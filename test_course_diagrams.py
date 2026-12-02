"""Test all course diagrams and all L001 scene renders."""
import os, time
os.environ["AIVIDEO_ENV"] = "test"

from aivideo.course_diagrams import diagram_for_concept, diagram_for_scene, CONCEPT_DIAGRAM_MAP
from aivideo.scene_visuals import draw_scene_visual
from aivideo.manuscript_scene_builder import build_full_scene_plan
from aivideo.manuscript_ingest import parse_manuscript

print(f"Concept mappings in library: {len(CONCEPT_DIAGRAM_MAP)}")

# ── Test one sample per course track ─────────────────────────────────────────
samples = [
    # CL01
    ("html structure",    "explain", {}),
    ("css box model",     "explain", {}),
    ("flexbox",           "explain", {}),
    ("css grid",          "explain", {}),
    ("responsive",        "explain", {}),
    ("git",               "explain", {}),
    ("dns",               "explain", {}),
    # CL02
    ("variables",         "explain", {}),
    ("dom tree",          "explain", {}),
    ("array methods",     "explain", {}),
    ("fetch",             "explain", {}),
    # CL03
    ("python",            "explain", {}),
    ("instances",         "explain", {}),
    # CL04
    ("sql",               "explain", {}),
    ("crud",              "explain", {}),
    # CL05
    ("react",             "explain", {}),
    # CL06
    ("ci/cd",             "explain", {}),
    # Role-based
    ("How the Web Works", "hook",         {"deliverable": "Create the project"}),
    ("Lesson route",      "orientation",  {}),
    ("Step 2: implement", "guided_practice", {"_step_num":2,"_total_steps":5,"_all_steps":["a","b","c","d","e"]}),
    ("Debugging: failure","misconception", {"panels":["style.css returns 404",""]}),
    ("Debugging: inspect","misconception", {}),
    ("Debugging: fix",    "misconception", {}),
]

failures = []
t_start = time.time()
for concept, role, vis in samples:
    try:
        img = diagram_for_scene(role, concept, vis, 0.6, "auto")
        if img is None:
            failures.append(f"None: [{role}] {concept}")
        elif img.size != (1920, 1080):
            failures.append(f"Wrong size {img.size}: [{role}] {concept}")
        else:
            print(f"  OK  [{role:16s}] {concept}")
    except Exception as e:
        failures.append(f"ERROR [{role}] {concept}: {e}")
        print(f"  FAIL [{role:16s}] {concept}: {e}")

print()
print(f"Sample tests: {len(samples)-len(failures)}/{len(samples)} passed  ({time.time()-t_start:.1f}s)")

# ── Test all 22 L001 scenes ───────────────────────────────────────────────────
print()
print("Testing all 22 L001 scenes at progress 0.1, 0.5, 0.9...")
pack = parse_manuscript(
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    r"\CL01_Web_Development_Foundations"
    r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
)
plan = build_full_scene_plan(pack)

scene_errors = []
t2 = time.time()
OUT = "output/jobs/test_course_diagrams"
os.makedirs(OUT, exist_ok=True)

for s in plan.scenes:
    for p in [0.1, 0.5, 0.9]:
        try:
            img = draw_scene_visual(s, p, "auto")
            if img and img.size != (1920, 1080):
                scene_errors.append(f"Wrong size {img.size}: {s.title}")
        except Exception as e:
            scene_errors.append(f"{s.title} p={p}: {e}")
    # Save mid-progress for inspection
    try:
        img = draw_scene_visual(s, 0.6, "auto")
        if img:
            role = s.teaching_role or "unknown"
            safe_title = s.title[:30].replace(" ","_").replace("/","-").replace(":","")
            img.save(os.path.join(OUT, f"{role}_{safe_title}.png"), optimize=True)
    except Exception:
        pass

if scene_errors:
    for e in scene_errors:
        print(f"  FAIL: {e}")
else:
    print(f"  All {len(plan.scenes)} scenes × 3 progress points: OK  ({time.time()-t2:.1f}s)")
    print(f"  Frames saved to {OUT}/")

print()
if failures or scene_errors:
    print("RESULT: FAIL")
else:
    print("RESULT: ALL PASS")
