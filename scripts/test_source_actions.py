import sys; sys.path.insert(0, ".")
from aivideo.pack_planner import source_actions
from aivideo.models import Scene

tests = [
    ("W3C validator",    "Open the W3C validator and paste your HTML. The validator shows stray end tags."),
    ("Lighthouse audit", "Open Lighthouse in Chrome DevTools. The score measures performance."),
    ("Tab order",        "Tab order determines keyboard navigation order. Check DevTools."),
    ("Python for loop",  "A Python for loop iterates over a sequence. Pip install adds packages."),
]

for title, narr in tests:
    s = Scene("teaching", title, narration=narr, teaching_role="explain", visual={"skip_dz": True})
    result = source_actions(s)
    if result:
        s0 = result[0]
        win  = s0.get("win", "?")
        card_k = (s0.get("card") or {}).get("k", "")
        bd = s0.get("bd", [])
        print(f"{title:25s}: source_actions -> win={win!r:6s} card={card_k!r:6s} bd={bd[:1]}")
    else:
        print(f"{title:25s}: source_actions -> None")
