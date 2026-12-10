import sys, json; sys.path.insert(0, ".")
from aivideo.pack_planner import source_actions
from aivideo.models import Scene

for title, narr in [
    ("W3C validator",    "Open the W3C validator and paste your HTML. The validator shows stray end tags."),
    ("Lighthouse audit", "Open Lighthouse in Chrome DevTools. The score measures performance."),
]:
    s = Scene("teaching", title, narration=narr, teaching_role="explain", visual={"skip_dz": True})
    result = source_actions(s)
    print(f"\n=== {title} ===")
    if result:
        for i, step in enumerate(result[:2]):
            keys = list(step.keys())
            print(f"  step {i}: keys={keys}")
            print(f"  step {i}: {str(step)[:150]}")
    else:
        print("  None")
