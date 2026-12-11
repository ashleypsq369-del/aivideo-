"""Verify newly built modules."""
import sys
sys.path.insert(0, ".")

print("=== SFX ===")
from aivideo.sfx import success_chime, error_tone, page_turn, intro_sting, typing_click
import os
for fn in [success_chime, error_tone, page_turn, intro_sting, typing_click]:
    path = fn()
    size = os.path.getsize(path)
    print(f"  {fn.__name__}: {path} ({size} bytes)")

print()
print("=== DIFFICULTY BANDS ===")
from aivideo.adaptive.difficulty import (
    band_for_lesson, scaffold_level_for_lesson,
    auto_profile_for_lesson, all_bands
)
for b in all_bands():
    print(f"  {b['lessons']}: {b['name']} -> {b['scaffold']} ({b['assume']})")

print()
print("Per-lesson lookup:")
for lid in ["L001", "L025", "L050", "L075", "L090", "L115", "L128"]:
    band = band_for_lesson(lid)
    p = auto_profile_for_lesson(lid, "visual")
    print(f"  {lid}: {band.name} -> skill={p.skill_level} pace={p.pace_preference}")
