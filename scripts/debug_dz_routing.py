"""Trace DZ design routing for scenes 3-5."""
import json, sys
sys.path.insert(0, ".")

job = sys.argv[1] if len(sys.argv) > 1 else "output/jobs/703b67ec55"
plan = json.load(open(f"{job}/scene_plan.json"))
scenes = plan.get("scenes", [])

from aivideo.models import Scene
from aivideo.dz_designs import design_for_scene, steps_for_design, DZ_REGISTRY
from aivideo.desktop_lesson import desktop_steps

for i in range(1, 6):
    s_dict = scenes[i]
    vis = s_dict.get("visual") or {}
    scene = Scene(
        kind=s_dict.get("kind", "teaching"),
        title=s_dict.get("title", ""),
        narration=s_dict.get("narration", ""),
        teaching_role=s_dict.get("teaching_role", ""),
        visual=vis,
    )
    # What DZ design does it pick?
    dz_id = design_for_scene(scene)
    narr_preview = (s_dict.get("narration") or "")[:80]
    print(f"Scene {i+1}: {scene.title!r}")
    print(f"  narration: {narr_preview!r}")
    print(f"  DZ design: {dz_id}")
    if dz_id:
        reg = DZ_REGISTRY.get(dz_id, {})
        beats = reg.get("beats", [])
        print(f"  DZ beats ({len(beats)}): {[b.get('say','')[:40] for b in beats[:2]]}")
    steps = steps_for_design(dz_id, scene=scene) if dz_id else []
    print(f"  steps_for_design gives {len(steps)} steps")
    if steps:
        print(f"  step 0 say: {steps[0].get('say','')[:60]!r}")
    print()
