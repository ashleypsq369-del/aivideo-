import sys; sys.path.insert(0, ".")
from aivideo.dz_designs import design_for_scene, DZ_REGISTRY
from aivideo.desktop_lesson import _xt_match
from aivideo.models import Scene

tests = [
    ("W3C validator",      "Open the W3C validator and paste your HTML. The validator shows stray end tags."),
    ("GitHub Pages",       "Push to GitHub. Enable Pages to publish your site live."),
    ("Lighthouse audit",   "Open Chrome DevTools and run Lighthouse. The score measures performance."),
    ("Tab order",          "Tab order determines keyboard navigation order. Check it in DevTools accessibility."),
    ("HTML validator",     "Run the validator at validator.w3.org. Fix any errors before submitting."),
    ("Python for loop",    "A Python for loop iterates over a sequence. The body runs once per item."),
]

print(f"{'Title':35s} {'DZ':8s} {'XW':8s} {'DZ name'}")
print("-"*70)
for title, narr in tests:
    s = Scene("teaching", title, narration=narr, teaching_role="explain", visual={"skip_dz": False})
    dz = design_for_scene(s)
    dz_name = DZ_REGISTRY.get(dz, {}).get("name", "") if dz else ""
    xw = _xt_match(title, narr)
    print(f"{title:35s} {str(dz):8s} {str(xw):8s} {dz_name[:30]}")
