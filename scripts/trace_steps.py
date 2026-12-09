"""Show what DZ design and first step each scene gets with current fixes."""
import sys
sys.path.insert(0, ".")
import json

pack = json.load(open("output/jobs/703b67ec55/lesson_pack.json"))

from aivideo.manuscript_scene_builder import _manuscript_plan
from aivideo.desktop_lesson import desktop_steps
from aivideo.dz_designs import DZ_REGISTRY

plan = _manuscript_plan(pack)

EXPECTED = {
    "explain":         "DZ diagram matching concept",
    "worked_example":  "terminal steps OR DZ",
    "guided_practice": "checklist / sequence card (NO DZ)",
    "misconception":   "debug steps / DevTools (NO DZ)",
    "knowledge_check": "recall / quiz card (NO DZ)",
    "recap":           "summary card (NO DZ)",
    "hook":            "intro or DZ",
}

print(f"{'#':>2}  {'role':<20} {'title':<38} {'DZ?':<6} {'design'}")
print("-" * 95)
for i, scene in enumerate(plan.scenes, 1):
    steps = desktop_steps(scene)
    dz_step = next((s for s in steps if s.get("dz")), None)
    dz_id = dz_step["dz"].get("frag") if dz_step else None
    dz_name = DZ_REGISTRY.get(dz_id, {}).get("name", "—")[:35] if dz_id else "none"

    # Colour-code: DZ on wrong role = BAD
    no_dz_roles = {"guided_practice", "knowledge_check", "recap", "misconception"}
    bad = dz_id and scene.teaching_role in no_dz_roles
    marker = "BAD" if bad else "ok"

    step0_say = (steps[0].get("say") or "")[:55] if steps else "NO STEPS"
    print(f"{i:>2}  [{scene.teaching_role:<18}] {scene.title[:35]:<38} {str(dz_id or '—'):<6} {dz_name}  [{marker}]")
    print(f"    step0: {step0_say!r}")
    print()
