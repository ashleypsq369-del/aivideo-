"""Audit which lesson_studio.html templates are actually used by the engine."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# ── 1. All templates available in lesson_studio.html ─────────────────────────
AVAILABLE = {
    "card_k": ["def", "ex", "demo", "how", "sum", "fm", "tb", "cmp", "q",
               "dbg", "task", "hook", "out", "dw", "gp", "rec", "lbl"],
    "win":    ["vs", "tm", "br", "dt", "xw", "wb", "lb"],
    "tm_type":["bash", "ps", "cmd", "py"],
    "dt_tab": ["Elements", "Console", "Network", "Sources"],
    "xw_key": ["ed", "exp", "git", "gh", "val", "tab", "lh", "dns"],
    "wb_prim":["c", "g", "f", "tr", "ar", "cy", "bc", "net", "bm", "fx", "gd", "gt", "cg"],
    "wb_named":["cas", "pt", "dl", "sl", "js", "lm", "ct", "tk", "bs", "fw",
                "nd", "ed"],  # named concept boards
    "intro": ["intro-course", "intro-words", "intro-picture", "intro-today", "intro-predict"],
    "s6":    ["gp", "dbg", "kc", "recap", "how", "mis"],
    "dz":    [f"d-{n:02d}" for n in range(1, 68)],  # 64 registered designs
}

# ── 2. Scan desktop_lesson.py for all emitted step keys ───────────────────────
dl_path = "aivideo/desktop_lesson.py"
dl_src = open(dl_path, encoding="utf-8").read()

USED = {k: set() for k in AVAILABLE}

# card k values actually emitted
for m in re.finditer(r'"k":\s*"(\w+)"', dl_src):
    USED["card_k"].add(m.group(1))

# win values
for m in re.finditer(r'"win":\s*"(\w+)"', dl_src):
    USED["win"].add(m.group(1))

# tm types
for m in re.finditer(r'"tm":\s*"(\w+)"', dl_src):
    USED["tm_type"].add(m.group(1))

# dt tabs
for m in re.finditer(r'"tab":\s*"(\w+)"', dl_src):
    USED["dt_tab"].add(m.group(1))

# xw keys
for m in re.finditer(r'"xw":\s*"(\w+)"', dl_src):
    USED["xw_key"].add(m.group(1))

# wb primitives in bd:[[...]]  (first element of each array is the primitive code)
for m in re.finditer(r'\[["\']([\w]+)["\'],', dl_src):
    code = m.group(1)
    if code in AVAILABLE["wb_prim"]:
        USED["wb_prim"].add(code)
    if code in AVAILABLE["wb_named"]:
        USED["wb_named"].add(code)

# S6 card keys
for m in re.finditer(r'"(gp|dbg|kc|recap|how|mis)":\s*\{', dl_src):
    USED["s6"].add(m.group(1))

# intro types
for m in re.finditer(r'"type":\s*"(intro-\w+)"', dl_src):
    USED["intro"].add(m.group(1))

# Also scan pack_planner.py and curriculum.py
for extra_file in ["aivideo/pack_planner.py", "aivideo/curriculum.py",
                   "aivideo/manuscript_scene_builder.py",
                   "aivideo/html_workshop.py", "aivideo/portfolio_demo.py"]:
    if os.path.exists(extra_file):
        src = open(extra_file, encoding="utf-8").read()
        for m in re.finditer(r'"k":\s*"(\w+)"', src):
            USED["card_k"].add(m.group(1))
        for m in re.finditer(r'"win":\s*"(\w+)"', src):
            USED["win"].add(m.group(1))
        for m in re.finditer(r'\[["\']([\w]+)["\'],', src):
            code = m.group(1)
            if code in AVAILABLE["wb_prim"]:
                USED["wb_prim"].add(code)
            if code in AVAILABLE["wb_named"]:
                USED["wb_named"].add(code)
        for m in re.finditer(r'"xw":\s*"(\w+)"', src):
            USED["xw_key"].add(m.group(1))

# DZ registry — which designs have subjects mapped to lessons
from aivideo.dz_designs import DZ_REGISTRY, _SUBJECT_INDEX, _LESSON_INDEX
dz_with_lessons = {did for did, info in DZ_REGISTRY.items() if info.get("lessons")}
dz_with_subjects = {did for did, info in DZ_REGISTRY.items() if info.get("subjects")}
USED["dz"] = dz_with_lessons | dz_with_subjects

# ── 3. Report ─────────────────────────────────────────────────────────────────
print("=" * 70)
print("TEMPLATE USAGE AUDIT")
print("=" * 70)

total_avail = sum(len(v) for v in AVAILABLE.values())
total_used  = sum(len(USED[k]) for k in AVAILABLE)

for category, available in AVAILABLE.items():
    used     = USED[category]
    unused   = [x for x in available if x not in used]
    pct      = int(len(used) / max(len(available), 1) * 100)
    status   = "OK" if pct >= 80 else ("PARTIAL" if pct >= 40 else "UNDERUSED")
    print(f"\n[{status}] {category} ({len(used)}/{len(available)} = {pct}%)")
    print(f"  Used:   {sorted(used)}")
    if unused:
        print(f"  UNUSED: {unused}")

print(f"\n{'='*70}")
print(f"OVERALL: {total_used} of {total_avail} template slots reachable ({int(total_used/total_avail*100)}%)")

# ── 4. Check content fill quality ─────────────────────────────────────────────
print("\n" + "="*70)
print("CONTENT FILL QUALITY CHECK")
print("="*70)

# Check if WB primitives use hardcoded vs scene-derived content
wb_patterns = {
    "bm": r'WB\.bm\(',
    "fx": r'WB\.fx\(',
    "gd": r'WB\.gd\(',
    "gt": r'WB\.gt\(',
    "cg": r'WB\.cg\(',
    "cas": r'WB\.cas\(',
    "pt":  r'WB\.pt\(',
    "lm":  r'WB\.lm\(',
}
for code, pattern in wb_patterns.items():
    matches = re.findall(pattern + r'[^)]*\)', dl_src)
    if matches:
        # Check if any argument looks like a variable (not a literal)
        has_var = any(re.search(r'\b[a-z_]\w+\b(?!\s*["\'])', m) for m in matches)
        print(f"  WB.{code}: {'lesson-data filled' if has_var else 'HARDCODED'} — {matches[0][:60]!r}")
    else:
        # Check in other files
        found_in = []
        for f in ["aivideo/pack_planner.py", "aivideo/curriculum.py"]:
            if os.path.exists(f) and re.search(pattern, open(f, encoding="utf-8").read()):
                found_in.append(f)
        if found_in:
            print(f"  WB.{code}: used in {found_in}")
        else:
            print(f"  WB.{code}: NOT DIRECTLY CALLED (dispatched via bd array)")

# ── 5. Scene role → template mapping ──────────────────────────────────────────
print("\n" + "="*70)
print("SCENE ROLE → TEMPLATE DISPATCH MAP")
print("="*70)

ROLE_DISPATCH = {
    "hook":            "_steps_hook",
    "orientation":     "_steps_orientation",
    "explain":         "_steps_explain + DZ + WB concepts",
    "worked_example":  "_steps_demo → tm/vs/br/dt/lb:demo",
    "guided_practice": "_steps_guided → S6:gp",
    "knowledge_check": "_steps_kc → S6:kc + lb:q",
    "misconception":   "_steps_debug → S6:dbg/mis",
    "recap":           "_steps_recap → S6:recap + lb:task",
}

# Which roles map to what — scan dispatch dict
for role, func in ROLE_DISPATCH.items():
    # Find the function in desktop_lesson.py
    fn_name = func.split(" ")[0]
    fn_match = re.search(r'def ' + fn_name.strip("_") + r'.*?(?=\ndef |\Z)', dl_src, re.DOTALL)
    if fn_match:
        fn_body = fn_match.group(0)[:600]
        wins = set(re.findall(r'"win":\s*"(\w+)"', fn_body))
        cards = set(re.findall(r'"k":\s*"(\w+)"', fn_body))
        s6 = set(re.findall(r'"(gp|dbg|kc|recap|how|mis)":\s*\{', fn_body))
        wb_prims = set(re.findall(r'\["(\w+)",', fn_body)) & set(AVAILABLE["wb_prim"])
        all_outputs = list(
            (["S6:"+x for x in s6]) +
            (["win:"+w for w in wins]) +
            (["lb:"+c for c in cards]) +
            (["wb:"+p for p in wb_prims])
        )
        print(f"  [{role}] -> {', '.join(all_outputs) or '(inspect manually)'}")
    else:
        print(f"  [{role}] -> {func}")
