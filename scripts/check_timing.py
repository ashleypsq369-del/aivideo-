from aivideo.dz_designs import steps_for_design

for design_id in ("d-05", "d-01", "d-17"):
    print(f"\n=== {design_id} ===")
    steps = steps_for_design(design_id)
    for i, s in enumerate(steps):
        say = (s.get("say") or "")
        words = len(say.split())
        w = s["w"]
        print(f"  Beat {i}: {words:2d} words  hold={w}ms  say={say[:55]!r}")
