"""Desktop step generator – complete design dispatcher for lesson_studio.html.

Maps every scene role + content to the native teaching renderer, with an
explicit bridge to all 198 v28 Studio templates.
All text fields are filled from scene data; nothing is left blank.

The v28 inventory is stored in ``aivideo/designs_v28/studio_library.json``.
Use ``scene.visual["template_id"]`` when a scene should use one of those
editable page layouts; otherwise the role renderer below supplies its native
animated card, code, browser, diagram, or tool-window visual.

LEGACY NATIVE INVENTORY (grouped as the renderer organises it)
══════════════════════════════════════════════════════════
INTRO & TITLES  (intro_slide types – set on scene.visual["intro_slide"])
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
  sum    Summary with checkmarks  (NOTE: sum ≠ rec – sum has ✓, rec has running recap)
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
  Document: win:"doc"  (plain prose, type/paste like Word – not used for auto-gen)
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
import html
import json
import re

# Module-level imports from design_stage so every function (including
# _steps_guided, _shell_commands) can call them without a local import.
from .design_stage import (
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
        total += len(out or []) * 260 + 400    # output lines (silent commands use None)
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
    Never truncates – always wraps completely.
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


def _shell_commands(code, language="bash"):
    """Return [[cmd, [output_line, ...]], ...] from a shell code block.
    Track created files so ls/dir output agrees with touch/New-Item.
    E7:  Always return something visible so the terminal animates."""
    created_files = []  # Only list files created by commands in this script.
    created_directories = set()
    current_directory = ""
    known_empty_directory = False
    out = []
    for line in (code or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            import shlex
            parts = shlex.split(line, posix=str(language).casefold() not in {"powershell", "ps", "ps1"})
        except ValueError:
            parts = line.split()
        parts = [part.strip("\"'") for part in parts]
        verb = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []

        if verb == "echo":
            m = re.search(r'echo\s+["\']?([^"\']+)["\']?', line, re.I)
            o = [m.group(1)] if m else ["+done"]
        elif verb == "touch":
            created_files.extend(arg for arg in args if arg not in created_files)
            o = []  # silence = success
        elif verb in ("new-item", "ni"):
            item_type = ""
            paths = []
            i = 0
            while i < len(args):
                arg = args[i]
                lowered = arg.casefold()
                if lowered in ("-itemtype", "-type") and i + 1 < len(args):
                    item_type = args[i + 1].casefold()
                    i += 2
                    continue
                if lowered in ("-path", "-name") and i + 1 < len(args):
                    paths.extend(args[i + 1].split(","))
                    i += 2
                    continue
                if lowered.startswith("-"):
                    i += 1
                    continue
                if lowered not in {"file", "directory", "dir"}:
                    paths.extend(arg.split(","))
                i += 1
            paths = [path.strip().strip("\"'") for path in paths if path.strip()]
            if item_type in {"directory", "dir"}:
                created_directories.update(paths)
                known_empty_directory = True
                o = []
            else:
                created_files.extend(path for path in paths if path not in created_files)
                o = list(paths)
        elif verb in ("ls", "dir", "get-childitem"):
            # Show a listing only when this sequence created the directory
            # and its complete contents are known from visible commands.
            o = sorted(created_files) if known_empty_directory and created_files else []
        elif verb in ("mkdir", "md"):
            created_directories.update(arg for arg in args if not arg.startswith("-"))
            known_empty_directory = True
            o = []  # silence = success
        elif verb in ("cd", "set-location", "sl"):
            current_directory = " ".join(args).strip()
            known_empty_directory = current_directory in created_directories
            o = []  # silence = success; prompt updates visually
        elif verb in ("pwd", "get-location"):
            # The real absolute path depends on where the learner saved the
            # project; never invent a machine-specific path in the capture.
            o = []
        elif verb in ("cp", "mv", "rm", "remove-item", "copy-item", "move-item"):
            o = []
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
    if lang in ("powershell", "windows powershell", "pwsh", "ps1"): return "ps"
    if lang in ("cmd", "bat", "command prompt"):                    return "cmd"
    if lang in ("python", "py"):      return "py"
    return "bash"


def _is_shell(language, code):
    SHELL = {"bash", "sh", "shell", "zsh", "terminal", "cmd", "powershell", "ps1"}
    if (language or "").lower() in SHELL:
        return True
    return bool(re.search(r"\b(mkdir|touch|cd\b|pwd\b|ls\b|npm|git\b)\b", code or ""))


_SCENE_SHELL_VERBS = {
    "mkdir", "md", "cd", "set-location", "sl", "pwd", "get-location",
    "ls", "dir", "get-childitem", "touch", "new-item", "ni", "echo",
    "cat", "type", "rm", "remove-item", "cp", "copy-item", "mv",
    "move-item", "python", "python3", "node", "npm", "npx", "git",
    "pip", "pip3", "curl", "grep", "find", "clear", "whoami", "chmod",
}


def _scene_terminal_steps(scene):
    """Route explicitly demonstrated shell work to the simulated terminal UI.

    Manuscript scenes often arrive as a guided-practice template or a lesson
    card whose prose contains the exact command.  Those are content sources,
    not a reason to render the command as prose.  This adapter only promotes
    recognized commands that are present in authored fields or code spans.
    """
    visual = getattr(scene, "visual", {}) or {}
    if not isinstance(visual, dict):
        return None

    sources = []
    row_text = []
    explicit_run = visual.get("terminal_run")
    language = str(visual.get("language") or visual.get("demo_language")
                   or visual.get("shell") or "bash")
    for heading in visual.get("panel_headings", []) or []:
        match = re.match(
            r"\s*(windows powershell|command prompt|powershell|pwsh|bash|sh|zsh|cmd)\b",
            str(heading), re.I,
        )
        if match:
            language = match.group(1).casefold()
            break

    for key in ("terminal_command", "terminal_commands", "command", "command_line",
                "commands", "code", "source_code", "example_code", "starter_code"):
        value = visual.get(key)
        if isinstance(value, str) and value.strip():
            sources.append(value)
        elif isinstance(value, list) and all(isinstance(item, str) for item in value):
            sources.append("\n".join(value))
    panels = visual.get("panels")
    if isinstance(panels, list):
        sources.extend(str(value) for value in panels if isinstance(value, str) and value.strip())
    if isinstance(explicit_run, list):
        sources.extend(str(pair[0]) for pair in explicit_run
                       if isinstance(pair, (list, tuple)) and pair and str(pair[0]).strip())

    # Authored command demonstrations keep the executable line in frame-level
    # panels; inspect those panels so the terminal can reproduce the exact
    # command instead of falling back to a generic lesson card.
    for frame in visual.get("_frames", []) or []:
        if not isinstance(frame, dict):
            continue
        for heading in frame.get("panel_headings", []) or []:
            match = re.match(
                r"\s*(windows powershell|command prompt|powershell|pwsh|bash|sh|zsh|cmd)\b",
                str(heading), re.I,
            )
            if match:
                language = match.group(1).casefold()
                break
        for key in ("terminal_command", "terminal_commands", "command", "command_line",
                    "commands", "code", "source_code", "panels"):
            value = frame.get(key)
            if isinstance(value, str) and value.strip():
                sources.append(value)
            elif isinstance(value, list):
                sources.extend(str(item) for item in value
                               if isinstance(item, str) and item.strip())
        row_text.extend(str(value) for value in frame.get("labels", []) if value)

    for key in ("template_data", "template_data_overrides"):
        data = visual.get(key)
        if isinstance(data, dict):
            language = str(data.get("language") or data.get("shell") or language)
            for field in ("src", "script", "commands", "command"):
                value = data.get(field)
                if isinstance(value, str) and value.strip():
                    sources.append(value)

    for step in visual.get("desktop_steps", []) or []:
        if not isinstance(step, dict):
            continue
        if step.get("tm"):
            language = str(step["tm"])
        data = step.get("data")
        if isinstance(data, dict):
            language = str(data.get("language") or data.get("shell") or language)
            for field in ("src", "script", "commands", "command"):
                value = data.get(field)
                if isinstance(value, str) and value.strip():
                    sources.append(value)
            for field in ("html", "say"):
                if isinstance(data.get(field), str):
                    row_text.append(re.sub(r"<[^>]+>", " ", data[field]))
        card = step.get("card")
        if isinstance(card, dict):
            row_text.append(str(card.get("t") or ""))
            row_text.extend(str(row) for row in card.get("r", []) if row)

    # Older authored guided plans keep the checklist outside desktop_steps.
    row_text.extend(str(value) for value in (visual.get("_all_steps") or []) if value)
    narration = str(getattr(scene, "narration", "") or "")
    all_text = "\n".join([narration, *row_text, *sources])
    extensions = r"[A-Za-z0-9_.-]+\.(?:html?|css|scss|js|jsx|ts|tsx|py|json|md|sql|ya?ml|toml|sh|txt)"

    def normalize_command(value):
        line = str(value or "").strip().strip("`\"'")
        line = re.sub(r"^(?:\$\s*|PS\s+[^>]+>\s*|\w+@\w+:[^$]*\$\s*)", "", line)
        line = re.sub(r"^(?:\d+[.)]\s*)", "", line).strip()
        if not line:
            return ""
        verb = re.split(r"\s+", line, maxsplit=1)[0].casefold()
        return line if verb in _SCENE_SHELL_VERBS else ""

    commands = []
    # Full command lines in authored source fields take priority.
    for source in sources:
        for line in source.splitlines():
            command = normalize_command(line)
            if command and command not in commands:
                commands.append(command)

    # Otherwise recover only explicitly formatted or explicitly instructed
    # commands from the scene's own visible card copy.
    if not commands:
        file_names = list(dict.fromkeys(re.findall(extensions, all_text, re.I)))
        for row in row_text:
            code_spans = re.findall(r"`([^`]+)`", row)
            for span in code_spans:
                command = normalize_command(span)
                if command:
                    commands.append(command)
                    continue
                verb = span.strip().casefold()
                target = ""
                if verb in {"mkdir", "md", "cd", "set-location", "sl"}:
                    other_spans = [item.strip() for item in code_spans
                                   if item.strip().casefold() != verb]
                    target = next((item for item in other_spans
                                   if re.fullmatch(r"[A-Za-z0-9_.-]+", item)), "")
                    if not target:
                        if verb in {"mkdir", "md"}:
                            match = re.search(r"creates? (?:the )?folder\s+([A-Za-z0-9_.-]+)",
                                              row, re.I)
                        else:
                            match = re.search(r"moves? .{0,60}? into\s+([A-Za-z0-9_.-]+)",
                                              row, re.I)
                        target = match.group(1).strip("`.,;:") if match else ""
                    if target:
                        commands.append(f"{verb} {target}")
                elif verb == "touch" and file_names:
                    commands.append("touch " + " ".join(file_names))
                elif verb in {"pwd", "ls", "dir", "get-childitem"} and re.search(
                        r"\b(?:run|enter|type|execute)\b", row, re.I):
                    commands.append(verb)
            # Some manuscripts display the complete command without backticks.
            for match in re.finditer(
                    r"(?:^|\$\s*)(mkdir|md|cd|pwd|ls|touch|new-item|ni|npm|git|python3?)"
                    r"\s+([^\n.;]+)", row, re.I):
                command = normalize_command(match.group(1) + " " + match.group(2))
                if command:
                    commands.append(command)
        commands = list(dict.fromkeys(commands))

    if not commands and re.match(r"\s*command:", str(getattr(scene, "title", "")), re.I):
        command = normalize_command(re.sub(r"(?i)^\s*command:\s*", "", scene.title))
        if command:
            commands = [command]
    if not commands:
        return None

    # An authored run payload is already authoritative; preserve it exactly.
    if isinstance(explicit_run, list) and explicit_run:
        run_pairs = explicit_run
        commands = [str(pair[0]) for pair in explicit_run
                    if isinstance(pair, (list, tuple)) and pair]
    else:
        computed = _shell_commands("\n".join(commands), language=language)
        run_pairs = []
        simulated = {"mkdir", "md", "cd", "set-location", "sl", "pwd",
                     "get-location", "ls", "dir", "touch"}
        for command, output in computed:
            verb = command.split(None, 1)[0].casefold()
            run_pairs.append([command, None if verb in simulated else output])

    context = visual.get("terminal_context")
    if not isinstance(context, dict):
        lesson_context = visual.get("lesson_context") or {}
        lesson_context = lesson_context if isinstance(lesson_context, dict) else {}
        project = str(lesson_context.get("project") or "").strip()
        if not project:
            for command in commands:
                if command.split(None, 1)[0].casefold() in {"mkdir", "md", "cd"}:
                    args = command.split(None, 1)
                    if len(args) > 1:
                        project = args[1].strip().strip("\"'").split()[0]
                        break
        if not project:
            match = re.search(r"\b([A-Za-z][A-Za-z0-9_.-]*(?:site|project|app))\b",
                              all_text, re.I)
            project = match.group(1) if match else ""
        lesson_files = lesson_context.get("files") or []
        if isinstance(lesson_files, str):
            lesson_files = [item.strip() for item in lesson_files.splitlines() if item.strip()]
        files = list(dict.fromkeys(str(item).strip() for item in lesson_files if str(item).strip()))
        if not files:
            files = list(dict.fromkeys(re.findall(extensions, all_text, re.I)))
        verbs = [command.split(None, 1)[0].casefold() for command in commands]
        creates_folder = any(verb in {"mkdir", "md"} for verb in verbs)
        changes_folder = any(verb in {"cd", "set-location", "sl"} for verb in verbs)
        working_folder = any(verb in {"touch", "pwd", "ls", "dir", "get-childitem"}
                             for verb in verbs)
        directories = [project] if project and (changes_folder or working_folder) and not creates_folder else []
        cwd = [project] if project and working_folder and not changes_folder and not creates_folder else []
        if "touch" in verbs:
            files = []
        elif not any(verb in {"ls", "pwd", "dir", "get-childitem"} for verb in verbs):
            files = []
        context = {"cwd": cwd, "directories": directories, "files": files}

    # Align voice beats with the command named in each sentence.  Introductory
    # and follow-up sentences remain on the same terminal scene.
    sentences = _sents(narration)
    command_says = [[] for _ in commands]
    pre, post = [], []
    matched = False
    for sentence in sentences:
        found = None
        for index, command in enumerate(commands):
            verb = re.escape(command.split(None, 1)[0])
            if re.search(rf"(?<![\w-]){verb}(?![\w-])", sentence, re.I):
                found = index
                break
        if found is not None:
            command_says[found].append(sentence)
            matched = True
        elif not matched:
            pre.append(sentence)
        else:
            post.append(sentence)
    if not matched and sentences and commands:
        command_says[0] = sentences
        pre, post = [], []

    tm = _tm_type(language)
    steps = []
    first_window = True
    if pre:
        steps.append({"win": "tm", "tm": tm, "context": context,
                      "say": " ".join(pre)})
        first_window = False
    for index, pair in enumerate(run_pairs):
        step = {"run": [pair], "say": " ".join(command_says[index]) if index < len(command_says) else ""}
        if first_window:
            step.update({"win": "tm", "tm": tm, "context": context})
            first_window = False
        steps.append(step)
    if post:
        steps.append({"say": " ".join(post)})
    return _timed(steps, narration)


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
    """Pick the right intro sub-type for a title/hook scene – uses ALL 5 types.

    Selection logic (richest match wins, in teaching-value order):
      1. intro-today    – objectives / "by the end" outcomes present
      2. intro-predict  – hook is a question (starts with what/how/why or ends ?)
      3. intro-words    – title splits into 2-4 short punchy concept words
      4. intro-picture  – narration names 2+ icon-able nouns (a journey)
      5. intro-course   – default opener with brand + code
    """
    n     = (scene.narration or "").lower()
    title = (scene.title or "").lower()
    visual = scene.visual or {}

    # V2: intro_override set by design_narration's lesson rotation wins first
    ov = visual.get("intro_override")
    # Prediction cards are not part of the lesson opening contract.
    if ov == "intro-predict":
        ov = "intro-course"
    if ov:
        return ov

    # 1. Objectives → intro-today (the strongest teaching opener)
    objectives = visual.get("learning_outcomes") or []
    if objectives and len(objectives) >= 2:
        return "intro-today"
    if "today you will" in n or "today we" in n or "by the end, you will" in n \
       or "by the end of today" in n or "you will be able" in n:
        return "intro-today"

    # Question-shaped openings use the lesson title; they do not ask the learner
    # to predict before the concept has been taught.

    # 2. Title lists 2-4 short concepts → intro-words (big words one by one)
    parts = [p.strip() for p in re.split(r"[,&/]", (scene.title or "")) if p.strip()]
    if 2 <= len(parts) <= 4 and all(len(p.split()) <= 3 for p in parts):
        return "intro-words"

    # 3. Journey narration – 2+ icon-able nouns → intro-picture (words+pics)
    icon_nouns = [k for k, pat in _ICON_WORDS
                  if pat.search((scene.narration or "") + " " + (scene.title or ""))]
    if len(icon_nouns) >= 3:
        return "intro-words-pics"

    # 4. Single punchy concept statement (not a greeting) → intro-words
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
        # 2. Try the pack directly – coordinate_plan puts concepts in visual
        if not outcomes:
            outcomes = visual.get("intro_words") or []
        # 3. Extract from narration – sentences with action verbs
        if not outcomes:
            outcomes = [s for s in sents if re.search(
                r"\b(explain|create|use|build|write|run|inspect|produce|"
                r"refactor|add|make|audit|deploy|connect|identify|confirm)\b",
                s, re.I)][:5]
        # 4. Fall back to first 4 sentences
        if not outcomes:
            outcomes = sents[:4]
        # 5. Absolute fallback – split title into action phrases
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
        # else split the title – keep short punchy fragments
        words = visual.get("intro_words") or visual.get("labels") or []
        if not words:
            # Split on & / , / spaces – keep short punchy fragments
            raw = re.split(r"[,&]", title)
            words = [w.strip().rstrip(".") + "." for w in raw if w.strip()][:5]
        if not words:
            words = title.split()[:4]
        base["type"]   = "intro-words"   # normalise both variants
        base["words"]  = [str(w) for w in words[:5]]
        base["footer"] = sents[-1] if sents else f"{len(words)} ideas. One lesson."

    elif itype in ("intro-picture", "intro-words-pics"):
        # Visual journey – prefer the concept-derived symbols from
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


# Generic whiteboard keyword routing is retired; authored or registered visuals only.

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

def _xt_match(concept_name):
    """Match the named scene subject against tool-window rules.
    Keywords with regex syntax are used as-is; plain keywords get \b boundaries.
    """
    combined = (concept_name or "").lower()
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
def _repair_blank_wb(steps, scene):
    """Preserve authored illustrations and replace empty boards safely.

    Older repairs guessed diagrams from narration keywords and filled them
    with invented values. A blank board now falls back to the scene's own
    explanation. An illustration must come from a matched registered design
    or explicit authored visual steps.
    """
    result = list(steps)
    has_board = any(step.get("win") == "wb" for step in result)
    has_illustration = any(step.get("bd") or step.get("svg") for step in result)
    if has_board and not has_illustration:
        return _steps_explain(scene)
    return result


# ── public entry point ────────────────────────────────────────────────────────

def desktop_steps(scene) -> list:
    # Preserve the actual scene visual. The previous wrapper converted a
    # canned classList.toggle board into a menu animation, even when the
    # lesson was demonstrating a different element or behaviour.
    return _desktop_steps(scene)


def _adaptive_visual_steps(scene):
    """Compile learner routes that the ordinary planner left generic.

    Adaptive hints are intentionally a fallback: explicit manuscript actions,
    registered designs, and native tool evidence still win.  This keeps the
    learner profile from replacing a real terminal/browser/editor scene with
    a decorative approximation.
    """
    visual = getattr(scene, "visual", {}) or {}
    route = visual.get("adaptive_visual_route")
    if route == "whiteboard":
        labels = [str(item).strip() for item in (getattr(scene, "bullets", []) or []) if str(item).strip()]
        if not labels:
            labels = [item.strip() for item in _sents(getattr(scene, "narration", "")) if item.strip()]
        labels = labels[:6] or [str(getattr(scene, "title", "") or "Key idea")]
        narration = str(getattr(scene, "narration", "") or "")
        return _timed([{
            "win": "wb",
            "clr": str(getattr(scene, "title", "") or "Concept map"),
            "bd": [["f", 180, labels, "#1F5FBF"]],
            "say": narration,
        }], narration)

    if route == "tool":
        terminal = _scene_terminal_steps(scene)
        if terminal:
            return terminal
        lines = [str(item).strip() for item in (getattr(scene, "bullets", []) or []) if str(item).strip()]
        if lines:
            narration = str(getattr(scene, "narration", "") or "")
            return _timed([{
                "win": "vs",
                "code": {"f": "lesson-notes.txt", "l": lines[:24]},
                "say": narration,
            }], narration)
    return None


def _apply_adaptive_design(scene, narration=None, title=None):
    """Translate legacy adaptive hints into native Studio steps.

    Older adaptive plans stamp ``adaptive_*`` keys without selecting a named
    route.  Keep those plans renderable by compiling the hints at the same
    boundary as the newer route-based adapter.
    """
    visual = getattr(scene, "visual", {}) or {}
    if not any(str(key).startswith("adaptive_") for key in visual):
        return None

    if visual.get("adaptive_visual_route"):
        return _adaptive_visual_steps(scene)

    if visual.get("adaptive_prefer_live_code"):
        commands = []
        for bullet in getattr(scene, "bullets", []) or []:
            match = re.match(
                r"\s*(mkdir|md|cd|pwd|ls|dir|touch|new-item|ni|npm|git|python3?|node)\b[^.;]*",
                str(bullet), re.I,
            )
            if match:
                command = match.group(0).strip()
                if command not in commands:
                    commands.append(command)
        if commands:
            had_command = "terminal_command" in visual
            previous = visual.get("terminal_command")
            visual["terminal_command"] = "\n".join(commands)
            try:
                steps = _scene_terminal_steps(scene)
            finally:
                if had_command:
                    visual["terminal_command"] = previous
                else:
                    visual.pop("terminal_command", None)
            if steps:
                return steps

    if visual.get("adaptive_prefer_diagram"):
        labels = [str(item).strip() for item in (getattr(scene, "bullets", []) or []) if str(item).strip()]
        if labels:
            return _timed([{
                "win": "wb",
                "clr": str(title or getattr(scene, "title", "") or "Concept map"),
                "bd": [["f", 180, labels[:6], "#1F5FBF"]],
                "say": str(narration or getattr(scene, "narration", "") or ""),
            }], str(narration or getattr(scene, "narration", "") or ""))

    if (visual.get("adaptive_background_simple") or
            (visual.get("adaptive_text_density") == "high" and visual.get("adaptive_show_annotations"))):
        return _steps_explain(scene)

    # Other stamped hints (for example accessibility or animation level) use
    # the ordinary explanation card while still remaining visibly adaptive.
    return _steps_explain(scene)


def _desktop_steps(scene) -> list:
    """Generate lesson_studio steps for one scene.

    Covers the native role renderer plus the explicitly selected v28 templates:
      5  intro types  (set on intro_slide, return [])
      17 card types   (lb:def/ex/demo/how/sum/fm/tb/cmp/q/hook/out/dw/gp/rec/task/dbg + qz)
      5  terminal/editor types (tm:bash/ps/cmd/py + vs)
      5  browser/devtools types (br static / br live + dt Elements/Console/Network)
      Authored and registered diagrams that match this scene's subject
      8  tool windows (xw: ed/exp/git/gh/val/tab/lh/dns)
      empty diagram boards fall back to the lesson's authored explanation
    """
    role      = getattr(scene, "teaching_role", "") or scene.visual.get("teaching_role", "")
    visual    = scene.visual or {}
    vtype     = visual.get("type", "")
    narration = scene.narration or ""
    title     = scene.title or ""
    cn        = visual.get("concept_name") or title

    # A command scene must render in the terminal, even when the manuscript
    # supplied it as an explanatory card or the guided-practice template.
    # Preserve explicitly selected v28 interfaces such as VS Code and browser
    # templates. A generic/native card lock does not override an authored shell
    # command: the command still belongs in the terminal UI.
    from .v28_designs import requested_template_id
    selected_template = requested_template_id(scene)
    if (role in {"worked_example", "guided_practice", "explain", "misconception", "debug"}
            and selected_template in (None, "lv-gp")):
        terminal_steps = _scene_terminal_steps(scene)
        if terminal_steps:
            visual["desktop_steps"] = terminal_steps
            return terminal_steps

    # Knowledge checks are authored as question/answer pairs in the lesson
    # plan.  Older plans also carry precomputed whiteboard steps, which can
    # override those pairs and leave a generic board or a narration-only
    # answer on screen.  Prefer the authored check and reveal the answer on
    # the same card after the think time.
    if role == "knowledge_check" and visual.get("knowledge_items"):
        steps = _steps_kc(scene)
        visual["desktop_steps"] = steps
        return steps

    # A learner profile may request a native diagram or hands-on tool route
    # for a planner-generated generic card.  Only use it before cached generic
    # cards and never over an authored/locked visual contract.
    if (visual.get("adaptive_visual_route")
            and not visual.get("desktop_steps_authoritative")
            and not visual.get("design_lock")
            and not visual.get("template_id")
            and not visual.get("html_workshop")):
        adaptive_steps = _adaptive_visual_steps(scene)
        if adaptive_steps:
            visual["desktop_steps"] = adaptive_steps
            return adaptive_steps

    if (not visual.get("desktop_steps_authoritative")
            and not visual.get("design_lock")
            and not visual.get("template_id")
            and not visual.get("html_workshop")):
        adaptive_steps = _apply_adaptive_design(scene, narration, title)
        if adaptive_steps:
            visual["desktop_steps"] = adaptive_steps
            return adaptive_steps

    # Explicit v28 routes use the editable Studio page contract.  The bridge
    # validates the ID and keeps the complete scene narration in the payload.
    from .v28_designs import requested_template_id, template_step_for_scene
    if requested_template_id(scene):
        explicit_data = visual.get("template_data") or visual.get("template_data_overrides") or {}
        suppress_heading = bool(visual.get("design_lock")) and "heading" not in explicit_data
        selected = template_step_for_scene(
            scene, data_overrides={"heading": ""} if suppress_heading else None
        )
        if selected:
            _align_scene_template_narration(selected, scene)
            return selected

    # An explicitly selected subject design is part of the authored lesson
    # contract. Resolve it before old precomputed cards so a generic cached
    # board cannot mask the requested visual.
    auto_design_id = visual.get("auto_design_id")
    explicit_design = any(
        visual.get(key) and not (auto_design_id and visual.get(key) == auto_design_id)
        for key in ("design_id", "dz_design")
    )
    if explicit_design and not visual.get("skip_design"):
        from .design_registry import resolve_scene_design
        named_design, _reason = resolve_scene_design(scene)
        if named_design:
            from .designs import steps_for_design
            named_steps = steps_for_design(named_design, scene=scene)
            if named_steps:
                return named_steps

    # These two lesson subjects have dedicated, purpose-built interfaces.
    # Route them before automatic registry suggestions or cached generic cards.
    browser_server_name = str(visual.get("concept_name") or title or "")
    if (role == "explain" and visual.get("design_lock") in (None, "browser-server")
            and re.search(r"\bbrowser\s*(?:/|and\s+)?\s*server\b|browser/server mental model",
                          browser_server_name, re.I)
            and re.search(r"\bHTTP request\b|\bbrowser.*server\b|\bURL.*browser\b"
                          r"|\brequest.*response\b|\bGET\s+/", narration, re.I)
            and not re.search(r"\b(?:404|500)\b", narration)):
        return _steps_explain(scene)

    vscode_name = " ".join((title, str(visual.get("concept_name") or "")))
    if (role == "explain" and visual.get("design_lock") in (None, "design-vscode")
            and re.search(r"\bvs\s*code\b|\bvisual studio code\b|\bcode editor interface\b",
                          vscode_name, re.I)
            and re.search(r"\binterface\b|\bexplorer\b|\beditor\b|\bterminal\b",
                          narration, re.I)):
        return _steps_explain(scene)

    # A manuscript-backed folder concept gets a real project tree. Route it
    # before auto_design_steps, whose older d-05 split card had empty fills and
    # mixed a filesystem explanation with terminal commands.
    folder_topic = " ".join((str(title), str(visual.get("concept_name") or "")))
    folder_context = visual.get("lesson_context") or {}
    if (role == "explain"
            and re.search(r"\bfolders?\s+and\s+files?\b|\bproject folder and files\b",
                          folder_topic, re.I)
            and isinstance(folder_context, dict)):
        project = str(folder_context.get("project") or "").strip()
        files = folder_context.get("files") or []
        if isinstance(files, str):
            files = [part.strip() for part in files.splitlines() if part.strip()]
        files = [str(item).strip() for item in files if str(item).strip()]
        if project and files:
            file_list = ", ".join(files[:-1]) + f", and {files[-1]}" if len(files) > 1 else files[0]
            folder_narration = "\n".join((
                "A project folder keeps related files together.",
                f"Here, {project} contains {file_list}.",
                "In a path, the folder name comes before the slash and the file name comes after it.",
            ))
            scene.narration = folder_narration
            visual["beat_phrases"] = [
                "A project folder is a named place",
                f"Here, {project} contains",
                "In a path, the folder name comes before the slash",
            ]
            from .v28_designs import template_step_for_scene
            folder_steps = template_step_for_scene(scene, "project-folder", {
                "project": project,
                "files": files,
                "target": files[0],
                "say": folder_narration,
            })
            if folder_steps:
                return folder_steps

    # Give generic or missing visual plans a subject-specific registered
    # design before they reach the lesson-board fallback. Authored concrete
    # editor, browser, terminal, and DevTools demonstrations stay intact.
    from .scene_visual_router import auto_design_steps
    designed = auto_design_steps(scene)
    if designed:
        return designed

    # Pre-computed steps from hand-crafted scenes take priority –
    # but repair any wb:clr steps that have no bd: primitive.
    if visual.get("desktop_steps"):
        raw = visual["desktop_steps"]
        if any(
            "des-split" in str((step.get("hero") or {}).get("c") or "")
            for step in raw if isinstance(step, dict)
        ):
            # Migrate saved split-screen hooks to one full-width lesson card.
            # Keep this scene's own script; never restore the template's sample
            # left/right content.
            from .v28_designs import template_step_for_scene
            migrated = template_step_for_scene(scene, "lv-concept", {
                "heading": "",
                "say": str(getattr(scene, "narration", "") or ""),
            })
            if migrated:
                visual["desktop_steps"] = migrated
                return migrated
        from .scene_visual_router import is_generic_card_plan
        generic_cards = is_generic_card_plan(raw)
        if generic_cards:
            # Board-only plans are content fallbacks, not finished visual
            # storyboards. Rebuild role-specific scenes from their authored
            # narration and evidence. Keep definition and task cards when no
            # more specific, evidence-backed treatment applies.
            has_subject_evidence = any(
                visual.get(key) not in (None, "", [], {})
                for key in (
                    "code", "source_code", "html", "html_source", "source",
                    "terminal_run", "terminal_command", "commands", "command",
                    "error_code", "fix_code", "corrected_code", "evidence",
                    "expected_output", "output", "files", "parts", "callouts",
                )
            )
            rebuild_card_plan = (
                getattr(scene, "kind", "") == "title"
                or role in {"hook", "guided_practice", "misconception", "debug", "recap"}
                or (role == "orientation" and visual.get("closing_kind") == "next_lesson")
                or (role in {"explain", "worked_example"} and has_subject_evidence)
            )
            # A design lock records a deliberate author choice, even when the
            # chosen page is a simple card. Honour that author intent.
            if visual.get("design_lock") or visual.get("skip_design"):
                rebuild_card_plan = False
            if not rebuild_card_plan:
                _align_scene_template_narration(raw, scene)
                return raw
        else:
            _align_scene_template_narration(raw, scene)
            if raw[0].get("hero") or any(s.get("svg") or "menuPhase" in s for s in raw):
                return raw
            fixed = _repair_blank_wb(raw, scene)
            if fixed is not raw:
                visual["desktop_steps"] = fixed
            return visual["desktop_steps"]

    # Title / intro scenes → set intro_slide type, return []
    if getattr(scene, "kind", "") == "title":
        return _steps_title(scene)

    # Browser/server scenes have a dedicated four-beat lesson design.  Route
    # them before source_actions(), whose generic concept lookup otherwise
    # collapses the whole request/response explanation into one static board.
    browser_server_name = str(visual.get("concept_name") or title or "")
    if (role == "explain" and visual.get("design_lock") in (None, "browser-server")
            and re.search(r"\bbrowser\s*(?:/|and\s+)?\s*server\b|browser/server mental model",
                          browser_server_name, re.I)
            and re.search(r"\bHTTP request\b|\bbrowser.*server\b|\bURL.*browser\b"
                          r"|\brequest.*response\b|\bGET\s+/", narration, re.I)
            and not re.search(r"\b(?:404|500)\b", narration)):
        return _steps_explain(scene)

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
        "debug":           _steps_debug,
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
    """Set intro_slide with all required fields and return [] – renderer handles the animation."""
    visual = scene.visual or {}
    itype  = _intro_type(scene)
    if not visual.get("intro_slide"):
        scene.visual["intro_slide"] = _build_intro_slide(scene, itype)
    else:
        slide = scene.visual["intro_slide"]
        existing_type = slide.get("type", itype)
        if existing_type == "intro-predict":
            existing_type = "intro-course"
            slide["type"] = existing_type
            slide.pop("instruction", None)
            slide.pop("question", None)
        full = _build_intro_slide(scene, existing_type)
        for k, v in full.items():
            slide.setdefault(k, v)

    # Build and return the hero step – it holds for the full TTS duration.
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
    - card reveal: w = tts_ms(say)  – the reveal IS the animation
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

        # wps: word-reveal speed for card rows – exact TTS pace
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
            # Card reveal or narration-only – hold exactly as long as TTS.
            # show="all" with no say = reveal continuation: use the minimum
            # readable hold so the frame sampler catches it, not a full TTS gap.
            s.setdefault("w", tts_w + gap)
        else:
            # No narration – brief pause to allow animation to register
            s.setdefault("w", max(STEP_GAP, 800))

        result.append(s)
    return result


# ── PAGES ─────────────────────────────────────────────────────────────────────

def _steps_hook(scene) -> list:
    """Show the lesson's actual outcome without a stock split-screen opener."""
    visual      = scene.visual or {}
    narration   = scene.narration or ""
    sents       = _sents(narration)
    deliverable = visual.get("deliverable") or _first(narration)

    rows = _iconify([
        f"**Deliverable:** {deliverable}",
        "Watch the whole lesson before attempting the task.",
    ])
    return _timed([
        {"win": "lb",
         "card": {"k": "hook", "t": scene.title, "r": rows},
         "say": scene.narration, "show": "all"},
    ], scene.narration)


def _steps_orientation(scene) -> list:
    """
    Orientation / overview – uses a 'how' card (numbered list), not the
    plain white document page, so it matches the lesson's visual style.
    The old Document design (win:"lb" doc:) looked like a Word file and
    jarred with every other scene – replaced with a card.
    """
    visual = scene.visual or {}
    if visual.get("closing_kind") == "next_lesson":
        title = str(visual.get("next_lesson_title") or "The next guided example").strip()
        goals = [str(g).strip() for g in (visual.get("next_lesson_bullets") or []) if str(g).strip()]
        if not goals:
            goals = []
        spoken = _spoken_groups(scene.narration or "", max(1, len(goals) + 1))
        return _video_template_action(
            scene,
            "lv-intro",
            {
                "title": "Coming up next",
                "heading": title,
                "summary": "This is what we will build on next. Keep today's work ready.",
                "goals": goals,
            },
            spoken,
        )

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
    """Legacy entry point retained for compatibility; prose is not tool output.

    Tool panels must be built from structured evidence by
    :func:`_build_authored_tool_html`.  Returning an empty panel here prevents
    old callers from inventing files, errors, network rows, or success states.
    """
    return ""

    # Historical implementation below is deliberately unreachable.  Keep it
    # temporarily for source history while all active call sites migrate.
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
        problem   = problem_m.group(0) + " – check the Problems panel" if problem_m \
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


def _build_authored_tool_html(key: str, visual: dict | None) -> str:
    """Render a tool panel only from structured, scene-authored evidence.

    Narration describes what the learner should hear; it is not tool output.
    Never turn prose into fabricated files, errors, scores, requests, commits,
    accessibility stops, or DevTools logs.
    """
    visual = visual if isinstance(visual, dict) else {}
    data = visual.get("tool_data")
    if not isinstance(data, dict):
        data = {}

    def row(value, cls=""):
        content = html.escape(str(value or "").strip())
        return f'<div class="xr {cls}">{content}</div>' if content else ""

    rendered = []
    rows = data.get("rows") or visual.get("tool_rows") or []
    if isinstance(rows, (list, tuple)):
        for item in rows[:12]:
            if isinstance(item, dict):
                label = str(item.get("label") or "").strip()
                value = str(item.get("text") or item.get("value") or "").strip()
                content = f"{label}: {value}" if label and value else label or value
                kind = str(item.get("kind") or "")
            else:
                content, kind = str(item).strip(), ""
            rendered.append(row(content, {"error": "xe", "success": "xk", "note": "xm"}.get(kind, "")))

    code = data.get("code") or visual.get("code") or visual.get("source_code")
    if isinstance(code, (list, tuple)):
        code = "\n".join(str(line) for line in code)
    if code:
        rendered.append('<pre class="xr" style="white-space:pre-wrap;font-family:monospace">'
                        + html.escape(str(code)) + "</pre>")

    if data.get("output"):
        rendered.append(row(data["output"], "xe" if data.get("output_kind") == "error" else "xk"))
    preview = data.get("preview")
    if isinstance(preview, (list, tuple)):
        preview = "\n".join(str(line) for line in preview)
    if preview:
        rendered.append(row(preview, "xg"))

    if key == "dt":
        logs = data.get("logs") or data.get("console_lines") or []
        if isinstance(logs, (list, tuple)):
            rendered.extend(row(line, "xe" if str(line).startswith("!") else "")
                            for line in logs[:8] if str(line).strip())
    elif key == "exp":
        files = data.get("files") or visual.get("files") or []
        if isinstance(files, str):
            files = files.splitlines()
        if isinstance(files, (list, tuple)):
            rendered.extend(row(file) for file in files[:12] if str(file).strip())

    return "".join(rendered)


def _steps_explain(scene) -> list:
    """
    Full v2 priority chain – 15 levels:

      0    Quick recall / glossary (fires first to avoid false diagram matches)
      0.1  design-vscode  – VS Code tour with reveal beats
      0a   Tool window (xw:ed/exp/git/gh/val/tab/lh/dns)
      0.5  form-card      – label|text rows for attribute/property lists
      0.6  icon-list      – icon|label|text for 3-5 enumerable items
      0b   browser-server – 4-beat animated SVG board
      4    design-paths   – annotated file-path tree (replaces wb:pt)
      5    pwd+ls         – terminal showing both commands
      6    Authored or registered subject illustration
      7    fm card        – formula/equation
      8    tb card        – tabular content
      8.5  document       – long prose (orientation scenes that land here)
      9    ex card        – narration that starts with an example
      9.5  design-countdown – timed challenge at end of guided practice
      10   def card       – default
    """
    visual    = scene.visual or {}
    cn        = visual.get("concept_name") or scene.title
    narration = scene.narration or ""
    sents     = _sents(narration)
    code      = visual.get("code") or ""
    language  = (visual.get("language") or "").lower()
    defn      = visual.get("definition") or narration
    browser_server_scene = (
        visual.get("design_lock") in (None, "browser-server")
        and re.search(
            r"\bbrowser\s*(?:/|and\s+)?\s*server\b|browser/server mental model",
            str(cn or scene.title or ""), re.I,
        )
        and re.search(
            r"\bHTTP request\b|\bbrowser.*server\b|\bURL.*browser\b"
            r"|\brequest.*response\b|\bGET\s+/",
            narration, re.I,
        )
        and not re.search(r"\b(?:404|500)\b", narration)
    )
    vscode_topic = " ".join((str(scene.title or ""), str(visual.get("concept_name") or "")))
    vscode_evidence = (
        visual.get("tool_workflow") == "editor"
        or any(visual.get(key) for key in ("parts", "callouts", "files", "code",
                                           "source_code", "terminal"))
        or re.search(r"\b(?:vs\s*code|visual studio code)\s+interface\b",
                     vscode_topic, re.I)
    )
    vscode_scene = (
        visual.get("design_lock") in (None, "design-vscode")
        and re.search(r"\bvs\s*code\b|\bvisual studio code\b", vscode_topic, re.I)
        and vscode_evidence
    )

    # ── 0. QUICK RECALL / GLOSSARY ───────────────────────────────────────────
    if (re.match(r"Quick re(?:call|cap):", narration, re.I)
            and not (browser_server_scene or vscode_scene)):
        rows = _iconify(_def_rows(narration))
        return _timed([
            {"win": "lb", "card": {"k": "def", "t": cn, "r": rows},
             "say": sents[0] if sents else narration, "show": "all"},
        ], narration)

    # ── 0.1  design-vscode ───────────────────────────────────────────────────
    # Use the VS Code tour only when this scene is explicitly about VS Code
    # and carries interface evidence. A passing mention in the narration used
    # to summon a canned workspace into an unrelated concept scene.
    # design_lock: when the narration was shaped for another rich design,
    # honour that lock instead of matching on shared keywords.
    if vscode_scene:
        context = visual.get("lesson_context") or {}
        context_files = (context.get("files", [])
                         if isinstance(context, dict) else [])
        if isinstance(context_files, str):
            context_files = [name.strip() for name in context_files.splitlines()
                             if name.strip()]
        context_files = [str(name).strip() for name in context_files if str(name).strip()]
        context_project = (str(context.get("project") or "").strip()
                           if isinstance(context, dict) else "")
        if context_files and re.search(r"\binterface\b", vscode_topic, re.I):
            def _join_file_names(names):
                if len(names) == 1:
                    return names[0]
                if len(names) == 2:
                    return f"{names[0]} and {names[1]}"
                return ", ".join(names[:-1]) + f", and {names[-1]}"

            project_phrase = (f"the {context_project} folder" if context_project
                              else "the project folder")
            open_file = context_files[0]
            scene.narration = "\n".join([
                "Let's preview the workspace we are about to build.",
                "VS Code stands for Visual Studio Code, the editor we will use.",
                f"In the Explorer on the left, {project_phrase} will contain {_join_file_names(context_files[:5])}. We create these files in the terminal demonstration.",
                f"The {open_file} tab is selected as an example; each open file gets its own tab.",
                "The editor is where we write a file's contents. The integrated terminal below runs commands inside this project.",
            ])
            visual["beat_phrases"] = [
                "Let's preview the workspace",
                "VS Code stands for Visual Studio Code",
                "In the Explorer on the left",
                f"The {open_file} tab is selected",
                "The editor is where we write",
            ]
            narration = scene.narration
            sents = _sents(narration)
        # Extract EVERY region mention across the whole narration.  Each
        # unique region becomes one structured v28 callout.
        # (region table _REGION_ALIASES is at module level, shared with design_narration)
        seen, parts = set(), []
        for key, pat in _REGION_ALIASES:
            m = pat.search(narration)
            if m and key not in seen:
                seen.add(key)
                # Use a sentence-specific note only when it discusses one
                # region.  A sentence that names several regions would repeat
                # the same prose on every card, which is visually confusing.
                note = next((s[:140] for s in sents
                             if pat.search(s) and sum(bool(other.search(s))
                                                       for _, other in _REGION_ALIASES) == 1), None)
                parts.append((key, _REGION_LABELS[key], note or _REGION_NOTES[key]))
        # Show only regions this scene actually names. Filling out a standard
        # VS Code tour here made unrelated scenes display unmentioned panels.
        if not parts and not any(visual.get(key) for key in
                                 ("parts", "callouts", "files", "code", "source_code", "terminal")):
            parts = []
        label_text = " ".join(str(item) for item in (visual.get("labels") or []))
        label_project = re.search(r"\b(?:select|open)\s+([\w.-]+)\b", label_text, re.I)
        project = str(visual.get("project") or context_project or
                      (label_project.group(1) if label_project else "") or
                      _extract_project_name(narration, cn, fallback=""))
        filename_list = _extract_files(narration, cn) or context_files
        filename = str(visual.get("file") or (filename_list[0] if filename_list else ""))
        terminal_m = re.findall(r"\$\s+([\w./: -]+)", narration)
        terminal_lines = [f"$ {command.strip()}" for command in terminal_m[:4]]
        code_value = visual.get("code") or visual.get("source_code") or ""
        if isinstance(code_value, (list, tuple)):
            code_value = "\n".join(str(line) for line in code_value)
        files_value = visual.get("files")
        if isinstance(files_value, (list, tuple)):
            files_value = "\n".join(str(name) for name in files_value)
        if not files_value:
            files_value = "\n".join(([f"{project}/"] if project else []) +
                                      [f"  {name}" for name in filename_list[:5]])
        terminal_value = visual.get("terminal") or "\n".join(terminal_lines)
        explicit_parts = visual.get("parts") or visual.get("callouts")
        if explicit_parts:
            rendered_parts = explicit_parts
        elif parts:
            rendered_parts = [f"{label} | {key} | {note}" for key, label, note in parts[:6]]
        else:
            rendered_parts = [f"Step {index + 1} | editor | {str(value)}"
                              for index, value in enumerate(visual.get("labels") or [])]
        from .v28_designs import template_step_for_scene
        data_overrides = {
            "title": visual.get("vscode_title") or "Your VS Code workspace",
            "heading": "",
            "project": project,
            "file": filename,
            "files": files_value,
            "code": code_value,
            "terminal": terminal_value,
            "parts": rendered_parts,
        }
        return template_step_for_scene(scene, "design-vscode", data_overrides)

    # ── 0a. TOOL WINDOW ──────────────────────────────────────────────────────
    # design_lock: a locked rich design must not be stolen by a tool window
    # Only match tool windows when the concept_name (scene title) names the tool.
    # Narration-only matches are too broad – every web dev scene mentions browsers/consoles.
    xt_key = None
    if not visual.get("design_lock") and not browser_server_scene:
        # Only the named topic may select a tool window. A passing narration
        # mention used to pull an unrelated panel and example into this scene.
        xt_key = _xt_match(cn)
    if xt_key:
        tool_title = _XT_TITLES.get(xt_key, cn or scene.title)
        tool_html  = _build_authored_tool_html(xt_key, visual)
        if not tool_html:
            xt_key = None
    if xt_key:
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
    if visual.get("design_lock") in (None, "form-card") and not browser_server_scene:
        _pipe_rows = [l.strip() for l in narration.splitlines() if "|" in l and
                      len(l.split("|")) == 2]
        if len(_pipe_rows) >= 2 and not re.search(
                r"\bhtml\b.*\bcss\b|\bcss\b.*\bjs\b", narration, re.I):
            # Check the rows look like label|text (not table data)
            all_short_labels = all(
                len(r.split("|")[0].strip()) <= 30 for r in _pipe_rows
            )
            if all_short_labels:
                # TTS must not read the pipes – build spoken text from the rows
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
    browser_server_name = str(cn or scene.title or "")
    if browser_server_scene:
        # Keep the four visible phases and their spoken explanation together.
        # Scene-provided data wins; generic topic videos get neutral labels
        # instead of an unrelated portfolio, route, or success code.
        model_data = (visual.get("browser_server_data") or visual.get("template_data") or
                      visual.get("template_data_overrides") or {})
        if not isinstance(model_data, dict):
            model_data = {}
        url_m   = re.search(r"\bhttps?://[^\s,.;)]+", narration, re.I)
        url     = str(model_data.get("url") or visual.get("url") or
                      (url_m.group(0) if url_m else "Web address"))
        req_m   = re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\s+(/[\w./%-]*)", narration, re.I)
        res_m   = re.search(r"\b(200|201|301|404|500)\b", narration)
        req     = req_m.group(0) if req_m else str(model_data.get("req") or visual.get("request_label") or "HTTP request")
        req_path = req_m.group(2) if req_m else str(model_data.get("requested_path") or visual.get("requested_path") or "")
        res     = (res_m.group(0) + " response" if res_m else
                   str(model_data.get("res") or visual.get("response_label") or "HTTP response"))
        page = model_data.get("page") or visual.get("page") or []
        terminal = str(model_data.get("terminal") or visual.get("terminal") or "")
        # L001 teaches the browser/server exchange here and teaches local
        # project paths in its terminal sequence. Combining both models on this
        # diagram crowded the request/response path and made one scene carry
        # two different explanations.
        l001_browser_model = str(visual.get("lesson_id") or "").upper() == "L001"
        if l001_browser_model:
            terminal = ""
        work = str(model_data.get("work") or visual.get("server_action") or "")
        server_sentence = next((sentence for sentence in sents
                                if re.search(r"\bserver\b", sentence, re.I)
                                and not re.search(r"\bbrowser\b.*\bserver\b", sentence, re.I)
                                and re.search(r"\b(find|locat|search|file|path|stor|process)\w*\b",
                                              sentence, re.I)), "")
        if not terminal and not l001_browser_model and re.search(
                r"\bterminal\b.{0,80}\blocal path\b|\blocal path\b.{0,80}\bterminal\b",
                narration, re.I):
            terminal = "Local path"

        method_explanations = {
            "GET": "GET asks the server to retrieve that resource.",
            "POST": "POST sends data to the server for processing.",
            "PUT": "PUT asks the server to create or replace the addressed resource.",
            "PATCH": "PATCH asks the server to change part of a resource.",
            "DELETE": "DELETE asks the server to remove the addressed resource.",
        }
        request_detail = (
            f"The label reads {req}. "
            + method_explanations.get(req_m.group(1).upper(), "")
            if req_m else
            (f"The request label reads {req}." if req and req != "HTTP request" else "")
        )
        if req_path:
            server_detail = f"checks for the requested resource at {req_path}"
        elif server_sentence:
            server_detail = re.sub(r"^.*?\bserver\b\s*", "", server_sentence, flags=re.I).strip()
            server_detail = re.sub(
                r"\s+and\s+(?:sends?|returns?)\s+(?:it|the\s+file)\s+back\b.*$",
                "", server_detail, flags=re.I).strip().rstrip(".")
        else:
            server_detail = str(work or "locates the requested resource").strip().rstrip(".")
        if not server_detail:
            server_detail = "handles the request and locates the requested page"
        work_label = str(work or server_detail).strip().rstrip(".").capitalize()

        status_explanations = {
            "200": "200 OK means the request succeeded.",
            "201": "201 Created means the request succeeded and a resource was created.",
            "301": "301 means the resource has moved to a different address.",
            "404": "404 Not Found means the server could not find the requested resource.",
            "500": "500 means the server encountered an error while handling the request.",
        }
        response_detail = status_explanations.get(res_m.group(1), "") if res_m else ""
        response_label_detail = (
            f"The response label reads {res}." if res != "HTTP response"
            else "The green arrow carries the HTTP response."
        )
        explicit_page = model_data.get("page") or visual.get("page")
        page_detail = (
            f"The browser now displays {explicit_page[0]}."
            if isinstance(explicit_page, (list, tuple)) and explicit_page
            else "The browser uses the returned page content to display the result."
        )
        local_path_detail = (
            "The web address identifies a web resource; the local path in the terminal identifies a file or folder on this computer."
            if terminal else ""
        )
        url_detail = f"Here the address bar shows {url}." if url != "Web address" else ""
        path_explanation = (
            f"The requested resource is {req_path}."
            if req_path and not l001_browser_model else ""
        )
        response_parts = [
            "Now follow the green arrow back to the browser.",
            response_label_detail,
            response_detail,
            page_detail,
            "The request and response complete one round trip.",
            "" if l001_browser_model else local_path_detail,
        ]
        response_phrase = " ".join(part.strip() for part in response_parts if part and part.strip())
        spoken = "\n".join([
            f"The browser is the app you use to open websites; the server stores or serves the site's files. The address is a URL, or Uniform Resource Locator: the web address for a page. {url_detail}",
            f"Follow the amber arrow to the server. This is an HTTP request. HTTP stands for Hypertext Transfer Protocol, the rules for exchanging web messages. {request_detail}",
            f"At the server, the request identifies the resource. The server {server_detail.rstrip('.')}. {path_explanation}".strip(),
            response_phrase,
        ])
        # The visual beat labels and the narration describe the same four actions.
        scene.narration = "\n".join(spoken.splitlines())
        if l001_browser_model:
            # This is the web request/response model. The local filesystem
            # path is taught in its own later scene so the diagram stays clear.
            page = []
            terminal = ""
            scene.visual["beat_phrases"] = [
                "The browser is the app you use",
                "Follow the amber arrow",
                "At the server, the request",
                "Now follow the green arrow",
            ]
        from .v28_designs import template_step_for_scene
        return template_step_for_scene(scene, "browser-server", {
            "heading": "",
            "title": cn or "Browser/server mental model",
            "head": "How a page moves between browser and server",
            "client": "Browser",
            "server": "Server",
            "url": url,
            "req": req,
            "work": work_label.capitalize(),
            "resource": req_path or str(model_data.get("resource") or ""),
            "res": res,
            "terminal": terminal,
            "page": page,
            "say": spoken,
        })

    # ── 4. design-paths (annotated file-path tree) ───────────────────────────
    # Replaces wb:pt for file/folder/path explanations
    if visual.get("design_lock") in (None, "design-paths") and re.search(
            r"\bfolder\b.*\bfile\b|\bfile\b.*\bpath\b|\brelative\s+path\b"
            r"|\bproject.*structure\b|\bsrc=\b|\bhref=\b|\bfolder tree\b"
            r"|\bimport\s+path\b|\bmodule\s+path\b|\b\.\./\b|\bfrom\s+\.\b",
            narration, re.I) and \
       not re.search(r"\bexplorer\b|\bpwd\b|\bls\b", narration, re.I) and \
       visual.get("source_file") and visual.get("target_file") and \
       str(visual.get("source_file")) != str(visual.get("target_file")):
        # A path diagram asserts a relationship. Require that relationship in
        # lesson metadata instead of guessing source and target from mention order.
        here = str(visual["source_file"])
        target_file = str(visual["target_file"])
        files = list(dict.fromkeys([here, target_file, *_extract_files(narration, cn)]))
        attr_m  = re.search(r"\b(src|href|action|data)\b", narration, re.I)
        attr    = str(visual.get("attribute") or (attr_m.group(1) if attr_m else ""))
        project = str(visual.get("project") or _extract_project_name(narration, cn, fallback=""))
        # Build the tree only from names present in the lesson.
        tree_entries = [(project, True, 0, "", "")] if project else []
        for f in files[:6]:
            mark = "@" if f == here else (">" if f == target_file else "")
            note = "source file" if mark == "@" else \
                   "referenced file" if mark == ">" else ""
            tree_entries.append((f, False, 1, mark, note))
        from .v28_designs import template_step_for_scene
        tree_lines = [f"{project}/"] if project else []
        tree_lines.extend(
            f"{'  ' * depth}{mark + ' ' if mark else ''}{name}"
            f"{' | ' + note if note else ''}"
            for name, _folder, depth, mark, note in tree_entries[1:]
        )
        return template_step_for_scene(scene, "design-paths", {
            "heading": "",
            "title": cn or "Finding a file from another file",
            "tree": "\n".join(tree_lines),
            "attr": attr,
        })

    # ── 5. pwd + ls terminal ─────────────────────────────────────────────────
    # Generic whiteboard synthesis was retired. Registered designs are chosen
    # by the scene subject above; unmatched scenes use their authored visuals
    # and lesson-role renderer instead of invented labels or example data.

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
    # explain scenes – those get a def card instead.
    # (removed: orientation was causing explain scenes with 5+ sentences to
    # render as the plain white Word doc page – wrong for concept explanation)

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
        from .v28_designs import template_step_for_scene
        return template_step_for_scene(scene, "design-countdown", {
            "heading": "",
            "tag": "Your turn",
            "title": cn or "Try it yourself",
            "steps": hint_sents or sents[1:4],
            "seconds": 30,
            "answerLabel": "One way to do it",
            "answer": answer,
            "done": "Time is up",
        })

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
        cmds = _shell_commands(code, language=language)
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

    # Command scene: title is "Command: X" – terminal only
    # Review E2: command scenes must show the terminal, not a text card preamble
    if re.match(r"command:", scene.title, re.I):
        cmd_text = re.sub(r"(?i)^command:\s*", "", scene.title).strip()
        if cmd_text:
            lang = "ps" if cmd_text.split()[0].lower() in ("powershell","get-childitem","set-location") else "bash"
            cmds = _shell_commands(cmd_text, language=lang) or [[cmd_text, []]]
            terminal_step = {"win": "tm", "tm": lang, "say": narration,
                             "run": visual.get("terminal_run") or cmds}
            if isinstance(visual.get("terminal_context"), dict):
                terminal_step["context"] = visual["terminal_context"]
            return _timed([terminal_step], narration)

    # Narration-only demo card – no code present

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

    # A DevTools screen is shown only when this lesson supplies actual rows.
    # Narration alone is not evidence of console output or a network request.
    if re.search(r"\bdevtools\b|\belements\s+tab\b|\bnetwork\s+tab\b|\bconsole\s+tab\b",
                 cn + " " + narration, re.I):
        tool_html = _build_authored_tool_html("dt", visual)
        if tool_html:
            tool_data = visual.get("tool_data") or {}
            tab = str(tool_data.get("tab") or "Console") if isinstance(tool_data, dict) else "Console"
            return _timed([
                {"win": "xw", "tool": {"t": f"DevTools: {tab}", "h": tool_html},
                 "say": narration},
            ], narration)

    # Live browser (HTML/CSS)
    if language in ("html", "css") or re.search(r"\blive\s+preview\b", narration, re.I):
        if not code.strip():
            return _steps_fallback(scene)
        html_body = code
        return [
            {"win": "br",
             "br": {"u": "Lesson preview", "ti": str(visual.get("page_title") or cn or "Lesson preview"),
                    "live": 1, "w": 900, "h": html_body},
             "say": sents[0] if sents else narration},
            {"vw": [900, 600, 380], "say": " ".join(sents[1:3]) or ""},
        ]

    # Shell terminal
    if _is_shell(language, code):
        tm = _tm_type(language)
        cmds = _shell_commands(code, language=language)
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


def _spoken_groups(text, count):
    """Split authored narration into contiguous visual beats without loss."""
    sents = _sents(text)
    if not sents:
        return [str(text or "Take one small step, then check the result.").strip()]
    count = max(1, min(int(count or 1), len(sents)))
    groups = []
    for i in range(count):
        start = (i * len(sents)) // count
        end = ((i + 1) * len(sents)) // count
        if end <= start:
            end = start + 1
        groups.append(" ".join(sents[start:end]))
    return groups


def _align_scene_template_narration(steps, scene):
    """Spread one scene's narration across a template's reveal beats.

    The scene-design templates have their own visual timeline (hero plus
    numbered reveals).  Supplying the entire narration as one ``say`` line
    leaves the hero on screen while the voice plays, then reveals all labels
    together at the end.  Keep the authored wording intact, but divide it
    into the same number of contiguous narration beats.
    """
    if not isinstance(steps, list):
        return steps
    narration = str(getattr(scene, "narration", "") or "").strip()
    if not narration:
        return steps
    for step in steps:
        if not isinstance(step, dict):
            continue
        template_id = str(step.get("tpl") or "")
        if template_id == "design-vscode":
            data = dict(step.get("data") or {})
            parts = data.get("parts") or []
            part_count = len(parts) if isinstance(parts, list) else len(str(parts).splitlines())
            beat_count = 1 + max(1, part_count)
        elif template_id == "design-paths":
            beat_count = 5  # hero, route, current/target, path pieces, final path
        elif template_id == "design-countdown":
            beat_count = 3  # task, countdown, answer
        else:
            continue
        data = dict(step.get("data") or {})
        data["say"] = "\n".join(_spoken_groups(narration, beat_count))
        step["data"] = data
    return steps


def _video_template_action(scene, template_id, payload, spoken):
    """Build one editable v28 video-layout action.

    ``win`` is retained only for callers that inspect the legacy window
    contract.  The capture runtime expands the ``tpl`` action into the
    template's own animated beats.
    """
    from .v28_designs import template_step_for_scene

    overrides = {
        "json": json.dumps(payload, ensure_ascii=False),
        "say": "\n".join(spoken),
    }
    title = str(payload.get("title") or getattr(scene, "title", "") or "Lesson")

    def paragraph(label, text):
        label = html.escape(str(label or "").strip())
        text = html.escape(str(text or "").strip())
        return f"<p><strong>{label}:</strong> {text}</p>" if label else f"<p>{text}</p>"

    if template_id == "lv-intro":
        custom_html = str((getattr(scene, "visual", {}) or {}).get("template_data", {}).get("html") or "").strip()
        heading = str(payload.get("heading") or title).strip()
        summary = str(payload.get("summary") or "").strip()
        goals = [str(item).strip() for item in payload.get("goals", []) if str(item).strip()]
        body = [paragraph("Next lesson", heading)]
        if summary:
            body.append(paragraph("What we'll build on", summary))
        if goals:
            body.append(paragraph("We'll focus on", "; ".join(goals)))
        overrides.update({
            "title": title,
            "html": custom_html or "".join(body),
            "exh": "NEXT LESSON",
            "src": "\n".join(f"{index} | {goal}" for index, goal in enumerate(goals, 1)),
            "out": "",
            "fix": "",
        })
    elif template_id == "lv-recap":
        custom_html = str((getattr(scene, "visual", {}) or {}).get("template_data", {}).get("html") or "").strip()
        items = payload.get("items") or []
        points = []
        for item in items:
            if isinstance(item, dict):
                point = str(item.get("text") or "").strip()
                sub = str(item.get("sub") or "").strip()
            else:
                point, sub = str(item).strip(), ""
            if point:
                points.append(paragraph("", point + (f" {sub}" if sub else "")))
        overrides.update({
            "title": title,
            "html": custom_html or "".join(points),
            "exh": "TODAY'S KEY IDEAS",
            "src": "",
            "out": "",
            "fix": "",
        })
    elif template_id == "lv-dbg":
        stages = payload.get("stages") or []
        body = []
        for stage in stages:
            if isinstance(stage, dict):
                body.append(paragraph(stage.get("name", "Evidence"), stage.get("desc", "")))
        for item in payload.get("evidence") or []:
            body.append(paragraph("Evidence", item))
        visual = getattr(scene, "visual", {}) or {}
        source_code = (visual.get("error_code") or visual.get("source_code")
                       or visual.get("code") or "")
        fixed_code = visual.get("fix_code") or visual.get("corrected_code") or ""
        output = visual.get("output") or ""
        authored_exh = (visual.get("template_data") or {}).get("exh", "")
        example_heading = (authored_exh or
                           ("BROKEN EXAMPLE" if visual.get("error_code") else
                            "LESSON EXAMPLE" if source_code else "INVESTIGATION NOTES"))
        overrides.update({
            "title": title,
            "html": "".join(body) or paragraph("Debugging", scene.narration or ""),
            "exh": example_heading,
            "src": str(source_code),
            "out": str(output),
            "fix": str(fixed_code),
        })
    elif template_id == "lv-gp":
        phases = payload.get("steps") or []
        body = []
        examples = []
        for phase in phases:
            if not isinstance(phase, dict):
                continue
            label = str(phase.get("label") or "Step")
            hints = phase.get("hints") or {}
            text = str(hints.get("guide") or hints.get("coach") or "").strip()
            if text:
                body.append(paragraph(label, text))
            code = str(phase.get("code") or "").strip()
            if code:
                examples.append(code)
        example = str(payload.get("example") or "").strip()
        if not example and examples:
            example = examples[0]
        overrides.update({
            "title": title,
            "html": "".join(body) or paragraph("Your turn", scene.narration or ""),
            "exh": str(payload.get("example_label") or ("STEP EXAMPLE" if example else "GUIDED STEP")),
            "src": example,
            "out": "",
            "fix": "",
        })

    result = template_step_for_scene(scene, template_id, overrides) or []
    if result:
        result[0]["win"] = "lb"
    return result


def _steps_guided_video(scene) -> list:
    """Show the actual learner action and its lesson-specific example."""
    visual = scene.visual or {}
    all_steps = [str(value).strip() for value in (visual.get("_all_steps") or []) if str(value).strip()]
    step_num = int(visual.get("_step_num", 1) or 1)
    narration = scene.narration or ""
    spoken = _spoken_groups(narration, min(3, max(1, len(_sents(narration)))))
    current = all_steps[step_num - 1] if 0 < step_num <= len(all_steps) else (scene.title or "Complete this step")
    guided_examples = visual.get("guided_examples")
    example = str(
        visual.get("example_code") or visual.get("starter_code") or ""
    ).strip()
    if not example and isinstance(guided_examples, list):
        example = next((str(item).strip() for item in guided_examples if str(item).strip()), "")
    frames = visual.get("_frames") or []
    check_frame = next((frame for frame in reversed(frames)
                        if frame.get("_frame_label") == "step_check"), {})
    check_labels = check_frame.get("labels") or []
    phases = [{
        "label": current,
        "code": example,
        "hints": {
            "guide": narration,
            "coach": "",
            "challenger": str(check_labels[-1]) if check_labels else "",
        },
    }]
    payload = {
        "title": scene.title or f"Step {step_num}: {current}",
        "steps": phases,
        "example": example,
        "example_label": str(visual.get("example_label") or ""),
    }
    return _video_template_action(scene, "lv-gp", payload, spoken)


def _steps_guided(scene) -> list:
    """gp card ? checklist with progressive reveal and tick-off.
    When the step involves a terminal command, prepend a terminal window
    so the learner sees the environment they're working in.
    """
    # The old native gp card is a Word-like page and clips long authored
    # instructions.  The v28 video layout keeps the text and example visible.
    return _steps_guided_video(scene)


def _steps_guided_legacy(scene) -> list:
    """gp card – checklist with progressive reveal and tick-off.
    When the step involves a terminal command, prepend a terminal window
    so the learner sees the environment they're working in.
    """
    visual    = scene.visual or {}
    all_steps = visual.get("_all_steps") or []
    step_num  = visual.get("_step_num", 1)
    narration = scene.narration or ""
    sents     = _sents(narration)

    rows = []
    for i, s in enumerate(all_steps[:6]):
        step_text_clean = str(s).strip()
        # No hard truncation – let CSS word-wrap handle long lines
        rows.append(step_text_clean)
    if not rows:
        rows = _iconify(_rows(narration, max_rows=4))

    # If this step is a pure explanation (no terminal command verb, step 5+),
    # and the narration is different from the previous step's content,
    # use an 'out' card to break the visual repetition the QA detects.
    # Only match terminal verbs when they appear as commands (run X / type X),
    # not when they appear as concept mentions ("pwd matters because...").
    no_command = not re.search(
        r"\brun\s+(pwd|ls|mkdir|touch|cd)\b"
        r"|\btype\s+(pwd|ls|mkdir|touch|cd)\b"
        r"|\b(mkdir|touch)\s+\w"
        r"|\bcd\s+\w",
        narration, re.I)
    if step_num >= 5 and no_command and len(sents) >= 2:
        explain_rows = _iconify(sents[:4])
        step_title = scene.title.replace(f"Step {step_num}: ", "")[:45]
        return _timed([
            {"win": "lb",
             "card": {"k": "out", "t": f"Step {step_num}: {step_title}", "r": explain_rows},
             "say": sents[0] if sents else narration, "show": 1},
            {"say": " ".join(sents[1:3]), "show": "all"},
        ], narration)

    steps = []

    # A terminal transcript must come from explicit lesson code/commands.
    explicit_commands = visual.get("commands") or visual.get("code")
    explicit_language = str(visual.get("language") or "bash")
    if explicit_commands and _is_shell(explicit_language, str(explicit_commands)):
        commands = _shell_commands(str(explicit_commands), language=explicit_language)
        if commands:
            steps.append({"win": "tm", "tm": _tm_type(explicit_language),
                          "say": sents[0] if sents else narration,
                          "run": commands})

    # Checklist card – always present
    steps.append(
        {"win": "lb", "card": {"k": "gp", "t": f"Step {step_num}: guided practice", "r": rows},
         "say": (sents[1] if len(sents) > 1 and steps else sents[0] if sents else narration),
         "show": step_num}
    )
    if len(sents) > (2 if steps else 1):
        steps.append({"say": " ".join(sents[2:4] if steps else sents[1:3]), "show": "all"})
    if step_num > 1:
        steps.append({"tick": list(range(step_num - 1))})
    return _timed(steps, narration)


def _steps_kc(scene) -> list:
    """Show each question, leave it visible during think time, then reveal its answer."""
    visual = scene.visual or {}
    narration = scene.narration or ""
    sents = _sents(narration)
    labels = visual.get("labels") or []
    if visual.get("qz"):
        return _timed([{
            "win": "lb", "qz": visual["qz"],
            "say": "Take a moment to consider each question before its answer is revealed.",
        }], narration)

    items = visual.get("knowledge_items")
    if not isinstance(items, list) or not items:
        question = str(visual.get("question") or (labels[0] if labels else "")
                       or getattr(scene, "question", "")
                       or (sents[0] if sents else scene.title)).strip()
        options = [str(value).strip() for value in (visual.get("options") or labels[2:])
                   if str(value).strip()]
        authored_correct = next((value[1:].strip() for value in options
                                 if value.startswith("*")), "")
        answer = str(visual.get("answer") or (labels[1] if len(labels) > 1 else "")
                     or authored_correct or getattr(scene, "takeaway", "")
                     or " ".join(sents[1:])).strip()
        explanation = str(visual.get("explanation") or "").strip()
        if explanation and explanation not in answer:
            answer = (answer + " " + explanation).strip()
        items = [{"question": question, "answer": answer}]

    items = [
        {"question": str(item.get("question") or "").strip(),
         "answer": str(item.get("answer") or "").strip()}
        for item in items if isinstance(item, dict)
        if str(item.get("question") or "").strip()
    ][:4]
    if not items:
        return _timed([{"win": "lb", "card": {"k": "def", "t": scene.title,
                                                  "r": _iconify(sents[:3] or [narration])},
                       "say": narration, "show": "all"}], narration)

    def clean_prompt(value: str) -> str:
        # These prompts ask learners to point at details that are not shown
        # on the check card. Keep the actual concept question self-contained.
        value = re.sub(
            r"\s*(?:Point to|Name|Use)\s+(?:the part|one detail|the code|the tool|the result)\b.*$",
            "", value, flags=re.I,
        )
        return value.strip()

    steps = []
    spoken_beats = []
    for index, item in enumerate(items):
        question, answer = clean_prompt(item["question"]), item["answer"]
        question_say = question
        answer_say = f"Here's the key idea: {answer}" if answer else "Let's return to the example and check what it shows."
        spoken_beats.extend((question_say, answer_say))
        steps.extend((
            {
                "win": "lb",
                "card": {
                    "k": "q", "open": True,
                    "t": "Question",
                    "r": [question, answer or "Return to the example and explain what you can verify."],
                },
                "say": question_say,
                "show": 1,
            },
            {"pr": 4},
            {"say": answer_say, "show": "all"},
        ))

    # Keep the audio script and on-screen reveal beats identical. This avoids
    # playing leftover manuscript questions while the final answer stays up.
    if visual.get("knowledge_items"):
        scene.narration = " ".join(spoken_beats)
    return _timed(steps, narration or " ".join(spoken_beats))

def _steps_error_fix(scene) -> list:
    """cmp card – wrong version vs right version side by side."""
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
    """
    dw card  – Failure|Evidence|Fix|Retest (sequential field extraction)
    dbg card – 7-field debugging record
    """
    visual    = scene.visual or {}
    narration = scene.narration or ""
    # The native dw/dbg cards share the Word-like lesson-board surface.  Use
    # the dedicated animated debugging layout so evidence and the current
    # diagnosis stay readable beside the narration.
    spoken = _spoken_groups(narration, min(4, max(1, len(_sents(narration)))))
    evidence = visual.get("evidence") or []
    if isinstance(evidence, str):
        evidence = [evidence] if evidence.strip() else []
    evidence = [str(item).strip() for item in evidence if str(item).strip()]
    payload = {
        "title": scene.title or "Debugging",
        "stages": [
            {"name": "Observe", "desc": spoken[0] if spoken else "Name the symptom before changing anything."},
            {"name": "Gather evidence", "desc": spoken[1] if len(spoken) > 1 else "Inspect the evidence that can confirm the cause."},
            {"name": "Form one hypothesis", "desc": spoken[2] if len(spoken) > 2 else "Choose one explanation to test."},
            {"name": "Fix and retest", "desc": spoken[3] if len(spoken) > 3 else "Make one change, then run the original check again."},
        ],
        "evidence": evidence,
    }
    return _video_template_action(scene, "lv-dbg", payload, spoken)


def _steps_debug_legacy(scene) -> list:
    """Legacy dw/dbg renderer retained for old hand-built lesson packs."""
    visual    = scene.visual or {}
    narration = scene.narration or ""
    sents     = _sents(narration)

    # Sequential extraction: assign each sentence to the FIRST field it matches,
    # then mark it used so it can't appear in a later field.
    # This prevents the same sentence appearing under Failure, Evidence AND Fix.
    _FIELD_PATTERNS = [
        ("failure",  re.compile(r"\bfailure\b|\bnot listed\b|\bmissing\b|\bdoes not\b|\bwrong\b|\bsymptom\b|\bbroken\b|\berror\b|\bmistake\b|\bforget\b", re.I)),
        ("evidence", re.compile(r"\binspect\b|\bevidence\b|\bpwd\b|\bconsole\b|\bhypothes\b|\bconfirm\b|\brun\b.*\bls\b|\breveals\b", re.I)),
        ("fix",      re.compile(r"\bfix\b|\bchange\b|\bcorrect\b|\bre-test\b|\bverify\b|\bcd\b.*\binto\b|\bone\s+change\b|\bmove\b.*\bfiles\b|\bdelete\b.*\brecreate\b", re.I)),
    ]
    used = set()
    fields = {}
    for field_name, pat in _FIELD_PATTERNS:
        for i, s in enumerate(sents):
            if i not in used and pat.search(s):
                fields[field_name] = s
                used.add(i)
                break

    # Fallbacks for any field that didn't match
    remaining = [s for i, s in enumerate(sents) if i not in used]
    failure  = fields.get("failure",  remaining[0] if remaining else narration)
    evidence = fields.get("evidence", remaining[1] if len(remaining) > 1 else "Open the terminal or DevTools and inspect the output.")
    fix      = fields.get("fix",      remaining[-1] if remaining else "Make one change, then re-test.")

    dw_rows = [
        f"Failure|{failure.strip()}",
        f"Evidence|{evidence.strip()}",
        f"Fix|{fix.strip()}",
        "Retest|Run the original test again. Does it now work?",
    ]
    wrong_code = visual.get("error_code") or ""
    right_code = visual.get("fix_code")   or ""
    if wrong_code:
        dw_rows.append(f"```!{wrong_code}")
    if right_code:
        dw_rows.append(f"```+{right_code}")

    steps = [
        {"win": "lb", "card": {"k": "dw", "t": "Debug workflow", "r": dw_rows},
         "say": sents[0] if sents else narration, "show": 1},
        {"say": " ".join(sents[1:3]) or "", "show": 2},
        {"say": " ".join(sents[3:5]) or "", "show": "all"},
    ]

    # Terminal: reproduce failure live
    demo_code = visual.get("code") or ""
    if not demo_code:
        m = re.search(r"\brun\s+(\w[\w ./-]+)", failure, re.I)
        demo_code = m.group(1).strip() if m else ""
    if demo_code and _is_shell("bash", demo_code):
        cmds = _shell_commands(demo_code, language="bash")
        if cmds:
            steps.insert(0, {"win": "tm", "tm": "bash", "say": failure, "run": cmds[:2]})

    # dbg record card
    dbg_rows = [
        "**1** Observed symptom", "**2** Expected behaviour",
        "**3** Evidence inspected", "**4** Hypothesis",
        "**5** Single change made", "**6** Result after re-test",
        "**7** Regression check",
    ]
    steps.append({"win": "lb",
                  "card": {"k": "dbg", "t": "Debugging record", "r": dbg_rows},
                  "say": "Record the evidence that helped you find the cause.",
                  "show": "all"})
    return _timed(steps, narration)


def _steps_recap(scene) -> list:
    """
    rec/sum card  – recap or summary
    task card     – appended for independent-task scenes
    """
    visual   = scene.visual or {}
    sents    = _sents(scene.narration or "")
    rows     = _iconify(sents[:6] or [scene.narration[:160]])
    title_lc = (scene.title or "").lower()
    narr_lc  = (scene.narration or "").lower()

    # Dedicated closing boards keep their own v28 layouts.
    if visual.get("closing_kind") == "summary":
        points = [str(p).strip() for p in (visual.get("closing_summary_points") or []) if str(p).strip()]
        items = [{"text": p, "sub": ""} for p in points] or [
            {"text": "The main idea", "sub": "Say it in your own words."},
            {"text": "The worked example", "sub": "Remember the evidence you saw."},
        ]
        spoken = [str(line).strip() for line in (visual.get("closing_summary_beats") or [])
                  if str(line).strip()]
        if not spoken:
            spoken = [str(item["text"]) for item in items]
        return _video_template_action(
            scene,
            "lv-recap",
            {"title": scene.title or "What you covered today", "items": items},
            spoken,
        )

    card_key = "sum" if re.search(
        r"\b(summary|what we covered|what you covered|today you learned|"
        r"key points|in summary)\b",
        title_lc + " " + narr_lc, re.I) else "rec"

    # Scene 31 / independent task: use task card as primary, rec as secondary
    if re.search(r"\b(attempt|independent task|your turn)\b", title_lc + " " + narr_lc, re.I):
        # Keep the handoff learner-facing and visual. Show a side example only
        # when the manuscript supplied a real starter snippet for this task.
        task_phases = visual.get("task_phases") or []
        spoken = [str(value).strip() for value in (visual.get("task_spoken_beats") or [])
                  if str(value).strip()]
        if not spoken:
            spoken = _spoken_groups(scene.narration or "", 3)
        deliverable = str(scene.visual.get("deliverable") or _first(scene.narration)).strip()
        if task_phases and len(spoken) == len(task_phases):
            phases = [
                {
                    "label": str(phase.get("label") or f"Step {index + 1}"),
                    "code": str(phase.get("code") or ""),
                    "hints": {
                        "guide": spoken[index],
                        "coach": str(phase.get("coach") or ""),
                        "challenger": str(phase.get("challenger") or ""),
                    },
                }
                for index, phase in enumerate(task_phases)
                if isinstance(phase, dict)
            ]
        else:
            phases = [
                {
                    "label": "Plan the deliverable",
                    "code": "",
                    "hints": {
                        "guide": spoken[0] if spoken else deliverable,
                        "coach": "Read the deliverable once, then decide what evidence will prove each part.",
                        "challenger": deliverable,
                    },
                },
                {
                    "label": "Work from the starter",
                    "code": "",
                    "hints": {
                        "guide": spoken[1] if len(spoken) > 1 else "Use the starter project and your notes; do not copy the worked example.",
                        "coach": "Make the smallest change that moves your own project toward the deliverable.",
                        "challenger": "What changed, and why was that the right place to change it?",
                    },
                },
                {
                    "label": "Check and explain",
                    "code": "",
                    "hints": {
                        "guide": spoken[2] if len(spoken) > 2 else "Run the checks, then explain what changed and what your evidence shows.",
                        "coach": "Keep the solution closed until you have made and checked your own attempt.",
                        "challenger": "Can another learner reproduce your result from the evidence you recorded?",
                    },
                },
            ]
        return _video_template_action(
            scene,
            "lv-gp",
            {"title": "Independent task: attempt before solution", "steps": phases},
            spoken,
        )

    steps = [
        {"win": "lb",
         "card": {"k": card_key, "t": "Summary" if card_key == "sum" else "Recap", "r": rows},
         "say": scene.narration, "show": 1},
        {"say": " ".join(sents[1:3]) or "", "show": "all"},
    ]
    return _timed(steps, scene.narration)


def _steps_glossary(scene) -> list:
    """def card – short definition, one concept per scene. Icon-prefixed rows."""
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
    """def card fallback – always produces a valid, renderable step. Icon-rich."""
    rows = _iconify(_rows(scene.narration or scene.title or ""))
    return _timed([
        {"win": "lb",
         "card": {"k": "def", "t": scene.title or "Lesson", "r": rows},
         "say": scene.narration, "show": "all"},
    ], scene.narration)
