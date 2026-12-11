"""Audit assets, lesson_studio.html coverage, and gaps."""
import sys, re
sys.path.insert(0, ".")
import inspect
from pathlib import Path

import aivideo.assets as a

src = inspect.getsource(a)
visual_fns = re.findall(r"^def ([a-z_]+)\(", src, re.MULTILINE)
print("Asset generator functions:", visual_fns)

types_in_make = re.findall(r'vt == ["\']([a-z_]+)["\']', src)
print("Types handled in make_visual:", types_in_make)

return_types = re.findall(r'return "([a-z_]+)"', src)
print("Return types in choose_visual_spec:", sorted(set(return_types)))

# Check lesson_studio.html window IDs and what each does
html = Path("lesson_studio.html").read_text(encoding="utf-8")
lines = html.splitlines()

# Find card k= types
card_k = re.findall(r'"k"\s*:\s*"([a-z_]+)"', html)
unique_k = sorted(set(card_k))
print("\nCard k= types in lesson_studio.html:", unique_k)

# Find board primitives used
board_prims = re.findall(r'case\s+"([a-zA-Z]+)"', html)
print("Board primitives (case statements):", sorted(set(board_prims))[:40])

# Window id divs
win_ids = re.findall(r'<div[^>]+id="([a-z]{2})"', html)
unique_wins = sorted(set(win_ids))
print("Window div IDs:", unique_wins)

# Count total JS functions
js_fns = re.findall(r"function\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*\(", html)
print(f"\nTotal JS functions in lesson_studio: {len(js_fns)}")

# Check teacher prompts directory
prompt_dir = Path("aivideo/teacher/prompts")
if prompt_dir.exists():
    for f in sorted(prompt_dir.glob("*")):
        print(f"\nTeacher prompt: {f.name} ({f.stat().st_size} bytes)")
        txt = f.read_text(encoding="utf-8")
        print("  First 200 chars:", txt[:200])
