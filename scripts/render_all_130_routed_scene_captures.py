"""Capture the actual per-scene visual selected by Basic and Detailed routing."""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "output" / "previews"
ROUTES = OUT / "all_130_scene_route_verification.json"
GALLERY = OUT / "all_130_design_routes.html"
CAPTURES = OUT / "all_130_design_route_captures"
LIBRARY = ROOT / "visual_library" / "custom_designs"
SOURCES = {
    "general_basic_v26": LIBRARY / "general_scenes_basic_v26.html",
    "general_subject_v26": LIBRARY / "general_scenes_subject_v26.html",
    "v118": LIBRARY / "scene_visuals_v118.html",
}
V28_RUNTIME = ROOT / "aivideo" / "design_stage_v28.html"
VIEWPORT = {"width": 1280, "height": 720}


def safe(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(value)).strip("_") or "scene"


def capture_native(page, layer: str, scene_id: str, out_path: Path) -> None:
    if layer == "v118":
        page.evaluate("""id => {
          const result = window.engine.load(id);
          if (!result || result.ok === false) throw Error('v118 scene not found: ' + id);
          window.engine.seek(1);
        }""", scene_id)
    else:
        page.evaluate("""id => {
          const i = DATA.findIndex(row => row.id === id);
          if (i < 0) throw Error('general scene not found: ' + id);
          const row = {...DATA[i]};
          V = [row];
          window.engine.load(0);
          window.engine.seek(1);
        }""", scene_id)
    page.wait_for_timeout(45)
    page.locator("#fit").first.screenshot(path=str(out_path), type="png", animations="disabled")


def create_gallery(db: dict) -> str:
    payload = json.dumps(db, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>All 130 lessons - routed scene captures</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f3f6f4;color:#18221e;font:15px/1.45 "Segoe UI",Arial,sans-serif}}header{{position:sticky;top:0;z-index:3;background:#fff;border-bottom:1px solid #d7e0db;padding:14px 22px;box-shadow:0 3px 12px #17231f0d}}.back{{display:inline-block;margin-bottom:6px;color:#245e4b;font-size:13px;font-weight:650;text-decoration:none}}h1{{font-size:24px;margin:0}}header p{{margin:4px 0 10px;color:#52635b}}.tools{{display:flex;gap:8px;align-items:center;flex-wrap:wrap}}input,button{{font:inherit;border:1px solid #cbd7d0;border-radius:7px;background:#fff;padding:8px 11px;color:inherit}}button{{cursor:pointer}}button.active{{background:#245e4b;color:white;border-color:#245e4b}}#search{{min-width:min(430px,90vw)}}#stats{{color:#53645b;font-size:13px}}main{{max-width:1500px;padding:18px;margin:auto}}#lessons{{display:grid;gap:12px}}details.lesson{{background:white;border:1px solid #d4ded8;border-radius:10px;overflow:hidden}}summary{{cursor:pointer;padding:13px 16px;font-weight:700;display:flex;justify-content:space-between;gap:16px}}summary small{{font-weight:500;color:#596a61}}.scenes{{padding:12px;border-top:1px solid #e2e9e4;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,500px),1fr));gap:14px}}article{{border:1px solid #d7e0db;border-radius:8px;overflow:hidden;background:#fafcfb}}article img{{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;background:#0e1822;cursor:zoom-in}}.info{{padding:9px 11px}}.info b{{display:block}}.meta{{color:#52635b;font-size:13px;margin-top:3px}}.missing{{aspect-ratio:16/9;display:grid;place-items:center;background:#fff1ee;color:#8d2b22;padding:20px;text-align:center}}dialog{{border:0;padding:0;background:#0b1119;border-radius:8px;max-width:98vw;max-height:96vh}}dialog::backdrop{{background:#000d}}dialog img{{display:block;max-width:96vw;max-height:94vh;object-fit:contain}}@media(max-width:650px){{summary{{display:block}}summary small{{display:block;margin-top:4px}}main{{padding:10px}}}}
</style></head><body><header><a class="back" href="/">Studio home</a><h1>Scene designs for all {db["lesson_count"]} lessons</h1><p>Open a lesson to inspect its captured scenes and routed design layer. Select any image to enlarge it.</p><div class="tools"><button class="mode active" data-mode="basic">Basic</button><button class="mode" data-mode="detailed">Detailed</button><input id="search" type="search" placeholder="Search lessons or scenes"><span id="stats"></span></div></header><main id="lessons"></main><dialog id="zoom"><img alt="Expanded routed scene"></dialog><script>
const DB={payload}; let mode='basic'; const q=document.getElementById('search');const captureUrl=p=>location.protocol==='file:'?p:'/scene-design-gallery/assets/'+encodeURIComponent(String(p).split('/').pop());
const e=s=>String(s??'').replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
function draw(){{const rows=DB.settings[mode].lessons;const query=q.value.trim().toLowerCase();let shown=0;document.getElementById('lessons').innerHTML=rows.map(l=>{{const scenes=l.scenes.filter(s=>!query||(l.lesson_id+' '+l.title+' '+s.title+' '+s.layer+' '+(s.scene_id||'')).toLowerCase().includes(query));if(!scenes.length)return '';shown++;return `<details class="lesson"><summary><span>${{e(l.lesson_id)}} · ${{e(l.title)}}</span><small>${{scenes.length}} scenes shown / ${{l.scene_count}} total · ${{Object.entries(l.scenes.reduce((a,s)=>(a[s.layer]=(a[s.layer]||0)+1,a),{{}})).map(([k,v])=>v+' '+k).join(' · ')}}</small></summary><div class="scenes">${{scenes.map(s=>{{const image=s.capture?`<img loading="lazy" src="${{e(captureUrl(s.capture))}}" alt="${{e(l.lesson_id)}} scene ${{s.scene}} · ${{e(s.title)}} · ${{e(s.layer)}}">`:`<div class="missing">No capture exists for this route. Check the capture report before treating this scene as verified.</div>`;return `<article>${{image}}<div class="info"><b>${{String(s.scene).padStart(2,'0')}} · ${{e(s.title)}}</b><div class="meta">Actual route: ${{e(s.layer)}}${{s.scene_id?' · '+e(s.scene_id):''}}${{s.template_id?' · '+e(s.template_id):''}}${{s.reason?' · '+e(s.reason):''}}</div></div></article>`}}).join('')}}</div></details>`}}).join('');document.getElementById('stats').textContent=`${{shown}} lessons shown · ${{rows.reduce((n,l)=>n+l.scenes.length,0).toLocaleString()}} routed scenes in this setting`;
document.querySelectorAll('#lessons img').forEach(img=>img.onclick=()=>{{const modal=document.getElementById('zoom');modal.querySelector('img').src=img.src;modal.querySelector('img').alt=img.alt;modal.showModal()}})}}
document.querySelectorAll('.mode').forEach(b=>b.onclick=()=>{{mode=b.dataset.mode;document.querySelectorAll('.mode').forEach(x=>x.classList.toggle('active',x===b));draw()}});q.oninput=draw;document.getElementById('zoom').onclick=x=>{{if(x.target.tagName==='DIALOG')x.target.close()}};draw();
</script></body></html>'''


def main() -> None:
    from scripts.render_all_130_lesson_frames import collect_lessons, capture_scene

    plans, plan_failures = collect_lessons(save_artifacts=False)
    db = {"source": "fresh post-narration production plans with per-setting source resolution",
          "lesson_count": len(plans), "settings": {}}
    for mode in ("basic", "detailed"):
        lesson_rows = []
        for lesson in plans:
            rows = [dict(scene["routes"][mode]) for scene in lesson["scenes"]]
            lesson_rows.append({"lesson_id": lesson["lesson_id"], "title": lesson["title"],
                                "scene_count": len(rows), "scenes": rows})
        counts = {}
        for lesson in lesson_rows:
            for scene in lesson["scenes"]:
                counts[scene["layer"]] = counts.get(scene["layer"], 0) + 1
        db["settings"][mode] = {"lessons": lesson_rows,
                                  "scene_total": sum(x["scene_count"] for x in lesson_rows),
                                  "route_counts": counts}
    CAPTURES.mkdir(parents=True, exist_ok=True)
    # Resolve each unique native source once. Every routed lesson scene still
    # points to its own captured file entry, with duplicate source captures reused.
    native_specs = {}
    for mode in ("basic", "detailed"):
        for lesson in db["settings"][mode]["lessons"]:
            for scene in lesson["scenes"]:
                if scene.get("layer") in SOURCES and scene.get("scene_id"):
                    key = (scene["layer"], scene["scene_id"])
                    native_specs.setdefault(key, scene)

    errors = []
    native_captures = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        for layer in SOURCES:
            needed = [(key, scene) for key, scene in native_specs.items() if key[0] == layer]
            if not needed:
                continue
            source = SOURCES[layer]
            if not source.is_file():
                errors.append({"layer": layer, "error": f"Missing source player: {source}"})
                continue
            page = browser.new_page(viewport=VIEWPORT, device_scale_factor=1)
            page.goto(source.as_uri(), wait_until="load")
            ready = "window.engine && window.engine.load && (typeof DATA !== 'undefined' || window.engine.scenes)"
            page.wait_for_function(ready, timeout=30000)
            page.add_style_tag(content="body{overflow:hidden!important}body>.wrap{width:100vw!important;height:100vh!important;max-width:none!important;margin:0!important;padding:0!important;display:block!important}body>.wrap>*:not(#fit){display:none!important}#fit{width:min(100vw,177.78vh)!important;height:min(56.25vw,100vh)!important;max-height:none!important;margin:0 auto!important;border-radius:0!important;box-shadow:none!important}#screen{transform:scale(min(calc(100vw / 1280),calc(100vh / 720)))!important;transform-origin:top left!important}")
            page.add_style_tag(content="#tbar,#task{display:none!important}")
            for ordinal, ((_, scene_id), scene) in enumerate(needed, 1):
                name = f"native_{safe(layer)}_{safe(scene_id)}.png"
                destination = CAPTURES / name
                try:
                    if not destination.is_file():
                        capture_native(page, layer, scene_id, destination)
                    native_captures[(layer, scene_id)] = f"all_130_design_route_captures/{name}"
                except Exception as exc:
                    errors.append({"layer": layer, "scene_id": scene_id, "error": str(exc)})
                if ordinal % 100 == 0:
                    print(f"Captured {ordinal}/{len(needed)} {layer} scenes", flush=True)
            page.close()
        browser.close()

    for mode in ("basic", "detailed"):
        for lesson in db["settings"][mode]["lessons"]:
            for scene in lesson["scenes"]:
                key = (scene.get("layer"), scene.get("scene_id"))
                if key in native_captures:
                    scene["capture"] = native_captures[key]

    plan_by_id = {item["lesson_id"]: item for item in plans}
    v28_count = sum(1 for mode in ("basic", "detailed")
                    for lesson in db["settings"][mode]["lessons"]
                    for scene in lesson["scenes"] if scene.get("layer") == "v28")
    v28_done = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1500, "height": 900}, device_scale_factor=1)
        page.goto(V28_RUNTIME.as_uri(), wait_until="domcontentloaded")
        page.wait_for_function('typeof window.setL === "function"', timeout=20000)
        page.evaluate("""()=>{window.narrate=()=>Promise.resolve();const original=window.mk;window.mk=function(id){const h=original(id);h.sl=()=>Promise.resolve();return h}}""")
        capture_report = {"blank_or_sparse": []}
        for mode in ("basic", "detailed"):
            for lesson in db["settings"][mode]["lessons"]:
                plan = plan_by_id.get(lesson["lesson_id"])
                if not plan:
                    continue
                by_index = {int(item["index"]): item for item in plan["scenes"]}
                if len(by_index) != lesson["scene_count"]:
                    errors.append({"lesson_id": lesson["lesson_id"], "setting": mode,
                                   "error": f"Current plan has {len(by_index)} scenes; route map has {lesson['scene_count']}."})
                    continue
                for scene in lesson["scenes"]:
                    if scene.get("layer") != "v28":
                        continue
                    name = f"v28_{mode}_{safe(lesson['lesson_id'])}_{int(scene['scene']):03d}.png"
                    destination = CAPTURES / name
                    try:
                        if not destination.is_file():
                            payload_scene = by_index[int(scene["scene"])]
                            frame_bytes = capture_scene(page, plan, payload_scene, capture_report)
                            # capture_scene returns exact browser PNG bytes for a
                            # single composition and merged PNG bytes otherwise.
                            destination.write_bytes(frame_bytes)
                        scene["capture"] = f"all_130_design_route_captures/{name}"
                        v28_done += 1
                    except Exception as exc:
                        errors.append({"lesson_id": lesson["lesson_id"], "scene": scene["scene"],
                                       "setting": mode, "error": str(exc)})
                    if v28_done % 50 == 0:
                        print(f"Captured {v28_done}/{v28_count} lesson-specific v28 scenes", flush=True)
        browser.close()

    for mode in ("basic", "detailed"):
        for lesson in db["settings"][mode]["lessons"]:
            for scene in lesson["scenes"]:
                if not scene.get("capture"):
                    scene["capture_error"] = "No actual scene capture was produced."

    GALLERY.write_text(create_gallery(db), encoding="utf-8")
    report = {"native_unique_scene_captures": len(native_specs),
              "v28_scene_captures": v28_done, "v28_scene_capture_target": v28_count,
              "current_plan_failures": plan_failures, "errors": errors,
              "unrendered_routes": sum(1 for mode in ("basic", "detailed")
                  for lesson in db["settings"][mode]["lessons"]
                  for scene in lesson["scenes"] if not scene.get("capture"))}
    (OUT / "all_130_scene_capture_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    ROUTES.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Gallery: {GALLERY}")


if __name__ == "__main__":
    main()
