"""Find exactly which scene causes the setL crash by simulating pack_lesson for every scene."""
import sys, os, json
sys.path.insert(0, ".")

job = sys.argv[1] if len(sys.argv) > 1 else "output/jobs/030187b896"
plan = json.load(open(f"{job}/scene_plan.json"))
scenes_data = plan.get("scenes", [])

from aivideo.models import Scene
from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson, _has_dz_steps, _TEMPLATE, _TEMPLATE_V18

print(f"Testing {len(scenes_data)} scenes from {os.path.basename(job)}")
print("-" * 70)

for i, s_dict in enumerate(scenes_data, 1):
    vis = s_dict.get("visual") or {}
    scene = Scene(
        kind=s_dict.get("kind", "teaching"),
        title=s_dict.get("title", ""),
        narration=s_dict.get("narration", ""),
        teaching_role=s_dict.get("teaching_role", ""),
        visual=vis,
    )
    try:
        steps = desktop_steps(scene)
        lesson_data = pack_lesson(scene, steps)
        # Verify JSON serialisable
        json.dumps(lesson_data)
        # Check template routing
        template = "v18" if _has_dz_steps(steps) else "lesson_studio"
        s0 = steps[0] if steps else {}
        s6_key = next((k for k in ("gp","kc","recap","dbg","mis","how") if k in s0), None)
        dz_frag = (s0.get("dz") or {}).get("frag") if isinstance(s0.get("dz"), dict) else None
        visual_key = s6_key or dz_frag or s0.get("win", "?")
        print(f"  OK  {i:2d}: [{scene.teaching_role}] {scene.title[:40]!r} -> {template}:{visual_key}")
    except Exception as e:
        print(f"FAIL {i:2d}: [{scene.teaching_role}] {scene.title[:40]!r}")
        print(f"      ERROR: {e}")
        # Show what steps look like
        try:
            steps2 = desktop_steps(scene)
            print(f"      steps[0] keys: {list(steps2[0].keys()) if steps2 else 'empty'}")
        except Exception as e2:
            print(f"      desktop_steps also failed: {e2}")
