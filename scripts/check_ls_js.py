import re, subprocess, tempfile, os

html = open("lesson_studio.html", encoding="utf-8").read()
scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, re.DOTALL)
block = scripts[1]

print(f"Block 1 length: {len(block)} chars")

# Check for S6
idx = block.find("var S6=")
print(f"S6 var: {'found at ' + str(idx) if idx>=0 else 'NOT FOUND'}")

# Check for mk
idx2 = block.find("function mk(id)")
print(f"mk function: {'found at ' + str(idx2) if idx2>=0 else 'NOT FOUND'}")

# Check for H handlers
for name in ["H.gp=", "H.dbg=", "H.kc=", "H.recap=", "H.how=", "H.mis="]:
    idx3 = block.find(name)
    result = "found" if idx3 >= 0 else "NOT FOUND"
    print(f"  {name}: {result}")

# Check for step dispatcher additions
for key in ["if(s.gp)", "if(s.dbg)", "if(s.kc)", "if(s.recap)", "if(s.how)", "if(s.mis)"]:
    idx4 = block.find(key)
    result = "found" if idx4 >= 0 else "NOT FOUND"
    print(f"  step dispatch {key}: {result}")

# Try to syntax-check by writing to temp and running node --check
tmpfile = os.path.join(tempfile.gettempdir(), "ls_check.js")
with open(tmpfile, "w", encoding="utf-8") as f:
    f.write(block)
result = subprocess.run(["node", "--check", tmpfile], capture_output=True, text=True)
if result.returncode == 0:
    print("\nNode syntax check: PASS")
else:
    print("\nNode syntax check: FAIL")
    print(result.stderr[:500])
