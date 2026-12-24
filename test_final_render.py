"""Final render test — goes through build_video directly, no manuscript_pipeline wrapper."""
import os, time, shutil
os.environ["AIVIDEO_ENV"] = "test"
os.environ["AIVIDEO_TTS_ENGINE"] = "mock"
os.environ["AIVIDEO_MANUSCRIPTS_DIR"] = (
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
)

from aivideo.pipeline import build_video
from aivideo.manuscript_ingest import parse_manuscript

DOCX = (
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    r"\CL01_Web_Development_Foundations"
    r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
)
OUTDIR = "output/jobs/test_final_L001"
shutil.rmtree(OUTDIR, ignore_errors=True)
os.makedirs(OUTDIR, exist_ok=True)

# Parse the manuscript
pack = parse_manuscript(DOCX)
print(f"Parsed: {pack['lesson_id']} | blockers: {pack['validation']['blocker_count']}")

# Build curriculum row with the manuscript pack attached
curriculum_row = {
    "lesson_id":        pack["lesson_id"],
    "course_id":        "CL01",
    "title":            pack["title"],
    "objective":        pack.get("deliverable", ""),
    "deliverable":      pack.get("deliverable", ""),
    "concepts":         [c["name"] for c in pack.get("teaching_script",{}).get("part_b_concepts",[])],
    "prereq":           "None",
    "version":          "manuscript-1.0",
    "example_revision": "manuscript",
    "checkpoints":      [],
    "final_assessment": "Portfolio review",
    "edited":           False,
    "walkthrough":      {"labels":[],"explanation":"","scenario": pack.get("deliverable","")},
    "example":          {"example":"","result":"","explanation":"","symptom":"","fix":""},
    "brief":            pack.get("deliverable", ""),
    "course_outcomes":  [],
    "rubric":           {},
    "manuscript":       None,
    # THE KEY: attach manuscript pack — pipeline picks this up automatically
    "_manuscript_pack": pack,
    "_production_contract": {
        "lesson_id": pack["lesson_id"],
        "course_id": "CL01",
        "objective": pack.get("deliverable",""),
        "video_minutes": [5, None],
        "outline": [], "media_rules": [],
        "course_outcomes": [], "course_rubric": {},
        "source_sections": {}, "brief": pack.get("deliverable",""),
        "assigned_requirements": {},
        "version": "manuscript-1.0", "example_revision": "manuscript",
        "manuscript": None, "manuscript_lesson": None,
    },
}

msgs = []
def say(m):
    msgs.append(m)
    print(f"  > {m}")

t_start = time.time()
result = build_video(
    text=pack.get("deliverable", pack["title"]),
    outdir=OUTDIR,
    topic=pack["lesson_id"] + " · " + pack["title"],
    engine="mock",
    quality="draft",
    style="auto",
    length="long",
    independent=True,
    planner_mode="basic",
    progress=say,
    curriculum=curriculum_row,
)
elapsed = time.time() - t_start

print()
print(f"Total time    : {elapsed:.0f}s ({elapsed/60:.1f} min)")
print(f"Video length  : {result.get('total_seconds',0):.0f}s")
print(f"Planning source: {result.get('planning_source')}")
print(f"Degraded       : {result.get('degraded')}")
print()

REQUIRED = ["lesson.mp4", "lesson_pack.json", "requirements_ledger.json",
            "scene_plan.json", "captions.srt"]
all_ok = True
for fname in REQUIRED:
    path = os.path.join(OUTDIR, fname)
    ok = os.path.exists(path)
    size = os.path.getsize(path)//1024 if ok else 0
    print(f"  {fname:30s}: {'OK' if ok else 'MISSING'} ({size} KB)")
    if not ok:
        all_ok = False

# Check QA
import json
qa = json.load(open(os.path.join(OUTDIR, "07_qa_report.json")))
print(f"\nQA score: {qa.get('overall_score')} ({qa.get('passed')}/{qa.get('total')} checks)")
failures = [c["check"] for c in qa.get("checks",[]) if not c.get("pass")]
real_failures = [f for f in failures if f not in
                 ("media_loudness","speech_confirmation","silence_share")]
print(f"Real failures (non-mock): {real_failures}")

print()
print("PASS" if all_ok and not real_failures else "FAIL")
