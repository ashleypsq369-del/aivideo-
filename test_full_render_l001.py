"""Full draft render of L001 through the new manuscript pipeline — with timing."""
import os, time, shutil
os.environ["AIVIDEO_ENV"] = "test"
os.environ["AIVIDEO_TTS_ENGINE"] = "mock"
os.environ["AIVIDEO_MANUSCRIPTS_DIR"] = (
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
)

from aivideo.manuscript_ingest import parse_manuscript
from aivideo.manuscript_pipeline import build_from_manuscript

DOCX = (
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    r"\CL01_Web_Development_Foundations"
    r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
)
OUTDIR = "output/jobs/test_full_L001"
shutil.rmtree(OUTDIR, ignore_errors=True)
os.makedirs(OUTDIR, exist_ok=True)

pack = parse_manuscript(DOCX)
print(f"Parsed: {pack['lesson_id']} | blockers: {pack['validation']['blocker_count']}")

stages = {}
def say(m):
    print(f"  > {m}")

t_start = time.time()
result = build_from_manuscript(
    pack, OUTDIR, engine="mock", quality="draft",
    progress=say,
)
elapsed = time.time() - t_start

print()
print(f"Total time  : {elapsed:.0f}s ({elapsed/60:.1f} min)")
print(f"Video length: {result.get('total_seconds', 0):.0f}s")
print(f"Degraded    : {result.get('degraded')}")
print()

REQUIRED = [
    "lesson_pack.json", "requirements_ledger.json",
    "scene_plan.json",  "coverage_report.json", "lesson.mp4",
]
all_ok = True
for fname in REQUIRED:
    path = os.path.join(OUTDIR, fname)
    ok = os.path.exists(path)
    size = os.path.getsize(path) // 1024 if ok else 0
    print(f"  {fname:30s}: {'OK' if ok else 'MISSING'} ({size} KB)")
    if not ok:
        all_ok = False

print()
print("PASS" if all_ok else "FAIL")
