"""Render a small, reproducible review set for the source-grounded composer."""

from __future__ import annotations

import html
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from aivideo.adaptive.profiles import get_profile
from aivideo.models import Scene
from aivideo.subject_library import get_subject
from aivideo.visual_authoring import compile_scene_authoring


OUTPUT = ROOT / "output" / "previews" / "design_playground" / "runs" / "final_engine_expanded"
GALLERY = ROOT / "output" / "previews" / "design_playground" / "final_engine_review.html"

EXAMPLES = (
    ("Planning lesson", "computer_science", "dark", "engine_only",
     "During planning, pick a user-visible outcome. Feature slicing connects the smallest useful input, request and display. Integration exposes disagreements about data shape. Start debugging at the first boundary where observed value differs from expected value."),
    ("Photosynthesis", "biology", "light", "engine_only",
     "Photosynthesis uses light and chlorophyll. Plants take in carbon dioxide and water. These inputs are converted into glucose. Oxygen is released."),
    ("Cause and result", "biology", "light", "engine_only",
     "Smoking causes lung damage. Lung damage increases the risk of disease. Prevention reduces exposure."),
    ("History timeline", "history", "paper", "engine_only",
     "In 1776, the declaration was adopted. In 1789, the constitution was ratified. In 1865, slavery was abolished."),
    ("Browser and server, library guided", "web_frontend", "dark", "library_guided",
     "A browser sends a request to a server. The server finds a file and sends a response. The browser displays the page."),
    ("Linear equation", "mathematics", "light", "engine_only",
     "To solve 3x + 5 = 20, subtract 5 to get 3x = 15. Divide by 3 so x = 5."),
    ("Energy comparison", "physics", "light", "engine_only",
     "Solar energy is replenished by sunlight and produces electricity without burning fuel at the point of generation. Coal is finite and releases carbon dioxide when burned. Both can provide electricity, but their fuel sources and emissions differ."),
    ("Plant and pollinator", "botany", "light", "engine_only",
     "A flower produces pollen in its anther. A bee carries pollen to another flower. The pollen reaches the stigma and helps the plant form seeds."),
    ("Water cycle source image", "hydrology", "light", "engine_only",
     "Water cycle: evaporation, condensation, precipitation, runoff, and groundwater."),
    ("Weather front", "meteorology", "dark", "engine_only",
     "A cold front forms when cooler air moves under warmer air. The warm air rises, cools, and can form clouds and rain. A weather map marks the boundary between the air masses."),
    ("Animal habitat", "zoology", "paper", "engine_only",
     "A habitat provides food, water, shelter, and space. Animals use those resources to survive. A change in habitat can change which species can live there."),
)


def render_screenshots(rows: list[dict[str, object]]) -> list[str]:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return ["Browser screenshot skipped because Python Playwright is unavailable."]

    messages: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page_errors: list[str] = []
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        for row in rows:
            html_path = Path(str(row["html_path"]))
            page.goto(html_path.as_uri(), wait_until="load")
            page.wait_for_timeout(1100)
            screenshot = OUTPUT / "frames" / f"{row['slug']}.png"
            screenshot.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(screenshot), full_page=True)
            row["screenshot"] = screenshot.relative_to(GALLERY.parent).as_posix()
        browser.close()
        messages.extend(page_errors or ["No browser script errors observed in rendered previews."])
    return messages


def main() -> int:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    for index, (title, subject_id, palette, reference_mode, narration) in enumerate(EXAMPLES, 1):
        lesson_id = "L001" if index == 1 else "SOURCE"
        scene = Scene("teaching", title, narration=narration, teaching_role="explain")
        scene.visual["theme"] = "dark" if palette == "dark" else "light"
        scene.visual["visual_detail"] = "detailed"
        if palette == "paper":
            scene.visual["palette"] = "paper"
        result = compile_scene_authoring(
            scene,
            lesson_id=lesson_id,
            scene_number=index,
            outdir=OUTPUT,
            subject_profile=get_subject(subject_id),
            learner=get_profile("visual_beginner"),
            reference_mode=reference_mode,
        )
        rows.append({
            "title": title,
            "route": result.route,
            "stable_ids": len(result.stable_ids),
            "warnings": list(result.warnings),
            "errors": list(result.errors),
            "html_path": result.html_path,
            "reference_mode": reference_mode,
            "template_adaptation": scene.visual.get("authoring_contract", {}).get("template_adaptation"),
            "slug": f"scene-{index:02d}",
        })

    browser_notes = render_screenshots(rows)
    for row in rows:
        row["html_link"] = Path(str(row["html_path"])).relative_to(GALLERY.parent).as_posix()
    (OUTPUT / "review_report.json").write_text(
        json.dumps({"examples": rows, "browser_notes": browser_notes}, indent=2),
        encoding="utf-8",
    )
    sections = []
    for row in rows:
        image = (f'<img src="{html.escape(str(row["screenshot"]))}" alt="Rendered {html.escape(str(row["title"]))} scene">'
                 if row.get("screenshot") else "")
        sections.append(
            '<section class="scene"><header><h2>' + html.escape(str(row["title"]))
            + '</h2><span>' + html.escape(str(row["route"])) + ' · '
            + str(row["stable_ids"]) + ' animated targets</span></header>' + image
            + '<a href="' + html.escape(str(row["html_link"])) + '">Open generated HTML and animation</a>'
            + ('<p class="issue">Warnings: ' + html.escape(", ".join(row["warnings"])) + '</p>'
               if row["warnings"] else "")
            + ('<p class="issue">Errors: ' + html.escape(", ".join(row["errors"])) + '</p>'
               if row["errors"] else "") + '</section>'
        )
    document = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Scene authoring review</title><style>*{box-sizing:border-box}body{margin:0;background:#f2f4f2;color:#17231f;font:16px/1.5 Segoe UI,Arial,sans-serif}main{max-width:1500px;margin:auto;padding:28px}header{display:flex;justify-content:space-between;align-items:center;gap:14px}h1{margin:0;font-size:32px}.scene{margin:24px 0;padding:20px;background:#fff;border:1px solid #d3dcd7;border-radius:12px}.scene header{margin-bottom:12px}.scene h2{margin:0;font-size:21px}.scene header span{color:#52615a}.scene img{display:block;width:100%;height:auto;border:1px solid #d8dfdb}.scene a{display:inline-block;margin-top:12px;color:#125f4b}.issue{color:#8a2e2e}@media(max-width:760px){main{padding:14px}.scene header{align-items:flex-start;flex-direction:column}}</style><main><h1>Scene authoring review</h1><p>Frames link to generated HTML. Engine-only cases use built-in composition rules. Library-guided cases adapt an editable source design when its content fits, then fall back safely when it does not.</p>''' + "".join(sections) + '</main></html>'
    GALLERY.parent.mkdir(parents=True, exist_ok=True)
    GALLERY.write_text(document, encoding="utf-8")
    for row in rows:
        print(f"{row['title']}: {row['route']}, targets={row['stable_ids']}, warnings={len(row['warnings'])}, errors={len(row['errors'])}")
    print("Browser notes: " + "; ".join(browser_notes))
    print(f"Gallery: {GALLERY}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
