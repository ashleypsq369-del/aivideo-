"""Trace what the full manuscript plan produces before desktop_steps are applied."""
import sys
sys.path.insert(0, ".")
import json

pack = json.load(open("output/jobs/703b67ec55/lesson_pack.json"))

from aivideo.manuscript_scene_builder import _manuscript_plan
plan = _manuscript_plan(pack)

print(f"Total scenes: {len(plan.scenes)}")
for i, scene in enumerate(plan.scenes, 1):
    narr = (scene.narration or "")[:90].replace("\n", " ")
    vtype = (scene.visual or {}).get("type", "none")
    print(f"Scene {i:>2}: [{scene.teaching_role}] {scene.title!r}")
    print(f"         vtype={vtype}")
    print(f"         narration={narr!r}")
    print()
