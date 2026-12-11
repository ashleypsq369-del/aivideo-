import json, sys

job = sys.argv[1] if len(sys.argv) > 1 else "output/jobs/703b67ec55"
plan = json.load(open(f"{job}/scene_plan.json"))
scenes = plan.get("scenes", [])

for i in range(min(6, len(scenes))):
    s = scenes[i]
    vis = s.get("visual") or {}
    steps = vis.get("desktop_steps") or []
    print(f"=== Scene {i+1}: [{s.get('teaching_role')}] {s.get('title')} ===")
    for j, step in enumerate(steps[:4]):
        win = step.get("win", "?")
        say = (step.get("say") or "")[:70]
        code = step.get("code") or {}
        fname = code.get("f", "?") if isinstance(code, dict) else "?"
        run = step.get("run")
        cmd = run[0][0] if run and run[0] else "?"
        print(f"  step {j}: win={win} file={fname} cmd={cmd!r} say={say!r}")
    print()
