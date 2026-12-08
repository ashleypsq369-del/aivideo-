"""design_stage.py — Python-side HTML builders for the four v2 hero designs.

NO hardcoded lesson content.  Every piece of text that appears on screen
(project names, filenames, URLs, paths, challenge steps, card labels) is
extracted from the scene narration, visual dict, or the keyword/icon tables.

Step sequences (must match lesson_studio.html exactly):
  design-vscode   {hero c:"dz des-vscode" h:...  w:900} + N×{reveal:i w:900}
  design-split    {hero c:"dz des-split"  h:...  w:900} + reveal:1 w:1400
                                                         + reveal:2 w:1400
                                                         + reveal:3 w:600
  design-paths    {hero c:"dz des-tree"   h:...  w:900} + reveal:1 w:900
                                                         + reveal:2 w:900
                                                         + reveal:3 w:1600
                                                         + reveal:4 w:600
  design-countdown{hero c:"dz des-count"  h:...  w:700} + {cd:{n,done} w:300}
                                                         + reveal:1   w:600
"""

import html as _html
import math
import re

# ── Icon/keyword inference (mirrors lesson_studio.html WORDS table) ──────────
# Used to pick an icon for any noun in the content.
_ICON_RULES = [
    ("check",    re.compile(r"valid|done|pass\b|correct|success", re.I)),
    ("rocket",   re.compile(r"live site|deploy|publish|launch", re.I)),
    ("cloud",    re.compile(r"github|remote|cloud|condens", re.I)),
    ("dns",      re.compile(r"\bdns\b|resolver|registrar", re.I)),
    ("globe",    re.compile(r"\broot\b|\btld\b|internet|network|domain", re.I)),
    ("database", re.compile(r"database|repositor|storage", re.I)),
    ("package",  re.compile(r"staging|staged|package|bundle", re.I)),
    ("folder",   re.compile(r"folder|director|mkdir", re.I)),
    ("image",    re.compile(r"\.(jpe?g|png|gif|webp|svg)\b|\bimage\b|picture|media", re.I)),
    ("code",     re.compile(r"\.(html?|css|js|py|json|ts)\b|<\w+|\bcode\b|script|stylesheet", re.I)),
    ("terminal", re.compile(r"terminal|command|cmd|bash|shell|prompt", re.I)),
    ("server",   re.compile(r"server|host|back.?end", re.I)),
    ("browser",  re.compile(r"browser|\bpage\b|website|front.?end", re.I)),
    ("laptop",   re.compile(r"computer|laptop|device", re.I)),
    ("lock",     re.compile(r"https?|secure|certificate|encrypt", re.I)),
    ("bug",      re.compile(r"\bbug\b|error|debug|mistake|broken|wrong", re.I)),
    ("file",     re.compile(r"\bfile\b|input|label|form", re.I)),
    ("gear",     re.compile(r"process|setting|build|compile|run\b|config", re.I)),
    ("search",   re.compile(r"search|find|look.?up|inspect", re.I)),
    ("bulb",     re.compile(r"\bidea\b|\btip\b|remember|key point", re.I)),
    ("warning",  re.compile(r"\bwarn|caution|careful|avoid|never", re.I)),
    ("link",     re.compile(r"\blink\b|href|anchor|url", re.I)),
    ("branch",   re.compile(r"branch|merge|git", re.I)),
    ("user",     re.compile(r"\buser\b|visitor|learner|student|person", re.I)),
    ("video",    re.compile(r"\bvideo\b|\bmedia\b", re.I)),
    ("book",     re.compile(r"\blesson\b|\bbook\b|\bguide\b", re.I)),
    ("target",   re.compile(r"\bgoal\b|\btarget\b|\bobjective\b", re.I)),
    ("chart",    re.compile(r"\bchart\b|\bgraph\b|\bdata\b", re.I)),
    ("keyboard", re.compile(r"keyboard|\btype\b|\btyping\b|\bshortcut\b", re.I)),
]

def icon_for(text: str) -> str:
    """Return the best icon key for text, or 'file' as default."""
    for key, pat in _ICON_RULES:
        if pat.search(text or ""):
            return key
    return "file"


# ── Relationship/diagram inference ───────────────────────────────────────────
# Maps narration keywords to whiteboard diagram codes.
_DIAGRAM_RULES = [
    ("net",   re.compile(r"request.*response|client.*server|browser.*server|http|url.*browser", re.I)),
    ("f",     re.compile(r"\bflowchart\b|\bif\b.*\bthen\b|\bdecision\b|\bstep.*by.*step\b", re.I)),
    ("cy",    re.compile(r"\bcycle\b|\bloop\b|\brepeat\b|\biterat", re.I)),
    ("gt",    re.compile(r"\bgit\b.*\badd\b|\bstaging\b|\bworking\s+tree\b|\bcommit\b", re.I)),
    ("cg",    re.compile(r"commit\s+histor|git\s+log|branch\s+graph", re.I)),
    ("bm",    re.compile(r"\bbox\s+model\b|\bmargin\b.*\bborder\b|\bpadding\b.*\bcontent\b", re.I)),
    ("fx",    re.compile(r"\bflexbox\b|\bflex-wrap\b|\bjustify-content\b|\balign-items\b", re.I)),
    ("gd",    re.compile(r"\bgrid\b|\bauto-fit\b|\bminmax\b|\bfr\b.*\bunit\b", re.I)),
    ("cas",   re.compile(r"\bspecificity\b|\bcascade\b|\binheritance\b", re.I)),
    ("pt",    re.compile(r"\brelative\s+path\b|\b\.\./\b|href.*\.\.", re.I)),
    ("lm",    re.compile(r"\blandmark\b|\bheader.*nav.*main\b|\bsemantic\s+layout\b", re.I)),
    ("ct",    re.compile(r"\bcontrast\s+ratio\b|\bwcag\b|\bcolou?r\s+contrast\b", re.I)),
    ("bc",    re.compile(r"\bbar\s+chart\b|\bbar\s+graph\b|\bcompare.*scores\b|\bpercentage\b", re.I)),
    ("ar",    re.compile(r"\barray\b|\bindex\b|\b\[\d+\]\b", re.I)),
    ("tr",    re.compile(r"\btree\b|\bnested\b|\bhierarch\b|\bdom\b", re.I)),
]

def diagram_for(narration: str):
    """Return (code, default_labels) for the best matching diagram, or None."""
    for code, pat in _DIAGRAM_RULES:
        if pat.search(narration or ""):
            return code
    return None


# ── File/project extraction from narration ───────────────────────────────────

def _extract_files(narration: str, title: str = "") -> list:
    """Extract filenames mentioned in narration, in order of first mention.
    Covers web, Python, data-science and general file extensions."""
    all_text = (narration or "") + " " + (title or "")
    seen, files = set(), []
    for m in re.finditer(
            r"\b([\w][\w.-]+\.(?:html?|css|js|ts|jsx|tsx|py|ipynb|"
            r"json|md|yml|yaml|sql|sh|rb|go|rs|java|kt|swift|txt|csv|xml))\b",
            all_text, re.I):
        f = m.group(1).lower()
        if f not in seen:
            seen.add(f)
            files.append(f)
    return files


def _extract_project_name(narration: str, title: str = "", fallback: str = "my-project") -> str:
    """Extract the most likely project/folder name from narration.

    Requires at least one of:
    - explicit 'mkdir X' where X is a valid identifier (not a stop-word)
    - 'folder called/named X'
    - a recognisable project slug pattern (X-site, X-app, X-project)
    """
    _STOP = {"to","the","a","an","your","our","its","this","that","any","all",
              "with","from","into","then","and","or","it","in","at","by","for",
              "of","on","up","out","if","so","as","do"}
    for pat in [
        re.compile(r"\bmkdir\s+([\w][\w.-]+)", re.I),
        re.compile(r"folder\s+(?:called|named|is)\s+([\w][\w.-]+)", re.I),
        re.compile(r"project\s+(?:folder|dir(?:ectory)?)\s+([\w][\w.-]+)", re.I),
        re.compile(r"([\w][\w.-]+-(?:site|app|project|demo|api))\b", re.I),
    ]:
        m = pat.search((narration or "") + " " + (title or ""))
        if m:
            name = m.group(1).lower()
            if name not in _STOP and len(name) > 2:
                return name
    return fallback


def _extract_url(narration: str, fallback: str = "example.com") -> str:
    m = re.search(r"\b([\w-]+\.(?:com|net|org|io|dev|app|co))\b", narration or "", re.I)
    return m.group(1) if m else fallback


def _extract_http_method(narration: str):
    m = re.search(r"\b(GET|POST|PUT|DELETE|PATCH)\b", narration or "")
    return m.group(1) if m else "GET"


def _extract_path_target(narration: str, fallback: str = "/") -> str:
    m = re.search(r"\b(GET|POST)\s+(/[\w./%-]+)", narration or "")
    return m.group(2) if m else fallback


def _sents(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", (text or "").strip())
            if len(s.strip()) > 4]


def _x(s):
    """HTML-escape a plain string."""
    return _html.escape(str(s or ""), quote=False)


def _x_no_icon(s):
    """HTML-escape and strip any leading :icon: token (safe for raw HTML injection
    into hero h: fields where icn() is not called on the outer string)."""
    text = str(s or "")
    # Remove :name: tokens — they don't render in raw innerHTML
    text = re.sub(r':[a-z][a-z0-9-]*:', '', text).strip()
    return _html.escape(text, quote=False)


# ─────────────────────────────────────────────────────────────────────────────
# 1.  design-vscode  (annotated VS Code layout)
#     All content extracted from scene narration + visual dict.
# ─────────────────────────────────────────────────────────────────────────────

_VSCODE_WHERE_MAP = [
    ("explorer",  re.compile(r"explor|sidebar|side.?bar|file.?list|file\s+panel", re.I)),
    ("activity",  re.compile(r"activity",                                           re.I)),
    ("status",    re.compile(r"status",                                             re.I)),
    ("terminal",  re.compile(r"term|panel|console|bottom",                          re.I)),
    ("menu",      re.compile(r"\bmenu\b|title\s*bar",                               re.I)),
    ("tabs",      re.compile(r"\btab\b|\bpane\b|tabbed",                            re.I)),
    ("editor",    re.compile(r"editor|code\s+area|middle|centre|center",            re.I)),
]

_DZ_REG = {
    "menu":     (0,   0,   800, 56,  772, 14),
    "activity": (0,   56,  52,  462, 26,  96),
    "explorer": (52,  56,  190, 462, 206, 86),
    "tabs":     (242, 56,  558, 34,  772, 73),
    "editor":   (242, 90,  558, 210, 772, 118),
    "terminal": (242, 300, 558, 218, 772, 330),
    "status":   (0,   518, 800, 26,  774, 531),
}

_VSCODE_REGION_DEFAULT_NOTES = {
    "explorer": "Your folders and files live here.",
    "tabs":     "Every open file gets its own tab.",
    "editor":   "Read and change the selected file here.",
    "terminal": "Type commands here, inside your project folder.",
    "activity": "Switch between Explorer, Search and Source Control.",
    "status":   "Shows the line, the column and the file type.",
    "menu":     "Menus group every command you might need.",
}


def _vscode_where(text: str) -> str:
    for key, pat in _VSCODE_WHERE_MAP:
        if pat.search(text):
            return key
    return "editor"


def build_vscode_hero(
    title:    str,
    parts:    list,           # [(label, note)] — up to 6; extracted from scene
    project:  str = "",       # extracted from narration — no default fallback
    filename: str = "",       # first file mentioned in narration
    code_lines: list = None,  # from scene visual or inferred
    tree_lines: list = None,  # from scene visual or inferred
    terminal_lines: list = None,  # from scene visual or inferred
) -> list:
    """Build a design-vscode step list from actual scene content.

    All arguments must come from the scene data — no L001 defaults here.
    The caller (desktop_lesson._steps_explain) is responsible for extraction.
    """
    parts    = list(parts)[:6]
    n        = max(1, len(parts))
    project  = project or "my-project"
    filename = filename or (parts[0][0].lower().replace(" ", "-") + ".html" if parts else "main.html")

    # Build tree from actual files, or fall back to just the filename
    tree = tree_lines or ([f"{project}/", f"  {filename}"] if project else [filename])
    code = code_lines or [f"<!-- {filename} -->", "<html>", "  <body>", "  </body>", "</html>"]
    term = terminal_lines or [f"$ pwd", f"/{project}", "$ ls", filename]

    ext  = filename.rsplit(".", 1)[-1].upper() if "." in filename else "TXT"

    # Build tree rows
    tree_rows_html = ""
    for line in tree[:24]:
        indent = len(line) - len(line.lstrip())
        is_folder = line.rstrip().endswith("/")
        depth_px  = 12 + (indent // 2) * 14
        is_sel    = line.strip().rstrip("/") == filename
        cls = " sel" if is_sel else ""
        icon = "📁" if is_folder else "📄"
        tree_rows_html += (
            f'<div class="dz-xr{cls}" style="padding-left:{depth_px}px">'
            f'{icon} {_x(line.strip().rstrip("/"))}'
            f'</div>'
        )

    # Build code rows (syntax-aware? No — just show, the HTML does its own hl())
    code_rows_html = "".join(f"<div>{_x(l)}</div>" for l in code[:14])
    line_nums = "<br>".join(str(i + 1) for i in range(min(len(code), 14)))

    # Build terminal rows
    term_rows_html = "".join(
        f'<div><i class="g">$</i> {_x(l[2:])}</div>'  if l.startswith("$ ") else
        f'<div><i class="e">{_x(l[1:])}</i></div>'    if l.startswith("!") else
        f"<div>{_x(l)}</div>"
        for l in term[:12]
    )

    # Build callout highlights + cards
    seen = {}
    highlights_html = ""
    cards_html      = ""
    for i, (label, note) in enumerate(parts):
        where = _vscode_where(label)
        g     = _DZ_REG.get(where, _DZ_REG["editor"])
        dup   = seen.get(where, 0)
        seen[where] = dup + 1
        k = i + 1
        highlights_html += (
            f'<div class="dz-hlr" data-k="{k}" '
            f'style="left:{g[0]}px;top:{g[1]}px;width:{g[2]}px;height:{g[3]}px"></div>'
            f'<div class="dz-bg rv" data-k="{k}" '
            f'style="left:{g[4]-15-dup*34}px;top:{g[5]-15}px">{k}</div>'
        )
        # Callout card — number badge + label + note (no icon tokens)
        cards_html += (
            f'<div class="dz-cc rv" data-k="{k}">'
            f'<span class="dz-cn">{k}</span>'
            f'<div><h3>{_x_no_icon(label)}</h3>'
            f'<p>{_x_no_icon(note)}</p>'
            f'</div></div>'
        )

    mock = (
        f'<div class="dz-vw">'
        f'<div class="dz-vt">{_x(filename)} — {_x(project)} — Visual Studio Code</div>'
        f'<div class="dz-vm"><span>File</span><span>Edit</span><span>View</span>'
        f'<span>Go</span><span>Run</span><span>Terminal</span></div>'
        f'<div class="dz-va"></div>'
        f'<div class="dz-vx"><h4>EXPLORER</h4>{tree_rows_html}</div>'
        f'<div class="dz-tabs"><span class="dz-tab">📄 {_x(filename)} <span>●</span></span></div>'
        f'<div class="dz-ed">'
        f'<div class="dz-gut">{line_nums}</div>'
        f'<div class="dz-cd">{code_rows_html}</div>'
        f'</div>'
        f'<div class="dz-tm"><h4>TERMINAL</h4><div class="dz-term">{term_rows_html}</div></div>'
        f'<div class="dz-st"><span>{_x(project)}</span>'
        f'<span>Ln {len(code)}, Col 1 &nbsp; Spaces: 2 &nbsp; UTF-8 &nbsp; {_x(ext)}</span></div>'
        f'{highlights_html}'
        f'</div>'
        f'<div class="dz-cards" style="--n:{n}">{cards_html}</div>'
    )

    h = f'<h1 class="dz-h">{_x_no_icon(title)}</h1>' + mock

    steps = [{"hero": {"c": "dz des-vscode", "h": h}, "w": 900}]
    for i in range(1, n + 1):
        steps.append({"reveal": i, "w": 900})
    return steps


# ─────────────────────────────────────────────────────────────────────────────
# 2.  design-split  (split-screen contrast)
#     Content extracted from narration — left/right inferred from keywords.
# ─────────────────────────────────────────────────────────────────────────────

def build_split_hero(
    hook:         str,
    left_tag:     str,
    left_lines:   list,
    right_tag:    str,
    right_lines:  list,
    left_icon:    str = "",   # inferred from tag if empty
    right_icon:   str = "",
    vs_badge:     str = "vs",
    footer:       str = "",
) -> list:
    """Build a design-split step list from actual scene content."""
    left_icon  = left_icon  or icon_for(left_tag + " " + " ".join(left_lines[:2]))
    right_icon = right_icon or icon_for(right_tag + " " + " ".join(right_lines[:2]))

    def side(cls, tag, icon, lines_, k):
        items = "".join(
            f'<li style="--i:{i}"><span>{_x_no_icon(s)}</span></li>'
            for i, s in enumerate(lines_[:8])
        )
        return (
            f'<div class="dz-half {cls}">'
            f'<div class="dz-in rv" data-k="{k}">'
            f'<div class="dz-tg">{_x_no_icon(tag)}</div>'
            f'<ul class="dz-ul">{items}</ul>'
            f'</div></div>'
        )

    seam = '<div class="dz-seam"></div>'
    vs   = f'<div class="dz-vsb">{_x(vs_badge)}</div>' if vs_badge.strip() else ""
    foot = (f'<div class="dz-foot"><span class="rv" data-k="3">'
            f'{_x_no_icon(footer)}</span></div>'
            if footer.strip() else "")

    h = (
        f'<div class="dz-top"><h1>{_x_no_icon(hook)}</h1></div>'
        + side("dz-l", left_tag,  left_icon,  left_lines,  1)
        + side("dz-r", right_tag, right_icon, right_lines, 2)
        + seam + vs + foot
    )

    steps = [
        {"hero": {"c": "dz des-split", "h": h}, "w": 900},
        {"reveal": 1, "w": 1400},
        {"reveal": 2, "w": 1400},
    ]
    if footer.strip():
        steps.append({"reveal": 3, "w": 600})
    return steps


# ─────────────────────────────────────────────────────────────────────────────
# 3.  design-paths  (annotated file-path tree)
#     All filenames, folder names and path pieces from narration.
# ─────────────────────────────────────────────────────────────────────────────

def build_paths_hero(
    title:        str,
    project:      str   = "",
    here:         str   = "",   # file @ (you are here) — extracted from narration
    target:       str   = "",   # file > (target)       — extracted from narration
    tree_entries: list  = None, # [(name, is_folder, depth, mark, note)]
    attr:         str   = "src",
) -> list:
    """Build a design-paths step list entirely from narration-derived content."""
    project = project or "project"
    here    = here    or "source.html"
    target  = target  or "target.file"

    if tree_entries is None:
        # Build a minimal but accurate tree from what we know
        # Infer whether target is in a subfolder by looking at mention context
        tree_entries = [
            (project,  True,  0, "",  ""),
            (here,     False, 1, "@", "you are editing this file"),
            (target,   False, 1, ">", "this is the file you want"),
        ]

    rh = min(46, int(480 / max(1, len(tree_entries))))
    fs = max(9, min(19, rh - 8)) if rh < 42 else 21

    rows_html = ""
    for name, is_folder, depth, mark, note in tree_entries:
        is_route = mark in ("@", ">")
        k_attr   = ' data-k="2"' if is_route else ""
        cls      = " dz-rt" if is_route else ""
        pill     = ""
        if mark == "@":
            pill = '<span class="dz-pill rv dz-here" data-k="1">you are here</span>'
        elif mark == ">":
            pill = '<span class="dz-pill rv dz-goal" data-k="1">target</span>'
        note_html = (f'<span class="dz-nt rv" data-k="1">{_x(note)}</span>' if note else "")
        icon      = "📁" if is_folder else "📄"
        display   = _x(name + ("/" if is_folder else ""))
        rows_html += (
            f'<div class="dz-row{cls}"{k_attr} '
            f'style="--d:{depth};--i:{len(rows_html)}">'
            f'{icon}<span>{display}</span>'
            f'{pill}{note_html}'
            f'</div>'
        )

    root_name = tree_entries[0][0] if tree_entries else project

    # Path pieces: how many directories separate @ from >
    at_depth  = next((d for (_, f, d, m, _) in tree_entries if m == "@"), 1)
    gt_path   = []
    for name, is_folder, depth, mark, note in tree_entries:
        if mark == ">":
            break
        if is_folder and depth > 0:
            gt_path.append(name)
    gt_path.append(target)

    ups    = [".."] * max(0, at_depth - 1)
    pieces = [(p, "go up" if p == ".." else
               ("folder" if p != target else f"{icon_for(target)} file"))
              for p in ups + gt_path]

    pieces_html = ""
    for idx, (p_text, p_note) in enumerate(pieces):
        pieces_html += (
            f'<div class="dz-pc rv" data-k="3" style="--i:{idx}">'
            f'<code>{_x(p_text)}</code><span>{_x(p_note)}</span>'
            f'</div>'
        )

    full_path = "/".join(p for p, _ in pieces)
    final_html = (f'<div class="dz-fin rv" data-k="4">'
                  + (f'{_x(attr)}=&quot;{_x(full_path)}&quot;' if attr.strip() else _x(full_path))
                  + "</div>")

    h = (
        f'<h1 class="dz-h">{_x_no_icon(title)}</h1>'
        f'<div class="dz-tc">'
        f'<div class="dz-th">{_x(root_name)}/ project tree</div>'
        f'<div class="dz-tb" style="--rh:{rh}px;--fs:{fs}px">{rows_html}</div>'
        f'</div>'
        f'<div class="dz-rp{" many" if len(pieces) > 5 else ""}">'
        f'<div class="dz-ft rv" data-k="1"><b>From</b><span>{_x(here)}</span></div>'
        f'<div class="dz-ft rv" data-k="1"><b>To</b><span>{_x(target)}</span></div>'
        f'<div class="dz-pcs">{pieces_html}</div>'
        f'{final_html}'
        f'</div>'
    )

    return [
        {"hero": {"c": "dz des-tree", "h": h}, "w": 900},
        {"reveal": 1, "w": 900},
        {"reveal": 2, "w": 900},
        {"reveal": 3, "w": 1600},
        {"reveal": 4, "w": 600},
    ]


# ─────────────────────────────────────────────────────────────────────────────
# 4.  design-countdown  (timed challenge with ring)
#     All text from narration — no lesson-specific defaults.
# ─────────────────────────────────────────────────────────────────────────────

def build_countdown_hero(
    tag:          str,
    title:        str,
    steps:        list,     # hint lines from narration
    seconds:      int  = 30,
    answer:       str  = "",
    answer_label: str  = "One way to do it",
    done_text:    str  = "Time is up",
) -> list:
    """Build a design-countdown step list from actual scene content."""
    n    = max(3, min(600, int(seconds)))
    C    = round(2 * math.pi * 150, 2)

    hints_html = "".join(
        f'<li><span>{_x_no_icon(s)}</span></li>'
        for s in steps[:8]
    )

    answer_html = ""
    if answer.strip():
        answer_html = (
            f'<div class="dz-ans rv" data-k="1">'
            f'<small>{_x_no_icon(answer_label)}</small>'
            f'<p>{_x_no_icon(answer)}</p>'
            f'</div>'
        )

    ring_html = (
        f'<div class="dz-ring" id="dz-ring" data-low="0">'
        f'<svg viewBox="0 0 340 340">'
        f'<circle class="dz-trk" cx="170" cy="170" r="150"/>'
        f'<circle class="dz-arc" id="dz-arc" cx="170" cy="170" r="150" '
        f'stroke-dasharray="{C}" stroke-dashoffset="0"/>'
        f'</svg>'
        f'<div class="dz-num" id="dz-num">{n}</div>'
        f'<div class="dz-lab" id="dz-lab">seconds left</div>'
        f'</div>'
    )

    h = (
        f'<div class="dz-cl">'
        f'<span class="dz-tag">{_x_no_icon(tag)}</span>'
        f'<h1>{_x_no_icon(title)}</h1>'
        f'<ul class="dz-cs">{hints_html}</ul>'
        f'</div>'
        f'{answer_html}'
        f'{ring_html}'
    )

    return [
        {"hero": {"c": "dz des-count", "h": h}, "w": 700},
        {"cd": {"n": n, "done": done_text}, "w": 300},
        {"reveal": 1, "w": 600},
    ]


# ─────────────────────────────────────────────────────────────────────────────
# 5.  browser-server  (4-beat animated network board)
#     URL, method, path, server role all extracted from narration.
# ─────────────────────────────────────────────────────────────────────────────

def build_browser_server_steps(
    head:   str = "",
    client: str = "",
    server: str = "",
    url:    str = "",
    req:    str = "",
    work:   str = "",
    res:    str = "",
    page:   list = None,
    narration: str = "",
) -> list:
    """Build a 4-beat browser/server board from narration-derived content.

    All arguments are extracted from the narration by the caller; none have
    lesson-specific defaults.  Empty args are filled from narration here.
    """
    if narration:
        if not url:
            url = _extract_url(narration, fallback="the server")
        if not req:
            method = _extract_http_method(narration)
            path   = _extract_path_target(narration, fallback="/")
            req    = f"{method} {path}"
        if not res:
            m = re.search(r"\b(200|201|301|302|404|500)\b", narration)
            res = m.group(0) + " — files sent back" if m else "response sent back"
        if not work:
            # Look for the verb phrase after "server" in the narration
            m = re.search(r"server\s+(\w+s?\s+\w+)", narration, re.I)
            work = m.group(1) if m else "finds and returns the file"
        if not client:
            m = re.search(r"\b(browser|client|your\s+computer)\b", narration, re.I)
            client = m.group(1).capitalize() if m else "Client"
        if not server:
            m = re.search(r"\b(web\s+server|back.?end|origin|server)\b", narration, re.I)
            server = m.group(0).capitalize() if m else "Server"

    client = client or "Client"
    server = server or "Server"
    url    = url    or "example.com"
    req    = req    or "GET /"
    work   = work   or "finds the file"
    res    = res    or "200 OK"
    head   = head   or f"{client} ↔ {server}"
    page   = page   or _extract_files(narration)[:3] or ["response"]

    return [
        # Beat 0 — show the network board
        {"win": "wb",
         "clr": head,
         "bd":  [["net", 150, [client, "Network", server], "#1F5FBF"]],
         "w":   1800},
        # Beat 1 — request arrow
        {"say": f"You type {url}. {client} sends a request: {req}.",
         "w":   1600},
        # Beat 2 — server works
        {"say": f"The server {work}.",
         "w":   1200},
        # Beat 3 — response
        {"say": f"The server sends back: {res}. {client} draws the page.",
         "w":   1800},
    ]


# ─────────────────────────────────────────────────────────────────────────────
# 6.  form-card  (label | text rows)
# ─────────────────────────────────────────────────────────────────────────────

def build_form_card_steps(
    title: str,
    rows:  list,     # list of "Label | text" strings or (label, text) tuples
    say:   str = "",
) -> list:
    """Build a form-card step list from narration-derived content.

    Rows must be pre-rendered HTML:
        <b class="fl">Label</b><span class="fv">text</span>
    with an optional icon token at the start of the label.
    """
    norm = []
    for r in rows:
        if isinstance(r, (list, tuple)) and len(r) >= 2:
            label, text = str(r[0]), str(r[1])
        elif isinstance(r, str) and "|" in r:
            label, text = r.split("|", 1)
            label, text = label.strip(), text.strip()
        else:
            label, text = "", str(r)
        # Split very long text at sentence boundaries
        parts = [""]
        for chunk in re.split(r"(?<=[.!?])\s+", text):
            if parts[-1] and len(parts[-1]) + len(chunk) > 420:
                parts.append(chunk)
            else:
                parts[-1] = (parts[-1] + " " + chunk).strip()
        for k, p in enumerate(parts):
            lbl_display = "…" if k else f":{icon_for(label)}: {_x(label)}"
            norm.append(
                f'<b class="fl">{lbl_display}</b>'
                f'<span class="fv">{_x(p)}</span>'
            )
    if not norm:
        norm = [f'<b class="fl">:{icon_for(title)}: {_x(title)}</b>'
                f'<span class="fv"></span>']

    return [
        {"win":  "lb",
         "card": {"k": "form", "t": _x(title), "r": norm},
         "say":  say or title,
         "show": "all"},
    ]


# ─────────────────────────────────────────────────────────────────────────────
# 7.  icon-list  (icon | label | text rows)
# ─────────────────────────────────────────────────────────────────────────────

def build_icon_list_steps(
    title: str,
    rows:  list,     # list of "icon | label | text" or (icon,label,text) tuples
    say:   str = "",
) -> list:
    """Build an icon-list step list from narration-derived content.

    Uses card k:"form" with inline SVG icon tokens (:name:) which the
    renderer's md() → icn() chain converts to pictures.
    """
    norm = []
    for r in rows:
        if isinstance(r, (list, tuple)) and len(r) >= 3:
            icon, label, text = str(r[0]), str(r[1]), str(r[2])
        elif isinstance(r, (list, tuple)) and len(r) == 2:
            icon = icon_for(str(r[0]) + " " + str(r[1]))
            label, text = str(r[0]), str(r[1])
        elif isinstance(r, str) and r.count("|") >= 2:
            icon, label, text = [p.strip() for p in r.split("|", 2)]
        else:
            icon, label, text = icon_for(str(r)), title, str(r)
        norm.append(
            f'<span class="icb">:{icon}:</span>'
            f'<b class="fl">{_x(label)}</b>'
            f'<span class="fv">{_x(text)}</span>'
        )
    if not norm:
        norm = [f'<span class="icb">:{icon_for(title)}:</span>'
                f'<b class="fl">{_x(title)}</b>'
                f'<span class="fv"></span>']

    return [
        {"win":  "lb",
         "card": {"k": "form", "t": _x(title), "r": norm},
         "say":  say or title,
         "show": "all"},
    ]
