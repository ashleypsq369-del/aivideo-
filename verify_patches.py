"""Verify all patched manuscripts now pass validation."""
from aivideo.manuscript_ingest import load_library, parse_manuscript
from pathlib import Path

ROOT = Path(r"C:\Users\User\Downloads\boame\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0")

print("Re-loading all 130 patched manuscripts...")
library = load_library(ROOT)

clean   = [lid for lid, p in library.items() if p["validation"]["blocker_count"] == 0]
blocked = [(lid, p) for lid, p in library.items() if p["validation"]["blocker_count"] > 0]

print(f"Clean (0 blockers) : {len(clean)}")
print(f"Still blocked      : {len(blocked)}")
print()

if blocked:
    print("Remaining blockers:")
    for lid, pack in sorted(blocked):
        for b in pack["validation"]["blockers"]:
            print(f"  {lid}: {b}")
else:
    print("All 130 manuscripts are now blocker-free.")

# Spot-check: re-read L001 and show the patched definitions
print()
print("=== L001 concept definitions after patch ===")
l001 = parse_manuscript(ROOT / "CL01_Web_Development_Foundations" /
                        "L001_How_the_Web_Works_VS_Code_Files_Terminal.docx")
for c in l001["teaching_script"]["part_b_concepts"]:
    print(f"\n  Concept : {c['name']}")
    print(f"  Def     : {c['definition'][:120]}")
