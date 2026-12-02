"""Audit narration length, sentence count, and suggest splits."""
import re
from aivideo.manuscript_ingest import parse_manuscript
from aivideo.manuscript_scene_builder import build_full_scene_plan

WPS = 2.6  # words per second

pack = parse_manuscript(
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    r"\CL01_Web_Development_Foundations"
    r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
)
plan = build_full_scene_plan(pack)

print(f"{'#':>3} {'role':18s} {'sec':>5} {'words':>5} {'sents':>5}  title")
print("-" * 100)
total_secs = 0
needs_split = []
for i, s in enumerate(plan.scenes):
    words = len(s.narration.split())
    sents = len(re.split(r"(?<=[.!?])\s+", s.narration.strip()))
    secs = words / WPS
    total_secs += secs
    flag = " <<< SPLIT" if secs > 45 else ""
    print(f"{i+1:>3} {s.teaching_role:18s} {secs:>5.0f}s {words:>5} {sents:>5}  {s.title[:50]}{flag}")
    if secs > 45:
        needs_split.append((i, s, words, secs, sents))

print()
print(f"Total estimated: {total_secs:.0f}s ({total_secs/60:.1f} min)")
print(f"Scenes needing split (>45s each): {len(needs_split)}")
print()

# Show sentences for scenes that need splitting
for i, s, words, secs, sents in needs_split:
    print(f"\n=== Scene {i+1}: {s.title} ({secs:.0f}s, {words} words) ===")
    sentences = re.split(r"(?<=[.!?])\s+", s.narration.strip())
    for j, sent in enumerate(sentences):
        w = len(sent.split())
        print(f"  [{j+1:2d}] {w:3d}w: {sent[:90]}")
