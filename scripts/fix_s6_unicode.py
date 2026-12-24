"""Replace problematic Unicode characters in the S6 engine block of lesson_studio.html
with safe HTML entity equivalents or ASCII alternatives."""

REPLACEMENTS = [
    # emoji that CANNOT be in JS string literals safely
    ("\u23f8", "&#x23F8;"),    # ⏸ pause
    ("\U0001f50d", "&#x1F50D;"),  # 🔍 magnifying glass
    ("\U0001f4a1", "&#x1F4A1;"),  # 💡 lightbulb
    ("\u26a0\ufe0f", "&#x26A0;"), # ⚠️ warning (with variation selector)
    ("\u26a0", "&#x26A0;"),    # ⚠ warning
    ("\ufe0f", ""),             # variation selector - remove
    ("\u2705", "&#x2705;"),    # ✅ check box
    ("\u2713", "&#x2713;"),    # ✓ checkmark  
    ("\u2717", "&#x2717;"),    # ✗ cross
    ("\u2192", "&#x2192;"),    # → arrow
    ("\u2014", "&#x2014;"),    # — em dash
    # Box drawing chars - safe in HTML but risky in JS strings
    ("\u2500", "-"),            # ─ horizontal line -> plain dash
    ("\u2502", "|"),            # │ vertical line -> pipe
    # Middot
    ("\u00b7", "·"),            # · this is in a comment so it's ok; leave
]

content = open("lesson_studio.html", encoding="utf-8").read()

# Find the S6 block boundaries
s6_start = content.find("var S6=")
mk_start = content.find("/* " + "-"*5, s6_start)   # find the separator
if mk_start < 0:
    mk_start = content.find("function mk(id)", s6_start)

if s6_start < 0:
    print("S6 block not found!")
    exit(1)

print(f"S6 block: chars {s6_start} to {mk_start}")

before = content[:s6_start]
s6_block = content[s6_start:mk_start]
after = content[mk_start:]

original_len = len(s6_block)
for old, new in REPLACEMENTS:
    s6_block = s6_block.replace(old, new)

changes = original_len - len(s6_block) + s6_block.count("&#x") - (original_len - len(content[s6_start:mk_start]))
print(f"Replacements applied")

# Verify no more problematic emoji in the block
remaining = [(i, ord(c), c) for i, c in enumerate(s6_block) 
             if ord(c) > 127 and ord(c) not in (0xb7, 0x2500, 0x2502)]
if remaining:
    print(f"Remaining non-ASCII ({len(remaining)}):")
    for pos, cp, ch in remaining[:10]:
        print(f"  U+{cp:04X} {ch!r} at {pos}")
else:
    print("No problematic non-ASCII characters remain in S6 block.")

content = before + s6_block + after
open("lesson_studio.html", "w", encoding="utf-8").write(content)
print("lesson_studio.html updated.")
