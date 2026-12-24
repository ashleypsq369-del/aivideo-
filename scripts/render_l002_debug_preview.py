"""Render checkpoints from the actual L002 manuscript debugging sequence."""
from __future__ import annotations

import json
import re
import sys
from html import escape
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from aivideo.curriculum import lesson
from aivideo.desktop_lesson import desktop_steps
from aivideo.manuscript_scene_builder import build_full_scene_plan


TEMPLATE = ROOT / "aivideo" / "design_stage_v28.html"
OUT = ROOT / "output" / "previews"
IMAGES = OUT / "l002_debug_scene"


def _caption(index: int, scene_title: str, action: dict) -> tuple[str, str]:
    win = str(action.get("win") or "")
    if action.get("card"):
        label = "Lesson card · " + str(action["card"].get("t") or action["card"].get("k") or "card")
    elif action.get("dt"):
        label = "Browser Developer Tools · " + str(action["dt"].get("tab") or "Elements")
    elif action.get("br"):
        label = "Browser · " + str(action["br"].get("ti") or "page preview")
    elif action.get("code") or action.get("edit"):
        label = "VS Code · " + str((action.get("code") or action.get("edit") or {}).get("f") or "index.html")
    elif action.get("pr"):
        label = "Thinking pause · answer stays on the question card"
    elif action.get("show") == "all":
        label = "Reveal the answer on the same question card"
    else:
        label = {"vs": "VS Code", "br": "Browser", "dt": "Developer Tools", "lb": "Lesson card"}.get(win, "Lesson scene")
    speech = re.sub(r"\s+", " ", str(action.get("say") or "")).strip()
    return f"Checkpoint {index:02d} · {scene_title}: {label}", speech


def main() -> None:
    pack = lesson("L002")["manuscript_pack"]
    plan = build_full_scene_plan(pack)
    target_titles = {"Debug the misplaced heading", "Fix it and verify the page"}
    scenes = [item for item in plan.scenes if item.title in target_titles]
    if {item.title for item in scenes} != target_titles:
        raise RuntimeError("The L002 manuscript plan is missing its debug or fix-and-verify scene.")
    actions = [(scene.title, action) for scene in scenes for action in desktop_steps(scene)]
    if not actions:
        raise RuntimeError("The L002 debugging scenes compiled to no visible actions.")

    OUT.mkdir(parents=True, exist_ok=True)
    IMAGES.mkdir(parents=True, exist_ok=True)
    page_errors: list[str] = []
    rendered = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        page.goto(TEMPLATE.as_uri(), wait_until="load")
        page.wait_for_function("typeof window.setL === 'function' && typeof window.step === 'function'")
        page.evaluate("setL({k:'L002 DEBUG PREVIEW',title:'Debug the misplaced heading',scenes:[]})")
        page.evaluate("""() => {
          ++run; paused = true;
          if (window.speechSynthesis) speechSynthesis.cancel();
          const h = window.__debugPreviewH = mk(run);
          h.sl = async () => {};
          h.say = async () => {};
          h.pr = async () => {};
          h.mv = async () => {};
        }""")
        for index, (scene_title, action) in enumerate(actions, start=1):
            page.evaluate("async action => { await step(window.__debugPreviewH, action); }", action)
            page.wait_for_timeout(120)
            image_name = f"checkpoint-{index:02d}.png"
            page.locator("#screen").screenshot(path=str(IMAGES / image_name), animations="disabled")
            title, speech = _caption(index, scene_title, action)
            rendered.append({"image": image_name, "title": title, "speech": speech,
                             "scene": scene_title, "action": action})
        browser.close()

    if page_errors:
        raise RuntimeError("Browser errors while rendering L002 debug checkpoints: " + " | ".join(page_errors))

    cards = []
    for item in rendered:
        desc = f'<p class="speech">{escape(item["speech"])}</p>' if item["speech"] else ""
        cards.append('<article><h2>' + escape(item["title"]) + '</h2>' + desc +
                     '<img src="l002_debug_scene/' + escape(item["image"]) + '" alt="' +
                     escape(item["title"]) + '"></article>')
    html = ('<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>L002 debug scene visual review</title>'
            '<style>body{margin:0;padding:24px;background:#eaf0f4;color:#172536;font:16px/1.5 Segoe UI,Arial,sans-serif}'
            'h1{margin:0 0 8px}.note{max-width:1000px;color:#455768;margin:0 0 24px}'
            'main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,620px),1fr));gap:24px}'
            'article{min-width:0}h2{font-size:18px;margin:0 0 6px}.speech{margin:0 0 10px;color:#40546a;min-height:3em}'
            'img{display:block;width:100%;height:auto;border:1px solid #becbd4;border-radius:8px;box-shadow:0 5px 16px #14243a22}'
            '</style><h1>Lesson 2 · Debugging scene preview</h1>'
            '<p class="note">These checkpoints are rendered from the lesson’s actual manuscript actions, in sequence. They show the editor, browser, Elements evidence, the same-card question and answer, and the debugging record as the scene progresses.</p>'
            '<main>' + ''.join(cards) + '</main></html>')
    (OUT / "l002_debug_scene_preview.html").write_text(html, encoding="utf-8")
    manifest = {"lesson": "L002", "scenes": [scene.title for scene in scenes],
                "narration": {scene.title: scene.narration for scene in scenes},
                "checkpoint_count": len(rendered), "checkpoints": rendered}
    (OUT / "l002_debug_scene_preview.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Rendered {len(rendered)} manuscript-driven debug and fix checkpoints to {OUT / 'l002_debug_scene_preview.html'}")


if __name__ == "__main__":
    main()
