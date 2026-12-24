from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aivideo.curriculum import lesson
from aivideo.lesson_action_compiler import compile_authored_operations
from aivideo.manuscript_scene_builder import build_full_scene_plan


def main() -> None:
    for lesson_id in ("L003", "L005", "L011", "L016", "L020", "L026", "L061"):
        plan = build_full_scene_plan(lesson(lesson_id)["manuscript_pack"])
        for scene in plan.scenes:
            raw = (scene.visual or {}).get("desktop_steps") or []
            ops = [step for step in raw if isinstance(step, dict) and "op" in step]
            if not ops:
                continue
            print(f"\n{lesson_id} | {scene.title}")
            print("RAW " + json.dumps(ops, ensure_ascii=False))
            try:
                compiled = compile_authored_operations(scene, raw)
                print("COMPILED " + json.dumps(compiled, ensure_ascii=False))
            except Exception as exc:
                print("COMPILE ERROR " + repr(exc))


if __name__ == "__main__":
    main()
