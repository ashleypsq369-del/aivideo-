"""Build a visual regression review for manuscript and non-lesson inputs.

The outputs are written under output/previews/design_skill_review. This uses
the production source-design selector and HTML/SVG authoring compiler; it does
not synthesize lesson facts for the samples.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from aivideo.design_orchestrator import stamp_presentation
from aivideo.models import Scene, ScenePlan
from aivideo.source_design_bridge import apply_source_designs, source_catalog
from aivideo.subject_library import detect_subject
from aivideo.visual_authoring import compile_scene_authoring
from aivideo.design_skills import compile_design_skills


OUT = ROOT / "output" / "previews" / "design_skill_review"
LESSON_PATH = ROOT / "curriculum" / "generated_lessons" / "L001.json"
NONLESSON_PATH = ROOT / "samples" / "lesson.txt"


def _write_lesson_preview() -> dict:
    data = json.loads(LESSON_PATH.read_text(encoding="utf-8"))
    candidates = [
        row
        for stage in data.get("stages", [])
        for row in stage.get("video_scenes", [])
        if "browser/server mental model" in str(row.get("title", "")).casefold()
    ]
    if len(candidates) != 1:
        raise RuntimeError("Could not identify the L001 browser/server manuscript scene.")
    source = candidates[0]
    profile, profile_report = detect_subject(
        source.get("narration", ""), topic="web development"
    )
    scene = Scene(
        kind="teaching",
        title=source["title"],
        narration=source.get("narration", ""),
        teaching_role="explain",
        source_refs=list(source.get("source_refs", [])),
        visual={
            "teaching_format": "animated_explainer",
            "explanation_depth": "detailed",
            "visual_detail": "detailed",
            "theme": "dark",
        },
    )
    plan = ScenePlan(data["title"], [scene], format="deep_dive", length="long")
    stamp_presentation(
        plan, "L001", subject_profile=profile, teaching_format="animated_explainer",
        visual_detail="detailed", theme="dark", allow_v41=True,
    )
    design_report = apply_source_designs(
        plan, "L001", native=True, visual_detail="detailed", allow_v41=True
    )
    contract = compile_design_skills(
        scene, lesson_id="L001", subject_profile=profile,
        explanation_depth="detailed", visual_detail="detailed",
        allow_v41=True, theme="dark",
    )
    row = compile_scene_authoring(
        scene, lesson_id="L001", scene_number=4, outdir=OUT,
        subject_profile=profile, explanation_depth="detailed",
        presentation_contract=scene.visual.get("presentation_contract"),
        allow_generated=True,
    )
    source_id = (scene.visual.get("source_design") or {}).get("scene_id")
    player_path = Path((scene.visual.get("source_design") or {}).get("source_path", ""))
    if not source_id or not player_path.is_file():
        raise RuntimeError("L001 exact design did not resolve to an available source player.")
    catalog_counts = {key: len(rows) for key, rows in source_catalog(prefer_runtime=False).items()}
    player_copy = OUT / "lesson_v41_native.html"
    source_html = player_path.read_text(encoding="utf-8", errors="replace")
    bootstrap = (
        "<script>setTimeout(()=>{if(window.engine){window.engine.load('"
        + source_id
        + "');window.engine.seek(5);}},80);</script>"
    )
    head_close = source_html.rfind("</head>")
    if head_close >= 0:
        source_html = source_html[:head_close] + (
            "<style>#tbar{display:none!important}</style>" + source_html[head_close:]
        )
    body_close = source_html.rfind("</body>")
    if body_close >= 0:
        source_html = source_html[:body_close] + bootstrap + source_html[body_close:]
    else:
        source_html += bootstrap
    player_copy.write_text(source_html, encoding="utf-8")
    result = {
        "sample": "lesson manuscript",
        "source_file": str(LESSON_PATH.relative_to(ROOT)),
        "source_reference": source.get("source_refs", []),
        "subject": profile.id,
        "subject_detection": profile_report,
        "selection": design_report,
        "design_skill_contract": contract,
        "authoring_result": row.to_dict(),
        "native_player_file": str(player_copy.relative_to(ROOT)),
        "native_scene_id": source_id,
        "narration": source.get("narration", ""),
        "catalog_counts": catalog_counts,
    }
    if source_id != "L001-S04" or (scene.visual.get("source_design") or {}).get("player") != "v41":
        raise AssertionError("The L001 browser/server manuscript did not select exact v41 L001-S04.")
    if not contract["quality"]["source_facts_preserved"]:
        raise AssertionError("Lesson source-grounding quality gate failed.")
    return result


def _write_nonlesson_preview() -> dict:
    text = NONLESSON_PATH.read_text(encoding="utf-8").strip()
    source_facts = [
        {
            "heading": "Reduce infection risk",
            "evidence": "Sleeping under insecticide treated bed nets reduces infection.",
            "icon": "shield-check",
        },
        {
            "heading": "Limit breeding places",
            "evidence": "Clean surroundings help reduce places where mosquitoes breed.",
            "icon": "sprout",
        },
        {
            "heading": "Test promptly",
            "evidence": "Clinics can test patients quickly with a rapid blood test.",
            "icon": "test-tube",
        },
        {
            "heading": "Treat early",
            "evidence": "Early testing and treatment save lives.",
            "icon": "heart-pulse",
        },
    ]
    for fact in source_facts:
        if fact["evidence"] not in text:
            raise AssertionError("A non-lesson visual fact is not present in its supplied source.")
    narration = " ".join(fact["evidence"] for fact in source_facts)
    profile, profile_report = detect_subject(text, topic="malaria prevention and care")
    scene = Scene(
        kind="teaching",
        title="Malaria prevention and early care",
        narration=narration,
        teaching_role="explain",
        source_excerpt=text,
        visual={
            "facts": source_facts,
            "teaching_format": "animated_explainer",
            "explanation_depth": "detailed",
            "visual_detail": "detailed",
            "theme": "dark",
        },
    )
    contract = compile_design_skills(
        scene, lesson_id="SOURCE", subject_profile=profile,
        explanation_depth="detailed", visual_detail="detailed",
        allow_v41=True, theme="dark",
    )
    row = compile_scene_authoring(
        scene, lesson_id="SOURCE", scene_number=1, outdir=OUT,
        subject_profile=profile, explanation_depth="detailed",
        presentation_contract={
            "teaching_format": "animated_explainer",
            "visual_detail": "detailed",
            "allow_v41": True,
            "theme": "dark",
        },
        allow_generated=True,
    )
    report = {
        "sample": "non-lesson source text",
        "source_file": str(NONLESSON_PATH.relative_to(ROOT)),
        "subject": profile.id,
        "subject_detection": profile_report,
        "design_skill_contract": contract,
        "authoring_result": row.to_dict(),
        "narration": narration,
        "source_facts": source_facts,
    }
    if row.mode != "generated_html" or row.html_path is None:
        raise AssertionError(
            f"Expected an editable generated scene for non-lesson text, got {row.mode}."
        )
    generated = Path(row.html_path)
    html_text = generated.read_text(encoding="utf-8")
    for fact in source_facts:
        if html.escape(fact["heading"], quote=True) not in html_text:
            raise AssertionError("Generated design is missing a source-grounded fact heading.")
        if html.escape(fact["evidence"], quote=True) not in html_text:
            raise AssertionError("Generated design is missing a source-grounded fact.")
    if contract["composition"]["route"] != "fact_grid":
        raise AssertionError("The non-lesson source did not select the evidence-grid design route.")
    return report


def _write_review_page(lesson: dict, nonlesson: dict) -> Path:
    lesson_image = "lesson_v41_frame.png"
    nonlesson_image = "nonlesson_malaria_frame.png"
    lesson_narration = html.escape(lesson["narration"])
    nonlesson_narration = html.escape(nonlesson["narration"])
    selected_lesson = html.escape(
        f"{lesson['native_scene_id']} · {lesson['design_skill_contract']['design']['player']} · exact lesson scene"
    )
    nonlesson_design = nonlesson["design_skill_contract"]["design"]
    selected_nonlesson = html.escape(
        f"{nonlesson['authoring_result']['route']} · {nonlesson_design['player']} · {nonlesson['subject']}"
    )
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Design skill review</title><style>
:root{{--ink:#edf3fb;--muted:#a8b7ca;--panel:#111c2d;--line:#2b3d55;--accent:#60d1df;background:#0b1320;color:var(--ink);font:16px/1.5 Segoe UI,Arial,sans-serif}}
*{{box-sizing:border-box}}body{{margin:0}}header{{padding:24px clamp(20px,4vw,64px);border-bottom:1px solid var(--line)}}h1{{margin:0;font-size:clamp(28px,3vw,42px)}}header p{{color:var(--muted);margin:8px 0 0}}main{{max-width:1600px;margin:auto;padding:28px clamp(16px,3vw,44px) 48px}}
.samples{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px;align-items:start}}article{{min-width:0;background:var(--panel);border:1px solid var(--line);border-radius:18px;overflow:hidden}}
.head{{padding:22px 24px 16px}}.tag{{color:var(--accent);font-size:12px;font-weight:800;letter-spacing:.12em;text-transform:uppercase}}h2{{font-size:23px;margin:6px 0}}.meta{{color:var(--muted);font-size:14px}}
figure{{margin:0;background:#050a12}}img{{display:block;width:100%;aspect-ratio:16/9;object-fit:contain}}.body{{padding:18px 24px 24px}}.body h3{{font-size:14px;text-transform:uppercase;letter-spacing:.08em;color:var(--accent);margin:0 0 8px}}.body p{{margin:0;color:#e0e8f2;line-height:1.55}}.links{{display:flex;gap:12px;flex-wrap:wrap;margin-top:18px}}a{{color:#83deea}}.warning{{padding:18px 20px;background:#231c10;border:1px solid #73552b;border-radius:12px;color:#ffe1a1;margin:0 0 22px}}
@media(max-width:900px){{.samples{{grid-template-columns:1fr}}}}
</style></head><body><header><h1>Generated scene review</h1><p>Two source cases run through the engine's design selection and scene renderer.</p></header>
<main><p class="warning">Review build only. The lesson panel uses its exact authored v41 scene. The non-lesson panel is a new editable scene composed from facts checked against the supplied text.</p>
<div class="samples">
<article><div class="head"><div class="tag">Lesson manuscript · L001</div><h2>Browser and server</h2><div class="meta">Selected design: {selected_lesson}</div></div>
<figure><img src="{lesson_image}" alt="Exact L001 v41 browser and server scene"></figure><div class="body"><h3>Lesson narration</h3><p>{lesson_narration}</p><div class="links"><a href="lesson_v41_native.html" target="_blank">Open v41 player at the selected scene</a></div></div></article>
<article><div class="head"><div class="tag">Non-lesson source text · malaria</div><h2>Prevention and early care</h2><div class="meta">Selected design: {selected_nonlesson}</div></div>
<figure><img src="{nonlesson_image}" alt="Engine-composed malaria evidence grid"></figure><div class="body"><h3>Source-grounded narration</h3><p>{nonlesson_narration}</p><div class="links"><a href="authoring/{html.escape(Path(nonlesson['authoring_result']['html_path']).name)}" target="_blank">Open editable generated scene</a></div></div></article>
</div></main></body></html>"""
    target = OUT / "index.html"
    target.write_text(page, encoding="utf-8")
    return target


def _render_and_check(lesson: dict, nonlesson: dict) -> dict:
    from playwright.sync_api import sync_playwright

    errors: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        lesson_page = browser.new_page(viewport={"width": 1280, "height": 720})
        lesson_page.on("pageerror", lambda error: errors.append("lesson: " + str(error)))
        lesson_page.goto(Path(lesson["native_player_file"]).resolve().as_uri(), wait_until="load")
        lesson_page.wait_for_function("window.engine && typeof window.engine.load === 'function'")
        lesson_page.add_style_tag(content="#tbar{display:none!important}")
        loaded = lesson_page.evaluate(
            "([id]) => { const result=window.engine.load(id); window.engine.seek(5); return result; }",
            [lesson["native_scene_id"]],
        )
        if not loaded or not loaded.get("ok"):
            raise AssertionError("The native v41 lesson scene did not load in Chromium.")
        lesson_page.wait_for_timeout(150)
        lesson_page.locator("#screen").screenshot(path=str(OUT / "lesson_v41_frame.png"))
        native_visible = lesson_page.locator("#screen").evaluate(
            "el => getComputedStyle(el).width !== '0px' && el.getBoundingClientRect().height > 0"
        )
        taskbar_hidden = lesson_page.locator("#tbar").evaluate(
            "el => getComputedStyle(el).display === 'none'"
        )
        if not native_visible:
            raise AssertionError("The v41 lesson scene rendered an empty frame.")
        if not taskbar_hidden:
            raise AssertionError("The decorative v41 taskbar is still visible.")
        lesson_page.close()

        generated_path = Path(nonlesson["authoring_result"]["html_path"]).resolve()
        generated_page = browser.new_page(viewport={"width": 1280, "height": 720})
        generated_page.on("pageerror", lambda error: errors.append("non-lesson: " + str(error)))
        generated_page.goto(generated_path.as_uri(), wait_until="load")
        generated_page.wait_for_timeout(250)
        generated_page.evaluate("""() => document.querySelectorAll('[data-source-fact="true"]').forEach(el => {
          el.classList.remove('hidden'); el.classList.add('visible');
        })""")
        result = generated_page.evaluate("""() => ({
          title:document.querySelector('#scene-title')?.textContent,
          cards:document.querySelectorAll('.evidence-card').length,
          bodyWidth:document.body.scrollWidth,
          viewportWidth:innerWidth,
          bodyHeight:document.body.scrollHeight,
          viewportHeight:innerHeight,
          missingTargets:(window.AUTHORING?.timeline||[]).flatMap(row=>row.operations||[])
            .filter(op=>!document.getElementById(op.target)).map(op=>op.target)
        })""")
        if result["cards"] != 4:
            raise AssertionError(f"Expected four source-grounded malaria cards, found {result['cards']}.")
        if result["bodyWidth"] > result["viewportWidth"] or result["bodyHeight"] > result["viewportHeight"]:
            raise AssertionError("The generated non-lesson scene overflows its 16:9 frame.")
        if result["missingTargets"]:
            raise AssertionError("Generated narration timeline has missing DOM targets.")
        generated_page.screenshot(path=str(OUT / "nonlesson_malaria_frame.png"))
        browser.close()
    if errors:
        raise AssertionError("Browser rendering errors: " + "; ".join(errors))
    return {"browser_errors": errors, "native_scene_visible": native_visible,
            "taskbar_hidden": taskbar_hidden, **result}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lesson = _write_lesson_preview()
    nonlesson = _write_nonlesson_preview()
    browser_report = _render_and_check(lesson, nonlesson)
    review = _write_review_page(lesson, nonlesson)
    report = {
        "version": "1.0",
        "review_page": str(review.relative_to(ROOT)),
        "lesson": lesson,
        "nonlesson": nonlesson,
        "render_check": browser_report,
    }
    (OUT / "review_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(review.resolve())
    print((OUT / "review_report.json").resolve())
    print(json.dumps({"lesson_design": lesson["design_skill_contract"]["design"],
                      "nonlesson_design": nonlesson["design_skill_contract"]["design"],
                      "render_check": browser_report}, ensure_ascii=True))


if __name__ == "__main__":
    main()
