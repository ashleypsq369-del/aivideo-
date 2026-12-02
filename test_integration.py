"""Integration test: manuscript → ledger → scenes → visuals → dry-run."""
import os
os.environ["AIVIDEO_ENV"] = "test"

from aivideo.manuscript_ingest import parse_manuscript
from aivideo.requirements_ledger import build_ledger, assert_complete
from aivideo.lesson_builder import (
    build_lesson, build_scene_skeleton, run_prerender_gates, extract_lesson_state
)
from aivideo.manuscript_pipeline import (
    build_from_manuscript, skeleton_to_scene_plan, _widen_beats, _pack_to_text
)
from aivideo.visual_director import choose_lesson_visuals

DOCX = (
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    r"\CL01_Web_Development_Foundations"
    r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
)

# 1. Parse
pack = parse_manuscript(DOCX)
print(f"1. Parsed: {pack['lesson_id']} | blockers: {pack['validation']['blocker_count']}")
for b in pack["validation"]["blockers"]:
    print(f"   BLOCKER: {b}")

# 2. Ledger
ledger = build_ledger(pack)
assert_complete(ledger)
print(f"2. Ledger: {ledger['total_sentences']} sentences, complete: {ledger['coverage_complete']}")
for d, n in ledger["by_disposition"].items():
    print(f"   {d}: {n}")

# 3. Build lesson (gate + repair loop)
state, scenes, failures = build_lesson(pack, ledger)
print(f"3. First attempt gates: {len(failures)} failure(s)")
for f in failures:
    print(f"   {f}")

if failures:
    patched_ledger = _widen_beats(pack, ledger, failures)
    pack_with_ledger = {**pack, "_ledger": patched_ledger}
    scenes = build_scene_skeleton(pack_with_ledger, patched_ledger)
    failures2 = run_prerender_gates(state, scenes, pack_with_ledger)
    print(f"   After repair: {len(failures2)} failure(s)")
    for f in failures2:
        print(f"   {f}")

print(f"\n4. ScenePlan: {len(scenes)} scenes")
plan = skeleton_to_scene_plan(state, scenes, pack)
for s in plan.scenes:
    print(f"   [{s.teaching_role:20s}] {s.title[:50]:50s} words={len(s.narration.split())}")

# 5. Visual selection
full_text = _pack_to_text(pack)
choose_lesson_visuals(plan, full_text, [])
print("\n5. Visuals assigned:")
for s in plan.scenes:
    vtype = s.visual.get("type", "?")
    intent = s.visual.get("intent", "")
    print(f"   [{s.teaching_role:20s}] type={vtype:20s} intent={intent}")

# 6. Verify no scene has empty narration
empty = [s.title for s in plan.scenes if not s.narration.strip()]
assert not empty, f"Empty narration in scenes: {empty}"

# 7. Verify all roles are present
roles = {s.teaching_role for s in plan.scenes}
required = {"hook", "explain", "worked_example", "guided_practice", "misconception", "recap"}
missing_roles = required - roles
assert not missing_roles, f"Missing roles: {missing_roles}"

print("\nIntegration test: PASS")
