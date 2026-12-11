"""Audit all teacher profiles and visual asset coverage."""
import json, os
from pathlib import Path

print("=" * 70)
print("TEACHER PROFILES")
print("=" * 70)
teacher_dir = Path("aivideo/teacher/personas")
for f in sorted(teacher_dir.glob("*.json")):
    data = json.loads(f.read_text())
    tid = data.get("id", "?")
    name = data.get("name", "?")
    voice = data.get("voice", {})
    narr = data.get("narration", {})
    teaching = data.get("teaching", {})
    review = data.get("review", {})
    visual = data.get("visual", {})
    print(f"\nTEACHER: {tid} — {name}")
    print(f"  TTS voice : {voice.get('tts_voice','?')}  speed={voice.get('speed','?')}")
    print(f"  Narration : person={narr.get('person','?')}  vocab={narr.get('vocabulary','?')}  max_words={narr.get('sentence_max_words','?')}")
    print(f"  Opening   : {str(data.get('opening',''))[:80]}")
    print(f"  Teaching  : {teaching}")
    print(f"  Review    : {review}")
    scene_weights = visual.get("scene_weights", {}) if visual else {}
    if scene_weights:
        top = sorted(scene_weights.items(), key=lambda x: -x[1])[:5]
        print(f"  Preferred scenes: {top}")

print()
print("=" * 70)
print("LESSON_STUDIO.HTML — AVAILABLE WINDOW TYPES")
print("=" * 70)
# Read the HTML to count available designs
html = Path("lesson_studio.html").read_text(encoding="utf-8")
# Count window IDs
import re
windows = re.findall(r'id="([a-z]{2})"', html)
unique_wins = sorted(set(windows))
print(f"Window IDs found: {unique_wins}")

# Count card types
cards = re.findall(r'card\.k\s*===?\s*["\']([a-z]+)["\']', html)
unique_cards = sorted(set(cards))
print(f"Card types (k=): {unique_cards}")

# Count wb board types
boards = re.findall(r'["\']([a-z]{2,4})["\'],\s*\d+,\s*\d+', html)
unique_boards = sorted(set(boards))
print(f"Whiteboard board refs: {unique_boards[:30]}")

# Count intro/hero types
heroes = re.findall(r'(intro-[a-z]+|design-[a-z]+)', html)
unique_heroes = sorted(set(heroes))
print(f"Hero/design types: {unique_heroes}")

print()
print("=" * 70)
print("ASSETS.PY — VISUAL TYPES AVAILABLE (14 diagram types)")
print("=" * 70)
import aivideo.assets as a
import inspect
src = inspect.getsource(a)
visual_fns = re.findall(r'^def ([a-z_]+)\(', src, re.MULTILINE)
print("Visual generator functions:", visual_fns)

print()
print("=" * 70)
print("COVERAGE CHECK: 130-lesson curriculum")
print("=" * 70)
# Check if curriculum lessons exist
curriculum_dir = Path("curriculum")
if curriculum_dir.exists():
    lesson_files = list(curriculum_dir.glob("**/*.json")) + list(curriculum_dir.glob("**/*.yaml"))
    print(f"Curriculum files found: {len(lesson_files)}")
    for f in sorted(lesson_files)[:10]:
        print(f"  {f}")
else:
    print("No curriculum/ directory found")

# Check manuscript lessons
manuscript_dirs = [
    Path("aivideo/manuscripts"),
    Path("output/manuscripts"),
    Path("curriculum/manuscripts"),
]
for d in manuscript_dirs:
    if d.exists():
        docx_files = list(d.glob("*.docx"))
        print(f"Manuscripts in {d}: {len(docx_files)}")
        for f in sorted(docx_files)[:5]:
            print(f"  {f.name}")
