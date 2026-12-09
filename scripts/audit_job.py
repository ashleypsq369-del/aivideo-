"""Full audit of a job's scene plan — design routing, repetition, mismatches."""
import json, sys, os, re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

job = sys.argv[1] if len(sys.argv) > 1 else "output/jobs/703b67ec55"
plan_path = os.path.join(job, "scene_plan.json")
pack_path = os.path.join(job, "lesson_pack.json")

plan_data = json.load(open(plan_path))
scenes = plan_data.get("scenes", [])
pack = json.load(open(pack_path)) if os.path.exists(pack_path) else {}

from aivideo.models import Scene as SceneModel
from aivideo.dz_designs import design_for_scene, DZ_REGISTRY
from aivideo.desktop_lesson import desktop_steps

ISSUES = []

def issue(scene_no, category, msg):
    ISSUES.append(f"Scene {scene_no:>2} [{category}] {msg}")

# Track what has been used
used_designs = {}   # design_id -> list of scene numbers
used_narr = {}      # first 60 chars of narration -> scene no
empty_narr = []

print("=" * 72)
print(f"JOB: {os.path.basename(job)}   SCENES: {len(scenes)}")
print("=" * 72)

for idx, s_dict in enumerate(scenes, 1):
    title        = s_dict.get("title", "")
    role         = s_dict.get("teaching_role", "")
    narration    = (s_dict.get("narration") or "").strip()
    visual       = s_dict.get("visual") or {}
    vtype        = visual.get("type", "none")

    # Build scene for routing
    scene = SceneModel(
        kind=s_dict.get("kind", "teaching"),
        title=title,
        narration=narration,
        teaching_role=role,
        visual=visual,
    )

    # What DZ design gets picked?
    lesson_id = visual.get("curriculum_id") or visual.get("lesson_id") or ""
    dz_id     = design_for_scene(scene, lesson_id=lesson_id)

    # What steps does the dispatcher actually produce?
    try:
        steps = desktop_steps(scene)
        actual_dz = steps[0].get("dz", {}).get("frag") if steps else None
        step0_say  = (steps[0].get("say") or "")[:60] if steps else ""
        n_steps    = len(steps)
    except Exception as e:
        actual_dz  = None
        step0_say  = f"ERROR: {e}"
        n_steps    = 0

    # Print scene summary
    dz_name = DZ_REGISTRY.get(actual_dz or "", {}).get("name", "—") if actual_dz else "no DZ"
    narr_preview = narration[:80].replace("\n", " ")
    print(f"\nScene {idx:>2}: [{role}] {title!r}")
    print(f"         vtype={vtype}  DZ={actual_dz} ({dz_name})")
    print(f"         steps={n_steps}  step0={step0_say!r}")
    print(f"         narration={narr_preview!r}")

    # ── Issue checks ──────────────────────────────────────────────────────

    # 1. Empty narration
    if not narration:
        issue(idx, "EMPTY_NARRATION", f"{role} scene has no narration: {title!r}")
        empty_narr.append(idx)

    # 2. Duplicate narration
    key = narration[:70]
    if key and key in used_narr:
        issue(idx, "DUPLICATE_NARRATION",
              f"Same narration as scene {used_narr[key]}: {key!r}")
    elif key:
        used_narr[key] = idx

    # 3. Duplicate design across scenes
    if actual_dz:
        used_designs.setdefault(actual_dz, []).append(idx)

    # 4. Design–content mismatch: check subjects
    if actual_dz:
        reg = DZ_REGISTRY.get(actual_dz, {})
        subjects = reg.get("subjects", [])
        combined = (title + " " + narration[:200]).lower()
        combined_ns = combined.replace(" ", "")
        subject_hits = sum(1 for s in subjects
                          if s in combined or s.replace(" ","") in combined_ns)
        if subject_hits == 0:
            issue(idx, "DESIGN_MISMATCH",
                  f"{actual_dz} ({dz_name}) — no subjects match title/narration. "
                  f"Subjects: {subjects[:4]}")

    # 5. Wrong role for content
    if role == "hook" and actual_dz and actual_dz not in ("d-01","d-02","d-03","d-04","d-05"):
        pass  # hooks can use any design
    if role == "knowledge_check" and actual_dz:
        issue(idx, "DESIGN_ON_KC",
              f"Knowledge-check scene using DZ design {actual_dz} — should be recall/quiz card")

    # 6. Too few steps for scene duration
    if n_steps == 0 and role not in ("knowledge_check", "recap"):
        issue(idx, "NO_STEPS", f"No desktop steps generated for [{role}] {title!r}")

    # 7. Narration much shorter or longer than expected
    words = len(narration.split())
    if words < 15 and role in ("explain", "worked_example"):
        issue(idx, "SHORT_NARRATION",
              f"Only {words} words for [{role}] scene. Too short to teach.")
    if words > 180 and role in ("hook", "recap"):
        issue(idx, "LONG_NARRATION",
              f"{words} words for [{role}] is too long — split into smaller beats.")

# ── Repetition report ─────────────────────────────────────────────────────────
print("\n" + "=" * 72)
print("DESIGN REPETITION REPORT")
print("=" * 72)
for did, scene_nos in sorted(used_designs.items(), key=lambda x: -len(x[1])):
    if len(scene_nos) > 1:
        name = DZ_REGISTRY.get(did, {}).get("name", "?")
        print(f"  {did} ({name}): used in scenes {scene_nos}")

# ── Issue summary ──────────────────────────────────────────────────────────────
print("\n" + "=" * 72)
print(f"ISSUES FOUND: {len(ISSUES)}")
print("=" * 72)
for iss in ISSUES:
    print(" •", iss)

if not ISSUES:
    print("  No issues found.")
