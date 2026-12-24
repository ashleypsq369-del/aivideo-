"""Check subject, asset, route, and animation contracts for visual authoring."""

from __future__ import annotations

import json
import re
import tempfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from aivideo.adaptive.profiles import LearnerProfile
from aivideo.models import Scene
from aivideo.subject_library import get_subject, subject_catalog
from aivideo.visual_assets import best_source_image, catalog, search_icons, search_visuals
from aivideo.visual_authoring import compile_scene_authoring


EXAMPLES = (
    ("process", "computer_science", "process_flow", "dark", "Input arrives. The system checks the value. The screen shows the result."),
    ("source diagram", "botany", "diagram", "light", "A flower produces pollen in its anther. A bee carries pollen to another flower. The pollen reaches the stigma and helps the plant form seeds."),
    ("equation", "mathematics", "equation_board", "light", "To solve 3x + 5 = 20, subtract 5 to get 3x = 15. Divide by 3 so x = 5."),
    ("timeline", "history", "timeline", "paper", "In 1776, the declaration was adopted. In 1789, the constitution was ratified. In 1865, slavery was abolished."),
    ("comparison", "physics", "comparison", "light", "Solar energy is replenished by sunlight. Coal is finite and releases carbon dioxide when burned. Both can provide electricity."),
    ("software surface", "web_frontend", "tool_surface", "dark", "A browser sends a request to a server. The server finds a file and sends a response. The browser displays the page."),
    ("text narration", "botany", "text_board", "light", "A flower produces pollen in its anther. Pollen can reach another flower and help the plant form seeds."),
    ("water cycle image", "hydrology", "rich_illustration", "light", "Water cycle: evaporation, condensation, precipitation, runoff, and groundwater."),
)


def main() -> int:
    checks: list[dict[str, object]] = []
    failures: list[str] = []

    subjects = subject_catalog()
    profiles = subjects.get("subjects", [])
    subject_ok = len(profiles) >= 100
    checks.append({"check": "subject_profiles", "count": len(profiles), "pass": subject_ok})
    if not subject_ok:
        failures.append(f"Expected at least 100 subject profiles, found {len(profiles)}")

    assets = catalog()
    packs = assets.get("packs", [])
    unlicensed = [str(pack.get("id")) for pack in packs if not pack.get("license_verified")]
    ids = [str(item.get("id")) for item in assets.get("icons", [])]
    icon_count = len(ids)
    unique_icons = len(set(ids)) == icon_count
    checks.append({
        "check": "local_asset_packs", "pack_count": len(packs),
        "icon_count": icon_count, "illustration_count": len(assets.get("visuals", [])),
        "unverified_packs": unlicensed, "unique_icon_ids": unique_icons,
        "pass": bool(packs) and not unlicensed and unique_icons,
    })
    if not packs or unlicensed or not unique_icons:
        failures.append("Asset catalog has missing packs, unverified licenses, or duplicate icon IDs")

    retrieval = {
        "botany": search_icons("flower", subject_id="botany", limit=5),
        "web_frontend": search_icons("browser", subject_id="web_frontend", limit=5),
        "meteorology": search_icons("cloud rain", subject_id="meteorology", limit=5),
    }
    broad_water = best_source_image("The water cycle describes water moving through the atmosphere and land.")
    detailed_water = best_source_image("Water cycle evaporation condensation precipitation")
    retrieval_ok = (all(retrieval.values()) and bool(search_visuals("flower", subject_id="botany", limit=5))
                    and broad_water is None and bool(detailed_water and detailed_water.get("id") == "usgs-water-cycle"))
    checks.append({"check": "subject_asset_retrieval", "pass": bool(retrieval_ok),
                   "icon_hits": {key: [str(item.get("id")) for item in value] for key, value in retrieval.items()},
                   "broad_water_query_rejected": broad_water is None,
                   "detailed_water_query_asset": detailed_water.get("id") if detailed_water else None})
    if not retrieval_ok:
        failures.append("A representative subject query returned no local icon or illustration")

    scene_results: list[dict[str, object]] = []
    with tempfile.TemporaryDirectory(prefix="aivideo-visual-readiness-") as temporary:
        for index, (name, subject_id, route, theme, narration) in enumerate(EXAMPLES, 1):
            palette = "paper" if theme == "paper" else "adaptive"
            text_only = name == "text narration"
            visual = {"visual_detail": "basic" if text_only else "detailed",
                      "theme": "light" if theme == "paper" else theme,
                      "palette": palette, "teaching_format": "quick_text" if text_only else "animated_explainer",
                      "force_generated_authoring": True}
            if name != "water cycle image":
                visual["visual_route"] = route
            scene = Scene(
                kind="teaching", title=name.title(), narration=narration,
                source_excerpt=narration, teaching_role="explain",
                visual=visual,
            )
            result = compile_scene_authoring(
                scene, lesson_id="READINESS", scene_number=index,
                outdir=Path(temporary) / str(index), subject_profile=get_subject(subject_id),
                learner=LearnerProfile(learning_style="visual"), reference_mode="engine_only",
            )
            html = Path(result.html_path).read_text(encoding="utf-8") if result.html_path else ""
            html_ids = re.findall(r'\bid="([^"]+)"', html)
            duplicate_ids = sorted({item for item in html_ids if html_ids.count(item) > 1})
            timeline = result.timeline
            missing_targets = sorted({
                str(action.get("target"))
                for beat in timeline for action in beat.get("operations", [])
                if action.get("target") and f'id="{action.get("target")}"' not in html
            })
            quality = (scene.visual.get("design_skill_contract") or {}).get("quality") or {}
            ok = bool(html) and not result.errors and not duplicate_ids and not missing_targets
            if name == "source diagram":
                ok = ok and html.count('class="relation-object"') >= 4 and html.count('class="relation-edge"') >= 2
            if name == "water cycle image":
                ok = ok and "reference-visual" in html and "usgs-water-cycle" in (scene.visual.get("_authoring_asset_ids") or [])
            scene_results.append({
                "name": name, "subject": subject_id, "expected_route": route,
                "actual_route": result.route, "stable_targets": len(result.stable_ids),
                "timeline_beats": len(timeline), "duplicate_html_ids": duplicate_ids,
                "missing_animation_targets": missing_targets,
                "contrast_ratio": quality.get("body_text_contrast_ratio"),
                "selected_assets": list(scene.visual.get("_authoring_asset_ids") or []),
                "warnings": list(result.warnings), "errors": list(result.errors), "pass": bool(ok),
            })
            if not ok:
                failures.append(f"Scene contract failed for {name}: {result.errors or missing_targets or duplicate_ids}")

    checks.append({"check": "scene_route_and_animation_contracts", "examples": scene_results,
                   "pass": all(bool(row["pass"]) for row in scene_results)})
    report = {
        "status": "pass" if not failures else "fail",
        "checks": checks,
        "failures": failures,
        "scope_note": "This verifies supported composition routes and bundled assets. It does not prove perfect design for every subject or source.",
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
