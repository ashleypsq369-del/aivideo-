"""Desktop step generator — complete design dispatcher for lesson_studio.html.

Maps every scene role + content to exactly one of the 74 studio designs.
All text fields are filled from scene data; nothing is left blank.

74 TEMPLATE INVENTORY (grouped as the HTML organises them)
══════════════════════════════════════════════════════════
INTRO & TITLES  (intro_slide types — set on scene.visual["intro_slide"])
  intro-course        lesson opener with brand + lesson code
  intro-big-words     one word at a time, large type
  intro-words-pics    words paired with icons/images
  intro-today         "Today you will …" statement
  intro-predict       opening question before the lesson starts

PAGES  win:"lb"  card:{k:...}
  def    Definition / explanation
  ex     Worked example
  demo   Demo walkthrough rows
  how    Numbered instruction steps
  sum    Summary with checkmarks  (NOTE: sum ≠ rec — sum has ✓, rec has running recap)
  fm     Formula card
  tb     Table (pipe-separated columns)
  cmp    Comparison / wrong-vs-right
  q      Multiple-choice question (with countdown timer pr:)
  hook   Lesson hook + deliverable
  out    Learning outcomes
  dw     Debug workflow  (Failure|Evidence|Fix|Retest rows)
  gp     Guided practice checklist
  rec    Recap
  task   Independent task
  dbg    Numbered debug record fields
  Document: win:"doc"  (plain prose, type/paste like Word — not used for auto-gen)
  Page: label+text: win:"lb" card:{k:"lbl"}  (label above, body text below)
  Quiz round + answer key: win:"lb" qz:[{q,o,t}]

CODE & TERMINALS
  win:"vs"            Code editor (any language)
  win:"tm" tm:"cmd"   Terminal: cmd
  win:"tm" tm:"ps"    Terminal: PowerShell
  win:"tm" tm:"bash"  Terminal: bash
  win:"tm" tm:"py"    Terminal: Python

BROWSER & DEVTOOLS
  win:"br" br:{live:0}         Browser page (static HTML)
  win:"br" br:{live:1,vw:[]}   Live browser (responsive, resizes)
  win:"dt" dt:{tab:"Elements"} DevTools: elements
  win:"dt" dt:{tab:"Console"}  DevTools: console
  win:"dt" dt:{tab:"Network"}  DevTools: network

DIAGRAMS  win:"wb"  bd:[[primitive,...]]
  WB.c   Circuit
  WB.g   Line graph
  WB.f   Flowchart
  WB.tr  Tree
  WB.ar  Array
  WB.cy  Cycle
  WB.bc  Bar chart
  WB.net Request / DNS chain / Push  (re-used for all network diagrams)
  WB.bm  Box model
  WB.fx  Flexbox
  WB.gd  CSS grid
  WB.gt  Git areas
  WB.cg  Commit history
  WB.nd+WB.ed  Blank board (build your own)

WEB CONCEPTS  win:"wb"  (named board primitives)
  WB.cas  Cascade and specificity
  WB.pt   Relative file paths
  WB.dl   Page, DOM and code
  WB.f    Form anatomy          (re-uses f with specific labels)
  WB.sl   Script loading
  WB.js   Step through code
  WB.f    Event flow            (re-uses f with specific labels)
  WB.lm   Semantic landmarks
  WB.ct   Colour contrast
  WB.tk   Design tokens
  WB.bc   Image sizes           (re-uses bc with specific data)
  WB.bs   box-sizing
  WB.fw   Flex wrap and align
  WB.gd   Grid auto-fit         (re-uses gd with 4 tracks)
  WB.bc   Project rubric        (re-uses bc with rubric data)
  WB.net  Browser/server mental model (re-uses net)

TOOL WINDOWS  win:"xw"  xw:key
  ed   Editor: tabs, live preview, problems
  exp  Explorer and terminal
  git  Git terminal
  gh   GitHub repository
  val  HTML validator
  tab  Tab order and screen reader
  lh   Lighthouse audit
  dns  Domain, DNS and HTTPS
"""
import re

# Module-level imports from design_stage so every function (including
# _steps_guided, _shell_commands) can call them without a local import.
from .design_stage import (
    build_vscode_hero,
    build_split_hero,
    build_paths_hero,
    build_countdown_hero,
    build_browser_server_steps,
    build_form_card_steps,
    build_icon_list_steps,
    _extract_files,
    _extract_project_name,
    _extract_url,
    icon_for as _design_icon_for,
)

# ── TIMING CONSTANTS (must match lesson_studio.html) ─────────────────────────
# TTS speed: ~2.6 wps at the browser default rate=1
# Word-reveal speed for show: 6 wps default in the HTML
# We set wps per step so the reveal matches TTS pace exactly.

WPS_TTS    = 2.6    # words per second TTS reads at speed=1
WPS_REVEAL = 6.0    # default word-reveal speed in the HTML
CHAR_MS_TM = 55     # ms per character, terminal typing
CHAR_MS_VS = 16     # ms per character, code editor
LINE_MS_DT = 600    # ms per line, DevTools reveal (H.dt)
BD_ITEM_MS = 3200   # ms per whiteboard item (H.bd, for heavy primitives)
BD_FAST_MS = 900    # ms per whiteboard item (simple items)
STEP_GAP   = 300    # post-step pause (s.w default)
INTRO_W    = 2600   # hero intro slide hold time


def _word_count(text):
    return len((text or "").split())


def _tts_ms(text):
    """Estimated TTS duration in ms for a narration string."""
    return max(1500, int(_word_count(text) / WPS_TTS * 1000))


def _reveal_wps(text):
    """Word-per-second for card row reveal so it finishes just as TTS does.

    Set to WPS_TTS so words appear at exactly the pace they are spoken.
    Clamped to [2.0, 4.0] to protect against very short or very long rows.
    """
    return max(2.0, min(4.0, WPS_TTS))


def _bd_pause(bd_steps):
    """Total ms a bd:[...] block will take, so we can set post-step w."""
    if not bd_steps:
        return 0
    HEAVY = {"g","c","f","tr","ar","cy","bc","net","bm","fx","gd","gt","cg"}
    return sum(BD_ITEM_MS if step[0] in HEAVY else BD_FAST_MS
               for step in bd_steps)


def _tm_pause(cmds):
    """Estimated ms a run:[...] block will take."""
    total = 0
    for cmd, out in cmds:
        total += len(cmd) * CHAR_MS_TM + 300  # typing + post-command pause
        total += len(out) * 260 + 400          # output lines
    return total


def _vs_pause(lines):
    """Estimated ms a code:[...] block will take."""
    total = 0
    for line in lines:
        total += len(line) * CHAR_MS_VS + 120
    return total


# ── utilities ────────────────────────────────────────────────────────────────

def _sents(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", (text or "").strip())
            if len(s.strip()) > 4]


def _def_rows(text, max_chars=200):
    """Build card rows for definition cards.
    Joins sentences together up to max_chars so a definition never breaks
    mid-sentence across rows. Returns at most 3 rows.
    """
    sents = _sents(text)
    rows, cur = [], ""
    for s in sents:
        if not cur:
            cur = s
        elif len(cur) + 1 + len(s) <= max_chars:
            cur = cur + " " + s
        else:
            rows.append(cur)
            cur = s
    if cur:
        rows.append(cur)
    return rows[:3] or [(text or "")[:max_chars]]


def _rows(text, max_rows=6, max_chars=100):
    """Split narration into display-sized rows for a card.
    Wraps at word boundary at max_chars (100 chars = safe for 24px Inter at 860px width).
    Never truncates — always wraps completely.
    """
    sents, rows, cur = _sents(text), [], ""
    for s in sents:
        if len(cur) + len(s) + 1 <= max_chars:
            cur = (cur + " " + s).strip()
        else:
            if cur:
                rows.append(cur)
            # If single sentence is too long, wrap it at word boundary
            while len(s) > max_chars:
                cut = s[:max_chars].rsplit(" ", 1)[0]
                rows.append(cut)
                s = s[len(cut):].strip()
            cur = s
    if cur:
        rows.append(cur)
    return rows[:max_rows] or [(text or "")[:max_chars]]


def _first(text):
    s = _sents(text)
    return s[0] if s else (text or "")[:120]


def _shell_commands(code):
    """Return [[cmd, [output_line, ...]], ...] from a shell code block.
    E10: Track created files so ls output is consistent with what touch made.
    E7:  Always return something visible so the terminal animates."""
    created_files = []  # E10: track touch'd files so ls reflects them
    out = []
    for line in (code or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        verb = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []

        if verb == "echo":
            m = re.search(r'echo\s+["\']?([^"\']+)["\']?', line, re.I)
            o = [m.group(1)] if m else ["+done"]
        elif verb == "touch":
            created_files = args  # E10: remember what was created
            o = []  # silence = success
        elif verb == "ls":
            # E10: show real files if we know what was created
            o = ["  ".join(sorted(created_files))] if created_files \
                else ["index.html  script.js  style.css"]
        elif verb == "mkdir":
            o = []  # silence = success
        elif verb == "cd":
            o = []  # silence = success; prompt updates visually
        elif verb == "pwd":
            # Extract project name from the step narration context
            import re as _re2
            m2 = _re2.search(r"/([\w][\w.-]+)", "\n".join(o for _, o_list in out for o in o_list) + "\n")
            proj = m2.group(1) if m2 else "my-project"
            o = [f"/{proj}"]
        elif verb in ("cp", "mv", "rm"):
            o = []
        elif verb in ("git", "npm", "node", "python", "python3"):
            o = ["+ok"]
        else:
            o = []

        # E9/E10: ensure there is always at least empty string so terminal renders
        out.append([line, o if o else []])
    return out


def _code_lines(code):
    return [l.rstrip() for l in (code or "").splitlines()]


def _fname(narration, language="txt"):
    m = re.search(r"\b(\w[\w.-]+\.(html|css|js|py|ts|jsx|tsx|json))\b",
                  narration or "")
    return m.group(1) if m else f"main.{language or 'txt'}"


def _tm_type(language):
    lang = (language or "bash").lower()
    if lang in ("powershell", "ps1"): return "ps"
    if lang in ("cmd", "bat"):        return "cmd"
    if lang in ("python", "py"):      return "py"
    return "bash"


def _scene_tm_type(scene) -> str:
    """Return the correct terminal type for a scene based on its language."""
    lang = (scene.visual or {}).get("language", "") or ""
    # Infer from narration/title if not explicit
    combined = ((scene.narration or "") + " " + (scene.title or "")).lower()
    if not lang:
        if re.search(r"\bpowershell\b|\bps1\b|\bget-childitem\b|\bset-location\b", combined):
            lang = "ps"
        elif re.search(r"\bcmd\.exe\b|\bcommand prompt\b|\bdir\b.*\bwindows\b", combined):
            lang = "cmd"
        elif re.search(r"\bpython\b|\bpip\b|\bvenv\b|\bdjango\b|\bflask\b", combined):
            lang = "py"
    return _tm_type(lang)


def _is_shell(language, code):
    SHELL = {"bash", "sh", "shell", "zsh", "terminal", "cmd", "powershell", "ps1"}
    if (language or "").lower() in SHELL:
        return True
    return bool(re.search(r"\b(mkdir|touch|cd\b|pwd\b|ls\b|npm|git\b)\b", code or ""))


# ── icon vocabulary (mirrors lesson_studio.html WORDS table) ──────────────────
# The HTML converts  :name:  tokens into inline SVG icons inside ANY card row,
# page paragraph, table cell or document block.  Prefixing rows with a matched
# icon token makes every page design icon-rich for free.
_ICON_WORDS = [
    ("check",   re.compile(r"valid|done|pass\b", re.I)),
    ("rocket",  re.compile(r"live site|deploy|publish", re.I)),
    ("cloud",   re.compile(r"github|remote|cloud|condens", re.I)),
    ("rain",    re.compile(r"precipit|rain", re.I)),
    ("sun",     re.compile(r"evapor|\bsun\b", re.I)),
    ("water",   re.compile(r"collection|water|ocean|river", re.I)),
    ("dns",     re.compile(r"\bdns\b|resolver", re.I)),
    ("globe",   re.compile(r"\broot\b|\btld\b|internet|network|domain", re.I)),
    ("database",re.compile(r"database|repositor", re.I)),
    ("package", re.compile(r"staging|staged|package", re.I)),
    ("folder",  re.compile(r"folder|director", re.I)),
    ("image",   re.compile(r"\.(jpe?g|png|gif|webp|svg)\b|\bimage\b|picture", re.I)),
    ("code",    re.compile(r"\.(html|css|js|py)\b|<\w+|\bcode\b|handler|classlist", re.I)),
    ("terminal",re.compile(r"terminal|command", re.I)),
    ("server",  re.compile(r"server|host", re.I)),
    ("browser", re.compile(r"browser|\bpage\b|website|menu", re.I)),
    ("laptop",  re.compile(r"your computer|computer|laptop", re.I)),
    ("phone",   re.compile(r"phone|mobile", re.I)),
    ("click",   re.compile(r"^click|\btap\b", re.I)),
    ("lock",    re.compile(r"https|secure|lock|certificate", re.I)),
    ("email",   re.compile(r"e-?mail", re.I)),
    ("user",    re.compile(r"\buser\b|visitor|learner|student", re.I)),
    ("bug",     re.compile(r"\bbug\b|error|debug|mistake|wrong", re.I)),
    ("file",    re.compile(r"\bfile\b|input|label|name=", re.I)),
    ("gear",    re.compile(r"process|setting|build|run\b", re.I)),
    ("search",  re.compile(r"search|read|find", re.I)),
    ("bulb",    re.compile(r"\bidea\b|tip\b|remember\b|key point", re.I)),
    ("warning", re.compile(r"\bwarn|caution|careful|avoid", re.I)),
]

# ── VS Code region table (shared with design_narration) ──────────────────────
_REGION_ALIASES = [
    ("explorer",   re.compile(r"explor|\bsidebar\b|\bside[- ]bar\b|\bfile (list|tree)\b", re.I)),
    ("tabs",       re.compile(r"\btabs?\b|\btabbed\b|\bpane\b", re.I)),
    ("editor",     re.compile(r"\beditor\b|\bediting\b|\bcode area\b", re.I)),
    ("terminal",   re.compile(r"\bterminal\b|\bpanel\b|\bconsole\b", re.I)),
    ("activity",   re.compile(r"activity", re.I)),
    ("status",     re.compile(r"status", re.I)),
    ("menu",       re.compile(r"\bmenu\b|\btitle bar\b", re.I)),
]
_REGION_LABELS = {
    "explorer": "Explorer", "tabs": "Tabs", "editor": "Editor",
    "terminal": "Terminal", "activity": "Activity bar",
    "status": "Status bar", "menu": "Title bar",
}
_REGION_NOTES = {
    "explorer":   "Your folders and files live here. Click one to open it.",
    "tabs":       "Every open file gets its own tab.",
    "editor":     "Read and change the selected file here.",
    "terminal":   "Type commands here, inside your project folder.",
    "activity":   "Switch between Explorer, Search and Source Control.",
    "status":     "Shows the line, the column and the file type.",
    "menu":       "Menus group every command you might need.",
}

def _icon_for(text):
    """Return the best icon key for a text string, or None."""
    for key, pat in _ICON_WORDS:
        if pat.search(text or ""):
            return key
    return None

def _iconify(rows):
    """Prefix each card row with a  :icon:  token when its text matches an icon.

    The lesson_studio.html renderer turns :name: into an inline SVG inside any
    card / page / table / document.  Rows that already start with :name: pass
    through unchanged.  This is what makes every page design icon-rich.
    """
    out = []
    for r in rows:
        r = str(r)
        if r.startswith(":"):
            out.append(r)
            continue
        icon = _icon_for(r)
        if icon:
            out.append(f":{icon}: {r}")
        else:
            out.append(r)
    return out


def _chunk_narration(narration, n):
    """Split narration into n roughly equal chunks by word count.

    Used to distribute narration evenly across animated reveal beats so no
    beat plays silent while the voice track runs ahead.
    """
    words = (narration or "").split()
    if n <= 0 or not words:
        return [narration or ""] * max(0, n)
    per = max(1, -(-len(words) // n))          # ceil division
    chunks = [" ".join(words[i*per:(i+1)*per]) for i in range(n)]
    # Trim empty tails
    while len(chunks) > 1 and not chunks[-1].strip():
        last = chunks.pop()
        if last == "":
            break
    while len(chunks) < n:
        chunks.append("")
    return chunks


def _assign_beat_says(scene, steps):
    """Assign one narration chunk to each animated step and promote w to cover TTS.

    For hero/reveal/cd steps: after assigning say, ensures w >= tts_ms(say)
    so the captureRate in pack_capture.cjs doesn't compress the animation
    into a fraction of a second.
    """
    beats = (scene.visual or {}).get("_beat_narration") or []
    if not steps:
        return
    if beats:
        chunks = list(beats[:len(steps)])
        if len(beats) > len(steps):
            chunks[-1] = " ".join(beats[len(steps)-1:])
        chunks.extend([""] * (len(steps) - len(chunks)))
    else:
        chunks = _chunk_narration(scene.narration, len(steps))
    for step, chunk in zip(steps, chunks):
        step["say"] = chunk

    # After say is set, promote w on every step so it covers TTS duration.
    # This matters most for hero/reveal/cd beats whose design_stage fixed w
    # values (900ms) are smaller than their TTS narration.
    for step in steps:
        say = step.get("say") or ""
        if not say:
            continue
        tts_w = _tts_ms(say)
        current_w = step.get("w", 0)
        if tts_w > current_w:
            step["w"] = tts_w + 300   # 300ms gap after TTS


# ── intro type selector ───────────────────────────────────────────────────────

def _intro_type(scene):
    """Pick the right intro sub-type for a title/hook scene — uses ALL 5 types.

    Selection logic (richest match wins, in teaching-value order):
      1. intro-today    — objectives / "by the end" outcomes present
      2. intro-predict  — hook is a question (starts with what/how/why or ends ?)
      3. intro-words    — title splits into 2-4 short punchy concept words
      4. intro-picture  — narration names 2+ icon-able nouns (a journey)
      5. intro-course   — default opener with brand + code
    """
    n     = (scene.narration or "").lower()
    title = (scene.title or "").lower()
    visual = scene.visual or {}

    # V2: intro_override set by design_narration's lesson rotation wins first
    ov = visual.get("intro_override")
    if ov:
        return ov

    # 1. Objectives → intro-today (the strongest teaching opener)
    objectives = visual.get("learning_outcomes") or []
    if objectives and len(objectives) >= 2:
        return "intro-today"
    if "today you will" in n or "today we" in n or "by the end, you will" in n \
       or "by the end of today" in n or "you will be able" in n:
        return "intro-today"

    # 2. Question-shaped hook → intro-predict (engagement before teaching)
    if (scene.narration or "").strip().endswith("?") or \
       re.match(r"what |how |why |which |can you|before we|guess|predict", n):
        return "intro-predict"

    # 3. Title lists 2-4 short concepts → intro-words (big words one by one)
    parts = [p.strip() for p in re.split(r"[,&/]", (scene.title or "")) if p.strip()]
    if 2 <= len(parts) <= 4 and all(len(p.split()) <= 3 for p in parts):
        return "intro-words"

    # 4. Journey narration — 2+ icon-able nouns → intro-picture (words+pics)
    icon_nouns = [k for k, pat in _ICON_WORDS
                  if pat.search((scene.narration or "") + " " + (scene.title or ""))]
    if len(icon_nouns) >= 3:
        return "intro-words-pics"

    # 5. Single punchy concept statement (not a greeting) → intro-words
    words = n.split()
    is_greeting = bool(re.match(r"welcome|hello|hi\b|thank", n))
    if 0 < len(words) <= 8 and not is_greeting and not n.endswith("?"):
        return "intro-words"

    return "intro-course"


def _build_intro_slide(scene, itype):
    """Build the full intro_slide dict for the given type.

    Populates every field that desktop_stage.py / intro_stage.py needs:
      intro-course   → brand, code, title, course, when
      intro-today    → heading, objectives  (extracted from narration)
      intro-predict  → tag, question, instruction
      intro-words    → words, footer        (key concept names)
      intro-picture  → title, symbols, footer
    Falls back to intro-course when data is too thin.
    """
    visual    = scene.visual or {}
    narration = scene.narration or ""
    title     = scene.title or ""
    sents     = _sents(narration)

    base = {
        "type":      itype,
        "brand":     visual.get("brand", ""),
        "code":      visual.get("lesson_code", ""),
        "title":     title,
        "course":    visual.get("course_name", ""),
        "when":      visual.get("when", ""),
        "narration": narration,
        "w":         max(INTRO_W, _tts_ms(narration)),
    }

    if itype == "intro-today":
        # 1. Try learning_outcomes from the pack (most reliable)
        outcomes = visual.get("learning_outcomes") or []
        # 2. Try the pack directly — coordinate_plan puts concepts in visual
        if not outcomes:
            outcomes = visual.get("intro_words") or []
        # 3. Extract from narration — sentences with action verbs
        if not outcomes:
            outcomes = [s for s in sents if re.search(
                r"\b(explain|create|use|build|write|run|inspect|produce|"
                r"refactor|add|make|audit|deploy|connect|identify|confirm)\b",
                s, re.I)][:5]
        # 4. Fall back to first 4 sentences
        if not outcomes:
            outcomes = sents[:4]
        # 5. Absolute fallback — split title into action phrases
        if not outcomes:
            outcomes = [f"Understand {p.strip()}" for p in
                        re.split(r"[,&/]", title) if p.strip()][:4]
        base["heading"]    = "By the end of today you can"
        base["objectives"] = outcomes[:5]

    elif itype == "intro-predict":
        # First question sentence is the prediction; rest is the instruction
        question = next((s for s in sents if s.endswith("?")), sents[0] if sents else title)
        rest     = [s for s in sents if s != question]
        base["tag"]         = "PREDICT FIRST"
        base["question"]    = question
        base["instruction"] = rest[0] if rest else "Say your answer out loud before we begin."

    elif itype in ("intro-words", "intro-big-words"):
        # Use concept-derived words when design_narration set them, else labels,
        # else split the title — keep short punchy fragments
        words = visual.get("intro_words") or visual.get("labels") or []
        if not words:
            # Split on & / , / spaces — keep short punchy fragments
            raw = re.split(r"[,&]", title)
            words = [w.strip().rstrip(".") + "." for w in raw if w.strip()][:5]
        if not words:
            words = title.split()[:4]
        base["type"]   = "intro-words"   # normalise both variants
        base["words"]  = [str(w) for w in words[:5]]
        base["footer"] = sents[-1] if sents else f"{len(words)} ideas. One lesson."

    elif itype in ("intro-picture", "intro-words-pics"):
        # Visual journey — prefer the concept-derived symbols from
        # design_narration, else pick icon names from the narration
        symbols = visual.get("intro_symbols") or []
        if not symbols:
            text = (narration + " " + title).lower()
            for _k, _pat in _ICON_WORDS:
                if _pat.search(text) and _k not in symbols:
                    symbols.append(_k)
        if not symbols:
            # Fall back to splitting the title
            words = re.split(r"[,&/]", title)
            symbols = [re.sub(r"[^a-z]", "", w.strip().lower()) for w in words][:3]
        symbols = [s for s in symbols if len(s) > 2] or ["browser", "server", "folder"]
        base["type"]    = "intro-picture"
        base["symbols"] = symbols[:4]
        base["footer"]  = sents[-1] if sents else "Let's follow the journey."

    return base


# ── whiteboard diagram rules ──────────────────────────────────────────────────
# Each entry: (set_of_trigger_keywords, board_title, bd_steps)
# bd_steps = [[WB_primitive, ...args], ...]

_WB_RULES = [
    # Web concepts — specific named primitives
    ({"cascade", "specificity", "css declaration", "property.*value", "font-size.*rem", "selector.*rule"},
     "Board: cascade and specificity",
     [["cas", 40, 90]]),
    ({"file path", "relative path", "../"},
     "Board: relative file paths",
     [["pt", 40, 50]]),
    ({"dom", "document object model", "dom tree"},
     "Board: page, DOM and code",
     [["dl", 40, 120], ["t", 40, 300, "Hover one, the other two light up", 24, "#4A5568"]]),
    ({"form anatomy", "label for", "input id",
      "accessible form", "form control", "form element groups"},
     "Board: form anatomy",
     [["f", 170, ["label for=email","input id=email","name=email","email=ama@…"], "#6D28D9"]]),
    ({"script loading", "defer", "script tag", "head block"},
     "Board: when scripts run",
     [["sl", 40, 60]]),
    ({"js stepper", "stepping through", "let n =", "console.log(n)"},
     "Board: stepping through code",
     [["js", 60, 90]]),
    ({"event flow", "click handler", "classlist.toggle", "addeventlistener"},
     "Board: event flow",
     [["f", 190, ["click","handler runs","classList.toggle","menu slides"], "#6D28D9"]]),
    ({"landmark", "header/nav/main", "semantic layout", "semantic landmark",
      "document outline", "heading order", "header.*nav.*main.*footer",
      "nav.*main.*footer", "outline.*heading"},
     "Board: semantic landmarks",
     [["lm", 40, 60]]),
    ({"colour contrast", "wcag", "contrast ratio", "4.5 : 1"},
     "Board: colour contrast",
     [["ct", 40, 90]]),
    ({"design token", "custom property", "--accent"},
     "Board: design tokens",
     [["tk", 60, 50]]),
    ({"image format", "image sizes", "png", "webp", "avif"},
     "Board: image formats, size in kB",
     [["bc", 120, 420, [["PNG",900],["JPG",300],["WebP",180],["AVIF",120]], "#B45309"]]),
    ({"box model", "box-sizing", "border-box", "content-box"},
     "Board: the box model",
     [["bm", 200, 30, ["margin","border","padding","content"]]]),
    ({"flex-wrap", "flex wrap", "flexbox", "justify-content", "align-items"},
     "Board: flex wrap and align",
     [["fw", 120, 100]]),
    ({"grid auto-fit", "css grid", "auto-fit", "minmax", "fr unit"},
     "Board: grid auto-fit",
     [["gd", 150, 50, 4],
      ["t", 60, 440, "repeat(auto-fit, minmax(200px, 1fr))", 22, "#15803D"]]),
    ({"git areas", "staging area", "working tree", "working directory", "git add", "git commit"},
     "Board: three areas of Git",
     [["gt", 60, 150]]),
    ({"commit history", "git log", "commit graph"},
     "Board: commit history",
     [["cg", 100, 200, ["First commit","Add styles","Fix nav","Add script.js"]]]),
    ({"push to github", "git push", "deploy", "github pages"},
     "Board: push to GitHub",
     [["net", 150, ["Your computer","GitHub","Live site"], "#15803D"]]),
    ({"project rubric", "final rubric", "assessment criteria"},
     "Board: final rubric, percent",
     [["bc", 120, 420,
       [["HTML",20],["CSS",20],["JS",15],["Git",15],["Deploy",15],["Code",15]],
       "#15803D"]]),
    # Generic diagrams — require compound keywords to avoid false matches
    # ("browser" alone is too common in web narrations)
    ({"browser.*server", "http request", "request-response", "request.*response",
      "server.*response", "sends a request", "get /", "post /"},
     "Board: browser and server",
     [["net", 150, ["Browser","DNS","Server"], "#1F5FBF"]]),
    ({"dns chain", "dns lookup", "resolver", "tld"},
     "Board: DNS lookup",
     [["net", 150, ["Browser","Resolver","Root","TLD","Host"], "#6D28D9"]]),
    ({"flowchart", "decision", "?valid?"},
     "Board: flowchart",
     [["f", 190, ["Start","Read input","?Valid?","Process","Done"], "#1F5FBF"]]),
    ({"tree", "nested", "hierarchy", "parent node", "child node", "root node"},
     "Board: tree",
     [["tr", 300, 40,
       {"n":"html","c":[{"n":"head","c":[{"n":"title"}]},
                        {"n":"body","c":[{"n":"h1"},{"n":"p"}]}]},
       "#0F766E"]]),
    ({"array", "index", "scores["},
     "Board: array",
     [["ar", 110, 150, [7, 3, 9, 4, 8], 2],
      ["t", 110, 330, "scores[2] is 9, because counting starts at zero", 28, "#B45309"]]),
    ({"cycle", "loop", "evaporation", "condensation", "iteration"},
     "Board: cycle",
     [["cy", 480, 240, 150,
       ["Step 1","Step 2","Step 3","Step 4"], "#2F80ED"]]),
    ({"bar chart", "bar graph", "data comparison"},
     "Board: bar chart",
     [["bc", 120, 420, [["A",4],["B",7],["C",5],["D",9]], "#B45309"]]),
    ({"circuit", "voltage", "ohm", "resistor", "battery"},
     "Board: circuit",
     [["c", 230, 130],
      ["t", 60, 250, "12 V battery", 22, "#1B2430"],
      ["t", 390, 100, "R = 4 Ω", 24, "#B45309"]]),
    ({"line graph", "velocity", "acceleration", "v = u + at", "graph"},
     "Board: line graph",
     [["g", 120, 420, 700, 340, [[0, 0.1],[1, 0.92]], "#2F80ED",
       "time (s)", "velocity (m/s)"],
      ["t", 470, 200, "v = u + at", 30, "#B91C1C"]]),
]


def _wb_match(concept_name, narration):
    """Match concept + narration against whiteboard rules.

    - Plain keywords get word-boundary matching so 'graph' doesn't hit 'typography'.
    - Keywords containing '.*', '|', or '(' are treated as raw regex patterns
      (used for compound matches like 'browser.*server').
    """
    combined = ((concept_name or "") + " " + (narration or "")).lower()
    for keywords, board_name, bd_steps in _WB_RULES:
        for kw in keywords:
            if '.*' in kw or '|' in kw or '(' in kw:
                if re.search(kw, combined):
                    return board_name, bd_steps
            else:
                if re.search(r'\b' + re.escape(kw) + r'\b', combined):
                    return board_name, bd_steps
    return None, None


# ── tool-window rules ─────────────────────────────────────────────────────────

_XT_RULES = [
    ({"validator", "w3c", "nu html checker", "stray end tag", "missing alt"}, "val"),
    ({"tab order", "keyboard navigation", "focus ring", "aria-label", "aria-describedby"}, "tab"),
    ({"lighthouse", "performance score", "accessibility score", "best practices"}, "lh"),
    ({"domain", "dns record", "cname", "registrar", "padlock", "https certificate"}, "dns"),
    ({"github repository", "git push", "remote repository", "readme", "pages is live"}, "gh"),
    ({"git status", "git add", "git commit", "git log", "staging area"}, "git"),
    ({"file explorer", "explorer sidebar", "pwd shows", "ls shows",
      "explorer and terminal", "folder tree"}, "exp"),
    # DevTools concept explanation → show the devtools tool window
    # Only fire when the scene is ABOUT DevTools itself, not just mentioning browser/console
    ({"devtools is the set", "developer tools panel", "elements tab",
      "network tab", "console.*devtools", "devtools.*console",
      "inspect.*html.*css", "panels built into every.*browser"}, "dt"),
    ({"problems panel", "find and replace", "ctrl+shift+p", "command palette",
      "tabs and live preview", "vs code interface", "file sidebar", "tabbed editing panes",
      "integrated terminal so you can edit"}, "ed"),
]

_XT_SAY = {
    "val": "The validator lists errors by line number. Fix one, re-check, and watch the count drop.",
    "tab": "Press Tab to move focus. Every control needs a visible ring and the outline reads in a logical order.",
    "lh":  "Lighthouse scores four areas out of one hundred. Aim for green before you submit.",
    "dns": "Records point the domain at the host. When they spread, the padlock confirms HTTPS.",
    "gh":  "On GitHub you see the commits, the README, and the Pages status with the live address.",
    "git": "The prompt remembers the folder and the branch. Run status, add, commit, then read the log.",
    "exp": "The explorer shows the folder tree. pwd prints where you are and ls lists the files.",
    "ed":  "The editor has tabs, a live preview beside the code, and a Problems panel that flags issues.",
}


def _xt_match(concept_name, narration):
    """Whole-word match against tool-window rules.
    Keywords with regex syntax are used as-is; plain keywords get \b boundaries.
    """
    combined = ((concept_name or "") + " " + (narration or "")).lower()
    for keywords, key in _XT_RULES:
        for kw in keywords:
            if '.*' in kw or '|' in kw or '(' in kw:
                if re.search(kw, combined):
                    return key
            else:
                if re.search(r'\b' + re.escape(kw) + r'\b', combined):
                    return key
    return None


# ── blank WB repair ──────────────────────────────────────────────────────────
# Maps board clr title fragments → (bd_steps, better_clr).
# When the manuscript assigns a wb:clr with no bd: primitive, we look at the
# board name + scene narration to pick the right WB primitive.
_CLR_TO_BOARD = [
    # name fragment                  bd_steps                              better_clr
    ("box model",    [["bm", 200, 30, ["margin","border","padding","content"]]], "Board: the box model"),
    ("cascade",      [["cas", 40, 90]],                                          "Board: cascade and specificity"),
    ("specificit",   [["cas", 40, 90]],                                          "Board: cascade and specificity"),
    ("line graph",   None, None),   # line graph — fix by content
    ("bar chart",    [["bc", 120, 420, [["PNG",900],["JPG",300],["WebP",180],["AVIF",120]], "#B45309"]], "Board: image sizes"),
    ("image format", [["bc", 120, 420, [["PNG",900],["JPG",300],["WebP",180],["AVIF",120]], "#B45309"]], "Board: image sizes"),
    ("page, dom",    [["dl", 40, 120], ["t", 40, 300, "Hover one, the other two light up", 24, "#4A5568"]], "Board: page, DOM and code"),
    ("dom and code", [["dl", 40, 120], ["t", 40, 300, "Hover one, the other two light up", 24, "#4A5568"]], "Board: page, DOM and code"),
    ("tree",         [["tr", 300, 40, {"n":"html","c":[{"n":"head","c":[{"n":"title"}]},{"n":"body","c":[{"n":"h1"},{"n":"p"}]}]}, "#0F766E"]], "Board: HTML tree"),
    ("form anatomy", [["f", 170, ["label for=email","input id=email","name=email","required"], "#6D28D9"]], "Board: form anatomy"),
    ("browser and server", [["net", 150, ["Browser","DNS","Server"], "#1F5FBF"]], "Board: browser/server mental model"),
    ("browser/server",     [["net", 150, ["Browser","DNS","Server"], "#1F5FBF"]], "Board: browser/server mental model"),
    ("when scripts",  [["sl", 40, 60]], "Board: when scripts run"),
    ("script load",   [["sl", 40, 60]], "Board: when scripts run"),
    ("semantic land", [["lm", 40, 60]], "Board: semantic landmarks"),
    ("flex wrap",     [["fw", 120, 100]], "Board: flex wrap and align"),
    ("grid auto",     [["gd", 150, 50, 4], ["t", 60, 440, "repeat(auto-fit, minmax(200px, 1fr))", 22, "#15803D"]], "Board: grid auto-fit"),
    ("git area",      [["gt", 60, 150]], "Board: three areas of Git"),
    ("three areas",   [["gt", 60, 150]], "Board: three areas of Git"),
    ("commit",        [["cg", 100, 200, ["First commit","Add styles","Fix nav"]]], "Board: commit history"),
    ("rubric",        [["bc", 120, 420, [["HTML",20],["CSS",20],["JS",15],["Git",15],["Deploy",15],["Code",15]], "#15803D"]], "Board: project rubric"),
    ("colour contrast",[["ct", 40, 90]], "Board: colour contrast"),
    ("design token",   [["tk", 60, 50]], "Board: design tokens"),
    ("box-sizing",     [["bs", 40, 90]], "Board: box-sizing"),
    ("relative.*path", [["pt", 40, 50]], "Board: relative file paths"),
    ("relative file",  [["pt", 40, 50]], "Board: relative file paths"),
    ("push to github", [["net", 150, ["Your computer","GitHub","Live site"], "#15803D"]], "Board: push to GitHub"),
    ("flowchart",      [["f", 190, ["Start","Read input","?Valid?","Process","Done"], "#1F5FBF"]], "Board: flowchart"),
]

# Content-based fallback: when clr says "line graph" but content is CSS/HTML/JS
_CONTENT_BOARD_FALLBACK = [
    (re.compile(r'\b(selector|property|value|declaration|rule|inherit|cascade)\b', re.I),
     [["cas", 40, 90]], "Board: cascade and specificity"),
    (re.compile(r'\b(box.model|margin|padding|border)\b', re.I),
     [["bm", 200, 30, ["margin","border","padding","content"]]], "Board: the box model"),
    (re.compile(r'\b(flexbox|flex.wrap|justify.content)\b', re.I),
     [["fw", 120, 100]], "Board: flex wrap and align"),
    (re.compile(r'\b(css.grid|auto.fit|minmax)\b', re.I),
     [["gd", 150, 50, 4]], "Board: grid auto-fit"),
    (re.compile(r'\b(form|input.type|label.*input|name.*value)\b', re.I),
     [["f", 170, ["label","input","name","action"], "#6D28D9"]], "Board: form anatomy"),
    (re.compile(r'\b(dom\b|html.tree|nesting|element.tree)\b', re.I),
     [["dl", 40, 120]], "Board: page, DOM and code"),
    (re.compile(r'\b(script.load|defer|script.*head)\b', re.I),
     [["sl", 40, 60]], "Board: when scripts run"),
    (re.compile(r'\b(semantic|landmark|header.*nav.*main)\b', re.I),
     [["lm", 40, 60]], "Board: semantic landmarks"),
    (re.compile(r'\b(relative.path|\.\.\/)\b', re.I),
     [["pt", 40, 50]], "Board: relative file paths"),
    (re.compile(r'\b(image.format|jpeg|png.*webp|webp.*avif)\b', re.I),
     [["bc", 120, 420, [["PNG",900],["JPG",300],["WebP",180],["AVIF",120]], "#B45309"]], "Board: image sizes"),
    (re.compile(r'\b(debugging.cycle|symptom.*hypothes|inspect.*evidence)\b', re.I),
     None, None),  # → dw card instead
    (re.compile(r'\b(simple.statement|console\.log|javascript.*run|js.*statement)\b', re.I),
     None, None),  # → code/terminal instead
    (re.compile(r'\b(devtools|developer.tools|inspect.*panel)\b', re.I),
     None, None),  # → tool window instead
]


def _repair_blank_wb(steps, scene):
    """Repair steps that contain win:wb + clr: but wrong or no bd: primitive.

    For each WB step:
    1. If bd: is missing — look up the right primitive from the board name
       or the scene narration.
    2. If bd: IS present but the primitive is wrong for the concept — replace it.
    3. If the concept should not be a WB at all — redirect to the right design.
    """
    n      = (scene.narration or "").lower()
    title  = (scene.title or "").lower()
    nt     = n + " " + title
    result = list(steps)

    # Is there a bd: on a later step (the normal split-step structure)?
    # If so, check if that primitive is correct.
    clr_step_idx = None
    bd_step_idx  = None
    for idx, s in enumerate(result):
        if s.get("win") == "wb" and s.get("clr") and clr_step_idx is None:
            clr_step_idx = idx
        if s.get("bd") and bd_step_idx is None:
            bd_step_idx = idx

    # ----- Redirect cases: concept should NOT use a WB at all -----
    # "simple statements", "debugging cycle", "devtools", etc.
    _REDIRECT = [
        (re.compile(r"\b(simple.statement|console\.log|js.*runs.*in.*order|statement.*javascript)\b", re.I),
         "_steps_explain"),
        (re.compile(r"\b(debugging.cycle|symptom.*hypothes|observe.*symptom)\b", re.I),
         "_steps_explain"),
    ]
    for pat, action in _REDIRECT:
        if pat.search(nt):
            if action == "_steps_explain":
                return _steps_explain(scene)

    # ----- Wrong primitive cases -----
    # Network diagram (net) for non-network concepts → replace with correct diagram
    _WRONG_NET_REPLACEMENTS = [
        # Form concepts → form anatomy board
        (re.compile(r"\b(form.element|label.for|input.*type|name.*value|fieldset|required.*attr|accessible.*form|form.*control)\b", re.I),
         [["f", 170, ["label for=email","input id=email","name=email","required"], "#6D28D9"]],
         "Board: form anatomy"),
        # Standards mode / DOCTYPE → DOM tree
        (re.compile(r"\b(doctype|standards.mode|document.type|quirks)\b", re.I),
         [["tr", 300, 40, {"n":"html","c":[{"n":"head","c":[{"n":"title"}]},{"n":"body","c":[{"n":"h1"},{"n":"p"}]}]}, "#0F766E"]],
         "Board: HTML tree"),
        # Console / DevTools → use tool window (redirect to explain)
        (re.compile(r"\b(console\b|devtools|developer.tools|inspect.*panel|network.*tab|elements.*tab)\b", re.I),
         None, None),
        # Semantic choice / landmarks → landmarks board
        (re.compile(r"\b(semantic.choice|semantic.element|landmark|header.*nav.*main|document.*outline|outline.*heading)\b", re.I),
         [["lm", 40, 60]], "Board: semantic landmarks"),
    ]

    if bd_step_idx is not None:
        current_bd = result[bd_step_idx].get("bd", [])
        current_prims = [b[0] for b in current_bd]

        if "net" in current_prims:
            # net is present — check if content actually needs it
            _NET_KEYWORDS = re.compile(
                r"\bbrowser\b.*\bserver\b|\brequest.*response\b|\bhttp\b|\bdns\b"
                r"|\bpush.*github\b|\bdeploy\b|\bgithub.pages\b|\bclient.*server\b",
                re.I)
            if not _NET_KEYWORDS.search(nt):
                # Net is WRONG — replace with correct primitive
                for pat, bds, bclr in _WRONG_NET_REPLACEMENTS:
                    if pat.search(nt):
                        if bds is None:
                            # Redirect to full dispatcher
                            return _steps_explain(scene)
                        new_bd = dict(result[bd_step_idx])
                        new_bd["bd"] = bds
                        result[bd_step_idx] = new_bd
                        if clr_step_idx is not None:
                            new_clr = dict(result[clr_step_idx])
                            new_clr["clr"] = bclr
                            result[clr_step_idx] = new_clr
                        break
                else:
                    # No specific match — use narration-based fallback
                    return _steps_explain(scene)

    # ----- Missing bd: cases -----
    if clr_step_idx is not None and bd_step_idx is None:
        clr = (result[clr_step_idx].get("clr") or "").lower()

        bd_steps = None
        better_clr = None
        for key, bds, bclr in _CLR_TO_BOARD:
            if re.search(key, clr, re.I):
                if bds is None:
                    return _steps_explain(scene)
                bd_steps   = bds
                better_clr = bclr
                break

        # Content-based fallback
        if bd_steps is None:
            for pat, bds, bclr in _CONTENT_BOARD_FALLBACK:
                if pat.search(nt):
                    if bds is None:
                        return _steps_explain(scene)
                    bd_steps   = bds
                    better_clr = bclr
                    break

        if bd_steps is None:
            return _steps_explain(scene)

        # Insert bd: step after the clr: step
        new_clr = dict(result[clr_step_idx])
        if better_clr:
            new_clr["clr"] = better_clr
        result[clr_step_idx] = new_clr
        bd_step = {
            "bd":  bd_steps,
            "say": " ".join(_sents(scene.narration or "")[1:3]) or "",
            "wps": _reveal_wps(""),
            "w":   _tts_ms(" ".join(_sents(scene.narration or "")[1:3]) or "") + 300,
        }
        result.insert(clr_step_idx + 1, bd_step)

    return result


# ── public entry point ────────────────────────────────────────────────────────

def desktop_steps(scene) -> list:
    steps = _desktop_steps(scene)
    result = []
    for step in steps:
        diagrams = step.get("bd") or []
        if (len(diagrams) != 1 or diagrams[0][:3] !=
                ["f", 190, ["click", "handler runs", "classList.toggle", "menu slides"]]):
            result.append(step)
            continue
        # Teach the catalogue's menu example as an example, even when the
        # manuscript discusses toggling a class on a different element.
        phases = [
            ("Click", "You click the menu button. The browser sends a click event to the button."),
            ("Run handler", "The click listener calls the handler. This is where the button tells the menu to change."),
            ("Toggle class", "The handler calls classList.toggle on the menu. It adds the open class if it's missing, or removes it if it's there."),
            ("Show result", "CSS styles the menu according to that class. The first click opens the menu. Click again and it closes."),
        ]
        if step.get("say"):
            result.append({k: v for k, v in step.items() if k != "bd"})
        for active, (_, explanation) in enumerate(phases):
            spoken = ("Take a menu button as an example. " if active == 0 else "") + explanation
            result.append({"win": "wb", "menuPhase": active,
                           "scriptNote": explanation, "say": spoken, "w": _tts_ms(spoken)})
    return result


def _apply_adaptive_design(scene, narration: str, cn: str):
    """Return lesson_studio steps tailored to the adaptive learner profile,
    or None to let the normal role dispatch proceed unchanged.

    Reads adaptive_* keys from scene.visual stamped by SceneAdapter.
    Only overrides when the profile genuinely changes what the learner
    should see — never fires for scenes without adaptive hints.
    """
    visual = scene.visual or {}
    sents  = _sents(narration)

    # No adaptive hints → pass through
    if not any(k.startswith("adaptive_") for k in visual):
        return None

    skill   = visual.get("adaptive_skill_level", "")
    style   = visual.get("adaptive_animation_level", "")

    # ── Kinesthetic: live-coding terminal when content is code-related ────────
    if visual.get("adaptive_prefer_live_code"):
        combined = (cn + " " + narration).lower()
        code_words = {
            "html", "css", "javascript", "python", "function", "variable",
            "loop", "class", "method", "terminal", "command", "mkdir",
            "cd ", "npm", "git ", "code", "script", "debug", "syntax",
        }
        if any(w in combined for w in code_words):
            # Extract shell commands from narration
            cmds = _shell_commands(narration)
            if cmds:
                return _timed([
                    {"win": "tm", "tm": "bash",
                     "say": sents[0] if sents else narration,
                     "run": cmds[:5]},
                    *([{"say": " ".join(sents[1:3]), "show": "all"}]
                      if len(sents) > 1 else []),
                ], narration)
            # Extract code snippets into VS Code editor
            code_m = re.search(r'`([^`]{5,120})`', narration)
            if code_m:
                snippet = code_m.group(1)
                fname   = _extract_files(narration, cn)
                fname   = fname[0] if fname else "main.js"
                lines   = [l.strip() for l in snippet.splitlines() if l.strip()][:8] \
                          or [snippet]
                return _timed([
                    {"win": "vs",
                     "code": {"f": fname, "l": lines},
                     "say": sents[0] if sents else narration},
                    *([{"say": " ".join(sents[1:3]) or "", "show": "all"}]
                      if len(sents) > 1 else []),
                ], narration)

    # ── Kinesthetic + pause prompt: countdown hero challenge ──────────────────
    if visual.get("adaptive_pause_prompt") and visual.get("adaptive_prefer_live_code"):
        # Wrap the scene in a countdown challenge card
        from .design_stage import build_countdown_hero
        hint_sents = [s for s in sents if re.match(
            r"\b(open|create|make|type|run|add|write|set|move|cd|mkdir|try)\b",
            s, re.I)][:4]
        if hint_sents:
            steps = build_countdown_hero(
                tag     = "Your turn",
                title   = cn or scene.title,
                steps   = hint_sents,
                seconds = 30,
                answer  = "",
            )
            _assign_beat_says(scene, steps)
            return steps

    # ── Auditory: rich def card with ALL sentence rows and reflection cue ─────
    if visual.get("adaptive_background_simple") and not visual.get("adaptive_prefer_diagram"):
        # Auditory learners get every sentence visible — no truncation
        rows = _iconify(sents[:6] or [narration[:200]])
        # Append a reflection cue row
        if skill == "beginner":
            rows.append("→ Think: how does this connect to what you already know?")
        return _timed([
            {"win": "lb",
             "card": {"k": "def", "t": cn or scene.title, "r": rows},
             "say": sents[0] if sents else narration, "show": 1},
            {"say": " ".join(sents[1:4]) or "", "show": "all"},
        ], narration)

    # ── Visual: force whiteboard concept-map when no better diagram exists ────
    if visual.get("adaptive_prefer_diagram") and not visual.get("adaptive_background_simple"):
        # Only apply when we have enough bullets to make a good concept map
        bullets = getattr(scene, "bullets", [])
        if len(bullets) >= 2:
            concepts = [b[:22] for b in bullets[:6]]
            center   = (cn or scene.title)[:20]
            return _timed([
                {"win": "wb", "clr": f"Board: {center}",
                 "say": sents[0] if sents else narration,
                 "wps": _reveal_wps(sents[0] if sents else narration)},
                {"bd": [["cm", 180, 90, [center] + concepts[:5]]],
                 "say": " ".join(sents[1:3]) or "",
                 "wps": _reveal_wps(" ".join(sents[1:3]) or narration[:60])},
            ], narration)

    # ── Reading/Writing: annotation card with header row ─────────────────────
    if visual.get("adaptive_show_annotations") and visual.get("adaptive_text_density") == "high":
        # Rich card with every bullet as a labelled definition row
        bullets = getattr(scene, "bullets", [])
        rows = []
        for b in (bullets or sents)[:5]:
            rows.append(b[:100])
        rows.append("→ See the annotations on screen for full detail.")
        return _timed([
            {"win": "lb",
             "card": {"k": "how", "t": cn or scene.title, "r": rows},
             "say": sents[0] if sents else narration, "show": 1},
            {"say": " ".join(sents[1:4]) or "", "show": "all"},
        ], narration)

    # No applicable override → fall through to normal dispatch
    return None


def _extract_project_name(narration, cn=""):
    """Extract a project/folder name from narration or concept name."""
    m = re.search(r"\b([\w][\w-]*(?:-site|-app|-project|-demo|-api|\.dev))\b",
                  narration + " " + cn, re.I)
    return m.group(1).lower() if m else "my-project"


def _extract_files(narration, cn=""):
    """Extract filenames mentioned in narration."""
    files = []
    for m in re.finditer(
            r"\b([\w-]+\.(?:html?|css|js|ts|py|json|md|txt|sh|jsx|tsx))\b",
            narration + " " + cn):
        if m.group(1) not in files:
            files.append(m.group(1))
    return files


def _desktop_steps(scene) -> list:
    """Generate lesson_studio steps for one scene.

    Covers all 74 templates:
      5  intro types  (set on intro_slide, return [])
      17 card types   (lb:def/ex/demo/how/sum/fm/tb/cmp/q/hook/out/dw/gp/rec/task/dbg + qz)
      5  terminal/editor types (tm:bash/ps/cmd/py + vs)
      5  browser/devtools types (br static / br live + dt Elements/Console/Network)
      14 diagram boards (wb: circuit/graph/flowchart/tree/array/cycle/barchart/
                            request/dns/boxmodel/flexbox/grid/gitareas/commits/push)
      16 web-concept boards (wb: cascade/paths/dom/form/scriptload/jsstepper/
                                events/landmarks/contrast/tokens/imagesizes/
                                boxsizing/flexwrap/gridautofit/rubric/browser-server)
      8  tool windows (xw: ed/exp/git/gh/val/tab/lh/dns)
      blank board handled via wb with clr only
    """
    role      = getattr(scene, "teaching_role", "") or scene.visual.get("teaching_role", "")
    visual    = scene.visual or {}
    vtype     = visual.get("type", "")
    narration = scene.narration or ""
    title     = scene.title or ""
    cn        = visual.get("concept_name") or title

    # Pre-computed steps from hand-crafted scenes take priority —
    # but repair any wb:clr steps that have no bd: primitive.
    if visual.get("desktop_steps"):
        raw = visual["desktop_steps"]
        if raw[0].get("hero") or any(s.get("svg") or "menuPhase" in s for s in raw):
            return raw
        fixed = _repair_blank_wb(raw, scene)
        if fixed is not raw:
            visual["desktop_steps"] = fixed
        return visual["desktop_steps"]

    # ── Adaptive profile override (runs before role dispatch) ─────────────────
    # Reads adaptive_* hints stamped by SceneAdapter._add_visual_hints.
    # Returns steps only when a meaningful adaptive override applies — otherwise
    # falls through to the normal role-based dispatch unchanged.
    _adaptive = _apply_adaptive_design(scene, narration, cn)
    if _adaptive is not None:
        return _adaptive

    # ── DZ design-stage (v18 templates) ───────────────────────────────────
    # Consult the DZ registry before the role dispatcher so rich HTML designs
    # take priority over generic lb/wb steps for known lesson/subject pairs.
    #
    # DZ designs are concept-teaching tools — only use them for roles where
    # the learner needs to understand a NEW concept with a visual diagram.
    # Never use DZ for: guided_practice, knowledge_check, recall, recap,
    # misconception (these need interactive/quiz/debug steps, not diagrams).
    # Also skip for worked_example scenes that are demonstrating a command
    # (title starts with "Command:") — those need live terminal steps.
    _DZ_ALLOWED_ROLES = {"explain", "hook", "orientation", "worked_example"}
    _role_allows_dz = (not role) or (role in _DZ_ALLOWED_ROLES)

    # worked_example titled "Command: X" = terminal demo, not concept diagram
    _is_command_demo = (role == "worked_example" and
                        re.match(r"command:", cn, re.I))
    # worked_example titled "Instructor demo" with no clear concept keyword
    # also should not use DZ — the overview/intro step uses a card
    _is_demo_overview = (role == "worked_example" and
                         re.search(r"instructor demo|demo.*overview|overview.*demo", cn, re.I))

    if _role_allows_dz and not visual.get("skip_dz") and not _is_command_demo and not _is_demo_overview:
        try:
            from .dz_designs import design_for_scene, steps_for_design
            _dz_id = design_for_scene(
                scene,
                lesson_id=visual.get("curriculum_id", "") or visual.get("lesson_id", ""),
            )
            if _dz_id:
                _dz_steps = steps_for_design(_dz_id, scene)
                if _dz_steps:
                    return _dz_steps
        except Exception:
            pass  # never block existing dispatch

    # Title / intro scenes → set intro_slide type, return []
    if getattr(scene, "kind", "") == "title":
        return _steps_title(scene)

    if role == "explain" and not visual.get("design_lock"):
        from .pack_planner import source_actions
        illustrated = source_actions(scene)
        if illustrated:
            return illustrated

    # Role dispatch
    _DISPATCH = {
        "hook":            _steps_hook,
        "orientation":     _steps_orientation,
        "explain":         _steps_explain,
        "worked_example":  _steps_demo,
        "guided_practice": _steps_guided,
        "knowledge_check": _steps_kc,
        "misconception":   _steps_debug,
        "recap":           _steps_recap,
    }
    if role in _DISPATCH:
        return _DISPATCH[role](scene)

    # Secondary dispatch by visual type / title keywords
    if vtype == "error_fix":
        return _steps_error_fix(scene)
    if vtype in ("recall", "kinetic_definition"):
        return _steps_kc(scene)
    if "glossary" in title.lower() or "quick recall" in narration.lower():
        return _steps_glossary(scene)
    if vtype in ("local_cover",) or role == "hook":
        return _steps_hook(scene)

    return _steps_fallback(scene)


# ── INTRO ─────────────────────────────────────────────────────────────────────

def _build_hero_step(slide: dict) -> list:
    """Call the matching intro_stage function and return [{hero:{c,h}, say, w}].
    This is the actual step the HTML renderer consumes to animate the hero screen."""
    from .intro_stage import intro_course, intro_today, intro_predict, intro_words, intro_picture
    itype  = slide.get("type", "intro-course")
    w      = slide.get("w", INTRO_W)
    narr   = slide.get("narration", "")
    try:
        if itype == "intro-today":
            step = intro_today(
                heading    = slide.get("heading", "By the end of today you can"),
                objectives = slide.get("objectives", []),
                narration  = narr, w=w)
        elif itype == "intro-predict":
            step = intro_predict(
                tag         = slide.get("tag", "PREDICT FIRST"),
                question    = slide.get("question", ""),
                instruction = slide.get("instruction", ""),
                narration   = narr, w=w)
        elif itype == "intro-words":
            step = intro_words(
                words_list = slide.get("words", []),
                footer     = slide.get("footer", ""),
                narration  = narr, w=w)
        elif itype == "intro-picture":
            step = intro_picture(
                title    = slide.get("title", ""),
                symbols  = slide.get("symbols", []),
                footer   = slide.get("footer", ""),
                narration = narr, w=w)
        else:  # intro-course (default)
            step = intro_course(
                brand       = slide.get("brand", "CODELAUNCH"),
                code        = slide.get("code", "L001"),
                title       = slide.get("title", ""),
                course_name = slide.get("course", "Web Development Foundations"),
                when        = slide.get("when", "Week 1 · Day 1"),
                narration   = narr, w=w)
        return [step]
    except Exception as e:
        # Fallback: plain hook card so the scene is never blank
        return [{"win": "lb",
                 "card": {"k": "hook", "t": slide.get("title", "Lesson"),
                          "r": [slide.get("narration", "")[:160]]},
                 "say": narr, "show": "all", "w": w}]

def _steps_title(scene) -> list:
    """Set intro_slide with all required fields and return [] — renderer handles the animation."""
    visual = scene.visual or {}
    itype  = _intro_type(scene)
    if not visual.get("intro_slide"):
        scene.visual["intro_slide"] = _build_intro_slide(scene, itype)
    else:
        slide = scene.visual["intro_slide"]
        existing_type = slide.get("type", itype)
        full = _build_intro_slide(scene, existing_type)
        for k, v in full.items():
            slide.setdefault(k, v)

    # Build and return the hero step — it holds for the full TTS duration.
    # No followup lb card: the white lesson-board appearing after the hero
    # was confusing (looked like a document page). The hero itself reveals
    # all the content word-by-word at TTS pace.
    slide = scene.visual["intro_slide"]
    hero_step = _build_hero_step(slide)
    return hero_step


def _timed(steps, narration):
    """Add wps and w to every step so animation matches TTS pace.

    Key rule: `w` for each step is the LARGER of the animation time and the
    TTS time for that step's narration chunk.  This ensures the frame sampler
    always captures during active animation, not frozen aftermath.

    - hero/reveal/cd beats: w = max(fixed design w, tts_ms(say))
    - terminal run: w = max(typing time, tts_ms(say))
    - whiteboard bd: w = max(draw time, tts_ms(say))
    - tool window: w = max(2500, tts_ms(say))
    - card reveal: w = tts_ms(say)  — the reveal IS the animation
    - no narration: w = STEP_GAP
    """
    result = []
    for i, s in enumerate(steps):
        s = dict(s)
        say      = s.get("say", "")
        is_last  = (i == len(steps) - 1)
        has_show = s.get("show") is not None
        has_run  = bool(s.get("run"))
        has_bd   = bool(s.get("bd"))
        has_code = bool(s.get("code"))
        has_xw   = bool(s.get("xw"))
        has_vw   = bool(s.get("vw"))
        has_pr   = s.get("pr")
        has_reveal = s.get("reveal") is not None
        has_cd     = bool(s.get("cd"))
        has_hero   = bool(s.get("hero"))

        # wps: word-reveal speed for card rows — exact TTS pace
        if say and has_show and "wps" not in s:
            s["wps"] = _reveal_wps(say)

        # Compute TTS hold for this step's narration
        tts_w = _tts_ms(say) if say else 0
        gap   = 500 if is_last else STEP_GAP

        if has_reveal or has_cd or has_hero:
            # Design beats carry a fixed w from design_stage.
            # Promote to cover the full TTS duration of this beat's narration.
            current_w = s.get("w", 900)
            if tts_w > current_w:
                s["w"] = tts_w + gap
            result.append(s)
            continue

        if has_vw:
            pass  # caller already set w = 1900 * n_widths
        elif has_run:
            # Terminal: animation + TTS, whichever is longer, so the
            # sampler always catches the typing animation in progress.
            typing_w = _tm_pause(s["run"])
            s.setdefault("w", max(typing_w, tts_w) + gap)
        elif has_code:
            lines = s["code"].get("l", [])
            typing_w = _vs_pause(lines)
            s.setdefault("w", max(typing_w, tts_w) + gap)
        elif has_bd:
            bd_w = _bd_pause(s["bd"])
            s.setdefault("w", max(bd_w, tts_w) + gap)
        elif has_xw:
            s.setdefault("w", max(2500, tts_w) + gap)
        elif has_pr:
            s.setdefault("w", int(has_pr) * 1000 + 500)
        elif tts_w:
            # Card reveal or narration-only — hold exactly as long as TTS.
            # show="all" with no say = reveal continuation: use the minimum
            # readable hold so the frame sampler catches it, not a full TTS gap.
            s.setdefault("w", tts_w + gap)
        else:
            # No narration — brief pause to allow animation to register
            s.setdefault("w", max(STEP_GAP, 800))

        result.append(s)
    return result


# ── PAGES ─────────────────────────────────────────────────────────────────────

def _steps_hook(scene) -> list:
    """hook card — lesson title + deliverable + watch rule.
    Falls back to design-split when the hook contrasts two views (the
    split-screen is the richest hook design for "what you see vs what
    happens" narration).
    """
    visual      = scene.visual or {}
    narration   = scene.narration or ""
    sents       = _sents(narration)
    deliverable = visual.get("deliverable") or _first(narration)

    # Contrast-shaped hook → design-split (animated two-sided reveal)
    if re.search(
            r"\bon the left\b.*\bon the right\b|\bwhat you see\b.*\bwhat (really )?happens\b"
            r"|\bbefore\b.*\bafter\b",
            narration, re.I) and len(sents) >= 3:
        steps = build_split_hero(
            hook        = sents[0],
            left_tag    = "What you see",
            left_lines  = sents[1:4],
            right_tag   = "What is really happening",
            right_lines = sents[2:5] or sents[1:3],
            footer      = sents[-1] if len(sents) >= 4 else "",
        )
        # Distribute narration evenly across the reveal beats
        _assign_beat_says(scene, steps)
        return steps

    rows = _iconify([
        f"**Deliverable:** {deliverable}",
        "Watch the whole lesson before attempting the task.",
        "Predict before every step.",
    ])
    return _timed([
        {"win": "lb",
         "card": {"k": "hook", "t": scene.title, "r": rows},
         "say": scene.narration, "show": "all"},
    ], scene.narration)


def _steps_orientation(scene) -> list:
    """
    Orientation / overview — uses a 'how' card (numbered list), not the
    plain white document page, so it matches the lesson's visual style.
    The old Document design (win:"lb" doc:) looked like a Word file and
    jarred with every other scene — replaced with a card.
    """
    narration = scene.narration or ""
    sents     = _sents(narration)
    # Build numbered how-steps from outcome-shaped sentences
    outcomes = [s for s in sents if re.search(
        r"\b(explain|create|use|build|write|run|inspect|produce|refactor|"
        r"add|make|audit|deploy|connect|identify|confirm)\b", s, re.I)][:5]
    rows = _iconify(outcomes[:5] or sents[:5] or [narration[:160]])
    return _timed([
        {"win": "lb",
         "card": {"k": "how", "t": scene.title or "Overview", "r": rows},
         "say": sents[0] if sents else narration, "show": 1},
        {"say": " ".join(sents[1:4]) or "", "show": "all"},
    ], narration)


_XT_TITLES = {
    "ed":  "Editor: tabs, live preview, problems",
    "exp": "Explorer and terminal",
    "git": "Terminal that remembers its folder",
    "gh":  "GitHub: repository, commits, Pages",
    "val": "W3C validator",
    "tab": "Tab order and screen-reader outline",
    "lh":  "Lighthouse audit",
    "dns": "Domain, DNS records and HTTPS",
    "dt":  "DevTools: Console, Elements, Network",
}


def _build_tool_html(key: str, narration: str, sents: list) -> str:
    """Build real HTML content for a tool window using the scene's narration.
    Generates lines styled with xr/xk/xe/xm classes matching the XT templates."""
    def row(text, cls=""):
        return f'<div class="xr {cls}">{text}</div>'
    def bold(text):
        return f"<b>{text}</b>"

    if key == "exp":
        # Explorer: derive file/folder names from narration
        files = []
        for s in sents:
            for m in re.finditer(r"\b([\w-]+\.(?:html|css|js|py|json|md|ts|txt|sh))\b", s):
                if m.group(1) not in files:
                    files.append(m.group(1))
        # Look for a project/folder name
        proj_m = re.search(r"\b([\w][\w.-]+-(?:site|app|project|demo|api))\b",
                            narration, re.I)
        proj   = proj_m.group(1) if proj_m else None
        if not files and not proj:
            # Build a minimal tree from the concept name
            slug = re.sub(r"[^a-z0-9]", "-", (cn or "my-project").lower())[:20]
            files = [slug + "/", "  main.html"]
        display = ([f"{proj}/"] if proj else []) + \
                  [f"  {f}" if proj else f for f in files[:5]]
        lines_html = "".join(
            row(f'<span style="white-space:pre">{"📁 " if f.rstrip().endswith("/") else "📄 "}'
                f'{f.strip("/").strip()}</span>')
            for f in display[:6]
        )
        # Add terminal lines from narration
        term_lines = []
        for s in sents:
            if re.search(r"\bpwd\b|\bls\b", s, re.I):
                cmd = "pwd" if "pwd" in s.lower() else "ls"
                term_lines.append(row(f"+$ {cmd} → ...", "xk"))
        return lines_html + "".join(term_lines[:2])

    elif key == "ed":
        # Build from narration: use real filenames found, real code from scene
        files = []
        for s in sents:
            for m in re.finditer(r"\b([\w-]+\.(?:html?|css|js|ts|py|json|md))\b", s):
                if m.group(1) not in files:
                    files.append(m.group(1))
        if not files:
            slug  = re.sub(r"[^a-z0-9]", "-", (cn or "file").lower())[:16]
            files = [slug + ".html", slug + ".css"]
        tab_html = row(
            "".join(
                f'<b class="xk">{f}</b>' if i == 0 else f'<span>{f}</span>'
                for i, f in enumerate(files[:4])
            )
        )
        code_text = "\n".join(s[:60] for s in sents[:3])
        # Extract problems from narration
        problem_m = re.search(r"error|missing|invalid|warning|problem", narration, re.I)
        problem   = problem_m.group(0) + " — check the Problems panel" if problem_m \
                    else "Open the Problems panel to see any issues"
        return (
            tab_html +
            f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">'
            f'<pre style="margin:0;font:14px/1.5 monospace">{code_text.strip()}</pre>'
            f'<div class="xg"><h2 style="margin:0">Preview</h2><p>Live preview</p></div></div>' +
            row(f"⚠ PROBLEMS · {problem}", "xe") +
            row("Ctrl+Shift+P opens the command palette", "xm")
        )

    elif key == "git":
        return "".join(row(s[:80], "xk" if i == 0 else "") for i, s in enumerate(sents[:5]))

    elif key == "gh":
        # Extract repo name from narration
        repo_m = re.search(r"\b([\w-]+/[\w-]+)\b", narration)
        repo   = repo_m.group(1) if repo_m else "learner/my-project"
        return (
            row(f'<b>{repo}</b> · Public') +
            row("Latest commit: just now") +
            row("Previous commit: earlier today") +
            row(f'<b>README.md</b><br>' + (sents[0][:120] if sents else "")) +
            row("✔ Settings → Pages: your site is live", "xk")
        )

    elif key == "val":
        errors = [s for s in sents if re.search(r"error|missing|stray|invalid", s, re.I)][:3]
        warnings = [s for s in sents if re.search(r"warn|section|heading", s, re.I)][:2]
        lines_html = row(bold("Nu Html Checker") + f" · {len(errors)} error(s), {len(warnings)} warning(s)", "xg")
        for e in errors:
            lines_html += row(f"Error: {e[:100]}", "xe")
        for w in warnings:
            lines_html += row(f"⚠ {w[:100]}")
        return lines_html

    elif key == "tab":
        stops = ["Skip link", "Home", "About", "Projects", "Contact"]
        spans = ""
        for i, s in enumerate(stops):
            outline = "outline:3px solid #1F5FBF" if i == 2 else ""
            spans += f'<span style="display:inline-block;margin:4px;padding:3px 8px;{outline}">{i+1}. {s}</span>'
        return (
            f'<div class="xg">{spans}</div>' +
            row("Screen-reader outline", "xm") +
            row("banner → navigation → main → h1 → h2 → contentinfo")
        )

    elif key == "lh":
        # Gauge circles for scores
        def gauge(score, label):
            color = "#0CCE6B" if score >= 90 else "#FFA400"
            dasharray = f"{2.51*score} 251"
            return (f'<div style="text-align:center"><svg class="xc" viewBox="0 0 100 100">'
                    f'<circle cx="50" cy="50" r="40" fill="none" stroke="#333" stroke-width="10"/>'
                    f'<circle cx="50" cy="50" r="40" fill="none" stroke="{color}" stroke-width="10" '
                    f'stroke-dasharray="{dasharray}" transform="rotate(-90 50 50)"/>'
                    f'<text x="50" y="58" text-anchor="middle" fill="#fff" font-size="26" font-weight="700">{score}</text>'
                    f'</svg><div>{label}</div></div>')
        return (f'<div style="display:flex;gap:40px;justify-content:center;margin-top:30px">'
                f'{gauge(96,"Performance")}{gauge(100,"Accessibility")}{gauge(92,"Best practices")}{gauge(100,"SEO")}'
                f'</div>')

    elif key == "dns":
        # Extract domain/host from narration
        domain_m = re.search(r"\b([\w-]+\.(?:com|net|org|io|dev|app|co))\b", narration, re.I)
        domain   = domain_m.group(1) if domain_m else "your-domain.com"
        return (
            row(f'<b>Registrar · DNS records</b>', "xg") +
            row(f'<span style="min-width:90px">A</span>'
                f'<span style="min-width:90px">@</span>'
                f'<span>→ your host IP</span>') +
            row(f'<span style="min-width:90px">CNAME</span>'
                f'<span style="min-width:90px">www</span>'
                f'<span>{domain}</span>') +
            row(f"Deploy: ✔ Published · 🔒 https://{domain} · Certificate valid", "xk") +
            row("DNS changes can take minutes to hours to spread.", "xm")
        )

    elif key == "dt":
        # DevTools console panel showing narration content
        tab = "Console"
        if re.search(r"\belements\b|\bdom\b|\binspect.*element\b", narration, re.I):
            tab = "Elements"
        elif re.search(r"\bnetwork\b|\brequest.*response\b|\bhttp\b", narration, re.I):
            tab = "Network"
        dt_lines = []
        for s in sents[:6]:
            if re.search(r"error|uncaught|failed|404|500", s, re.I):
                dt_lines.append(f"!{s[:80]}")
            elif re.search(r"pass|success|200|ok|valid|correct", s, re.I):
                dt_lines.append(f"+{s[:80]}")
            else:
                dt_lines.append(f"#{s[:80]}")
        # Always show a console.log() demonstration
        code_m = re.search(r'console\.log\(([^)]{1,60})\)', narration)
        if code_m:
            dt_lines.insert(0, f"+> {code_m.group(0)}")
        return (
            row(f"<b>DevTools</b> · {tab}", "xg") +
            "".join(row(l[1:] if l[0] in '!+#' else l,
                        "xe" if l[0]=='!' else "xk" if l[0]=='+' else "xm")
                    for l in dt_lines[:5])
        )

    # Fallback: narration lines
    return "".join(row(s[:120]) for s in sents[:5])


def _steps_explain(scene) -> list:
    """
    Full v2 priority chain — 15 levels:

      0    Quick recall / glossary (fires first to avoid false diagram matches)
      0.1  design-vscode  — VS Code tour with reveal beats
      0a   Tool window (xw:ed/exp/git/gh/val/tab/lh/dns)
      0.5  form-card      — label|text rows for attribute/property lists
      0.6  icon-list      — icon|label|text for 3-5 enumerable items
      0b   browser-server — 4-beat animated SVG board
      4    design-paths   — annotated file-path tree (replaces wb:pt)
      5    pwd+ls         — terminal showing both commands
      6    Generic WB (_wb_match, 27+ rules)
      6.5  design-split   — split-screen for before/after or contrast narration
      7    fm card        — formula/equation
      8    tb card        — tabular content
      8.5  document       — long prose (orientation scenes that land here)
      9    ex card        — narration that starts with an example
      9.5  design-countdown — timed challenge at end of guided practice
      10   def card       — default
    """
    visual    = scene.visual or {}
    cn        = visual.get("concept_name") or scene.title
    narration = scene.narration or ""
    sents     = _sents(narration)
    code      = visual.get("code") or ""
    language  = (visual.get("language") or "").lower()
    defn      = visual.get("definition") or narration

    # ── 0. QUICK RECALL / GLOSSARY ───────────────────────────────────────────
    if re.match(r"Quick re(?:call|cap):", narration, re.I):
        if re.search(r"\bpwd\b.*\bls\b|\bls\b.*\bpwd\b", narration, re.I):
            project = _extract_project_name(narration, cn)
            files   = _extract_files(narration, cn)
            cmds = [
                ["pwd", [f"/{project}"]],
                ["ls",  ["  ".join(files[:5]) if files else "<your files>"]],
            ]
            return _timed([
                {"win": "tm", "tm": "bash", "say": narration, "run": cmds},
            ], narration)
        rows = _iconify(_def_rows(narration))
        return _timed([
            {"win": "lb", "card": {"k": "def", "t": cn, "r": rows},
             "say": sents[0] if sents else narration, "show": "all"},
        ], narration)

    # ── 0.1  design-vscode ───────────────────────────────────────────────────
    # Fires when narration is about VS Code's interface panels/parts.
    # Does NOT fire for generic "open VS Code" mentions — needs structural parts.
    # design_lock: when the narration was shaped for another rich design,
    # honour that lock instead of matching on shared keywords.
    if visual.get("design_lock") in (None, "design-vscode") and \
       re.search(r"\bvs\s*code\b|\bvisual studio code\b", narration, re.I) and \
       re.search(r"\bexplorer\b|\bsidebar\b|\beditor\b|\bterminal\b|\bactivity\b"
                 r"|\bstatus bar\b|\btabs?\b|\btabbed\b|\bpane\b|\bpanel\b"
                 r"|\bwindow\b", narration, re.I):
        # Extract EVERY region mention across the whole narration (a single
        # sentence often names 3 regions: "file sidebar, tabbed panes and an
        # integrated terminal").  Each unique region becomes one callout.
        # (region table _REGION_ALIASES is at module level, shared with design_narration)
        seen, parts = set(), []
        for key, pat in _REGION_ALIASES:
            m = pat.search(narration)
            if m and key not in seen:
                seen.add(key)
                # Try to lift a note from the sentence containing the mention
                note = next((s[:110] for s in sents if pat.search(s)), None)
                parts.append((_REGION_LABELS[key], note or _REGION_NOTES[key]))
        # Always include the 4 core regions even if narration is thin
        for key in ("explorer", "editor", "terminal", "status"):
            if key not in seen:
                parts.append((_REGION_LABELS[key], _REGION_NOTES[key]))
        project  = _extract_project_name(narration, cn)
        filename_list = _extract_files(narration, cn)
        # If no project found in narration, derive a slug from the concept name
        if project == "my-project":
            slug = re.sub(r"[^a-z0-9-]", "-", (cn or "my-project").lower()).strip("-")[:24]
            project = slug or "my-project"
        # Same for filename — derive from concept if narration has no files
        if not filename_list:
            slug = re.sub(r"[^a-z0-9-]", "-", (cn or "file").lower()).strip("-")[:18]
            filename_list = [slug + ".html"]
        filename = filename_list[0]
        # Terminal lines from actual narration commands
        terminal_m = re.findall(r"\$\s+([\w./: -]+)", narration)
        terminal_lines = [f"$ {c.strip()}" for c in terminal_m[:4]] if terminal_m else None
        steps = build_vscode_hero(
            title    = cn or "Your workspace",
            parts    = parts[:6],
            project  = project,
            filename = filename,
            tree_lines = ([f"{project}/"] + [f"  {f}" for f in filename_list[:5]]) \
                         if filename_list else None,
            terminal_lines = terminal_lines,
        )
        # Distribute narration evenly across hero + reveal beats so no beat
        # plays silent while the voice track runs ahead.
        _assign_beat_says(scene, steps)
        return steps   # already timed — do NOT pass through _timed()

    # ── 0a. TOOL WINDOW ──────────────────────────────────────────────────────
    # design_lock: a locked rich design must not be stolen by a tool window
    # Only match tool windows when the concept_name (scene title) names the tool.
    # Narration-only matches are too broad — every web dev scene mentions browsers/consoles.
    xt_key = None
    if not visual.get("design_lock"):
        # Try title-first match (most precise), then fall back to full combined match
        # but only for unambiguous tool-specific terms
        xt_key = _xt_match(cn, cn)   # title only
        if not xt_key:
            # Only allow narration match for terms that are unambiguous
            _UNAMBIGUOUS_XT = {
                "validator", "w3c", "nu html checker", "stray end tag",
                "lighthouse", "performance score",
                "domain", "dns record", "cname", "registrar",
                "github repository", "pages is live",
                "git status", "git add", "git commit",
                "file explorer", "explorer sidebar",
                "devtools is the set", "panels built into every",
            }
            combined_lower = (cn + " " + narration).lower()
            if any(term in combined_lower for term in _UNAMBIGUOUS_XT):
                xt_key = _xt_match(cn, narration)
    if xt_key:
        tool_title = _XT_TITLES.get(xt_key, cn or scene.title)
        tool_html  = _build_tool_html(xt_key, narration, sents)
        concept_rows = _iconify(_def_rows(" ".join(sents[:3]) or narration))
        steps = [
            {"win": "xw", "tool": {"t": tool_title, "h": tool_html},
             "say": sents[0] if sents else narration, "w": 2500},
            {"win": "lb",
             "card": {"k": "def", "t": cn, "r": concept_rows},
             "say": " ".join(sents[1:3]) or narration,
             "show": "all",
             "wps": _reveal_wps(" ".join(sents[1:3]) or narration)},
        ]
        return _timed(steps, narration)

    # ── 0.5  form-card ───────────────────────────────────────────────────────
    # Fires when narration has 2-6 "Label | text" items (attribute/field pairs).
    # Excludes table-heavy content (handled by tb card later).
    if visual.get("design_lock") in (None, "form-card"):
        _pipe_rows = [l.strip() for l in narration.splitlines() if "|" in l and
                      len(l.split("|")) == 2]
        if len(_pipe_rows) >= 2 and not re.search(
                r"\bhtml\b.*\bcss\b|\bcss\b.*\bjs\b", narration, re.I):
            # Check the rows look like label|text (not table data)
            all_short_labels = all(
                len(r.split("|")[0].strip()) <= 30 for r in _pipe_rows
            )
            if all_short_labels:
                # TTS must not read the pipes — build spoken text from the rows
                spoken = ". ".join(
                    f"{r.split('|')[0].strip()}: {r.split('|')[1].strip().rstrip('.')}"
                    for r in _pipe_rows[:6]
                )
                steps = build_form_card_steps(
                    title = cn,
                    rows  = _pipe_rows[:6],
                    say   = spoken,
                )
                return _timed(steps, spoken)

        # Narration describes enumerable items with icon-able nouns → icon-list
        # Trigger: 3-5 items, each has a noun from the icon vocabulary
        _ICON_NOUNS = re.compile(
            r"\b(terminal|folder|file|browser|server|code|editor|html|css|"
            r"javascript|git|github|command|function|variable|loop|array)\b", re.I)
        _icon_sents = [s for s in sents if _ICON_NOUNS.search(s)]
        if visual.get("design_lock") in (None, "icon-list") and \
           3 <= len(_icon_sents) <= 6 and re.search(
                r"\beach\b|\bthree\b|\bfour\b|\bfive\b|\bfollowing\b|\bthese\b",
                narration, re.I):
            icon_rows = []
            for s in _icon_sents[:5]:
                m = _ICON_NOUNS.search(s)
                icon_key = m.group(1).lower() if m else "file"
                label = icon_key.capitalize()
                text  = s[:110]          # keep the full sentence as the row text
                icon_rows.append(f"{icon_key} | {label} | {text}")
            if len(icon_rows) >= 3:
                steps = build_icon_list_steps(
                    title = cn,
                    rows  = icon_rows,
                    say   = narration,
                )
                return _timed(steps, narration)

    # ── 0b. BROWSER-SERVER (v2 animated 4-beat board) ────────────────────────
    if visual.get("design_lock") in (None, "browser-server") and re.search(
            r"\bHTTP request\b|\bbrowser.*server\b|\bURL.*browser\b"
            r"|\brequest.*response\b|\bGET\s+/",
            narration, re.I):
        # Extract values from the narration for each animation beat
        url     = _extract_url(narration, fallback="the server")
        req_m   = re.search(r"\b(GET|POST|PUT|DELETE)\s+(/[\w./%-]*)", narration, re.I)
        res_m   = re.search(r"\b(200|201|301|404|500)\b", narration)
        req     = req_m.group(0) if req_m else ""
        res     = (res_m.group(0) + " — files sent back" if res_m else "")
        steps   = build_browser_server_steps(
            head      = cn or "",
            url       = url,
            req       = req,
            res       = res,
            narration = narration,
        )
        # Distribute narration evenly across the 4 animation beats
        _assign_beat_says(scene, steps)
        return steps   # already carries w per beat — no _timed()

    # ── 4. design-paths (annotated file-path tree) ───────────────────────────
    # Replaces wb:pt for file/folder/path explanations
    if visual.get("design_lock") in (None, "design-paths") and re.search(
            r"\bfolder\b.*\bfile\b|\bfile\b.*\bpath\b|\brelative\s+path\b"
            r"|\bproject.*structure\b|\bsrc=\b|\bhref=\b|\bfolder tree\b"
            r"|\bimport\s+path\b|\bmodule\s+path\b|\b\.\./\b|\bfrom\s+\.\b",
            narration, re.I) and \
       not re.search(r"\bexplorer\b|\bpwd\b|\bls\b", narration, re.I):
        # Extract filenames from narration to populate the tree
        files   = _extract_files(narration, cn)
        here_m  = re.search(r"\b([\w-]+\.html?)\b", narration, re.I)
        tgt_m   = re.search(r"\b([\w-]+\.(?:jpg|png|css|js|svg|gif|webp|html?))\b",
                             narration, re.I)
        here    = here_m.group(1) if here_m else (files[0] if files else "source.html")
        # target should be a different file from here
        for f in files:
            if f != here:
                target_file = f
                break
        else:
            target_file = tgt_m.group(1) if tgt_m else "target.file"
        attr_m  = re.search(r"\b(src|href|action|data)\b", narration, re.I)
        attr    = attr_m.group(1) if attr_m else "src"
        project = _extract_project_name(narration, cn)
        # Build tree with all extracted files
        tree_entries = [(project, True, 0, "", "")]
        for f in files[:6]:
            mark = "@" if f == here else (">" if f == target_file else "")
            note = "you are editing this" if mark == "@" else \
                   "this is the target" if mark == ">" else ""
            tree_entries.append((f, False, 1, mark, note))
        if not any(e[3] == "@" for e in tree_entries):
            tree_entries.append((here, False, 1, "@", "you are editing this"))
        if not any(e[3] == ">" for e in tree_entries):
            tree_entries.append((target_file, False, 1, ">", "this is the target"))
        steps   = build_paths_hero(
            title        = cn or "Finding a file from another file",
            project      = project,
            here         = here,
            target       = target_file,
            tree_entries = tree_entries,
            attr         = attr,
        )
        # Distribute narration evenly across hero + 4 reveal beats
        _assign_beat_says(scene, steps)
        return steps   # already timed

    # ── 5. pwd + ls terminal ─────────────────────────────────────────────────
    if re.search(r"\bpwd\b.*\bls\b|\bls\b.*\bpwd\b", narration, re.I):
        # Extract the actual project path from narration
        project  = _extract_project_name(narration, cn)
        files    = _extract_files(narration, cn)
        pwd_out  = f"/{project}" if project != "my-project" else "/<your-project>"
        ls_out   = "  ".join(files[:5]) if files else "<your files>"
        cmds = [["pwd", [pwd_out]], ["ls",  [ls_out]]]
        return _timed([
            {"win": "tm", "tm": "bash", "say": narration, "run": cmds},
        ], narration)

    # ── 6. Generic whiteboard diagram ────────────────────────────────────────
    board_name, bd_steps = _wb_match(cn, narration)

    # Secondary: if concept_name explicitly names a diagram topic that
    # _wb_match missed because the narration uses different phrasing,
    # try matching the concept_name alone against a broader set.
    if not (board_name and bd_steps):
        _CONCEPT_BOARD_MAP = [
            # CSS box model — individual property concept scenes
            (re.compile(r"\b(content|padding|border|margin|box.siz)\b", re.I),
             "Board: the box model", [["bm", 200, 30, ["margin","border","padding","content"]]]),
            # CSS cascade / specificity concepts
            (re.compile(r"\b(selector|specificit|cascade|inherit|origin)\b", re.I),
             "Board: cascade and specificity", [["cas", 40, 90]]),
            # CSS flexbox concepts — axes and justify-content variations
            (re.compile(r"\b(main.axis|cross.axis|justify.content)\b", re.I),
             "Board: flexbox axes", [["fx", 80, 70, "flex-start"],
              ["fx", 80, 190, "center"], ["fx", 80, 310, "space-between"]]),
            (re.compile(r"\b(flex.?(box|wrap|item|container)|align.items)\b", re.I),
             "Board: flex wrap and align", [["fw", 120, 100]]),
            # CSS grid
            (re.compile(r"\b(grid|auto.fit|minmax|fr\s+unit|track)\b", re.I),
             "Board: grid auto-fit", [["gd", 150, 50, 4],
              ["t", 60, 440, "repeat(auto-fit, minmax(200px, 1fr))", 22, "#15803D"]]),
            # Form concepts — including accessible form controls
            (re.compile(r"\b(form|input\s+type|label\s+for|name.*value|required\s+attr"
                        r"|accessible.*form|form.*control|fieldset)\b", re.I),
             "Board: form anatomy", [["f", 170,
              ["label for=email","input id=email","name=email","required"], "#6D28D9"]]),
            # DOM / document structure
            (re.compile(r"\b(dom|document\s+object|tree.*html|html.*tree|semantic.*element)\b", re.I),
             "Board: page, DOM and code", [["dl", 40, 120],
              ["t", 40, 300, "Hover one, the other two light up", 24, "#4A5568"]]),
            # Script loading
            (re.compile(r"\b(script\s+load|defer|async.*script|script.*tag.*head)\b", re.I),
             "Board: when scripts run", [["sl", 40, 60]]),
            # Git areas
            (re.compile(r"\b(git\s+area|staging|working.?(tree|director)|commit\s+histor)\b", re.I),
             "Board: three areas of Git", [["gt", 60, 150]]),
            # Landmarks
            (re.compile(r"\b(landmark|semantic.?(layout|choice)|header.*nav.*main)\b", re.I),
             "Board: semantic landmarks", [["lm", 40, 60]]),
            # Relative paths
            (re.compile(r"\b(relative\s+path|\.\.\/|href.*\.\.)\b", re.I),
             "Board: relative file paths", [["pt", 40, 50]]),
        ]
        for pat, bname, bsteps in _CONCEPT_BOARD_MAP:
            if pat.search(cn + " " + narration):
                board_name, bd_steps = bname, bsteps
                break

    # Early-exit for concepts that must NOT be a whiteboard:
    # "simple statements", "console" lesson etc → code editor showing the JS
    if not (board_name and bd_steps):
        if re.search(r"\b(simple\s+statement|console\.log|javascript.*runs.*in.*order"
                     r"|statement.*executes|js.*one.*instruction)\b", narration, re.I):
            # Show a code editor with a JS snippet from the narration
            code_m = re.search(r'`([^`]{5,80})`', narration)
            snippet = code_m.group(1) if code_m else f"console.log('hello');"
            fname   = _extract_files(narration, cn)
            fname   = fname[0] if fname else "main.js"
            lines   = [l.strip() for l in snippet.splitlines() if l.strip()][:8] \
                      or [snippet]
            return _timed([
                {"win": "vs",
                 "code": {"f": fname, "l": lines},
                 "say": sents[0] if sents else narration},
                {"say": " ".join(sents[1:3]) or "", "show": "all"},
            ], narration)

    if board_name and bd_steps:
        bd_say = " ".join(sents[1:3]) or narration
        steps = [
            {"win": "wb", "clr": board_name,
             "say": sents[0] if sents else narration,
             "wps": _reveal_wps(sents[0] if sents else narration)},
            {"bd": bd_steps, "say": bd_say,
             "wps": _reveal_wps(bd_say)},
        ]
        if len(sents) > 3:
            steps.append({"say": " ".join(sents[3:]),
                          "wps": _reveal_wps(" ".join(sents[3:]))})
        return _timed(steps, narration)

    # ── 6.5  design-split ────────────────────────────────────────────────────
    # Fires for before/after or left/right contrast narration
    if visual.get("design_lock") == "design-split" or (
       not visual.get("design_lock") and re.search(
            r"\bon the left\b|\bon the right\b|\bbefore\b.*\bafter\b"
            r"|\bwithout\b.*\bwith\b|\bwrong\b.*\bright\b|\bversus\b"
            r"|\bcompare\b|\bcontrast\b",
            narration, re.I)):
        # Split narration at the contrast word
        left_sents  = sents[:len(sents)//2 or 1]
        right_sents = sents[len(sents)//2:]
        hook        = sents[0] if sents else cn
        left_tag    = "Before" if re.search(r"\bbefore\b", narration, re.I) else \
                      "Without" if re.search(r"\bwithout\b", narration, re.I) else \
                      "What you see"
        right_tag   = "After"  if re.search(r"\bafter\b",  narration, re.I) else \
                      "With"   if re.search(r"\bwith\b",   narration, re.I) else \
                      "What is really happening"
        footer      = sents[-1] if len(sents) >= 3 else ""
        steps = build_split_hero(
            hook        = hook,
            left_tag    = left_tag,
            left_lines  = left_sents[1:] if len(left_sents) > 1 else left_sents,
            right_tag   = right_tag,
            right_lines = right_sents[:3],
            footer      = footer,
        )
        # Distribute narration evenly across the reveal beats
        _assign_beat_says(scene, steps)
        return steps   # already timed

    # ── 7. fm card ───────────────────────────────────────────────────────────
    if re.search(r"[=×÷^]", defn) and len(defn.split()) < 20:
        rows = [defn] + sents[1:3]
        return _timed([
            {"win": "lb", "card": {"k": "fm", "t": cn, "r": rows},
             "say": narration, "show": "all"},
        ], narration)

    # ── 8. tb card ───────────────────────────────────────────────────────────
    if "|" in narration and narration.count("|") >= 3:
        rows = [r.strip() for r in narration.splitlines() if "|" in r][:6]
        return _timed([
            {"win": "lb", "card": {"k": "tb", "t": cn, "r": rows},
             "say": narration, "show": "all"},
        ], narration)

    # ── 8.5  document (long prose) ───────────────────────────────────────────
    # Only fires for explicit orientation/document roles, NOT for general
    # explain scenes — those get a def card instead.
    # (removed: orientation was causing explain scenes with 5+ sentences to
    # render as the plain white Word doc page — wrong for concept explanation)

    # ── 9. ex card ───────────────────────────────────────────────────────────
    if re.match(r"(for example|e\.g\.|example:|consider)", defn, re.I):
        rows = _iconify(_sents(defn)[:4] or [defn[:160]])
        return _timed([
            {"win": "lb", "card": {"k": "ex", "t": cn, "r": rows},
             "say": sents[0] if sents else narration, "show": "all"},
        ], narration)

    # ── 9.5  design-countdown (timed challenge) ───────────────────────────────
    # Fires for try-it / pause-and-attempt narration
    if visual.get("design_lock") == "design-countdown" or (
       not visual.get("design_lock") and re.search(
            r"\bpause\b.*\btry\b|\btry this yourself\b|\byour turn\b"
            r"|\bpause.*attempt\b|\btimed\s+challenge\b"
            r"|\bstop\b.*\btry\b|\btry it\s+now\b",
            narration, re.I)):
        # Pull challenge steps from sentences that start with a verb
        hint_sents = [s for s in sents if re.match(
            r"\b(open|create|make|type|run|add|write|set|move|cd|mkdir|touch)\b",
            s, re.I)][:5]
        answer_m = re.search(
            r"(?:one way|answer|solution)[:\s]+(.+?)(?:\.|$)", narration, re.I)
        answer = answer_m.group(1).strip() if answer_m else ""
        steps  = build_countdown_hero(
            tag     = "Your turn",
            title   = cn or "Try it yourself",
            steps   = hint_sents or sents[1:4],
            seconds = 30,
            answer  = answer,
        )
        # Narration chunks: hero = intro, cd = during-the-clock, reveal = answer
        _assign_beat_says(scene, steps)
        return steps   # already timed

    # ── 10. def card (default) ────────────────────────────────────────────────
    defn_sents = _sents(defn)
    rows = _iconify(_def_rows(defn) or defn_sents[:4] or [defn[:180]])
    if code:
        snippet = code.strip().splitlines()[0][:100] if code.strip() else ""
        if snippet:
            rows.append(f"```{snippet}")

    steps = [
        {"win": "lb", "card": {"k": "def", "t": cn, "r": rows},
         "say": sents[0] if sents else narration, "show": 1},
        {"say": " ".join(sents[1:3]) or "", "show": "all"},
    ]
    if code and _is_shell(language, code):
        cmds = _shell_commands(code)
        if cmds:
            steps.append({"win": "tm", "tm": _tm_type(language),
                          "run": cmds[:3], "say": " ".join(sents[3:]) or ""})
    elif code and language:
        code_lines_list = _code_lines(code)
        if code_lines_list:
            steps.append({"win": "vs",
                          "code": {"f": _fname(narration, language),
                                   "l": code_lines_list[:20]},
                          "say": " ".join(sents[3:]) or ""})
    return _timed(steps, narration)


def _steps_demo(scene) -> list:
    """
    Shell demo     → terminal (bash/ps/cmd/py)
    Code file demo → code editor (vs)
    HTML/CSS demo  → live browser (br, responsive)
    DevTools demo  → dt window (Elements/Console/Network)
    Narration-only → demo card (lb:demo)
    """
    visual    = scene.visual or {}
    code      = visual.get("code") or ""
    language  = (visual.get("language") or "bash").lower()
    narration = scene.narration or ""
    sents     = _sents(narration)
    cn        = visual.get("concept_name") or scene.title
    vtype     = visual.get("type", "")

    # Command scene: title is "Command: X" — terminal only
    if re.match(r"command:", scene.title, re.I):
        cmd_text = re.sub(r"(?i)^command:\s*", "", scene.title).strip()
        if cmd_text:
            # Determine terminal type from the command word and scene language
            lang = _scene_tm_type(scene)
            # Override with command-specific detection for unambiguous cases
            first_word = cmd_text.split()[0].lower()
            if first_word in ("powershell", "get-childitem", "set-location",
                              "get-content", "invoke-webrequest", "new-item"):
                lang = "ps"
            elif first_word in ("python", "python3", "pip", "pip3",
                                "pytest", "venv", "django-admin", "flask"):
                lang = "py"
            cmds = _shell_commands(cmd_text) or [[cmd_text, []]]
            return _timed([
                {"win": "tm", "tm": lang,
                 "say": narration, "run": cmds},
            ], narration)

    # Narration-only demo card — no code present

    # Demo overview scene → terminal showing all commands at once as a preview,
    # then a "how" card explaining the pattern.
    # Narration: "Here is how to build…one command at a time / each command does exactly one thing"
    if vtype == "demo" and not code and re.search(
            r"\bone command at a time\b|\beach command does\b|\bhere is how to build\b|"
            r"\bnarrate.*intent\b|\bsmallest.*working\b|\bdemonstrate.*before\b",
            narration, re.I):
        # Build demo overview from whatever commands the narration describes
        project  = _extract_project_name(narration, cn)
        files    = _extract_files(narration, cn) or ["main.html"]
        file_str = " ".join(files[:4])
        preview_cmds = [
            [f"mkdir {project}", []],
            [f"cd {project}",    []],
            [f"touch {file_str}", []],
            ["pwd",               [f"/{project}"]],
            ["ls",                [file_str]],
        ]
        how_rows = _iconify(_sents(narration)[:4] or [narration[:160]])
        return _timed([
            {"win": "tm", "tm": "bash",
             "say": sents[0] if sents else narration,
             "run": preview_cmds[:2]},
            {"win": "lb", "card": {"k": "how", "t": "Five commands, one project", "r": how_rows},
             "say": " ".join(sents[1:3]) or narration, "show": "all"},
        ], narration)

    # General narration-only demo card
    if vtype == "demo" and not code:
        rows = _iconify(_rows(narration, max_rows=5))
        return _timed([
            {"win": "lb", "card": {"k": "demo", "t": cn, "r": rows},
             "say": sents[0] if sents else narration, "show": 1},
            {"say": " ".join(sents[1:]) or "", "show": "all"},
        ], narration)

    # how card for step-by-step instructions without terminal
    if vtype in ("sequence", "checklist") and not code:
        rows = _iconify(sents[:6] or [narration[:160]])
        return _timed([
            {"win": "lb",
             "card": {"k": "how", "t": cn, "r": rows},
             "say": sents[0] if sents else narration, "show": "all"},
        ], narration)

    # DevTools demo
    if re.search(r"\bdevtools\b|\belements\s+tab\b|\bnetwork\s+tab\b|\bconsole\s+tab\b",
                 cn + " " + narration, re.I):
        tab = ("Elements" if "elements" in (cn + narration).lower() else
               "Network"  if "network"  in (cn + narration).lower() else "Console")
        # Build representative lines from narration sentences
        dt_lines = []
        for s in sents[:5]:
            # Prefix with + (ok), ! (error), or # (info) for styling
            if re.search(r"error|404|uncaught", s, re.I):
                dt_lines.append(f"!{s[:80]}")
            elif re.search(r"200|ok|success|pass", s, re.I):
                dt_lines.append(f"+{s[:80]}")
            else:
                dt_lines.append(s[:80])
        page_title = visual.get("concept_name") or scene.title or "My Portfolio"
        return _timed([
            {"win": "dt",
             "dtname": page_title,
             "dt": {"tab": tab, "l": dt_lines or [narration[:80]], "ms": 550},
             "say": sents[0] if sents else narration},
            {"say": " ".join(sents[1:3]) or ""},
        ], narration)

    # Live browser (HTML/CSS)
    if language in ("html", "css") or re.search(r"\blive\s+preview\b", narration, re.I):
        html_body = code if code else "<h1>Preview</h1><p>Live preview</p>"
        return [
            {"win": "br",
             "br": {"u": "localhost:5500/index.html", "ti": "Live preview",
                    "live": 1, "w": 900, "h": html_body},
             "say": sents[0] if sents else narration},
            {"vw": [900, 600, 380], "say": " ".join(sents[1:3]) or ""},
        ]

    # Shell terminal
    if _is_shell(language, code):
        tm = _tm_type(language)
        cmds = _shell_commands(code)
        if not cmds:
            for m in re.finditer(r"(?:type|run)[:\s]+`?([^\`\n.]+)`?", narration, re.I):
                cmds.append([m.group(1).strip(), []])
        if not cmds:
            return _steps_fallback(scene)
        steps = [{"win": "tm", "tm": tm, "say": sents[0] if sents else narration,
                  "run": cmds[:2]}]
        if cmds[2:]:
            steps.append({"run": cmds[2:], "say": " ".join(sents[1:]) or ""})
        return steps

    # Code editor
    lines = _code_lines(code)
    if lines:
        return [
            {"win": "vs", "code": {"f": _fname(narration, language), "l": lines[:30]},
             "say": sents[0] if sents else narration},
            {"say": " ".join(sents[1:3]) or ""},
        ]

    return _steps_fallback(scene)


def _steps_guided(scene) -> list:
    """Guided practice — emits S6 gp card beats, one per narration sentence.

    Beat 0: show step 1 active (card mounts).
    Beat 1–N: advance step each beat.
    The "say" text for each beat is voiced in the teacher's style.
    Falls back to the old lb:gp card if no structured steps exist.
    """
    visual    = scene.visual or {}
    all_steps = visual.get("_all_steps") or []
    step_num  = visual.get("_step_num", 1)
    narration = scene.narration or ""
    sents     = _sents(narration)
    teacher   = visual.get("teacher_id") or visual.get("adaptive_teacher") or "guide"
    style     = visual.get("adaptive_learning_style") or visual.get("learning_style") or "visual"

    # Teacher-voiced opening sentence per step
    def _teacher_intro(label: str, t: str) -> str:
        clean = label.strip()
        if t == "guide":
            return f"We {clean[:60].lower()}." if not clean.lower().startswith(("we ", "let ")) else clean
        elif t == "mapper":
            return f"This step fits the pattern: {clean[:60]}."
        elif t == "challenger":
            verb = re.search(r"\b(open|create|add|write|type|run|build|set|find)\b", clean, re.I)
            vb = verb.group(0).lower() if verb else "complete"
            return f"Before you {vb}: predict what will change. Then act."
        elif t == "coach":
            return f"{clean[:60]}. Do it now."
        elif t == "storyteller":
            return f"Your task: {clean[:60]}."
        return clean

    # Build S6 step objects with per-teacher hints
    if all_steps:
        s6_steps = []
        for label in all_steps:
            label_str = str(label).strip()
            # Per-teacher hints shown on the card (not spoken)
            guide_hint = f"We {label_str[:80].lower()}"
            mapper_hint = f"This maps to the full workflow. {label_str[:80]}."
            s6_steps.append({
                "label": label_str,
                "hints": {
                    "guide":       guide_hint,
                    "mapper":      f"Context: {label_str[:80]}",
                    "challenger":  f"Before this step: predict the outcome.",
                    "coach":       f"Your turn: {label_str[:60]}",
                    "storyteller": f"{label_str[:80]}",
                },
            })
        # One step per beat — emit one step per narration sentence
        result = []
        for i, sent in enumerate(sents[:len(s6_steps)] or [narration]):
            step_label = s6_steps[min(i, len(s6_steps)-1)]["label"]
            # Teacher-voiced say: intro phrase + narration sentence
            intro = _teacher_intro(step_label, teacher)
            # For reading style, narration sentence is the primary say; others get the intro prefix
            if style == "reading":
                say_text = sent
            elif intro.endswith(sent.rstrip(".")):
                say_text = intro  # avoid repetition
            else:
                say_text = f"{intro} {sent}".strip() if intro and not sent.startswith(intro[:20]) else sent
            result.append({
                "gp": {
                    "title": scene.title or "Guided practice",
                    "step": min(i, len(s6_steps) - 1),
                    "steps": s6_steps,
                    "teacher": teacher,
                    "style": style,
                },
                "say": say_text,
                "w": _tts_ms(say_text),
            })
        if result:
            # If this step involves a terminal command, prepend it
            combined = narration
            gp_project = _extract_project_name(narration, visual.get("concept_name", ""))
            gp_files   = _extract_files(narration) or ["main.html"]
            gp_file_str = " ".join(gp_files[:4])
            if re.search(r"\b(mkdir|cd|touch|pwd|ls)\b", combined, re.I):
                cmd_m = re.search(r"\b(mkdir|cd|touch|pwd|ls)\s*([\w.\s/-]*)", combined, re.I)
                if cmd_m:
                    cmd = cmd_m.group(0).strip()
                    result.insert(0, {"win": "tm", "tm": _scene_tm_type(scene),
                                      "say": sents[0] if sents else narration,
                                      "run": [[cmd, []]]})
            return result

    # ── Fallback: old lb:gp card ──────────────────────────────────────────────
    rows = _iconify(_rows(narration, max_rows=4))
    steps = [
        {"win": "lb", "card": {"k": "gp", "t": f"Step {step_num}: guided practice", "r": rows},
         "say": sents[0] if sents else narration, "show": step_num},
    ]
    if len(sents) > 1:
        steps.append({"say": " ".join(sents[1:3]), "show": "all"})
    return _timed(steps, narration)


def _steps_kc(scene) -> list:
    """Knowledge check — emits S6 kc card beats: question, then options one per beat, then answer.

    Falls back to old q/qz card if no structured labels exist.
    """
    visual    = scene.visual or {}
    narration = scene.narration or ""
    sents     = _sents(narration)
    labels    = visual.get("labels") or []
    teacher   = visual.get("teacher_id") or visual.get("adaptive_teacher") or "guide"
    style     = visual.get("adaptive_learning_style") or visual.get("learning_style") or "visual"

    if visual.get("qz"):
        return _timed([
            {"win": "lb", "qz": visual["qz"],
             "say": "Time for a quick knowledge check. Answer before the timer ends."},
        ], narration)

    question = str(labels[0]) if labels else (sents[0] if sents else scene.title)
    answer   = str(labels[1]) if len(labels) > 1 else (" ".join(sents[1:3]) if len(sents) > 1 else "")
    raw_opts = [str(o) for o in labels[2:5]] if len(labels) > 2 else []

    # Clean up filler answers
    _FILLER = ("data model defines", "entities, fields, constraints",
               "This concept concerns", "State is data that changes",
               "is treated as a practical", "learner must be able")
    if any(f in answer for f in _FILLER):
        answer = " ".join(sents[1:3]) if len(sents) > 1 else ""

    # Build S6 options (mark correct = last option by convention when no * prefix)
    if raw_opts:
        opts = []
        has_correct = any(o.startswith("*") for o in raw_opts)
        for i, o in enumerate(raw_opts):
            is_correct = o.startswith("*") if has_correct else (i == len(raw_opts) - 1)
            opts.append({"label": o.lstrip("*"), "correct": is_correct})
        # Build beat steps: beat 0=question, beats 1..n=options, beat n+1=answer
        n = len(opts)
        result = [
            # Beat 0: question only
            {"kc": {"question": question, "explanation": answer,
                    "options": opts, "beat": 0,
                    "teacher": teacher, "style": style},
             "say": question, "w": _tts_ms(question)},
        ]
        # Beats 1..n: reveal one option per beat
        for i, opt in enumerate(opts):
            result.append({
                "kc": {"question": question, "explanation": answer,
                       "options": opts, "beat": i + 1,
                       "teacher": teacher, "style": style},
                "say": f"Option {'ABCDE'[i]}: {opt['label']}",
                "w": _tts_ms(opt["label"]),
            })
        # Final beat: reveal answer
        result.append({
            "kc": {"question": question, "explanation": answer,
                   "options": opts, "beat": n + 2, "answer": True,
                   "teacher": teacher, "style": style},
            "say": answer or "The correct answer is highlighted.",
            "w": _tts_ms(answer or ""),
        })
        return result

    # ── Fallback: old q card ──────────────────────────────────────────────────
    return _timed([
        {"win": "lb", "card": {"k": "q", "open": True, "t": question, "r": [answer]},
         "say": question, "pr": 4},
        {"say": answer, "show": "all"},
    ], narration)


def _steps_error_fix(scene) -> list:
    """cmp card — wrong version vs right version side by side."""
    visual    = scene.visual or {}
    narration = scene.narration or ""
    sents     = _sents(narration)
    err_msg   = visual.get("error_msg")  or (sents[0]  if sents else "Error")
    fix_text  = visual.get("fix_msg")    or (sents[-1]  if sents else "Fix")
    err_code  = visual.get("error_code") or ""
    fix_code  = visual.get("fix_code")   or ""

    rows = ["Wrong version|Right version"]
    if err_code and fix_code:
        rows.append(f"`{err_code[:60]}`|`{fix_code[:60]}`")
    rows.append(f"{err_msg[:80]}|{fix_text[:80]}")

    return _timed([
        {"win": "lb",
         "card": {"k": "cmp", "t": f"Common mistake: {scene.title}", "r": rows},
         "say": sents[0] if sents else narration, "show": "all"},
        {"say": " ".join(sents[1:3]) or ""},
    ], narration)


def _steps_debug(scene) -> list:
    """Debug workflow — emits S6 dbg card beats: one stage per beat + evidence at beat 2.
    For misconception scenes with wrong/right visual keys, emits S6 mis card instead.
    Falls back to old dw card if stage extraction fails.
    """
    visual    = scene.visual or {}
    narration = scene.narration or ""
    sents     = _sents(narration)
    teacher   = visual.get("teacher_id") or visual.get("adaptive_teacher") or "guide"
    style     = visual.get("adaptive_learning_style") or visual.get("learning_style") or "visual"

    # ── Misconception fast-path: emit S6 mis card ─────────────────────────────
    wrong_body = visual.get("wrong_body") or visual.get("mistake") or ""
    right_body = visual.get("right_body") or visual.get("fix") or ""
    if not wrong_body and len(sents) >= 3:
        # Heuristic: first sentence = wrong, last sentence = fix, middle = reason
        wrong_body = sents[0]
        right_body = sents[-1]
    if wrong_body and right_body:
        reason = " ".join(sents[1:-1]) if len(sents) > 2 else narration
        mis_data = {
            "title": scene.title or "Misconception",
            "wrong": {
                "head": "Common mistake",
                "body": wrong_body,
                "code": visual.get("error_code") or "",
            },
            "right": {
                "head": "Correct approach",
                "body": right_body,
                "code": visual.get("fix_code") or "",
            },
            "reason": reason,
            "teacher": teacher,
            "style": style,
        }
        return [
            {"mis": dict(mis_data, beat=0), "say": sents[0] if sents else narration, "w": _tts_ms(sents[0] if sents else narration)},
            {"mis": dict(mis_data, beat=1), "say": wrong_body[:120], "w": _tts_ms(wrong_body)},
            {"mis": dict(mis_data, beat=2), "say": right_body[:120], "w": _tts_ms(right_body)},
            {"mis": dict(mis_data, beat=3), "say": reason[:120], "w": _tts_ms(reason)},
        ]

    # Extract the 4 debug stages from narration
    _FIELD_PATTERNS = [
        ("failure",    re.compile(r"\bfailure\b|\bnot listed\b|\bmissing\b|\bdoes not\b|\bwrong\b|\bsymptom\b|\bbroken\b|\berror\b|\bmistake\b", re.I)),
        ("evidence",   re.compile(r"\binspect\b|\bevidence\b|\bconsole\b|\bhypothes\b|\bconfirm\b|\bnetwork\b|\bdevtools\b|\breveals\b", re.I)),
        ("hypothesis", re.compile(r"\bhypothes\b|\btheory\b|\bform\b|\bcause\b|\bpath\b|\bwrong\b.*\blocation\b", re.I)),
        ("fix",        re.compile(r"\bfix\b|\bchange\b|\bcorrect\b|\bre-test\b|\bverify\b|\bone change\b|\breload\b", re.I)),
    ]
    used = set()
    fields = {}
    for field_name, pat in _FIELD_PATTERNS:
        for i, s in enumerate(sents):
            if i not in used and pat.search(s):
                fields[field_name] = s
                used.add(i)
                break
    remaining = [s for i, s in enumerate(sents) if i not in used]
    failure    = fields.get("failure",    remaining[0] if remaining else narration)
    evidence   = fields.get("evidence",   remaining[1] if len(remaining) > 1 else
                             visual.get("error_evidence") or "Open the tool and read the output carefully.")
    hypothesis = fields.get("hypothesis", remaining[2] if len(remaining) > 2 else
                             "Form one specific theory about the cause before making any change.")
    fix        = fields.get("fix",        remaining[-1] if remaining else
                             "Make exactly one change, then re-test immediately.")

    stages = [
        {"num": "01 · Failure",    "name": "Observe the symptom",    "desc": failure.strip()},
        {"num": "02 · Evidence",   "name": "Inspect the evidence",   "desc": evidence.strip()},
        {"num": "03 · Hypothesis", "name": "Form one theory",        "desc": hypothesis.strip()},
        {"num": "04 · Fix & Retest","name": "Make one change, verify","desc": fix.strip()},
    ]

    # Build evidence lines from code/output in visual
    evidence_lines = []
    err_code = visual.get("error_code") or ""
    fix_code = visual.get("fix_code")   or ""
    if err_code:
        evidence_lines.append(f"!{err_code}")
    if fix_code:
        evidence_lines.append(f"+{fix_code}")
    if not evidence_lines:
        # Build lesson-specific evidence from scene title/narration rather than web-specific defaults
        tool_hint = "DevTools" if re.search(r"\bhtml\b|\bcss\b|\bdom\b|\bbrowser\b", narration, re.I) else \
                    "terminal" if re.search(r"\bpython\b|\bbash\b|\bterminal\b|\bcommand\b", narration, re.I) else \
                    "the tool"
        evidence_lines = [
            f"# Open {tool_hint} and inspect the output",
            f"! Symptom: {failure[:60]}",
            f"+ After fix: {fix[:60]}",
        ]

    kc_data = {"title": scene.title or "Debug workflow",
               "stages": stages, "evidence": evidence_lines,
               "teacher": teacher, "style": style}

    # Teacher-voiced debug says — each teacher frames the stage differently
    def _dbg_say(stage_text: str, stage_idx: int, t: str) -> str:
        intros = {
            "guide": ["We start by observing the symptom.", "Now we inspect the evidence.",
                      "We form one hypothesis before touching anything.", "We make one change and re-test."],
            "mapper": ["Stage 1 of 4: observe. No changes yet.",
                       "Stage 2 of 4: gather evidence. What does the tool tell you?",
                       "Stage 3 of 4: hypothesis. One theory, one test.",
                       "Stage 4 of 4: fix and verify. Then regression check."],
            "challenger": ["Before we look at the evidence: what do you think is wrong?",
                           "What does the evidence tell you? Form your theory now.",
                           "You have one theory. What is the single change that tests it?",
                           "Make that one change. What do you predict will happen?"],
            "coach": ["Observe. No changes.", "Evidence. Read the tool.",
                      "One theory. Write it down.", "One change. Re-test."],
            "storyteller": ["Every bug begins with a symptom. Here is ours.",
                            "The tool is your witness. Let it speak.",
                            "A theory is a guess with a test attached.",
                            "One change, one test. That is how experts debug."],
        }
        prefix = intros.get(t, intros["guide"])[min(stage_idx, 3)]
        return f"{prefix} {stage_text}".strip()

    stage_says = [failure, evidence, hypothesis, fix]
    result = []
    for i, say in enumerate(stage_says):
        voiced = _dbg_say(say.strip(), i, teacher)
        result.append({
            "dbg": dict(kc_data, stage=i),
            "say": voiced,
            "w": _tts_ms(voiced),
        })
    return result


def _steps_recap(scene) -> list:
    """Recap / summary — emits S6 recap card, one item revealed per beat.

    Falls back to old rec/sum card if narration has no sentence structure.
    """
    sents    = _sents(scene.narration or "")
    teacher  = (scene.visual or {}).get("teacher_id") or (scene.visual or {}).get("adaptive_teacher") or "guide"
    style    = (scene.visual or {}).get("adaptive_learning_style") or (scene.visual or {}).get("learning_style") or "visual"
    title_lc = (scene.title or "").lower()
    narr_lc  = (scene.narration or "").lower()

    # Independent task scene — keep the task card
    if re.search(r"\b(attempt|independent task|your turn)\b", title_lc + " " + narr_lc, re.I):
        deliverable = scene.visual.get("deliverable") or _first(scene.narration)
        task_rows = [
            deliverable[:160],
            "Try the task on your own first.",
            "Add at least one check that proves it works.",
            "Write a short reflection: what changed, what failed, how you fixed it.",
        ]
        return _timed([
            {"win": "lb",
             "card": {"k": "task", "t": "Independent task", "r": task_rows},
             "say": sents[0] if sents else scene.narration, "show": 1},
            {"say": " ".join(sents[1:3]) or "", "show": "all"},
        ], scene.narration)

    if not sents:
        return _timed([
            {"win": "lb",
             "card": {"k": "rec", "t": "Recap", "r": _iconify([scene.narration[:160]])},
             "say": scene.narration, "show": "all"},
        ], scene.narration)

    # Decide card type: sum (checkmarks) for summary-labelled scenes, rec for recap
    is_summary = bool(re.search(
        r"\b(summary|what we covered|what you covered|today you learned|"
        r"key points|in summary|you have learned|you now know)\b",
        title_lc + " " + narr_lc, re.I))
    card_key = "sum" if is_summary else "rec"

    # Build S6 recap items — one per sentence, with emoji icon
    ICONS = ["🌐", "📁", "🖥️", "✅", "🎯", "💡", "⚡", "🔑"]
    items = []
    for i, sent in enumerate(sents[:8]):
        # Split sentence into headline + sub-note at the semicolon or em-dash
        m = re.split(r"[;—–]", sent, maxsplit=1)
        text = m[0].strip()
        sub  = m[1].strip() if len(m) > 1 else ""
        items.append({"icon": ICONS[i % len(ICONS)], "text": text, "sub": sub})

    # Teacher-voiced recap say — each teacher closes a lesson differently
    def _recap_say(text: str, sub: str, t: str, is_last: bool) -> str:
        body = text + (". " + sub if sub else "")
        if t == "guide":
            return body
        elif t == "mapper":
            return f"{body} This connects to everything else in the course."
        elif t == "challenger":
            return f"{body} Can you explain this without looking at the notes?"
        elif t == "coach":
            return body  # brief — no additions
        elif t == "storyteller":
            if is_last:
                return f"{body} That is what you built today."
            return body
        return body

    # One item per beat
    result = []
    for i, item in enumerate(items):
        is_last = i == len(items) - 1
        say_text = _recap_say(item["text"], item["sub"], teacher, is_last)
        result.append({
            "recap": {
                "title": scene.title or ("Summary" if card_key == "sum" else "What you built today"),
                "items": items,
                "beat": i,
                "teacher": teacher,
                "style": style,
                "card_key": card_key,   # sum = checkmarks, rec = recap bullets
            },
            "say": say_text,
            "w": _tts_ms(say_text),
        })
    return result


def _steps_glossary(scene) -> list:
    """def card — short definition, one concept per scene. Icon-prefixed rows."""
    visual = scene.visual or {}
    cn     = (visual.get("concept_name") or scene.title
              ).replace("Glossary: ", "").replace("Quick recall: ", "")
    defn   = visual.get("definition") or scene.narration or ""
    sents  = _sents(defn)
    rows   = _iconify(sents[:3] or [defn[:160]])
    return _timed([
        {"win": "lb", "card": {"k": "def", "t": cn, "r": rows},
         "say": scene.narration, "show": "all"},
    ], scene.narration)


def _steps_fallback(scene) -> list:
    """def card fallback — always produces a valid, renderable step. Icon-rich."""
    rows = _iconify(_rows(scene.narration or scene.title or ""))
    return _timed([
        {"win": "lb",
         "card": {"k": "def", "t": scene.title or "Lesson", "r": rows},
         "say": scene.narration, "show": "all"},
    ], scene.narration)
