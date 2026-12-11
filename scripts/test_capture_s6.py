"""Test that pack_lesson + pack_capture works for an S6 guided practice scene."""
import sys, json, os
sys.path.insert(0, ".")
from aivideo.models import Scene
from aivideo.desktop_stage import pack_lesson
from aivideo.desktop_lesson import desktop_steps

# Build an S6 guided-practice scene
scene = Scene("teaching", "Step 1: Open VS Code",
    narration="Open VS Code. Right-click the folder. Create index.html. Save and open in browser.",
    teaching_role="guided_practice",
    visual={
        "_all_steps": ["Open VS Code", "Create index.html", "Save and reload"],
        "_step_num": 1,
        "teacher_id": "guide",
        "adaptive_learning_style": "auditory",
    })

steps = desktop_steps(scene)
print(f"Steps count: {len(steps)}")
print(f"Step 0 keys: {list(steps[0].keys()) if steps else 'empty'}")
if steps:
    s0 = steps[0]
    if "gp" in s0:
        print(f"gp.title: {s0['gp']['title']!r}")
        print(f"gp.step: {s0['gp']['step']}")
        print(f"gp.teacher: {s0['gp']['teacher']!r}")
        print(f"say: {s0.get('say','')[:60]!r}")

# Build lesson_data as pack_capture would receive it
lesson_data = pack_lesson(scene, steps)
print(f"\nlesson_data keys: {list(lesson_data.keys())}")
print(f"scenes count: {len(lesson_data.get('scenes',[]))}")
if lesson_data.get("scenes"):
    beat0 = lesson_data["scenes"][0]
    print(f"beat0 keys: {list(beat0.keys())}")
    if beat0.get("s"):
        step0 = beat0["s"][0]
        print(f"beat0.s[0] keys: {list(step0.keys())}")
        # This is what gets passed to setL() — does it have 'gp' key?
        for k in ("gp","kc","recap","dbg","mis","win","card","dz"):
            if k in step0:
                print(f"  key '{k}': {str(step0[k])[:80]}")

# Confirm which template would be used
from aivideo.desktop_stage import _has_dz_steps, _TEMPLATE, _TEMPLATE_V18, _template_for_steps
print(f"\n_has_dz_steps: {_has_dz_steps(steps)}")
print(f"Template: {_template_for_steps(steps).name}")

# Verify JSON serialisability (pack_capture will JSON.stringify this)
try:
    serialised = json.dumps(lesson_data)
    print(f"\nJSON serialisation: OK ({len(serialised)} chars)")
except Exception as e:
    print(f"\nJSON serialisation FAILED: {e}")
