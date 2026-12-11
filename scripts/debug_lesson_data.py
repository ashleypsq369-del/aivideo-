"""Show what pack_lesson produces for a DZ scene."""
import json, sys
sys.path.insert(0, ".")

job = sys.argv[1] if len(sys.argv) > 1 else "output/jobs/703b67ec55"
plan_data = json.load(open(f"{job}/scene_plan.json"))
scenes_data = plan_data.get("scenes", [])

from aivideo.models import Scene
from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson

# Scene 3 (index 2) — VS Code interface
s_dict = scenes_data[2]
vis = s_dict.get("visual") or {}
scene = Scene(
    kind=s_dict.get("kind", "teaching"),
    title=s_dict.get("title", ""),
    narration=s_dict.get("narration", ""),
    teaching_role=s_dict.get("teaching_role", ""),
    visual=vis,
)
steps = desktop_steps(scene)
print(f"desktop_steps count: {len(steps)}")
print(f"step[0]: {json.dumps(steps[0], indent=2)[:300]}")
print()

lesson_data = pack_lesson(scene, steps)
print(f"lesson_data keys: {list(lesson_data.keys())}")
print(f"scenes count: {len(lesson_data.get('scenes', []))}")
if lesson_data.get("scenes"):
    beat0 = lesson_data["scenes"][0]
    print(f"beat[0] keys: {list(beat0.keys())}")
    if beat0.get("s"):
        step0 = beat0["s"][0]
        print(f"beat[0].s[0] keys: {list(step0.keys())}")
        print(f"beat[0].s[0]: {json.dumps(step0, indent=2)[:400]}")
