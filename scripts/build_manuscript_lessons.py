"""Compile every installed manuscript into a source-linked lesson sequence."""
import json
from pathlib import Path

from aivideo.curriculum import lesson, teaching_plan
from aivideo.lesson_sequence import compile_lesson
from aivideo.manuscripts import manifest
from aivideo.visual_director import choose_lesson_visuals


def main():
    root = Path(__file__).resolve().parents[1] / "curriculum" / "generated_lessons"
    root.mkdir(parents=True, exist_ok=True)
    summary = []
    for lesson_id in manifest():
        row = lesson(lesson_id)
        plan = teaching_plan(row)
        choose_lesson_visuals(plan, row["brief"], [])
        sequence = compile_lesson(row, plan)
        if len(sequence) != 6 or any(not item["instructions"] for item in sequence):
            raise ValueError(f"{lesson_id}: manuscript lesson stages are incomplete")
        path = root / f"{lesson_id}.json"
        path.write_text(json.dumps({"lesson_id": lesson_id, "title": row["title"],
                                    "objective": row["objective"], "stages": sequence},
                                   ensure_ascii=False, indent=2), encoding="utf-8")
        summary.append({"lesson_id": lesson_id, "stages": len(sequence),
                        "scenes": sum(len(part["video_scenes"]) for part in sequence)})
    (root / "index.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Compiled {len(summary)} manuscript lesson sequences in {root}")


if __name__ == "__main__":
    main()
