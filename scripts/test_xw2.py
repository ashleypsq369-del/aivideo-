import sys; sys.path.insert(0, ".")
from aivideo.desktop_lesson import desktop_steps
from aivideo.models import Scene

# Test without DZ interference
tests = [
    ("W3C validator",    "Open the W3C validator and paste your HTML. The validator shows stray end tags and missing attributes.",
     {"skip_dz": True}),
    ("HTML validator",   "Run the validator at validator.w3.org. Fix any error before submitting your work.",
     {"skip_dz": True}),
    ("Tab order",        "Tab order determines keyboard navigation order. Check it in DevTools accessibility tab.",
     {"skip_dz": True}),
    ("Lighthouse audit", "Open Lighthouse in Chrome DevTools. The score measures performance and accessibility.",
     {"skip_dz": True}),
    ("Python for loop",  "A Python for loop iterates. Use pip install to add packages to your environment.",
     {"skip_dz": True, "language": "python"}),
]

for title, narr, vis in tests:
    s = Scene("teaching", title, narration=narr, teaching_role="explain", visual=vis)
    steps = desktop_steps(s)
    s0 = steps[0] if steps else {}
    win  = s0.get("win", "MISSING")
    tool = s0.get("tool") or {}
    tool_t = tool.get("t", "")[:30] if isinstance(tool, dict) else ""
    card = (s0.get("card") or {}).get("k", "")
    print(f"{title:25s}: win={win!r:6s} tool={tool_t!r:30s} card={card!r}")
