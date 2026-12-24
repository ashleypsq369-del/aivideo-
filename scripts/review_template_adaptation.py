"""Render a reproducible real-library adaptation with an explicit fixture plan."""
import json
from pathlib import Path

from aivideo.design_template_library import get_template
from aivideo.models import Scene
from aivideo.template_editing import inspect_template
from aivideo.visual_authoring import compile_scene_authoring


def main():
    root = Path(__file__).resolve().parents[1]
    out = root / "output/previews/template_adaptation_review"
    out.mkdir(parents=True, exist_ok=True)
    template = get_template("v68", "L002-S04")
    manifest = inspect_template(template)
    replacements = ["Weather", "Local forecast", "Main heading", "2", "Tomorrow",
                    "Forecast paragraph", "Forecast section", "3"]
    retained = {"My Portfolio": "Weather", "The tab says My Portfolio": "The tab says Weather",
                "1": "1", "file:///home/student/projects/codelaunch-site/index.html": "/forecast"}
    bindings = []
    for i, slot in enumerate(manifest["slots"]):
        text = replacements[i] if i < len(replacements) else retained[slot["original"]]
        bindings.append({"slot": slot["id"], "text": text, "evidence": text})
    narration = "The tab says Weather. The Main heading reads Local forecast. The Forecast section contains Tomorrow and a Forecast paragraph."
    source = narration + "\nApproved page labels: " + " | ".join(x["text"] for x in bindings)
    cues = []
    for target, phrase in [("tab", "The tab says Weather."), ("mh", "Main heading"), ("ps", "Forecast section")]:
        element = next(x for x in manifest["elements"] if x["id"] == target)
        cues.append({"element": element["key"], "phrase": phrase})
    plan = {"template_id": template["id"], "bindings": bindings, "artwork": [], "cues": cues}
    scene = Scene("teaching", "Weather page structure", narration=narration, source_excerpt=source,
                  visual={"template_edit_plan": plan})
    result = compile_scene_authoring(scene, lesson_id="REVIEW", scene_number=1, outdir=out)
    (out / "report.json").write_text(json.dumps({"plan_origin": "explicit_test_fixture_not_model_generated",
        "source": source, "edit_plan": plan, "result": result.to_dict(),
        "adaptation": scene.visual["authoring_contract"]}, indent=2), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.add_init_script("window.__AIVIDEO_CAPTURE__=true")
        page.goto(Path(result.html_path).as_uri())
        page.evaluate("engine.seek(4)")
        page.screenshot(path=str(out / "adapted_v68.png"))
        text = page.locator("body").inner_text()
        assert "My Portfolio" not in text and "codelaunch-site" not in text
        browser.close()
    print(result.html_path)


if __name__ == "__main__":
    main()
