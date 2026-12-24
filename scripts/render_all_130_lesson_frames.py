"""Render final still frames and a narration transcript for every curriculum lesson.

Frames show the completed visual state for each scene. They do not certify
animation timing or audio synchronization; those require video playback.
"""
from __future__ import annotations

import html
import argparse
import copy
import json
import re
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, ImageStat
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "output" / "previews" / "all_130_lesson_frames"
FRAMES = OUT / "frames"
RUNTIME = ROOT / "aivideo" / "design_stage_v28.html"
VIEWPORT = {"width": 1500, "height": 900}


def lesson_sort_key(value: object) -> tuple:
    text = str(value)
    match = re.match(r"([A-Za-z]+)(\d+)(.*)", text)
    if match:
        prefix, number, suffix = match.groups()
        return prefix.casefold(), int(number), suffix.casefold()
    return text.casefold(), 0, ""


def safe_id(value: object) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(value)).strip("_") or "lesson"


def collect_lessons(lesson_ids: list[str] | None = None, *, save_artifacts: bool = True) -> tuple[list[dict], list[dict]]:
    from aivideo import curriculum
    from aivideo.curriculum import lesson as get_lesson
    from aivideo.codelaunch_scene_guide import build_guide_plan
    from aivideo.desktop_lesson import desktop_steps
    from aivideo.desktop_stage import pack_lesson
    from aivideo.lesson_action_compiler import sanitize_video_teaching
    from aivideo.lesson_closing import add_lesson_closing
    from aivideo.manuscript_scene_builder import build_full_scene_plan
    from aivideo.teaching_speech import prepare_teaching_speech
    from aivideo.technical_terms import (
        expand_acronyms,
        expand_command_terms,
        materialize_term_cards,
        sanitize_command_term_artifacts,
    )

    if lesson_ids is None:
        lesson_ids = [
            key for key in curriculum.library()[1]
            if re.fullmatch(r"L\d{3}", str(key), re.I)
        ]
    lesson_ids = sorted(lesson_ids, key=lesson_sort_key)
    lessons: list[dict] = []
    failures: list[dict] = []
    for lesson_id in lesson_ids:
        try:
            source = get_lesson(lesson_id)
            pack = source.get("manuscript_pack") if isinstance(source, dict) else None
            plan = build_full_scene_plan(pack) if isinstance(pack, dict) else build_guide_plan(lesson_id)
            if plan is None:
                plan = curriculum.teaching_plan(source)

            add_lesson_closing(plan, source)
            expand_acronyms(plan)
            expand_command_terms(plan)
            materialize_term_cards(plan)

            for scene in plan.scenes:
                prepare_teaching_speech(scene)
            for scene in plan.scenes:
                visual = scene.visual if isinstance(scene.visual, dict) else {}
                scene.visual = visual
                visual["desktop_steps"] = desktop_steps(scene)
                sanitize_command_term_artifacts(scene)
            sanitize_video_teaching(plan)

            # Record the same per-setting source resolution used by the
            # production pipeline. This keeps routed previews aligned with
            # the final post-narration scene order instead of a stale audit.
            from aivideo.source_design_bridge import apply_source_designs
            from aivideo.v28_designs import resolve_scene_template

            routes_by_setting: dict[str, list[dict]] = {}
            for setting in ("basic", "detailed"):
                routed_plan = copy.deepcopy(plan)
                route_report = apply_source_designs(
                    routed_plan, lesson_id, native=True, prefer_runtime=True,
                    visual_detail=setting, allow_v41=True,
                )
                v28_details = {
                    int(item.get("scene", 0)): item
                    for item in route_report.get("v28_routes", [])
                    if isinstance(item, dict)
                }
                rows = []
                for route_index, routed_scene in enumerate(routed_plan.scenes, 1):
                    visual = routed_scene.visual if isinstance(routed_scene.visual, dict) else {}
                    source_design = visual.get("source_design") or {}
                    source_layer = str(source_design.get("library_version") or
                                        source_design.get("player") or "")
                    if source_layer == "v68":
                        source_layer = "v118"
                    if source_layer not in {"v118", "general_subject_v26", "general_basic_v26"}:
                        source_layer = "v28"
                    details = v28_details.get(route_index, {})
                    template_id = resolve_scene_template(routed_scene)[0] if source_layer == "v28" else None
                    rows.append({
                        "scene": route_index,
                        "title": str(routed_scene.title or f"Scene {route_index}"),
                        "layer": source_layer,
                        **({"scene_id": str(source_design.get("scene_id")),
                            "source_path": str(source_design.get("source_path") or "")}
                           if source_layer != "v28" else {}),
                        **({"template_id": str(details.get("template_id") or template_id)}
                           if details.get("template_id") or template_id else {}),
                        **({"reason": str(details.get("reason"))}
                           if details.get("reason") else {}),
                        **({"source_scene_id": str(details.get("source_scene_id"))}
                           if details.get("source_scene_id") else {}),
                    })
                routes_by_setting[setting] = rows

            scenes: list[dict] = []
            for scene_index, scene in enumerate(plan.scenes, start=1):
                visual = scene.visual if isinstance(scene.visual, dict) else {}
                steps = visual.get("desktop_steps") or desktop_steps(scene)
                packed = pack_lesson(scene, steps, with_intro=True)
                packed_steps = packed.get("scenes", [])
                scenes.append({
                    "index": scene_index,
                    "title": str(scene.title or f"Scene {scene_index}"),
                    "narration": str(scene.narration or "").strip(),
                    "steps": packed_steps,
                    "kind": str(getattr(scene, "kind", "") or ""),
                    "role": str(getattr(scene, "teaching_role", "") or ""),
                    "routes": {
                        setting: routes_by_setting[setting][scene_index - 1]
                        for setting in ("basic", "detailed")
                    },
                })

            lessons.append({
                "lesson_id": str(lesson_id),
                "title": str(source.get("title") or lesson_id),
                "course": str(source.get("course_title") or source.get("course_id") or ""),
                "source_type": "manuscript" if isinstance(pack, dict) else "guide fallback",
                "scenes": scenes,
            })
            # Keep the plan data and transcript available even if frame capture
            # is interrupted partway through the catalog.
            if save_artifacts and len(lessons) % 5 == 0:
                save_plan_artifacts(lessons, failures)
            print(f"Prepared {lesson_id}: {len(scenes)} scenes", flush=True)
        except Exception as exc:
            failures.append({"lesson_id": str(lesson_id), "error": str(exc)})
            print(f"Plan failed {lesson_id}: {exc}", flush=True)

    if save_artifacts:
        save_plan_artifacts(lessons, failures)
    return lessons, failures


def save_plan_artifacts(lessons: list[dict], failures: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "lesson_plans.json").write_text(
        json.dumps(lessons, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (OUT / "narration_scripts_all_130.md").write_text(
        build_transcript(lessons, failures), encoding="utf-8"
    )


def build_transcript(lessons: list[dict], failures: list[dict]) -> str:
    lines = [
        "# Curriculum narration scripts",
        "",
        f"Generated from {len(lessons)} current lesson plans.",
        "",
        "This is the engine's planned narration text, not an audio-verified transcript. "
        "Final voice pacing and scene synchronization need playback review.",
        "",
        "## Contents",
        "",
    ]
    for lesson in lessons:
        anchor = safe_id(lesson["lesson_id"]).lower()
        lines.append(f"- [{lesson['lesson_id']} — {lesson['title']}](#{anchor})")
    if failures:
        lines.extend(["", "## Lessons whose scene plan could not be built", ""])
        lines.extend(f"- {item['lesson_id']}: {item['error']}" for item in failures)
    for lesson in lessons:
        lines.extend([
            "",
            f"## {lesson['lesson_id']} — {lesson['title']}",
            "",
            f"Plan source: {lesson['source_type']}.",
            "",
        ])
        for scene in lesson["scenes"]:
            lines.extend([
                f"### Scene {scene['index']:02d}: {scene['title']}",
                "",
                scene["narration"] or "[No narration text in the current scene plan.]",
                "",
            ])
    return "\n".join(lines).rstrip() + "\n"


def scene_payloads(lesson: dict, scene: dict) -> list[dict]:
    raw = scene.get("steps") or []
    template_steps = []
    action_steps = []
    # pack_lesson stores a scene wrapper {n, s:[steps]}. Flatten that wrapper
    # before building the preview payload; passing the wrapper as an action
    # makes the runtime render only its background for card/action scenes.
    for item in raw:
        if not isinstance(item, dict):
            continue
        entries = item.get("s") if isinstance(item.get("s"), list) else [item]
        for step in entries:
            if not isinstance(step, dict):
                continue
            if step.get("tpl"):
                template_steps.append(step)
            else:
                action_steps.append(step)
    payloads = []
    for index, step in enumerate(template_steps, start=1):
        name = scene["title"] if len(template_steps) == 1 and not action_steps else f"{scene['title']} — Design {index}"
        payloads.append({
            "k": lesson["lesson_id"],
            "title": lesson["title"],
            "scenes": [{"tpl": step["tpl"], "data": step.get("data", {}), "n": name}],
        })
    if action_steps:
        payloads.append({
            "k": lesson["lesson_id"],
            "title": lesson["title"],
            "scenes": [{"n": scene["title"], "s": action_steps}],
        })
    return payloads or [{
        "k": lesson["lesson_id"],
        "title": lesson["title"],
        "scenes": [{"n": scene["title"], "s": raw}],
    }]


def merge_frames(frames: list[Image.Image]) -> Image.Image:
    frames = [frame.convert("RGB") for frame in frames]
    if len(frames) == 1:
        return frames[0]
    width, height = frames[0].size
    gap = 8
    canvas = Image.new("RGB", (len(frames) * width + (len(frames) - 1) * gap, height), "#101923")
    for index, frame in enumerate(frames):
        if frame.size != (width, height):
            frame = frame.resize((width, height), Image.Resampling.LANCZOS)
        canvas.paste(frame, (index * (width + gap), 0))
    return canvas


def capture_scene(page, lesson: dict, scene: dict, report: dict) -> bytes:
    captures: list[tuple[Image.Image, bytes]] = []
    for payload in scene_payloads(lesson, scene):
        state = page.evaluate("""async l=>{
          setL(l);
          await play(0);
          await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
          for(const a of document.getAnimations())try{a.finish()}catch(e){}
          document.querySelectorAll('#wbs svg').forEach(s=>{try{s.pauseAnimations();s.setCurrentTime(99999)}catch(e){}});
          document.querySelectorAll('#lp .b').forEach(b=>{
            b.style.opacity='1';b.classList.add('on','seen');b.classList.remove('cur');
            b.querySelectorAll('.tw').forEach(word=>word.classList.add('in'));
          });
          document.querySelectorAll('#lp .sn.now').forEach(x=>x.classList.remove('now'));
          $('cur').style.opacity=0;$('rip').style.opacity=0;
          return {text:$("lp").innerText.slice(0,160),windows:[...document.querySelectorAll('.win.on')].map(x=>x.id)};
        }""", payload)
        page.wait_for_timeout(35)
        # All active transitions were completed above. Avoid a second
        # animation-disable wait during each of the thousands of still captures.
        image_bytes = page.locator("#fit").screenshot(type="png")
        frame = Image.open(BytesIO(image_bytes)).convert("RGB")
        # A blue gradient/striped background has plenty of color variance even
        # when every lesson element is missing. Measure high-frequency visual
        # detail after downsampling instead, which picks up text, code, and UI.
        small = frame.convert("L").resize((240, 135))
        high_frequency = ImageChops.difference(small, small.filter(ImageFilter.GaussianBlur(2)))
        histogram = high_frequency.histogram()
        high_detail_ratio = sum(histogram[12:]) / max(1, sum(histogram))
        if high_detail_ratio < 0.01:
            report["blank_or_sparse"].append({
                "lesson_id": lesson["lesson_id"], "scene": scene["index"],
                "title": scene["title"], "high_detail_ratio": round(high_detail_ratio, 4),
                "runtime_state": state,
            })
        captures.append((frame, image_bytes))
    if len(captures) == 1:
        # Preserve the browser's already-encoded PNG. Recompressing every
        # single-design frame was needlessly expensive across 2,500 scenes.
        return captures[0][1]
    composite = merge_frames([frame for frame, _data in captures])
    output = BytesIO()
    composite.save(output, format="PNG")
    return output.getvalue()


def build_gallery(lessons: list[dict], failures: list[dict], report: dict) -> str:
    sections = []
    for lesson in lessons:
        lid = html.escape(safe_id(lesson["lesson_id"]))
        title = html.escape(lesson["title"])
        cards = []
        for scene in lesson["scenes"]:
            path = f"frames/{safe_id(lesson['lesson_id'])}_scene_{scene['index']:03d}.png"
            narration = html.escape(scene["narration"] or "No narration text in plan.")
            search_text = html.escape((lesson["lesson_id"] + " " + lesson["title"] + " " + scene["title"]).casefold(), quote=True)
            frame = (
                f"<a class='frame-link' href='{path}'><img loading='lazy' src='{path}' alt='Final frame: {html.escape(scene['title'], quote=True)}'></a>"
                if scene.get("frame") else "<div class='missing'>Frame could not be rendered. See render_report.json for details.</div>"
            )
            cards.append(
                f"<article class='scene' data-search='{search_text}'>"
                f"{frame}<div class='scene-info'><strong>{scene['index']:02d}. {html.escape(scene['title'])}</strong>"
                f"<details><summary>Narration</summary><p>{narration}</p></details></div></article>"
            )
        sections.append(
            f"<section class='lesson' id='{lid}' data-search='{html.escape((lesson['lesson_id']+' '+lesson['title']+' '+lesson['course']).casefold(), quote=True)}'>"
            f"<header><h2>{html.escape(lesson['lesson_id'])} · {title}</h2><span>{len(lesson['scenes'])} scenes · {html.escape(lesson['source_type'])}</span></header>"
            f"<div class='scene-grid'>{''.join(cards)}</div></section>"
        )
    failed = "".join(
        f"<li>{html.escape(item['lesson_id'])}: {html.escape(item['error'])}</li>"
        for item in failures
    )
    failures_section = f"<section class='failures'><h2>Plan build failures</h2><ul>{failed}</ul></section>" if failures else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>All curriculum lessons · final scene frames</title>
<style>
:root{{font:16px/1.5 'Segoe UI',system-ui,sans-serif;color:#172638;background:#eef2f5}}*{{box-sizing:border-box}}body{{margin:0}}.top{{position:sticky;top:0;z-index:5;background:#13233a;color:#fff;padding:16px max(20px,calc((100vw - 1600px)/2));box-shadow:0 3px 10px #0002}}.top h1{{margin:0 0 5px;font-size:25px}}.top p{{margin:0;color:#d7e1ec}}.tools{{display:flex;gap:12px;flex-wrap:wrap;margin-top:12px;align-items:center}}input{{font:inherit;min-width:min(440px,90vw);padding:10px 12px;border-radius:7px;border:1px solid #aab7c5}}#count{{font-weight:700;color:#fff}}main{{max-width:1700px;margin:auto;padding:20px}}.note{{background:#fff8df;border-left:4px solid #d99420;padding:12px 15px;margin:0 0 18px;border-radius:5px}}.lesson{{background:#fff;border:1px solid #cdd6df;border-radius:12px;margin:22px 0;padding:16px;scroll-margin-top:150px}}.lesson>header{{display:flex;justify-content:space-between;align-items:baseline;gap:14px;margin:0 0 13px;border-bottom:1px solid #e1e6eb;padding-bottom:9px}}h2{{margin:0;font-size:21px}}.lesson>header span{{color:#566778;font-size:14px}}.scene-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,480px),1fr));gap:14px}}.scene{{min-width:0;background:#f8fafc;border:1px solid #d7dfe7;border-radius:9px;overflow:hidden}}.frame-link{{display:block;background:#071421;cursor:zoom-in}}.scene img{{display:block;width:100%;aspect-ratio:16/9;object-fit:contain}}.missing{{aspect-ratio:16/9;display:grid;place-items:center;background:#fbe8e7;color:#8b2222;padding:18px;text-align:center}}.scene-info{{padding:9px 12px}}.scene-info strong{{display:block}}details{{margin-top:5px;color:#394c5e}}summary{{cursor:pointer;color:#2055a3;font-weight:650}}details p{{margin:6px 0 2px}}.failures{{background:#fff;border:1px solid #cdd6df;border-radius:10px;padding:16px}}dialog{{border:0;padding:0;background:#0b1119;color:white;border-radius:9px;max-width:98vw;max-height:96vh;box-shadow:0 16px 60px #0009}}dialog::backdrop{{background:#000c}}dialog img{{display:block;max-width:96vw;max-height:94vh;object-fit:contain}}@media(max-width:640px){{main{{padding:12px}}.lesson{{padding:10px}}.lesson>header{{display:block}}.lesson>header span{{display:block;margin-top:3px}}}}
</style></head><body>
<div class="top"><h1>Final scene frames for {len(lessons)} lessons</h1>
<p>Each image shows the completed still for one scene. Multi-design scenes are shown side by side at equal width.</p>
<div class="tools"><input id="search" type="search" placeholder="Search lesson ID, title, or scene"><span id="count"></span><a href="narration_scripts_all_130.md" style="color:#fff;font-weight:700">Open all narration scripts (Markdown)</a></div></div>
<main><p class="note"><strong>Frame review only:</strong> still images show the final visual state. They do not prove that animation timing, handoffs, or spoken audio are correct. The script transcript is planned narration, not a verified audio transcript.</p>
{''.join(sections)}{failures_section}</main>
<dialog id="zoom"><img alt="Expanded final scene frame"></dialog>
<script>
const search=document.getElementById('search'),count=document.getElementById('count');
function filter(){{const q=search.value.trim().toLowerCase();let visible=0;for(const lesson of document.querySelectorAll('.lesson')){{let any=false;for(const scene of lesson.querySelectorAll('.scene')){{const ok=!q||scene.dataset.search.includes(q)||lesson.dataset.search.includes(q);scene.hidden=!ok;if(ok)any=true}}lesson.hidden=!any;if(any)visible++}}count.textContent=visible+' lessons shown';}}
search.addEventListener('input',filter);filter();const dialog=document.getElementById('zoom');for(const a of document.querySelectorAll('.frame-link'))a.addEventListener('click',e=>{{e.preventDefault();const img=dialog.querySelector('img');img.src=a.href;img.alt=a.querySelector('img').alt;dialog.showModal()}});dialog.addEventListener('click',e=>{{if(e.target===dialog)dialog.close()}});
</script></body></html>"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume", action="store_true", help="reuse saved plans and rendered frames")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    FRAMES.mkdir(parents=True, exist_ok=True)
    report_path = OUT / "render_report.json"
    plans_path = OUT / "lesson_plans.json"
    if args.resume and report_path.is_file() and plans_path.is_file():
        lessons = json.loads(plans_path.read_text(encoding="utf-8"))
        report = json.loads(report_path.read_text(encoding="utf-8"))
        plan_ids = {item["lesson_id"] for item in lessons}
        report_ids = {item.get("lesson_id") for item in report.get("lessons", [])}
        if not (plan_ids & report_ids):
            # A previous interrupted run may have left a report for a different
            # lesson selection. Keep the fresh plans and actual image files.
            report["lessons"] = []
            report["page_errors"] = []
            report["blank_or_sparse"] = []
        else:
            report["lessons"] = [item for item in report.get("lessons", [])
                                 if item.get("lesson_id") in plan_ids]
        failed_ids = [item["lesson_id"] for item in report.get("plan_failures", [])
                      if item.get("lesson_id") not in plan_ids]
        rebuilt, failures = collect_lessons(failed_ids, save_artifacts=False) if failed_ids else ([], [])
        by_id = {item["lesson_id"]: item for item in lessons}
        by_id.update({item["lesson_id"]: item for item in rebuilt})
        lessons = sorted(by_id.values(), key=lambda item: lesson_sort_key(item["lesson_id"]))
        report["plan_failures"] = failures
        report["lesson_count"] = len(lessons)
        print(f"Resuming with {len(rebuilt)} rebuilt lessons; {len(lessons)} plans total", flush=True)
    else:
        lessons, failures = collect_lessons()
        report = {
            "runtime": str(RUNTIME), "lesson_count": len(lessons), "plan_failures": failures,
            "lessons": [], "page_errors": [], "blank_or_sparse": [],
        }
    save_plan_artifacts(lessons, failures)
    previous_reports = {item["lesson_id"]: item for item in report.get("lessons", [])}
    render_targets = []
    for lesson in lessons:
        existing_names = []
        for scene in lesson["scenes"]:
            name = f"{safe_id(lesson['lesson_id'])}_scene_{scene['index']:03d}.png"
            if (FRAMES / name).is_file():
                scene["frame"] = f"frames/{name}"
                existing_names.append(name)
        if existing_names and lesson["lesson_id"] not in previous_reports:
            previous_reports[lesson["lesson_id"]] = {
                "lesson_id": lesson["lesson_id"], "title": lesson["title"],
                "scene_count": len(lesson["scenes"]), "frames": existing_names, "errors": [],
            }
        needs_frames = any(
            not (FRAMES / f"{safe_id(lesson['lesson_id'])}_scene_{scene['index']:03d}.png").is_file()
            for scene in lesson["scenes"]
        )
        if needs_frames:
            render_targets.append(lesson)
    if render_targets:
        print(f"Rendering final frames for {len(render_targets)} lessons", flush=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport=VIEWPORT, device_scale_factor=1)
        page.on("pageerror", lambda error: report["page_errors"].append(str(error)))
        page.goto(RUNTIME.as_uri(), wait_until="domcontentloaded")
        page.wait_for_function('typeof window.setL === "function"', timeout=15000)
        page.wait_for_timeout(300)
        page.evaluate("""()=>{
          window.narrate=()=>Promise.resolve();
          const original=window.mk;
          window.mk=function(id){const handle=original(id);handle.sl=()=>Promise.resolve();return handle};
        }""")
        for lesson_index, lesson in enumerate(render_targets, start=1):
            lesson_report = previous_reports.get(lesson["lesson_id"], {
                "lesson_id": lesson["lesson_id"], "title": lesson["title"],
                "scene_count": len(lesson["scenes"]), "frames": [], "errors": [],
            })
            old_frame_names = set(lesson_report.get("frames", []))
            for scene in lesson["scenes"]:
                name = f"{safe_id(lesson['lesson_id'])}_scene_{scene['index']:03d}.png"
                frame_path = FRAMES / name
                if frame_path.is_file():
                    scene["frame"] = f"frames/{name}"
                    if name not in old_frame_names:
                        lesson_report.setdefault("frames", []).append(name)
                    continue
                try:
                    frame_data = capture_scene(page, lesson, scene, report)
                    frame_path.write_bytes(frame_data)
                    scene["frame"] = f"frames/{name}"
                    if name not in old_frame_names:
                        lesson_report.setdefault("frames", []).append(name)
                except Exception as exc:
                    lesson_report.setdefault("errors", []).append({"scene": scene["index"], "title": scene["title"], "error": str(exc)})
                    print(f"Frame failed {lesson['lesson_id']} scene {scene['index']}: {exc}", flush=True)
            previous_reports[lesson["lesson_id"]] = lesson_report
            report["lessons"] = [previous_reports[key] for key in sorted(previous_reports, key=lesson_sort_key)]
            print(f"Rendered {lesson_index}/{len(render_targets)} {lesson['lesson_id']}: {len(lesson_report['frames'])}/{lesson_report['scene_count']} scene frames", flush=True)
            if lesson_index % 5 == 0 or lesson_index == len(lessons):
                (OUT / "index.html").write_text(build_gallery(lessons, failures, report), encoding="utf-8")
                report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
                save_plan_artifacts(lessons, failures)
        browser.close()
    report["lessons"] = [previous_reports[key] for key in sorted(previous_reports, key=lesson_sort_key)]
    (OUT / "index.html").write_text(build_gallery(lessons, failures, report), encoding="utf-8")
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    save_plan_artifacts(lessons, failures)
    print(json.dumps({
        "lessons": len(lessons),
        "scenes": sum(len(item["scenes"]) for item in lessons),
        "frames": sum(len(item["frames"]) for item in report["lessons"]),
        "plan_failures": len(failures),
        "frame_failures": sum(len(item["errors"]) for item in report["lessons"]),
        "blank_or_sparse": len(report["blank_or_sparse"]),
        "page_errors": len(report["page_errors"]),
    }, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
