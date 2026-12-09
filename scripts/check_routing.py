from aivideo.desktop_lesson import desktop_steps
from aivideo.models import Scene

concepts = [
    ("CSS cascade", "cas"), ("DOM", "dl"), ("file paths", "pt"), ("Git staging", "gt"),
    ("box model", "bm"), ("border-box", "bs"), ("flex-wrap", "fw"), ("script loading", "sl"),
    ("color contrast", "ct"), ("semantic landmarks", "lm"), ("design tokens", "tk"),
    ("HTTP requests", "net"),
]
for concept, kind in concepts:
    scene = Scene("teaching", concept, narration="Look.", teaching_role="explain")
    steps = desktop_steps(scene)
    s0 = steps[0] if steps else {}
    dz = s0.get("dz")
    if dz:
        frag = dz.get("frag", "?")
        print(f"{concept:<22} -> DZ {frag}")
    elif s0.get("win"):
        bd0 = s0.get("bd", [[]])[0][0] if s0.get("bd") else "?"
        print(f"{concept:<22} -> win={s0['win']}  bd={bd0}")
    else:
        print(f"{concept:<22} -> keys={list(s0.keys())}")
