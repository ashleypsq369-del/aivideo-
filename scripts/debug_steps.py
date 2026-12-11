"""Debug: show what desktop_steps produces for scenes 2-5 of the most recent job."""
import json, sys

job = sys.argv[1] if len(sys.argv) > 1 else "output/jobs/703b67ec55"
plan = json.load(open(f"{job}/scene_plan.json"))
scenes = plan.get("scenes", [])

# Reconstruct scenes as Scene objects and run desktop_steps on them
import sys; sys.path.insert(0, ".")
from aivideo.models import Scene
from aivideo.desktop_lesson import desktop_steps

for i in range(1, min(6, len(scenes))):
    s_dict = scenes[i]
    vis = s_dict.get("visual") or {}
    scene = Scene(
        kind=s_dict.get("kind", "teaching"),
        title=s_dict.get("title", ""),
        narration=s_dict.get("narration", ""),
        teaching_role=s_dict.get("teaching_role", ""),
        visual=vis,
    )
    steps = desktop_steps(scene)
    print(f"Scene {i+1}: [{scene.teaching_role}] {scene.title!r}")
    print(f"  visual.type={vis.get('type')} visual.keys={list(vis.keys())[:6]}")
    for j, step in enumerate(steps[:3]):
        keys = list(step.keys())
        win = step.get("win", "MISSING")
        dz = step.get("dz", None)
        say = (step.get("say") or "")[:60]
        print(f"  step {j}: keys={keys} win={win} dz={bool(dz)} say={say!r}")
    print()
