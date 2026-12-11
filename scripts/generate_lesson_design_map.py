"""Generate the lesson-by-lesson visual routing catalogue.

The report deliberately evaluates each metadata concept as a scene.  It does
not list every design registered for a lesson, because a lesson may contain
several concepts and those concepts must not all be forced into one diagram.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from aivideo.dz_designs import DZ_REGISTRY, design_for_scene, designs_for_lesson
from aivideo.models import Scene


ROOT = Path(__file__).resolve().parents[1]
METADATA = ROOT / "curriculum" / "CodeLaunch" / "10_lesson_metadata.json"
OUTPUT = ROOT / "LESSON_DESIGN_MAP.md"


def main() -> None:
    rows = json.loads(METADATA.read_text(encoding="utf-8"))
    v18_count = 0
    fallback_count = 0
    lines = [
        "# CodeLaunch lesson visual routing map",
        "",
        "Generated from `curriculum/CodeLaunch/10_lesson_metadata.json` and the active scene dispatcher.",
        "",
        "A v18 design is assigned only when the scene concept matches its registered subjects. "
        "If no design matches, the engine uses the normal Studio role renderer so it never shows an unrelated diagram.",
        "",
        "## Legend",
        "",
        "- `d-XX` — matched v18 design-stage visual; slot content is populated from the lesson scene.",
        "- `Studio role renderer` — safe content-specific intro, editor, terminal, browser, practice, debug, check, or recap visual.",
        "- Intro, demonstration, practice, debugging, knowledge-check, and recap scenes remain role-directed; the table below maps concept scenes.",
        "",
        "## Lesson map",
        "",
    ]

    for row in rows:
        lesson_id = row.get("lesson_id", "?")
        title = row.get("title", lesson_id)
        registered = designs_for_lesson(lesson_id)
        registered_text = ", ".join(
            f"`{did}` {DZ_REGISTRY.get(did, {}).get('name', did)}"
            for did in registered
        ) or "none"
        lines.extend([
            f"### {lesson_id} — {title}",
            "",
            f"Registered candidates: {registered_text}",
            "",
        ])
        concepts = row.get("concepts") or [title]
        for concept in concepts:
            scene = Scene(
                "teaching",
                concept,
                narration=concept,
                teaching_role="explain",
                visual={"lesson_id": lesson_id, "concept_name": concept},
            )
            design_id = design_for_scene(scene, lesson_id=lesson_id)
            if design_id:
                v18_count += 1
                name = DZ_REGISTRY.get(design_id, {}).get("name", design_id)
                route = f"`{design_id}` {name}"
            else:
                fallback_count += 1
                route = "Studio role renderer (safe fallback; no matched v18 design)"
            lines.append(f"- **{concept}** → {route}")
        lines.extend(["", "Non-concept scenes: intro card → demonstrations → guided practice → debugging → knowledge check → recap, selected by teaching role.", ""])

    lines.extend([
        "## Totals",
        "",
        f"- Lessons: {len(rows)}",
        f"- Concept routes evaluated: {v18_count + fallback_count}",
        f"- Matched v18 concept routes: {v18_count}",
        f"- Safe Studio fallbacks: {fallback_count}",
        "",
    ])
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUTPUT} ({len(rows)} lessons, {v18_count} v18 routes, {fallback_count} safe fallbacks)")


if __name__ == "__main__":
    main()
