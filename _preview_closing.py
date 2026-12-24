"""Capture previews for the three split closing boards."""
from __future__ import annotations

import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

from aivideo.desktop_lesson import desktop_steps
from aivideo.lesson_closing import add_lesson_closing
from aivideo.models import Scene, ScenePlan
from aivideo.technical_terms import expand_acronyms, materialize_term_cards

ROOT = Path(__file__).resolve().parent
HTML = ROOT / "aivideo" / "design_stage_v28.html"
OUT = ROOT / "output" / "closing_previews"


def chromium_exe() -> str:
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    candidates = [
        local / "ms-playwright" / "chromium-1200" / "chrome-win64" / "chrome.exe",
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    for path in candidates:
        if path.is_file():
            return str(path)
    raise SystemExit("No Chromium/Chrome executable found")


def build_plan() -> ScenePlan:
    plan = ScenePlan("L001 · How the Web Works", [
        Scene(
            "summary",
            "Independent task — attempt before solution",
            narration=(
                "Now it's your turn to try: Create a local project folder with "
                "index.html, style.css and script.js; confirm the working directory "
                "and files from the terminal. Use your notes and the starter project "
                "rather than copying the worked example. The starter project is at "
                "L001_starter/. When you're done, explain the choices you made."
            ),
            teaching_role="recap",
            takeaway="You can confirm the working folder with pwd and ls.",
            visual={
                "type": "demo",
                "deliverable": (
                    "Create a local project folder with index.html, style.css and "
                    "script.js; confirm the working directory and files from the terminal."
                ),
            },
        ),
    ])
    add_lesson_closing(plan, {
        "lesson_id": "L001",
        "course_id": "CL01",
        "concepts": [
            "browser/server mental model",
            "VS Code interface",
            "folders and files",
        ],
    })
    expand_acronyms(plan)
    materialize_term_cards(plan)
    return plan


def scene_boot(scene: Scene) -> dict:
    steps = desktop_steps(scene)
    if not steps:
        raise SystemExit(f"No steps for {scene.title}")
    first = steps[0]
    if first.get("tpl"):
        return {
            "title": scene.title,
            "scenes": [{"tpl": first["tpl"], "data": first.get("data") or {}}],
        }
    # Fallback: pack native steps into a saved lesson boot
    return {
        "title": scene.title,
        "scenes": [{"n": scene.title, "s": steps}],
    }


def capture(page, boot: dict, path: Path) -> None:
    page.evaluate(
        """(boot) => {
          setL(boot);
          play(0);
        }""",
        boot,
    )
    page.wait_for_timeout(1400)
    page.screenshot(path=str(path), full_page=False)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    plan = build_plan()
    labels = ["01_task_lv-gp", "02_summary_lv-recap", "03_next_lv-intro"]
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=chromium_exe(),
            headless=True,
        )
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.goto(HTML.as_uri(), wait_until="domcontentloaded", timeout=120_000)
        page.wait_for_function("typeof window.setL === 'function'", timeout=120_000)
        for label, scene in zip(labels, plan.scenes):
            boot = scene_boot(scene)
            out = OUT / f"{label}.png"
            capture(page, boot, out)
            print(out)
            meta = {
                "title": scene.title,
                "teaching_role": scene.teaching_role,
                "closing_kind": (scene.visual or {}).get("closing_kind"),
                "template": ((desktop_steps(scene) or [{}])[0] or {}).get("tpl"),
                "narration": scene.narration,
            }
            (OUT / f"{label}.json").write_text(
                json.dumps(meta, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        browser.close()
    index = OUT / "index.html"
    cards = []
    for label in labels:
        cards.append(
            f'<section><h2>{label}</h2><img src="{label}.png" alt="{label}"></section>'
        )
    index.write_text(
        "<!doctype html><meta charset=utf-8><title>Closing previews</title>"
        "<style>body{font:16px system-ui;max-width:1100px;margin:24px auto;padding:0 16px;"
        "background:#f4f6fa;color:#172033}section{background:#fff;border:1px solid #dbe2ee;"
        "border-radius:12px;padding:16px;margin:18px 0}img{width:100%;border-radius:8px;"
        "border:1px solid #e7ebf2}h1{margin-bottom:4px}p{color:#526078}</style>"
        "<h1>Closing scene previews</h1>"
        "<p>Task (lv-gp) · Summary (lv-recap) · Next lesson (lv-intro)</p>"
        + "".join(cards),
        encoding="utf-8",
    )
    print(index)


if __name__ == "__main__":
    main()
