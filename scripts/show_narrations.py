import json, sys
job = sys.argv[1] if len(sys.argv) > 1 else "output/jobs/703b67ec55"
plan = json.load(open(f"{job}/scene_plan.json"))
scenes = plan.get("scenes", [])
for i in range(1, 7):
    s = scenes[i]
    print(f"Scene {i+1}: [{s.get('teaching_role')}] {s.get('title')!r}")
    print(f"  narration: {(s.get('narration') or '')[:200]!r}")
    print()
