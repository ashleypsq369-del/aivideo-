"""Find the actual runtime issue in lesson_studio.html S6 injection."""
import re

html = open("lesson_studio.html", encoding="utf-8").read()
scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, re.DOTALL)
block = scripts[1]

# Find the S6 engine block
s6_start = block.find("/* == S6  \u2014  scene card engine")
if s6_start < 0:
    s6_start = block.find("var S6=")
mk_start = block.find("/* \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\nfunction mk(id)")
mk_start2 = block.find("function mk(id)")
print(f"S6 starts at: {s6_start}")
print(f"mk(id) at: {mk_start2}")

# Find the S6 var declaration details
s6_var = block.find("var S6=(function()")
print(f"var S6=(function(): {s6_var}")

# Check if S6 ends with return H  
s6_section = block[s6_var:s6_var+500] if s6_var >= 0 else ""
print(f"S6 opening: {s6_section[:200]!r}")

# Check the step() dispatcher additions
step_fn = block.find("async function step(h,s)")
print(f"step function at: {step_fn}")
if step_fn >= 0:
    step_body = block[step_fn:step_fn+600]
    print(f"step body first 400: {step_body[:400]!r}")

# Count opening/closing braces in block to find imbalance
depth = 0
max_depth = 0
for i, c in enumerate(block):
    if c == '{':
        depth += 1
        max_depth = max(max_depth, depth)
    elif c == '}':
        depth -= 1
        if depth < 0:
            print(f"Unmatched }} at position {i}, context: {block[max(0,i-30):i+30]!r}")
            break
print(f"Final brace depth: {depth} (should be 0)")
print(f"Max depth: {max_depth}")
