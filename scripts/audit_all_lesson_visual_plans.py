"""Structural audit of all available CodeLaunch manuscript visual plans.

This checks scene/action coverage and obvious repeated filler. It does not
replace a subject expert's fact check of each lesson's technical content.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from aivideo import curriculum
from aivideo.curriculum import lesson
from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson
from aivideo.manuscript_scene_builder import build_full_scene_plan
from aivideo.scene_visual_router import select_registered_design
from aivideo.codelaunch_scene_guide import build_guide_plan


OUT = ROOT / "output" / "previews"
VISIBLE_KEYS = {
    "card", "br", "dt", "bd", "code", "run", "tpl", "svg", "hero",
    "xw", "lv", "doc", "fresh", "tool", "pr", "qz", "sp", "menuPhase",
}
AUTHORED_VISUAL_KEYS = {
    "br", "dt", "tm", "vs", "xw", "svg", "hero", "tpl", "design",
    "dz", "bd", "html_workshop", "menuPhase", "run", "code", "editor",
}
GENERIC_DEBUG_TEXT = re.compile(r"code with a bug|let count = 5|console\.log\(Count\)", re.I)
CONNECT_FILLER = re.compile(r"connect .{0,100} to .{0,100} within the lesson project", re.I)


def main() -> None:
    report: dict = {"lesson_count": 0, "scene_count": 0, "issues": [], "lessons": []}
    narration_occurrences: dict[str, list[dict]] = defaultdict(list)
    failures = []
    lesson_ids = sorted(
        curriculum.library()[1],
        key=lambda value: (
            int(re.search(r"\d+", str(value)).group())
            if re.search(r"\d+", str(value)) else 10**9,
            str(value),
        ),
    )
    for lesson_id in lesson_ids:
        try:
            source = lesson(lesson_id)
            pack = source.get("manuscript_pack") if isinstance(source, dict) else None
            plan = build_full_scene_plan(pack) if isinstance(pack, dict) else build_guide_plan(lesson_id)
            if plan is None:
                plan = curriculum.teaching_plan(source)
            lesson_row = {"lesson_id": lesson_id, "title": str(source.get("title") or ""),
                          "plan_source": "manuscript" if isinstance(pack, dict) else "guide fallback",
                          "scenes": 0, "empty_actions": [], "generic_debug": [],
                          "uncompiled_operations": [], "filler_phrases": [],
                          "registered_design_scenes": [], "unmatched_concept_cards": [],
                          "capture_mapping_errors": []}
            for scene_index, scene in enumerate(plan.scenes, start=1):
                lesson_row["scenes"] += 1
                narration = re.sub(r"\s+", " ", str(scene.narration or "")).strip()
                if narration:
                    narration_occurrences[narration.casefold()].append(
                        {"lesson_id": lesson_id, "scene": scene_index, "title": scene.title}
                    )
                if CONNECT_FILLER.search(narration):
                    lesson_row["filler_phrases"].append({"scene": scene_index, "title": scene.title})
                design_id = select_registered_design(scene)
                if design_id:
                    lesson_row["registered_design_scenes"].append(
                        {"scene": scene_index, "title": scene.title, "design_id": design_id}
                    )
                visual = scene.visual or {}
                try:
                    actions = desktop_steps(scene)
                    if actions:
                        packed = pack_lesson(scene, actions, with_intro=True)
                        action_map = packed.get("_capture_action_beats", [])
                        invalid = [beat for beat in action_map
                                   if not isinstance(beat, int)
                                   or beat < 0
                                   or beat >= len(packed.get("scenes", []))]
                        if len(action_map) != len(actions) or invalid:
                            lesson_row["capture_mapping_errors"].append({
                                "scene": scene_index,
                                "title": scene.title,
                                "actions": len(actions),
                                "mapped_actions": len(action_map),
                                "invalid_beats": invalid,
                            })
                except Exception as exc:  # collect so the rest of the catalog is checked
                    lesson_row.setdefault("render_errors", []).append(
                        {"scene": scene_index, "title": scene.title, "error": str(exc)}
                    )
                    continue
                if not actions:
                    lesson_row["empty_actions"].append({"scene": scene_index, "title": scene.title})
                authored_visual = any(visual.get(key) for key in (
                    "template_id", "v28_template", "design_template", "design_id",
                    "design_lock", "skip_design", "html_workshop", "custom_visual",
                )) or any(
                    isinstance(action, dict)
                    and bool(AUTHORED_VISUAL_KEYS.intersection(action))
                    for action in actions
                )
                if not design_id and not authored_visual and str(
                        visual.get("type") or "").casefold() == "sketch_collage":
                    lesson_row["unmatched_concept_cards"].append(
                        {"scene": scene_index, "title": scene.title}
                    )
                for action in actions:
                    if isinstance(action, dict) and "op" in action:
                        lesson_row["uncompiled_operations"].append(
                            {"scene": scene_index, "title": scene.title, "op": action.get("op")}
                        )
                    text = json.dumps(action, ensure_ascii=False)
                    if scene.teaching_role == "misconception" and GENERIC_DEBUG_TEXT.search(text):
                        lesson_row["generic_debug"].append({"scene": scene_index, "title": scene.title})
            report["scene_count"] += lesson_row["scenes"]
            report["lessons"].append(lesson_row)
            if any(lesson_row.get(key) for key in (
                "empty_actions", "render_errors", "generic_debug",
                "uncompiled_operations", "filler_phrases", "unmatched_concept_cards",
                "capture_mapping_errors",
            )):
                report["issues"].append(lesson_row)
        except Exception as exc:
            failures.append({"lesson_id": lesson_id, "error": str(exc)})

    duplicate_narration = [
        {"text": text, "occurrences": rows}
        for text, rows in narration_occurrences.items()
        if len(rows) > 1 and len(text.split()) >= 12
    ]
    report["lesson_count"] = len(report["lessons"])
    report["plan_build_failures"] = failures
    report["repeated_long_narration"] = duplicate_narration
    report["summary"] = {
        "plans_built": len(report["lessons"]),
        "scenes_checked": report["scene_count"],
        "lessons_using_guide_fallback": sum(row["plan_source"] == "guide fallback" for row in report["lessons"]),
        "scenes_using_registered_design": sum(len(row["registered_design_scenes"]) for row in report["lessons"]),
        "concept_cards_without_registered_design": sum(len(row["unmatched_concept_cards"]) for row in report["lessons"]),
        "plan_build_failures": len(failures),
        "lessons_with_structural_findings": len(report["issues"]),
        "capture_mapping_errors": sum(len(row["capture_mapping_errors"])
                                       for row in report["lessons"]),
        "repeated_long_narration_groups": len(duplicate_narration),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "lesson_visual_audit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    findings = ["# Curriculum visual-plan structural audit", "",
                "This checks plan construction and visible-action wiring. It does not certify the factual accuracy of every subject claim.", "",
                "## Summary", ""]
    findings.extend(f"- **{key.replace('_', ' ')}:** {value}" for key, value in report["summary"].items())
    findings.extend(["", "## Findings", ""])
    if failures:
        findings.append("### Plan construction failures")
        findings.extend(f"- {item['lesson_id']}: {item['error']}" for item in failures)
    for row in report["issues"]:
        categories = []
        for key, label in (("empty_actions", "no visible actions"), ("render_errors", "render errors"),
                           ("generic_debug", "generic debug example"),
                           ("uncompiled_operations", "uncompiled author operation"),
                           ("filler_phrases", "generic project filler"),
                           ("capture_mapping_errors", "capture action mapping errors"),
                           ("unmatched_concept_cards", "concept cards without a matching registered design")):
            if row.get(key):
                categories.append(f"{label}: {len(row[key])}")
        if categories:
            findings.append(f"- **{row['lesson_id']} — {row['title']}**: " + "; ".join(categories))
    if not report["issues"] and not failures:
        findings.append(f"No structural findings were detected in the {len(lesson_ids)} generated lesson plans.")
    if duplicate_narration:
        findings.extend(["", "## Repeated narration (12+ words)", ""])
        for item in duplicate_narration[:40]:
            locations = ", ".join(f"{o['lesson_id']} scene {o['scene']} ({o['title']})" for o in item["occurrences"])
            findings.append(f"- {item['text']}  \n  Locations: {locations}")
    (OUT / "lesson_visual_audit.md").write_text("\n".join(findings) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False))
    if failures:
        print(json.dumps(failures, ensure_ascii=False, indent=2))
    if report["issues"]:
        print(json.dumps([{key: row.get(key) for key in ("lesson_id", "title", "empty_actions", "render_errors", "generic_debug", "uncompiled_operations", "filler_phrases") if row.get(key)} for row in report["issues"]], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
