"""Draft render of L002 through the new manuscript pipeline."""
import os
os.environ["AIVIDEO_ENV"] = "test"
os.environ["AIVIDEO_TTS_ENGINE"] = "mock"

from aivideo.manuscript_ingest import parse_manuscript
from aivideo.manuscript_pipeline import build_from_manuscript

DOCX = (
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    r"\CL01_Web_Development_Foundations"
    r"\L002_HTML_Structure_Elements_Nesting.docx"
)
OUTDIR = "output/jobs/test_manuscript_L002"
os.makedirs(OUTDIR, exist_ok=True)

pack = parse_manuscript(DOCX)
print(f"Parsed: {pack['lesson_id']} | blockers: {pack['validation']['blocker_count']}")

def say(m):
    print(f" > {m}")

result = build_from_manuscript(pack, OUTDIR, engine="mock", quality="draft", progress=say)

print()
print("total_seconds:", result.get("total_seconds"))
print("degraded:", result.get("degraded"))

EXPECTED = [
    "lesson_pack.json",
    "requirements_ledger.json",
    "scene_plan.json",
    "coverage_report.json",
    "lesson.mp4",
]
print()
all_ok = True
for fname in EXPECTED:
    path = os.path.join(OUTDIR, fname)
    exists = os.path.exists(path)
    size = os.path.getsize(path) if exists else 0
    status = "OK" if exists else "MISSING"
    print(f"  {fname}: {status} ({size} bytes)")
    if not exists:
        all_ok = False

print()
print("PASS" if all_ok else "FAIL - some output files missing")
