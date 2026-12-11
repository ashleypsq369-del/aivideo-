"""Trace what narration _build_concept_scenes generates for each concept."""
import json, sys
sys.path.insert(0, ".")

pack = json.load(open("output/jobs/703b67ec55/lesson_pack.json"))
ts = pack.get("teaching_script", {})
concepts = ts.get("part_b_concepts", [])

from aivideo.manuscript_scene_builder import _build_concept_scenes
scenes = _build_concept_scenes(pack)

for i, scene in enumerate(scenes):
    print(f"=== Concept scene {i+1}: {scene.title!r} ===")
    print(f"  narration[:200]: {scene.narration[:200]!r}")
    print()
