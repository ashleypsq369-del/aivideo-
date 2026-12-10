"""Verify every scene type routes to the correct template category.

Runs a sample of scene titles/narrations per teaching role and reports
which template each one resolves to, grouped by category.
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from aivideo.desktop_lesson import desktop_steps
from aivideo.models import Scene

CATEGORIES = {
    "Intro & titles":        ["intro-course","intro-today","intro-predict","intro-words","intro-picture"],
    "Scene designs":         ["d-01","d-02","d-03","d-04","d-05","d-06","d-07","d-08","d-09","d-10",
                              "d-11","d-12","d-13","d-14","d-15","d-16","d-17","d-18","d-19","d-21",
                              "d-22","d-23","d-24","d-25","d-26","d-27","d-28","d-29","d-30","d-31",
                              "d-32","d-33","d-34","d-35","d-36","d-37","d-38","d-39","d-40","d-41",
                              "d-42","d-43","d-44","d-45","d-46","d-47","d-48","d-49","d-50","d-51",
                              "d-52","d-53","d-55","d-56","d-57","d-58","d-59","d-60","d-61","d-62",
                              "d-63","d-64","d-65","d-66"],
    "Pages":                 ["def","ex","demo","how","sum","rec","fm","tb","cmp","hook","out","lbl",
                              "task","gp","q","dbg","dw"],
    "Code & terminals":      ["win:vs","win:tm:bash","win:tm:ps","win:tm:cmd","win:tm:py"],
    "Browser & DevTools":    ["win:br","win:dt:Elements","win:dt:Console","win:dt:Network"],
    "Diagrams":              ["wb:c","wb:g","wb:f","wb:tr","wb:ar","wb:cy","wb:bc","wb:net",
                              "wb:bm","wb:fx","wb:gd","wb:gt","wb:cg"],
    "Web concepts":          ["wb:cas","wb:pt","wb:dl","wb:sl","wb:js","wb:lm","wb:ct","wb:tk",
                              "wb:bs","wb:fw"],
    "Tool windows":          ["xw:ed","xw:exp","xw:git","xw:gh","xw:val","xw:tab","xw:lh","xw:dns"],
    "S6 scenes":             ["S6:gp","S6:kc","S6:recap","S6:dbg","S6:mis","S6:how"],
}

def classify_steps(steps: list) -> str:
    """Return template identifier for the first meaningful step."""
    if not steps:
        return "empty"
    s0 = steps[0]
    # S6 card types
    for key in ("gp","kc","recap","dbg","mis","how"):
        if key in s0:
            return f"S6:{key}"
    # DZ design
    dz = s0.get("dz") or {}
    if isinstance(dz, dict) and dz.get("frag"):
        return dz["frag"]
    # Old-format op steps
    if s0.get("op") == "tool":
        return f"xw:{s0.get('tool','?')}"
    if s0.get("op") == "devtools":
        return f"win:dt:{s0.get('dt',{}).get('tab','?')}"
    if s0.get("op") == "diagram":
        diag = s0.get("diagram") or []
        return f"wb:{diag[0]}" if diag else "wb:diagram"
    # New-format steps
    win = s0.get("win","")
    if win == "tm":
        return f"win:tm:{s0.get('tm','bash')}"
    if win == "dt":
        return f"win:dt:{(s0.get('dt') or {}).get('tab','?')}"
    if win == "xw":
        return f"xw:{(s0.get('tool') or {}).get('t','')[:10]}"
    if win == "vs":
        return "win:vs"
    if win == "br":
        return "win:br"
    if win == "wb":
        # Check both step 0 and step 1 for bd primitives
        bd = s0.get("bd")
        if not bd and len(steps) > 1:
            bd = steps[1].get("bd")
        if bd and bd[0]:
            return f"wb:{bd[0][0]}"
        return "win:wb(clr-only)"
    if win == "lb":
        card = (s0.get("card") or {}).get("k","?")
        return f"card:{card}"
    # Hero/intro step
    hero = s0.get("hero") or {}
    c = hero.get("c","")
    if "intro" in str(c):
        itype = re.search(r"(intro-\w+)", str(c))
        return itype.group(1) if itype else "intro"
    if hero:
        return "hero"
    return f"other:{list(s0.keys())[:3]}"

TEST_SCENES = [
    # (role, title, narration, visual_extra)
    # ── Intro & titles ──
    ("hook",  "How the Web Works", "By the end of today you will explain how a browser requests a page.",
     {"learning_outcomes": ["explain HTTP","use VS Code","build a folder"]}, "title"),
    ("hook",  "What is a Variable?", "What actually happens when JavaScript stores a value?", {}, "title"),
    ("hook",  "CSS, Grid and Flexbox", "Three powerful layout tools in one lesson.", {}, "title"),

    # ── DZ scene designs ──
    ("explain","browser/server model","You type a URL. The browser sends a GET request. The server responds.",{}, "teaching"),
    ("explain","VS Code interface","VS Code has a file sidebar, tabbed editing panes, and an integrated terminal.",{}, "teaching"),
    ("explain","CSS box model","Content, padding, border and margin form four concentric layers.",{}, "teaching"),
    ("explain","Flexbox axes","The main axis runs left to right. The cross axis runs top to bottom. justify-content spaces items along the main axis.",{}, "teaching"),
    ("explain","Git staging zones","The working tree holds your edits. git add moves them to staging. git commit saves them.",{}, "teaching"),
    ("explain","JavaScript variables","A variable is a named container. const locks it; let allows reassignment.",{}, "teaching"),
    ("explain","Python virtual environment","Create a venv. Activate it. pip install lands inside the environment only.",{}, "teaching"),
    ("explain","SQL SELECT query","SELECT declares the columns. FROM names the table. WHERE filters the rows.",{}, "teaching"),

    # ── Pages (card types) ──
    ("recap",  "What you built today","Browser requests pages. mkdir creates folders. pwd confirms location.",{}, "teaching"),
    ("recap",  "Summary: key concepts","In summary today you learned how the browser requests pages and how the server responds.",{}, "teaching"),
    ("knowledge_check","Check for understanding","What does pwd print? It prints the full path of the working directory.",
     {"labels":["What does pwd print?","The working directory path","Nothing","An error","*The full path of the current folder"]}, "teaching"),
    ("guided_practice","Step 1: Open VS Code","Open VS Code and locate index.html in the Explorer panel.",
     {"_all_steps":["Open VS Code","Create index.html","Save and reload"],"_step_num":1}, "teaching"),

    # ── Code & terminals ──
    ("worked_example","Command: mkdir codelaunch-site","mkdir creates a new folder. The name after mkdir becomes the folder name.",
     {"language":"bash"}, "teaching"),
    ("worked_example","Command: Get-ChildItem","In PowerShell Get-ChildItem lists all files in the current directory.",
     {"language":"powershell"}, "teaching"),
    ("worked_example","Command: python main.py","Run the script with python main.py. The output appears in the terminal.",
     {"language":"python"}, "teaching"),
    ("explain","CSS to VS Code editor","Open the file in VS Code. Add `color: red` to the h1 rule and save.",
     {"code":"h1 { color: red }","language":"css"}, "teaching"),

    # ── Browser & DevTools ──
    ("explain","Live browser preview","Open the page in Chrome. The heading appears as soon as the body tag is saved.",
     {"language":"html","code":"<h1>Hello</h1>"}, "teaching"),
    ("misconception","Debugging: inspect evidence","Open DevTools Network tab. The 404 on the image reveals the wrong path.",{}, "teaching"),

    # ── Web concepts ──
    ("explain","CSS cascade and specificity","The cascade resolves competing declarations. Specificity determines which rule wins.",{}, "teaching"),
    ("explain","Semantic landmarks","header, nav, main, aside and footer are landmark elements. Screen readers use them to navigate.",{}, "teaching"),
    ("explain","Colour contrast","Text needs at least 4.5 to 1 contrast ratio against its background.",{}, "teaching"),

    # ── Tool windows ──
    ("explain","W3C validator","Open the W3C validator and paste your HTML. The validator shows stray end tags.",{}, "teaching"),
    ("explain","Lighthouse audit","Open Lighthouse in Chrome DevTools. The score measures performance and accessibility.",{}, "teaching"),
    ("explain","GitHub repository","Push your commits to GitHub. Enable Pages to publish the site live.",{}, "teaching"),

    # ── Diagrams ──
    ("explain","Git commit history","Each commit is a snapshot. The history grows from left to right.",{}, "teaching"),
    ("explain","Bar chart: image formats","Compare PNG, JPG and WebP by file size. Smaller files load faster.",{}, "teaching"),
    ("explain","Cycle diagram","The water cycle repeats: evaporation, condensation, precipitation, collection.",{}, "teaching"),
]

print("=" * 75)
print(f"{'Role':18s} {'Title':35s} {'Template'}")
print("=" * 75)

counts = {cat: 0 for cat in CATEGORIES}
counts["unmatched"] = 0

for role, title, narr, vis, kind in TEST_SCENES:
    s = Scene(kind, title, narration=narr, teaching_role=role, visual=vis)
    try:
        steps = desktop_steps(s)
        tmpl  = classify_steps(steps)
    except Exception as e:
        tmpl = f"ERROR:{e}"

    # Categorise
    matched = None
    for cat, tokens in CATEGORIES.items():
        for tok in tokens:
            if tmpl == tok or tmpl.startswith(tok):
                matched = cat
                break
        if matched:
            break
    if matched:
        counts[matched] += 1
    else:
        counts["unmatched"] += 1

    flag = "   " if matched else "???"
    print(f"{flag} {role:18s} {title:35s} {tmpl}")

print("\n" + "=" * 75)
print("CATEGORY COVERAGE")
print("=" * 75)
for cat, n in counts.items():
    bar = "#" * n
    print(f"  {cat:25s}: {n:2d} scenes  {bar}")
