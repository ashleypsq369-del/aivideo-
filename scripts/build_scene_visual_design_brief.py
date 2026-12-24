"""Build a source-grounded visual specification for every lesson scene.

The scene plans are the factual source. This document describes the intended
production screen, including the real application surface and visible actions;
it does not treat an existing sparse frame as the design to copy.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "previews" / "all_130_lesson_frames"
PLAN_PATH = OUT / "lesson_plans.json"
BRIEF_PATH = OUT / "all_130_scene_visual_design_brief.md"
CURRICULUM_LESSONS: list[dict] = []

WINDOWS = {
    "tm": "Terminal",
    "vs": "VS Code editor",
    "br": "Browser",
    "dt": "Browser DevTools",
    "wb": "Lesson board diagram",
    "lb": "Lesson board",
    "xw": "Subject tool window",
}

TEMPLATE_NOTES = {
    "browser-server": "A browser window and a remote server. Show a labelled request moving to the server, the lookup named in the narration, then the response returning to the browser. Use the scene's URL and HTTP wording; keep a local folder out of this network exchange.",
    "design-vscode": "A recognizable VS Code workspace with Explorer, tabs, editor and integrated terminal. Focus only the region currently named. Keep the lesson's actual project and file names consistent across the workspace.",
    "project-folder": "A realistic File Explorer project view. Show the actual project folder and its files at the correct nesting depth; connect the path separators to the folder/file names being explained.",
    "tree": "A labelled document or project tree chosen from the source. Draw only parent/child relationships stated by the lesson. Keep declarations outside the element tree when the source says they are at document level.",
    "d-04": "An element anatomy view built from the exact source snippet: opening tag, attributes, content and closing tag. Animate a pointer or highlight to the spoken part while keeping the full example visible.",
    "live-lab": "A working editor and its live result in one coherent workspace. Type or change only the source line given by the lesson, then show its observable effect in the same project.",
    "d-19": "A source editor paired with the rendered page. Keep the same file and content in both states; reveal code first and the browser result when the narration describes it.",
    "lv-gp": "A guided task in the actual tool named by the action (terminal, editor, browser, or DevTools). Keep the task steps compact and visible beside the working surface; reveal one action and its evidence at a time.",
    "lv-dbg": "A debugging workspace showing the actual symptom, source evidence, one supported change, and the retest in the same application. Do not substitute a generic code sample or invent an error.",
    "lv-recap": "A recap built from this lesson's actual code, commands, results, or diagrams. Arrange those artifacts in lesson order and show the evidence that proves each takeaway.",
    "lv-intro": "A restrained preview of the next lesson's stated subject using its real first artifact. Connect it to today's work; do not add a quiz, generic title slide, or unrelated icon scene.",
}

DESIGN_DIR = ROOT / "aivideo" / "designs_v22"
DESIGN_REGISTRY = json.loads((DESIGN_DIR / "registry.json").read_text(encoding="utf-8"))
STUDIO_LIBRARY = json.loads((DESIGN_DIR / "studio_library.json").read_text(encoding="utf-8"))
DESIGN_ALIASES = DESIGN_REGISTRY.get("aliases", {})
LEGACY_BY_DESIGN = {value: key for key, value in DESIGN_ALIASES.items()}
REGISTRY_BY_DESIGN = {item.get("id"): item for item in DESIGN_REGISTRY.get("designs", [])}
LIBRARY_BY_DESIGN = {item.get("id"): item for item in STUDIO_LIBRARY.get("templates", [])}

DESIGN_VISUALS = {
    "arrays": "Show the authored array expression as indexed cells; reveal each value at its real zero-based index and point to the exact item accessed by the code.",
    "component-tree-and-rendered-ui": "Show the actual parent/child component tree beside its matching rendered interface. Highlight the component that owns the changed region and update only that region when the source says it re-renders.",
    "css-box-model": "Draw the selected element as nested content, padding, border, and margin bands. Use the lesson's exact dimensions and highlight each band as it is named; do not invent measurements.",
    "decision-fork-if-else-flowchart": "Use one decision diamond with the authored condition and two labelled true/false paths. Animate only the path supported by the lesson's example, then show its stated result.",
    "dns-lookup": "Show only authored DNS record types and supplied name/address values. If the source gives no literal domain or IP, explain the name-to-record-to-host relationship without a fake domain, fake address, or empty field.",
    "dom-tree-and-html-source": "Keep the actual HTML source and its matching DOM hierarchy tied together. Highlight the source line, locate the same node in the tree, and animate only the authored mutation or value change.",
    "events-and-listeners": "Show the actual browser control and the matching JavaScript event listener. At the spoken click/event cue, animate the event to the handler and update the stated before/after result.",
    "flexbox-axes": "Show the authored items inside one flex container with clearly marked main and cross axes. Apply only the stated direction and alignment/justification values; move items as those properties are explained.",
    "folder-tree-and-terminal": "Use the lesson's real project tree and path notation. Show a terminal only when this scene actually runs a command; for a path lesson, trace the authored href/src from the current file to its target without adding a fake command panel.",
    "git-commit-chain-and-push": "Show the authored commits as a chronological graph, the branch and HEAD pointer, then the same commits on the named remote after the exact push command.",
    "git-three-zones": "Show the same authored files moving among the working tree, staging area, and local repository. Animate only the stated add/commit action and use the lesson's real commit message.",
    "grid-lines-and-spans": "Draw the authored grid with numbered track lines, then place each named item between the specified lines. Highlight the exact span from the code; do not use arbitrary sample columns.",
    "http-request-and-response": "Show the actual client request with its method, path, and URL moving to the server; then show the authored status and response content returning to the same browser.",
    "loop-execution-cycle-with-exit": "Show the authored initialization, condition, body, and update in a loop cycle. Highlight each pass in order and take the exit path only when the source condition becomes false.",
    "objects": "Show the authored object literal as named properties and values, then point from each code access to the matching property. Do not invent additional fields or values.",
    "promise-traffic-light-and-async-await": "Show the actual asynchronous operation as pending until the authored result arrives; then show the fulfilled/rejected state and where `await` resumes. Never reveal completion before the narration's result cue.",
    "queryselector": "Show the exact selector in the authored JavaScript, the matching DOM element, and the stated before/after value. Make the selector-to-element match explicit; do not create a second example page.",
    "relative-file-path": "Use the actual project file tree to mark the current file and target resource. Trace the relative path from the current file to that target, then show the same path in its authored `href` or `src` attribute.",
    "tag-anatomy": "Show one exact HTML element at readable size. Label the opening tag, tag name, attribute name/value, content, and closing tag from the lesson's actual markup; reveal each label with its matching narration cue.",
    "transactions": "Show the exact authored SQL operations and transaction states. Add balances only when the source supplies them; otherwise show the actual account identifiers and transfer amount, and distinguish uncommitted changes from COMMIT or ROLLBACK without inventing values.",
    "variable-box-farm": "Show each authored variable name connected to its current value and type. Animate assignment/update in code order, keeping the previous and new values distinct when the lesson compares them.",
}

OPTIONAL_FRAGMENT_FIELDS = {
    # These slots belong to broader versions of the library designs. Hide them
    # when the lesson source does not teach those states or values.
    "grid-lines-and-spans": {"item_a_code", "item_b_code"},
    "queryselector": {"tag", "old"},
    "git-three-zones": {"file_2", "commit_msg"},
    "git-commit-chain-and-push": {"msg_1", "msg_2", "msg_3"},
    "dns-lookup": {"domain", "ip"},
    "transactions": {"a_bal", "b_bal"},
    "component-tree-and-rendered-ui": {"child_2", "grandchild"},
    "objects": {"age"},
    "folder-tree-and-terminal": {"pwd_path"},
    "arrays": {"code_4"},
}


def fragment_details(fragment: str, steps: list[dict], lesson: dict | None = None) -> tuple[str, list[str], dict[str, str]]:
    registry = REGISTRY_BY_DESIGN.get(fragment, {})
    library = LIBRARY_BY_DESIGN.get(fragment, {})
    legacy = clean(registry.get("legacy_id")) or LEGACY_BY_DESIGN.get(fragment, "")
    fields = [clean(field.get("key", "")).removeprefix("s_") for field in library.get("fields", []) if clean(field.get("key", "")) not in {"say", "s_say"}]
    if not fields:
        fields = list((registry.get("slots") or {}).keys())
    fills = fragment_fills(steps, fragment)
    if lesson:
        fills = derive_fragment_fills(fragment, lesson, steps, fills)
    missing = [field for field in fields if not fills.get(field)]
    missing = [field for field in missing if field not in OPTIONAL_FRAGMENT_FIELDS.get(fragment, set())]
    path = clean(registry.get("template_file"))
    if not path:
        path = clean(library.get("html_file"))
    css = clean(registry.get("style_file")) or clean(library.get("style_file"))
    library_name = clean(library.get("name")) or clean(registry.get("name")) or fragment
    source_files = [path] + ([css] if css else [])
    source_files = [f"aivideo/designs_v22/{item}" for item in source_files if item]
    label = f"`{fragment}`" + (f" (legacy `{legacy}`)" if legacy else "")
    summary = f"Design fragment {label} — {library_name}. Source: " + ", ".join(f"`{item}`" for item in source_files or ["design library entry"])
    if fills:
        summary += ". Source-bound fields: " + "; ".join(f"`{key}` = `{value}`" for key, value in fills.items())
    unused = [field for field in OPTIONAL_FRAGMENT_FIELDS.get(fragment, set()) if not fills.get(field)]
    if unused:
        summary += ". Hide unused template slots: " + ", ".join(f"`{key}`" for key in sorted(unused))
    if missing:
        summary += ". Blank fields in this scene plan: " + ", ".join(f"`{key}`" for key in missing) + "; populate only from the lesson source before rendering—never show empty slots or template-default examples as if they were taught"
    return summary, missing, fills

SHELL_VERBS = {
    "mkdir", "md", "cd", "pwd", "ls", "dir", "touch", "new-item", "ni",
    "get-childitem", "get-location", "set-location", "sl", "npm", "npx",
    "node", "python", "python3", "pip", "pip3", "git", "curl", "cat", "source",
    "type", "echo", "pytest", "uv", "clear", "whoami", "chmod",
}
FILE_RE = re.compile(
    r"(?<![\w./-])[A-Za-z0-9_-]+\.(?:html?|css|scss|js|jsx|ts|tsx|py|json|md|sql|ya?ml|toml|sh|txt)\b",
    re.I,
)


def clean(value: object) -> str:
    text = html.unescape(str(value or ""))
    text = text.replace("\r", "").strip()
    return text


def plain_html(value: object) -> str:
    if isinstance(value, (list, tuple)):
        return "\n".join(html.unescape(str(line)) for line in value if str(line).strip())
    # Strip actual markup before decoding entities so authored code such as
    # &lt;section&gt; remains visible as literal instructional text.
    text = str(value or "")
    # Preserve a word boundary when the authored hero uses inline emphasis
    # around a list number (for example, <em>1</em>Explain ...).
    text = re.sub(r"(?i)</(?:em|strong|b|i|span)\s*>", " ", text)
    text = re.sub(r"(?i)<br\s*/?>|</(?:p|li|div|h[1-6])\s*>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())


def source_language(label: object, source: str) -> str:
    hint = clean(label).casefold() + " " + source[:500].casefold()
    for token, language in (
        ("html", "HTML"), ("css", "CSS"), ("javascript", "JavaScript"),
        ("typescript", "TypeScript"), ("tsx", "TSX/React"), ("python", "Python"),
        ("yaml", "YAML"), ("sql", "SQL"), ("bash", "Bash"),
    ):
        if token in hint:
            return language
    if re.search(r"(?m)^\s*(?:from\s+\w+\s+import|def\s+\w+|print\()", source):
        return "Python"
    if re.search(r"(?m)^\s*(?:SELECT|INSERT|UPDATE|CREATE TABLE|BEGIN;|COMMIT;)", source, re.I):
        return "SQL"
    if re.search(r"(?m)^\s*(?:<(!DOCTYPE|/?[a-z][\w:-]*\b))", source, re.I):
        return "HTML"
    if re.search(r"(?m)^\s*(?:const|let|var|function|async function|export default|document\.)\b", source):
        return "JavaScript"
    if re.search(r"(?m)^\s*(?:on:|jobs:|steps:|runs-on:|name:)", source):
        return "YAML"
    if re.search(r"(?m)^\s*[.#][\w-]+\s*\{", source):
        return "CSS"
    return "source"


def scene_data(steps: list[dict]) -> dict:
    return next((step.get("data") for step in steps if isinstance(step.get("data"), dict)), {})


def structured_data(data: dict) -> dict:
    raw = clean(data.get("json"))
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return parsed
        except (json.JSONDecodeError, TypeError):
            pass
    return {}


def following_lesson(lesson: dict) -> dict | None:
    if not CURRICULUM_LESSONS:
        return None
    current = clean(lesson.get("lesson_id"))
    for index, item in enumerate(CURRICULUM_LESSONS):
        if clean(item.get("lesson_id")) == current and index + 1 < len(CURRICULUM_LESSONS):
            return CURRICULUM_LESSONS[index + 1]
    return None


def browser_page_summary(step: dict) -> tuple[str, str, str] | None:
    """Return authored tab/URL/visible-page facts from a packed browser step."""
    browser = step.get("br")
    if not isinstance(browser, dict):
        return None
    tab = clean(browser.get("ti"))
    url = clean(browser.get("u"))
    markup = clean(browser.get("h"))
    visible: list[str] = []
    for match in re.finditer(r"<(title|h[1-6]|p)\b[^>]*>(.*?)</\1\s*>", markup, re.I | re.S):
        label = match.group(1).casefold()
        text = plain_html(match.group(2))
        if text:
            visible.append(f"{label}: {text}")
    return tab, url, "; ".join(visible[:8])


def browser_scene_layout(title: str, steps: list[dict], narration: str = "") -> str:
    """Specify the real browser state and flag spoken labels that contradict it."""
    details = [(step, browser_page_summary(step)) for step in steps]
    details = [(step, detail) for step, detail in details if detail is not None]
    if not details:
        return "Show the real browser tab and page/result named by the scene. Use only the authored title, URL, content, and state; do not place a lesson board or unrelated code sample over the browser."

    descriptions: list[str] = []
    mismatches: list[str] = []
    narration_text = narration or " ".join(clean(step.get("say")) for step, _ in details)
    for step, detail in details:
        tab, url, visible = detail
        markup = clean((step.get("br") or {}).get("h"))
        section_headings = [plain_html(match.group(1)) for match in re.finditer(r"<h2\b[^>]*>(.*?)</h2\s*>", markup, re.I | re.S)]
        if tab:
            descriptions.append(f"tab title `{tab}`")
        if url:
            descriptions.append(f"address `{url}`")
        if visible:
            descriptions.append(f"rendered content {visible}")
        for spoken in re.findall(r"\b([A-Z][A-Za-z0-9&'-]*(?:\s+[A-Z][A-Za-z0-9&'-]*)?)\s+section\b", narration_text):
            spoken = spoken.strip()
            if spoken.casefold() in {"the", "this", "that", "same", "next", "current"}:
                continue
            if section_headings and not any(spoken.casefold() == heading.casefold() for heading in section_headings):
                mismatches.append(f"narration names the `{spoken}` section, but the authored section heading is `{', '.join(section_headings)}`")

    exact = "; ".join(dict.fromkeys(descriptions))
    note = (" Source consistency issue to resolve before rendering: " + "; ".join(dict.fromkeys(mismatches)) + "." if mismatches else "")
    return (f"Open one native browser window for `{title}`. Render the authored page exactly: {exact}. "
            "Keep the page as the main visual, point to the tab/title/content only when the narration names it, and do not add a second window, fake controls, or a lesson-board overlay." + note)


def first_teaching_artifact(lesson: dict) -> tuple[str, str] | None:
    for scene in lesson.get("scenes") or []:
        role = clean(scene.get("role")).casefold()
        title = clean(scene.get("title"))
        if role in {"hook", "orientation", "recap", "summary", "knowledge_check"} or re.search(r"coming up|next lesson", title, re.I):
            continue
        steps = flat_steps(scene)
        for step in steps:
            browser = browser_page_summary(step)
            if browser:
                return title, browser_scene_layout(title, steps, clean(scene.get("narration")))
        codes = collect_codes(steps)
        if codes:
            filename, lines = codes[0]
            return title, f"`{filename}`: " + " / ".join(lines[:8])
        fragments = authored_fragments(steps)
        if fragments:
            _, _, fills = fragment_details(fragments[0], steps, lesson)
            if fills:
                return title, "; ".join(f"`{key}` = `{value}`" for key, value in fills.items())
        data = scene_data(steps)
        source = clean(data.get("src"))
        if source:
            return title, source.replace("\n", " / ")
        figure_spec = figure_scene_spec(steps)
        if figure_spec:
            return title, figure_spec[1]
    return None


def is_attempt_scene(scene: dict, templates: list[str]) -> bool:
    role = clean(scene.get("role")).casefold()
    title = clean(scene.get("title"))
    return (role == "independent_practice" or
            ("lv-gp" in templates and re.search(r"independent task|attempt before solution", title, re.I) is not None))


def is_next_lesson_scene(scene: dict, templates: list[str]) -> bool:
    title = clean(scene.get("title"))
    return ("lv-intro" in templates or
            re.search(r"\b(?:coming up next|next lesson|preview the next lesson|what's next)\b", title, re.I) is not None)


def is_ci_workflow(steps: list[dict]) -> bool:
    for step in steps:
        data = step.get("data")
        if not isinstance(data, dict):
            continue
        src = clean(data.get("src"))
        if re.search(r"(?m)^\s*jobs\s*:", src) and re.search(r"(?m)^\s*(?:-\s*)?run\s*:", src):
            return True
    return False


def is_browser_server_flow(steps: list[dict]) -> bool:
    for step in steps:
        data = step.get("data")
        if not isinstance(data, dict):
            continue
        if all(clean(data.get(key)) for key in ("client", "server", "req", "res")):
            return True
        src = clean(data.get("src"))
        if re.search(r"(?i)browser\s*[-<].*request.*server", src) and re.search(r"(?i)browser.*response.*server", src):
            return True
    return False


def browser_server_layout(steps: list[dict]) -> str:
    data = scene_data(steps)
    src = clean(data.get("src"))
    if src:
        flow = " / ".join(line.strip() for line in src.splitlines() if line.strip())
        local = re.search(r"Local project files:\s*(.+)", src, re.I)
        local_note = (f" Put `{local.group(1).strip()}` in a separate local-project strip below the browser; visually distinguish its computer path from the web address." if local else "")
        return (f"Draw one request/response model from the authored lines: `{flow}`. Put Browser on the left and Server on the right, keep both arrows labelled from the source, and reveal the forward request then return response at the matching spoken cues.{local_note} Do not add another window, a tree, or extra HTTP labels that this scene does not say.")
    return (f"Draw one browser/server request cycle. Put `{clean(data.get('client')) or 'Browser'}` on the left and `{clean(data.get('server')) or 'Server'}` on the right. Above the browser show `{clean(data.get('url')) or 'the web address'}`. Draw the forward arrow labelled `{clean(data.get('req')) or 'request'}`; at the server show `{clean(data.get('work')) or 'the authored server action'}`; then draw the return arrow labelled `{clean(data.get('res')) or 'response'}`. Keep all endpoints and labels visible through the explanation; do not add a local folder tree unless the narration names one.")


def nearest_lesson_artifact(lesson: dict, scene: dict) -> tuple[str, str, str] | None:
    """Find the closest authored teaching artifact to anchor a practice scene."""
    current = int(scene.get("index") or 0)
    candidates = sorted(lesson.get("scenes") or [], key=lambda item: abs(int(item.get("index") or 0) - current))
    candidates = [item for item in candidates if int(item.get("index") or 0) != current]
    for candidate in candidates:
        steps = flat_steps(candidate)
        codes = collect_codes(steps)
        if codes:
            filename, lines = codes[0]
            return clean(candidate.get("title")), filename, "\n".join(lines)
        for step in steps:
            if step.get("tpl") in {"browser-server", "design-vscode", "project-folder", "live-lab", "lv-code"}:
                data = step.get("data") or {}
                src = clean(data.get("src")) or clean(data.get("files")) or clean(data.get("say"))
                if src:
                    return clean(candidate.get("title")), "lesson-authored artifact", src
    return None


def lesson_tool_surface(lesson: dict, scene: dict, steps: list[dict], codes: list[tuple[str, list[str]]]) -> str:
    text = " ".join([clean(lesson.get("title")), clean(lesson.get("course")), clean(scene.get("title")), clean(scene.get("narration"))])
    data = scene_data(steps)
    label = clean(data.get("exh"))
    src = clean(data.get("src"))
    if codes:
        language = source_language(label, "\n".join(line for _, lines in codes for line in lines))
        if language == "SQL":
            return "SQL editor or database query console with the authored statement and actual database result"
        if language == "Python":
            return "VS Code Python editor with the integrated terminal or Python REPL when the scene runs code"
        if language in {"HTML", "CSS", "JavaScript", "TypeScript", "TSX/React"}:
            return "VS Code editor for the authored file, then the same project in its browser when a visible result is part of this scene"
        if language == "YAML":
            return "VS Code YAML editor for the authored workflow/configuration file; show a hosted run view only when the source supplies one"
    if re.search(r"\b(?:Python|pytest|venv|pip)\b", text, re.I):
        return "VS Code Python workspace with the selected interpreter and integrated terminal; use only commands and output supplied by this lesson"
    if re.search(r"\b(?:SQL|database|PostgreSQL|query|transaction)\b", text, re.I):
        return "SQL editor or database client with the lesson's actual query and result grid"
    if re.search(r"\b(?:GitHub Actions|workflow|YAML|CI/CD|pipeline)\b", text, re.I):
        return "VS Code with the authored workflow file; show the GitHub Actions run page only if this scene supplies run evidence"
    if re.search(r"\b(?:Git|GitHub|commit|branch|remote|pull request)\b", text, re.I):
        return "terminal for the authored Git command, with the same repository's source-control/status view when that state is shown"
    if re.search(r"\b(?:HTML|CSS|JavaScript|React|Next\.js|browser|web page|DOM)\b", text, re.I):
        return "VS Code with the lesson starter file and the same page in a browser; switch focus only when the narrated action requires it"
    if src and re.search(r"(?i)browser\s*[-<].*request|server.*response", src):
        return "one browser/server request-flow diagram using the exact authored actor and arrow labels"
    artifact = nearest_lesson_artifact(lesson, scene)
    if artifact:
        title, filename, _ = artifact
        return f"the lesson's native application for `{title}` and its authored artifact `{filename}`; continue from the lesson starter state"
    return f"the application or diagram directly tied to `{clean(scene.get('title'))}`; render the explicit starter task and source labels, without a guessed interface or stock example"


def looks_like_source_code(label: object, source: str) -> bool:
    if not source.strip():
        return False
    if re.search(r"(?:HTML|CSS|JAVASCRIPT|TYPESCRIPT|TSX|PYTHON|YAML|SQL) CODE", clean(label), re.I):
        return True
    return bool(
        re.search(r"(?m)^\s*(?:<!DOCTYPE\s+html|</?[a-z][\w:-]*(?:\s|>|/))", source, re.I)
        or re.search(r"(?m)^\s*(?:const|let|var|function|async\s+function|export\s+default|document\.|return\s*<)", source)
        or re.search(r"(?m)^\s*(?:from\s+\w+\s+import|import\s+\w+|def\s+\w+\s*\(|class\s+\w+\s*[:(]|print\s*\()", source)
        or re.search(r"(?m)^\s*(?:SELECT|INSERT\s+INTO|UPDATE\s+\w+|CREATE\s+TABLE|BEGIN;|COMMIT;|ROLLBACK;)", source, re.I)
        or re.search(r"(?m)^\s*(?:jobs|steps|runs-on|name|on)\s*:", source)
        or re.search(r"(?m)^\s*[.#][\w-]+\s*\{", source)
    )


def valid_shell_command(line: str) -> bool:
    """Reject code identifiers that happen to share a shell command name."""
    line = re.sub(r"^(?:\$\s*|PS\s+[^>]+>\s*)", "", line.strip())
    if not line or "=" in line.split(None, 1)[0]:
        return False
    parts = line.split()
    verb = parts[0].casefold()
    args = parts[1:]
    if verb in {"pwd", "ls", "dir", "clear", "whoami", "get-location"}:
        return not args or all(arg.startswith("-") for arg in args)
    if verb == "type":
        return bool(args) and not args[0].endswith(":")
    if verb in {"mkdir", "md", "cd", "set-location", "sl", "touch", "new-item", "ni", "get-childitem", "cat", "chmod", "curl", "source", "echo"}:
        return bool(args)
    if verb == "git":
        return len(args) >= 1 and args[0].casefold() in {
            "init", "status", "add", "commit", "log", "diff", "branch", "switch",
            "checkout", "remote", "push", "pull", "fetch", "merge", "restore", "reset",
        }
    if verb in {"npm", "npx", "pip", "pip3", "uv"}:
        return bool(args) and args[0].casefold() in {"test", "run", "install", "ci", "build", "lint", "add", "list", "show", "sync", "pytest"}
    if verb == "pytest":
        return True
    if verb in {"python", "python3", "node"}:
        return bool(args) and (args[0].startswith("-") or FILE_RE.search(args[0]) is not None)
    return False


def short_cue(value: object, limit: int = 112) -> str:
    text = clean(value)
    if not text:
        return "the narration"
    sentence = re.split(r"(?<=[.!?])\s+", text)[0]
    if len(sentence) > limit:
        sentence = sentence[:limit - 1].rstrip() + "…"
    return sentence


def flat_steps(scene: dict) -> list[dict]:
    result: list[dict] = []
    for item in scene.get("steps") or []:
        if not isinstance(item, dict):
            continue
        nested = item.get("s")
        if isinstance(nested, list):
            result.extend(step for step in nested if isinstance(step, dict))
        else:
            result.append(item)
    return result


def step_text(step: dict) -> list[str]:
    values = [clean(step.get("say"))]
    card = step.get("card")
    if isinstance(card, dict):
        values.append(clean(card.get("t")))
        values.extend(clean(row) for row in card.get("r", []) if clean(row))
    hero = step.get("hero")
    if isinstance(hero, dict):
        values.append(plain_html(hero.get("h")))
    for key in ("design", "dz"):
        block = step.get(key)
        if isinstance(block, dict):
            values.append(clean(block.get("frag")))
            values.extend(clean(value) for value in (block.get("fills") or {}).values() if clean(value))
    data = step.get("data")
    if isinstance(data, dict):
        for key in ("title", "say", "exh", "src", "out", "fix", "html"):
            value = plain_html(data.get(key)) if key == "html" else clean(data.get(key))
            if value:
                values.append(value if key == "html" else re.sub(r"<[^>]+>", " ", value))
    return [value for value in values if value]


def card_figures(steps: list[dict]) -> list[tuple[str, list[str]]]:
    """Return authored figure rows without mistaking every figure for code."""
    figures: list[tuple[str, list[str]]] = []
    seen: set[tuple[str, tuple[str, ...]]] = set()
    for step in steps:
        card = step.get("card")
        figure = card.get("figure") if isinstance(card, dict) else None
        if not isinstance(figure, dict):
            continue
        lines = figure.get("lines") or []
        if not isinstance(lines, list):
            continue
        rows = [clean(line) for line in lines if clean(line)]
        label = clean(figure.get("file")) or "lesson figure"
        key = (label, tuple(rows))
        if rows and key not in seen:
            figures.append((label, rows))
            seen.add(key)
    return figures


def card_code_blocks(steps: list[dict]) -> list[tuple[str, list[str]]]:
    """Extract code examples deliberately embedded in authored card text."""
    blocks: list[tuple[str, list[str]]] = []
    for step in steps:
        card = step.get("card")
        if not isinstance(card, dict):
            continue
        for row in card.get("r", []) or []:
            for match in re.finditer(r"```([^\n`]*)\n(.*?)(?:```|$)", clean(row), re.S):
                label = clean(match.group(1)) or "lesson source"
                lines = [line.rstrip() for line in match.group(2).splitlines() if line.strip()]
                if lines:
                    blocks.append((label, lines))
    return blocks


def figure_scene_spec(steps: list[dict]) -> tuple[str, str] | None:
    """Describe the authored card figures as the real subject surface."""
    figures = card_figures(steps)
    if not figures:
        return None
    labels = [label.casefold() for label, _ in figures]
    exact = "; then ".join(f"{label}: " + " / ".join(lines) for label, lines in figures)
    if any("form preview" in label for label in labels) and any("submitted fields" in label for label in labels):
        ui = "Browser form for the email input/submit example, followed by VS Code for the separate menu click-listener example"
        layout = (f"Use the authored figures in order: {exact}. Start with the actual browser form. As the narration describes typing and submission, update that same field and show the submitted name/value pair. Then transition to the separate menu example in VS Code and highlight the actual `#menu` selector, click listener, and class toggle. Label it as a second example; do not imply that the menu handler submits the email form or that these are one shared UI. The excerpt references `button`; include its binding only if the lesson source supplies it, and do not invent a declaration.")
        return ui, layout
    if any("variable trace" in label for label in labels) and any("loop" in label for label in labels):
        ui = "Code editor and a worked trace of the same authored loop"
        layout = (f"Keep the exact loop code and trace rows from the source: {exact}. First focus the actual loop line, then walk the authored state values in order. Highlight the current value and condition together on each pass; show the final false condition and stop. Keep code and trace tied to this one example; do not add a second loop or a blank animation tail.")
        return ui, layout
    code_figures = [(label, lines) for label, lines in figures if figure_is_code(label, lines)]
    if code_figures:
        ui = "Editor or native subject tool for the authored code, with any accompanying trace/result figure"
        layout = (f"Show the exact authored figure content in narration order: {exact}. Use a readable editor for the code figure, and transition to its matching result or trace only if one is present. Keep earlier source context visible; do not invent output or an unrelated side example.")
        return ui, layout
    return ("Lesson-specific diagram or application mockup authored for this concept",
            f"Use the authored figure data exactly: {exact}. Render its objects in the application or diagram they represent, with readable labels and meaningful spatial relationships. Reveal and point to one authored item at its narration cue; do not replace it with a generic icon card or add unprovided details.")


def figure_is_code(label: str, lines: list[str]) -> bool:
    """Identify genuine code figures; UI mockups and tables stay diagrams."""
    text = "\n".join(lines)
    if re.search(r"(?i)\.(?:html?|css|js|jsx|ts|tsx|py|sql|ya?ml|sh)$", label):
        return True
    if clean(label).casefold() in {"html", "css", "javascript", "js", "typescript", "tsx", "react", "python", "sql", "bash", "shell", "yaml"}:
        return True
    return source_language("", text) != "source"


def collect_codes(steps: list[dict]) -> list[tuple[str, list[str]]]:
    output: list[tuple[str, list[str]]] = []
    for step in steps:
        code = step.get("code")
        if isinstance(code, dict):
            filename = clean(code.get("f")) or "lesson source"
            lines = code.get("l") or []
            if isinstance(lines, list) and lines:
                output.append((filename, [clean(line) for line in lines]))
        edit = step.get("edit")
        if isinstance(edit, dict):
            filename = clean(edit.get("f")) or "lesson source"
            change = []
            if clean(edit.get("old")):
                change.append("- " + clean(edit["old"]))
            if clean(edit.get("text")):
                change.append("+ " + clean(edit["text"]))
            if change:
                output.append((filename + " — exact edit", change))
        data = step.get("data")
        if isinstance(data, dict) and clean(data.get("src")):
            src = clean(data["src"])
            src_lines = [line.strip() for line in src.splitlines() if line.strip() and not line.lstrip().startswith("#")]
            shell_source = bool(src_lines) and all(valid_shell_command(line) for line in src_lines)
            if not shell_source and looks_like_source_code(data.get("exh"), src):
                language = source_language(data.get("exh"), src)
                filename = clean((step.get("edit") or {}).get("f")) or f"lesson source ({language}; filename not specified)"
                output.append((filename, src.splitlines()))
        if isinstance(data, dict):
            structured_lines = data.get("s_code_lines")
            if isinstance(structured_lines, list) and structured_lines:
                filename = clean(data.get("s_filename")) or "lesson source"
                output.append((filename, [clean(line) for line in structured_lines if clean(line)]))
        for label, lines in card_figures([step]):
            if figure_is_code(label, lines):
                language = source_language(label, "\n".join(lines))
                output.append((label if FILE_RE.search(label) else f"lesson figure ({language})", lines))
        for label, lines in card_code_blocks([step]):
            if figure_is_code(label, lines):
                output.append((label, lines))
    deduped: list[tuple[str, list[str]]] = []
    seen: set[tuple[str, str]] = set()
    for filename, lines in output:
        key = (filename, "\n".join(lines))
        if key not in seen:
            deduped.append((filename, lines))
            seen.add(key)
    return deduped


def collect_commands(scene: dict, steps: list[dict], codes: list[tuple[str, list[str]]]) -> list[str]:
    if is_ci_workflow(steps):
        return []
    if (clean(scene.get("role")).casefold() in {"recap", "independent_practice"}
            and re.search(r"independent task|attempt before solution", clean(scene.get("title")), re.I)):
        return []
    explicit: list[str] = []
    for step in steps:
        for pair in step.get("run") or []:
            if isinstance(pair, (list, tuple)) and pair:
                command = clean(pair[0])
                if command:
                    explicit.append(command)
        data = step.get("data")
        if isinstance(data, dict):
            source = clean(data.get("src"))
            source_lines = [line.strip() for line in source.splitlines() if line.strip() and not line.lstrip().startswith("#")]
            # A raw source block is treated as a command sequence only when
            # every non-comment line is a valid shell command. This prevents
            # TypeScript `type Project = ...` and code examples from opening
            # a terminal by accident.
            normalized = [re.sub(r"^(?:\$\s*|PS\s+[^>]+>\s*)", "", line) for line in source_lines]
            if normalized and all(valid_shell_command(line) for line in normalized):
                explicit.extend(normalized)
        for label, lines in card_figures([step]):
            if re.search(r"(?i)\b(?:bash|shell|terminal|command)\b", label) and all(valid_shell_command(line) for line in lines):
                explicit.extend(lines)

    title = clean(scene.get("title"))
    match = re.match(r"(?i)\s*command:\s*(.+)$", title)
    if match:
        explicit.append(match.group(1).strip())
    run_title = re.match(r"(?i)\s*run\s+(.+)$", title)
    if run_title and valid_shell_command(run_title.group(1).strip()):
        explicit.append(run_title.group(1).strip())
    if explicit:
        return list(dict.fromkeys(explicit))

    # Prefer the lesson's assembled narration (it is the sequence the learner
    # hears); only use unique step cues when the scene has no narration.
    narrative = clean(scene.get("narration"))
    if not narrative:
        cues = list(dict.fromkeys(clean(step.get("say")) for step in steps if clean(step.get("say"))))
        narrative = " ".join(cues)
    events: list[tuple[int, int, str]] = []
    for match in re.finditer(r"`([^`]+)`", narrative):
        command = clean(match.group(1))
        parts = command.split(None, 1)
        prefix = narrative[max(0, match.start() - 45):match.start()]
        is_action_cue = bool(re.search(r"\b(?:run|enter|type|execute|use)(?:\s+the)?\s+$", prefix, re.I))
        context = narrative[max(0, match.start() - 100):min(len(narrative), match.end() + 100)]
        if parts and parts[0].casefold() == "type" and not re.search(r"\b(?:terminal|shell|command prompt|powershell|bash)\b", context, re.I):
            continue
        if (len(parts) > 1 and valid_shell_command(command) and is_action_cue) or (
            len(parts) == 1 and parts[0].casefold() in SHELL_VERBS and is_action_cue
        ):
            events.append((match.start(), match.end(), command))

    # A narrated command definition may explain the command before its effect
    # and Enter cue. Reconstruct only the command and operands explicitly
    # named in that same explanation; do not promote an unrelated code term.
    for match in re.finditer(r"`(mkdir|cd|touch)`", narrative, re.I):
        verb = match.group(1).casefold()
        tail = narrative[match.end():match.end() + 280]
        if verb == "mkdir":
            target = re.search(r"creates?\s+(?:the\s+)?folder\s+`?([A-Za-z0-9_.-]+)`?", tail, re.I)
            if target:
                events.append((match.start(), match.end(), f"mkdir {target.group(1)}"))
        elif verb == "cd":
            target = re.search(r"moves?\s+(?:the\s+terminal\s+)?(?:into|to)\s+`?([A-Za-z0-9_.-]+)`?", tail, re.I)
            if target:
                events.append((match.start(), match.end(), f"cd {target.group(1)}"))
        elif verb == "touch" and re.search(r"creates?\s+(?:a\s+)?(?:new,?\s+)?empty\s+file", tail, re.I):
            names_match = re.search(r"(?:the\s+)?names\s+are\s+(.+?)(?=\.\s|\bPress\s+Enter\b|$)", tail, re.I | re.S)
            names = list(dict.fromkeys(FILE_RE.findall(names_match.group(1)))) if names_match else []
            if names:
                events.append((match.start(), match.end(), "touch " + " ".join(names)))

    folder_match = re.search(r"\bcreate\s+(?:a\s+)?folder\s+named\s+([A-Za-z0-9_.-]+)", narrative, re.I)
    if folder_match and not any(command.casefold().startswith("mkdir ") for _, _, command in events):
        events.append((folder_match.start(), folder_match.end(), f"mkdir {folder_match.group(1)}"))
        move = re.search(r"\bmove\s+into\s+(?:it|that\s+folder)\b", narrative[folder_match.end():], re.I)
        if move:
            events.append((folder_match.end() + move.start(), folder_match.end() + move.end(), f"cd {folder_match.group(1)}"))

    # Capture unquoted command instructions and preserve intentional repeats
    # such as the first `ls` before file creation and the second `ls` after it.
    for match in re.finditer(r"\b(?:use|run|enter|type)(?:\s+the)?\s+`?(pwd|ls|dir)`?(?=\b|\s)", narrative, re.I):
        events.append((match.start(), match.end(), match.group(1)))

    # Keep one event when a backticked command is also covered by its
    # surrounding imperative phrase; retain later same-command events.
    selected: list[tuple[int, int, str]] = []
    for event in sorted(events, key=lambda item: (item[0], -(item[1] - item[0]))):
        start, end, command = event
        if any(start < old_end and end > old_start for old_start, old_end, _ in selected):
            continue
        selected.append(event)
    selected.sort(key=lambda item: item[0])
    return [command for _, _, command in selected]


def authored_windows(steps: list[dict]) -> list[str]:
    result: list[str] = []
    for step in steps:
        key = clean(step.get("win"))
        if key and key not in result:
            result.append(key)
    return result


def authored_templates(steps: list[dict]) -> list[str]:
    return list(dict.fromkeys(clean(step.get("tpl")) for step in steps if clean(step.get("tpl"))))


def authored_fragments(steps: list[dict]) -> list[str]:
    fragments: list[str] = []
    for step in steps:
        for key in ("design", "dz"):
            block = step.get(key)
            if not isinstance(block, dict) or not clean(block.get("frag")):
                continue
            raw = clean(block["frag"])
            canonical = DESIGN_ALIASES.get(raw, raw)
            if canonical not in fragments:
                fragments.append(canonical)
    return fragments


def fragment_fills(steps: list[dict], fragment: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for step in steps:
        for key in ("design", "dz"):
            block = step.get(key)
            if not isinstance(block, dict) or not clean(block.get("frag")):
                continue
            canonical = DESIGN_ALIASES.get(clean(block["frag"]), clean(block["frag"]))
            if canonical != fragment:
                continue
            for name, value in (block.get("fills") or {}).items():
                if clean(value):
                    values[clean(name).removeprefix("s_")] = clean(value)
    return values


def lesson_source_blocks(lesson: dict) -> list[tuple[str, str, str]]:
    """Collect exact code/data authored anywhere in this same lesson."""
    blocks: list[tuple[str, str, str]] = []
    for scene in lesson.get("scenes") or []:
        for step in flat_steps(scene):
            code = step.get("code")
            if isinstance(code, dict) and code.get("l"):
                blocks.append((clean(code.get("f")) or "lesson source", "\n".join(map(str, code["l"])), "code"))
            edit = step.get("edit")
            if isinstance(edit, dict) and clean(edit.get("final")):
                blocks.append((clean(edit.get("f")) or "lesson source", clean(edit["final"]), "code"))
            for label, lines in card_figures([step]):
                if figure_is_code(label, lines):
                    blocks.append((label, "\n".join(lines), source_language(label, "\n".join(lines))))
            for label, lines in card_code_blocks([step]):
                if figure_is_code(label, lines):
                    blocks.append((label, "\n".join(lines), source_language(label, "\n".join(lines))))
            for pair in step.get("run") or []:
                if isinstance(pair, (list, tuple)) and pair and clean(pair[0]):
                    blocks.append(("terminal command", clean(pair[0]), "shell command"))
            data = step.get("data")
            if not isinstance(data, dict):
                continue
            structured_lines = data.get("s_code_lines")
            if isinstance(structured_lines, list) and structured_lines:
                blocks.append((clean(data.get("s_filename")) or "lesson source", "\n".join(map(str, structured_lines)), "structured code"))
            src = clean(data.get("src"))
            src_lines = [line.strip() for line in src.splitlines() if line.strip() and not line.lstrip().startswith("#")]
            is_command_source = bool(src_lines) and all(valid_shell_command(line) for line in src_lines)
            if looks_like_source_code(data.get("exh"), src) or is_command_source:
                blocks.append((clean((step.get("edit") or {}).get("f")) or "lesson source", src, clean(data.get("exh"))))
            for key in ("html", "css"):
                value = data.get(key)
                if isinstance(value, list) and value:
                    blocks.append(("lesson source", "\n".join(map(str, value)), key))
    unique: list[tuple[str, str, str]] = []
    seen: set[str] = set()
    for item in blocks:
        text = item[1].strip()
        if text and text not in seen:
            unique.append((item[0], text, item[2]))
            seen.add(text)
    return unique


def lesson_authored_text(lesson: dict) -> str:
    """Return only lesson-provided code and structured source examples."""
    items: list[str] = []
    for scene in lesson.get("scenes") or []:
        for step in flat_steps(scene):
            code = step.get("code")
            if isinstance(code, dict) and code.get("l"):
                items.append("\n".join(map(str, code["l"])))
            edit = step.get("edit")
            if isinstance(edit, dict):
                items.extend(clean(edit.get(key)) for key in ("old", "text", "final") if clean(edit.get(key)))
            for label, lines in card_figures([step]):
                if figure_is_code(label, lines):
                    items.append("\n".join(lines))
            for label, lines in card_code_blocks([step]):
                if figure_is_code(label, lines):
                    items.append("\n".join(lines))
            for pair in step.get("run") or []:
                if isinstance(pair, (list, tuple)) and pair and clean(pair[0]):
                    items.append(clean(pair[0]))
            data = step.get("data")
            if isinstance(data, dict):
                items.extend(clean(data.get(key)) for key in ("src", "fix") if clean(data.get(key)))
                structured_lines = data.get("s_code_lines")
                if isinstance(structured_lines, list) and structured_lines:
                    items.append("\n".join(map(str, structured_lines)))
                for key in ("html", "css"):
                    value = data.get(key)
                    if isinstance(value, list) and value:
                        items.append("\n".join(map(str, value)))
    return "\n".join(items)


def supporting_code_for_concept(lesson: dict, scene: dict) -> tuple[str, list[str]] | None:
    """Find a same-lesson code excerpt that directly contains the taught term."""
    title = clean(scene.get("title"))
    narration = clean(scene.get("narration"))
    explicit = re.findall(r"`([^`]+)`", title + " " + narration)
    terms = list(dict.fromkeys(term.strip() for term in explicit if re.fullmatch(r"[\w.#-]{2,}", term.strip())))
    if not terms:
        stop = {"this", "that", "with", "from", "when", "what", "then", "into", "your", "their", "about", "lesson", "example", "means", "shows", "using", "inside", "outside", "element", "elements", "browser", "server", "project", "value", "values"}
        terms = [word for word in re.findall(r"[A-Za-z_][\w-]*", title) if len(word) >= 4 and word.casefold() not in stop]
    if not terms:
        return None
    candidates = []
    for filename, block, label in lesson_source_blocks(lesson):
        if "shell command" in label.casefold() or "terminal command" in filename.casefold():
            continue
        if source_language(label or filename, block) == "source":
            continue
        score = sum(4 if term in explicit else 1 for term in terms if re.search(r"(?<![\w])" + re.escape(term) + r"(?![\w])", block, re.I))
        if score:
            candidates.append((score, filename, block, terms))
    if not candidates:
        return None
    _, filename, block, found_terms = max(candidates, key=lambda item: item[0])
    lines = block.splitlines()
    matches = [i for i, line in enumerate(lines) if any(re.search(r"(?<![\w])" + re.escape(term) + r"(?![\w])", line, re.I) for term in found_terms)]
    if not matches:
        return None
    first, last = max(0, matches[0] - 2), min(len(lines), matches[-1] + 3)
    return filename, lines[first:last]


def derive_fragment_fills(fragment: str, lesson: dict, steps: list[dict], values: dict[str, str]) -> dict[str, str]:
    """Bind empty design slots only from concrete material in this lesson."""
    out = dict(values)
    blocks = lesson_source_blocks(lesson)
    source = lesson_authored_text(lesson) or "\n".join(block for _, block, _ in blocks)
    local_parts: list[str] = []
    for step in steps:
        code = step.get("code")
        if isinstance(code, dict) and code.get("l"):
            local_parts.append("\n".join(map(str, code["l"])))
        edit = step.get("edit")
        if isinstance(edit, dict):
            local_parts.extend(clean(edit.get(key)) for key in ("old", "text", "final") if clean(edit.get(key)))
        data = step.get("data")
        if isinstance(data, dict):
            local_parts.extend(clean(data.get(key)) for key in ("src", "fix") if clean(data.get(key)))
            if isinstance(data.get("s_code_lines"), list):
                local_parts.append("\n".join(map(str, data["s_code_lines"])))
        for label, lines in card_figures([step]):
            if figure_is_code(label, lines):
                local_parts.append("\n".join(lines))
        for label, lines in card_code_blocks([step]):
            if figure_is_code(label, lines):
                local_parts.append("\n".join(lines))
    local_source = "\n".join(part for part in local_parts if part)
    narration = " ".join(clean(scene.get("narration")) for scene in lesson.get("scenes") or [])
    title = clean(lesson.get("title"))

    def put(key: str, value: object) -> None:
        text = clean(value)
        if text:
            out[key] = text

    if fragment == "tag-anatomy":
        matches = list(re.finditer(r"<([A-Za-z][\w:-]*)(\s+[^<>]*?)?>([^<>]*)</\1\s*>", source, re.S))
        match = next((m for m in matches if m.group(2) and re.search(r"\b(?:href|src|alt|id)\s*=", m.group(2), re.I)), None)
        if match:
            attrs = re.findall(r"([:\w-]+)\s*=\s*['\"]([^'\"]*)['\"]", match.group(2) or "")
            preferred = next((pair for pair in attrs if pair[0] == "href"), attrs[0] if attrs else ("", ""))
            put("tag_name", match.group(1))
            put("content", re.sub(r"\s+", " ", match.group(3)).strip())
            put("attr_name", preferred[0])
            put("attr_value", preferred[1])

    elif fragment == "relative-file-path":
        # Use a path already authored in this lesson. The file's name is left
        # explicit as unknown when the manuscript does not supply one.
        match = re.search(r"(?:src|href)\s*=\s*['\"]([^'\"]+)['\"]", source, re.I)
        if match:
            path = match.group(1)
            bits = path.replace("\\", "/").split("/")
            starter = re.search(r"L\d{3}_starter", narration)
            put("root", starter.group(0) + "/" if starter else "project root (name not supplied)")
            put("current_folder", "project root")
            put("current_file", "current HTML file (filename not supplied)")
            put("target_folder", "/".join(bits[:-1]) or "project root")
            put("target_file", bits[-1])
            put("attribute", re.search(r"\b(src|href)\s*=", source, re.I).group(1))
            put("final_path", path)
        if "nested page" in narration.casefold() and re.search(r"two dots|\.\./|parent folder", narration, re.I):
            put("current_folder", "nested subfolder (name not supplied)")
            put("current_file", "nested page (filename not supplied)")
            if out.get("target_file") and out.get("target_folder"):
                put("final_path", "../" + out["target_folder"].strip("/") + "/" + out["target_file"])

    elif fragment == "folder-tree-and-terminal":
        tree_match = re.search(r"(?m)^([A-Za-z0-9_.-]+/)\s*$((?:\n(?: {1,6}[^\n]+|\s*))+)" , source)
        if tree_match:
            put("root_folder", tree_match.group(1))
            put("files", "\n".join(line.strip() for line in tree_match.group(2).splitlines() if line.strip()))

    elif fragment == "css-box-model":
        for key, prop in (("content_w", "width"), ("padding", "padding"), ("border", "border"), ("margin", "margin")):
            match = re.search(r"(?m)^\s*" + prop + r"\s*:\s*([^;{}]+)\s*;", source)
            if match:
                put(key, match.group(1).strip())

    elif fragment == "flexbox-axes":
        direction = re.search(r"(?m)^\s*flex-direction\s*:\s*([^;]+)", source)
        put("direction", direction.group(1).strip() if direction else "row (CSS default; no flex-direction declaration)")
        align = re.search(r"(?m)^\s*align-items\s*:\s*([^;]+)", source)
        wrap = re.search(r"(?m)^\s*flex-wrap\s*:\s*([^;]+)", source)
        gap = re.search(r"(?m)^\s*gap\s*:\s*([^;]+)", source)
        bits = [f"align-items: {align.group(1).strip()}" if align else ""]
        bits += [f"flex-wrap: {wrap.group(1).strip()}" if wrap else "", f"gap: {gap.group(1).strip()}" if gap else ""]
        put("jc_values", "; ".join(bit for bit in bits if bit) or "justify-content not specified; omit that control")

    elif fragment == "grid-lines-and-spans":
        cols = re.search(r"(?m)^\s*grid-template-columns\s*:\s*([^;]+)", source)
        if cols:
            put("cols", cols.group(1).strip())
        # This lesson's CSS source defines responsive tracks but no named
        # spanning items; the renderer must hide those unused template slots.

    elif fragment in {"dom-tree-and-html-source", "queryselector"}:
        source_for_dom = local_source or source
        selector = re.search(r"querySelector(?:All)?\(\s*['\"]([^'\"]+)['\"]\s*\)", source_for_dom)
        mutation = re.search(r"(?:\w+)\.textContent\s*=\s*['\"]([^'\"]*)['\"]", source_for_dom)
        if fragment == "dom-tree-and-html-source":
            if selector:
                put("mutation_id", selector.group(1).lstrip("#."))
            if mutation:
                put("mutation_value", mutation.group(1))
            # Use only a selector-labelled DOM node if the actual HTML tag is
            # absent; do not fabricate the element's tag name or old content.
            if not out.get("html_lines") and selector:
                put("html_lines", f"DOM node selected by {selector.group(1)} (element tag not supplied)")
        else:
            if selector:
                put("selector", selector.group(1))
                put("tag", "element matched by the selector (tag not supplied)")
            if mutation:
                put("new", mutation.group(1))
            if not out.get("old"):
                put("old", "prior text not supplied; show no invented value")

    elif fragment == "events-and-listeners":
        source_for_event = local_source or source
        button = re.search(r"querySelector(?:All)?\(\s*['\"]([^'\"]+)['\"]\s*\)", source_for_event)
        event = re.search(r"addEventListener\(\s*['\"]([^'\"]+)['\"]", source_for_event)
        effect = re.search(r"([\w.]+\.classList\.toggle\(['\"][^'\"]+['\"]\))", source_for_event)
        put("button", button.group(1) if button else "control named in the source")
        put("event", event.group(1) if event else "")
        if effect:
            put("after", effect.group(1))
            put("before", "class state before click (not specified in source)")

    elif fragment == "git-three-zones":
        add = re.search(r"\bgit\s+add\s+([^\n`]+)", source, re.I)
        commit = re.search(r"\bgit\s+commit\s+-m\s+['\"]([^'\"]+)['\"]", source, re.I)
        if add:
            names = [name for name in add.group(1).split() if not name.startswith("-")]
            put("file_1", names[0] if names else "")
            put("file_2", names[1] if len(names) > 1 else "")
        if commit:
            put("commit_msg", commit.group(1))

    elif fragment == "git-commit-chain-and-push":
        branch = re.search(r"git\s+branch\s+-M\s+([\w./-]+)", source)
        remote = re.search(r"git\s+remote\s+add\s+(\w+)", source)
        messages = re.findall(r"git\s+commit\s+-m\s+['\"]([^'\"]+)['\"]", source)
        push = re.search(r"git\s+push\s+-u\s+(\w+)\s+([\w./-]+)", source)
        put("branch", (push.group(2) if push else branch.group(1)) if (push or branch) else "")
        put("remote", (push.group(1) if push else remote.group(1)) if (push or remote) else "")
        for i, message in enumerate(messages[:3], 1):
            put(f"msg_{i}", message)

    elif fragment == "dns-lookup":
        domain = re.search(r"\b(?:https?://)?([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b", source)
        if domain:
            put("domain", domain.group(1))
        ip = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", source)
        if ip:
            put("ip", ip.group(0))

    elif fragment == "variable-box-farm":
        declarations = re.findall(r"(?m)^\s*(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*([^;\n]+)", local_source or source)
        for i, (name, value) in enumerate(declarations[:3], 1):
            put(f"var_{i}_name", name)
            put(f"var_{i}_val", value.strip())
            expr = value.strip()
            value_type = ("string" if expr.startswith(("'", '"', "`")) else "boolean" if expr in {"true", "false"}
                          else "number" if re.fullmatch(r"-?\d+(?:\.\d+)?", expr) or re.search(r"\d\s*[+*/%-]|[+*/%-]\s*\d", expr)
                          else "expression")
            put(f"var_{i}_type", value_type)

    elif fragment == "decision-fork-if-else-flowchart":
        branch = re.search(r"if\s*\(([^)]+)\)\s*\{(.*?)\}\s*else\s*\{(.*?)\}", source, re.S)
        if branch:
            put("condition", branch.group(1).strip())
            put("yes_action", re.sub(r"\s+", " ", branch.group(2)).strip())
            put("no_action", re.sub(r"\s+", " ", branch.group(3)).strip())

    elif fragment == "loop-execution-cycle-with-exit":
        candidates = ([local_source] if local_source else []) + [block for _, block, _ in blocks if block != local_source]
        parsed = False
        for candidate in candidates:
            each = re.search(r"for\s*\(\s*(?:const|let|var)\s+(\w+)\s+of\s+(\w+)\s*\)\s*\{([^{}]*)\}", candidate, re.S)
            if each:
                variable, collection, body_text = each.groups()
                put("init", f"{variable} = first item in {collection}")
                put("condition", f"another item remains in {collection}")
                put("update", f"advance to next {variable}")
                put("body", re.sub(r"\s+", " ", body_text).strip())
                parsed = True
                break
            loop = re.search(r"for\s*\(\s*([^;]+);\s*([^;]+);\s*([^)]+)\)\s*\{([^{}]*)\}", candidate, re.S)
            if loop:
                for key, value in zip(("init", "condition", "update"), loop.groups()[:3]):
                    put(key, value.strip())
                put("body", re.sub(r"\s+", " ", loop.group(4)).strip())
                parsed = True
                break
        if not parsed:
            for candidate in candidates:
                while_loop = re.search(r"while\s*\(([^)]+)\)\s*\{([^{}]*)\}", candidate, re.S)
                if while_loop:
                    put("init", "initialize the authored variable before the loop")
                    put("condition", while_loop.group(1).strip())
                    put("body", re.sub(r"\s+", " ", while_loop.group(2)).strip())
                    put("update", "the authored update inside the loop body")
                    break

    elif fragment == "arrays":
        lines = [line.strip() for _, block, _ in blocks for line in block.splitlines() if line.strip()]
        arr = re.search(r"(?:const|let|var)\s+(\w+)\s*=\s*(\[[^\]]*\])", source)
        push = re.search(r"([\w$]+)\.push\(([^)]+)\)", source)
        if arr:
            put("heading", arr.group(1))
            put("items", arr.group(2))
        if push:
            put("extra", push.group(2))
        for i, line in enumerate(lines[:4], 1):
            put(f"code_{i}", line)

    elif fragment == "objects":
        lines = [line.strip() for _, block, _ in blocks for line in block.splitlines() if line.strip()]
        for i, line in enumerate(lines[:4], 1):
            put(f"code_{i}", line)
        obj = re.search(r"(?:const|let|var)\s+(\w+)\s*=\s*\{(.*?)\}", source, re.S)
        if obj:
            put("heading", obj.group(1))
            title_value = re.search(r"\btitle\s*:\s*['\"]([^'\"]+)", obj.group(2))
            if title_value:
                put("name", title_value.group(1))

    elif fragment == "promise-traffic-light-and-async-await":
        fetch = re.search(r"fetch\(([^)]+)\)", source)
        put("url", fetch.group(1).strip() if fetch else "request target not supplied")

    elif fragment == "http-request-and-response":
        source_for_http = local_source or source
        route = re.search(r"@app\.(get|post|put|patch|delete)\(\s*['\"]([^'\"]+)['\"]", source_for_http, re.I)
        if route:
            put("method", route.group(1).upper())
            put("path", route.group(2))
            put("url", route.group(2))
        status = re.search(r"HTTP\s*(\d{3})|status_code\s*=\s*(\d{3})", source_for_http, re.I)
        if status:
            put("status", next(x for x in status.groups() if x))
        elif route and route.group(1).casefold() == "get" and re.search(r"return\s*\{", source_for_http):
            put("status", "200 (FastAPI default for a successful GET)")
        payload = re.search(r"return\s*(\{[^}]+\})", source_for_http, re.S)
        if payload:
            put("render_content", payload.group(1).strip())

    elif fragment == "transactions":
        put("heading", "SQL transfer: account 1 to account 2")
        # No opening balances are present in this source. The scene must show
        # the exact debit/credit sequence and rollback outcome without a fake
        # balance table.

    elif fragment == "component-tree-and-rendered-ui":
        source_for_component = local_source or source
        app = re.search(r"export\s+default\s+function\s+(\w+)", source_for_component)
        child = re.search(r"return\s*<([A-Z][\w]*)\b([^>]*)/?>", source_for_component)
        nested = re.search(r"return\s*<([a-z][\w]*)[^>]*>\s*<([a-z][\w]*)\b", source_for_component)
        put("app_name", app.group(1) if app else "App")
        if child:
            put("child_1", child.group(1))
        if nested:
            put("grandchild", nested.group(2))

    return out


def hero_blocks(steps: list[dict]) -> list[dict]:
    return [step["hero"] for step in steps if isinstance(step.get("hero"), dict) and clean(step["hero"].get("h"))]


def card_content(steps: list[dict]) -> list[str]:
    rows: list[str] = []
    for step in steps:
        card = step.get("card")
        if not isinstance(card, dict):
            continue
        for row in card.get("r", []) or []:
            row = clean(row)
            row = re.sub(r"^:[A-Za-z0-9_-]+:\s*", "", row)
            if row and row not in rows:
                rows.append(row)
    return rows


def language_for(scene: dict, steps: list[dict], codes: list[tuple[str, list[str]]]) -> str:
    text = " ".join([clean(scene.get("title")), clean(scene.get("narration"))])
    for step in steps:
        data = step.get("data") or {}
        text += " " + " ".join(clean(data.get(key)) for key in ("src", "exh", "title"))
    for filename, _ in codes:
        text += " " + filename
    if re.search(r"\b(?:PowerShell|New-Item|Get-ChildItem|Set-Location)\b", text, re.I) or re.search(r"\.ps1\b", text, re.I):
        return "PowerShell"
    if re.search(r"\bpython\d*\s+-m\s+venv\b", text, re.I):
        return "native terminal running Python's virtual-environment command"
    if re.search(r"\bPython\b|\.py\b|\bpytest\b|\bpip\b|\bvenv\b", text, re.I):
        return "Python terminal or REPL, according to the action"
    if re.search(r"\b(?:npm|npx|node)\b|package\.json", text, re.I):
        return "Node.js project terminal with `package.json` visible in the editor when the script definition is discussed"
    if re.search(r"\b(?:bash|mkdir|touch|pwd|\bls\b|\bcd\b)\b", text, re.I):
        return "Bash terminal"
    if re.search(r"\.sql\b|\bSELECT\b|\bCREATE TABLE\b", text, re.I):
        return "SQL editor or database query console"
    if re.search(r"\bJavaScript\b|\.js\b|\.ts\b|\bconsole\.log\b", text, re.I):
        return "JavaScript/TypeScript editor or browser console, according to the action"
    return "Use the language/tool named in the lesson source; do not guess a shell."


def task_tool_surface(scene: dict, steps: list[dict], codes: list[tuple[str, list[str]]]) -> str:
    text = " ".join([clean(scene.get("title")), clean(scene.get("narration"))]
                    + [row for step in steps for row in step_text(step)])
    if re.search(r"\b(?:terminal|pwd|\bls\b|mkdir|touch|working directory|command line)\b", text, re.I):
        return "the native terminal with the lesson's project folder visible in File Explorer"
    if codes:
        language = source_language(codes[0][0], "\n".join(codes[0][1]))
        if language in {"HTML", "CSS", "JavaScript", "TypeScript", "TSX/React"}:
            if re.search(r"\bbrowser|render|page|element tree|DevTools\b", text, re.I):
                return "VS Code editing the named starter file, then the same page in the browser and DevTools Elements view when requested"
            return "the named VS Code starter file"
        return f"the native {language} editor and the named lesson starter"
    if re.search(r"\bbrowser|render|page|element tree|HTML|heading|section\b", text, re.I):
        return "VS Code with the named HTML starter, then the same page in the browser and DevTools Elements view when requested"
    return "the application named in the authored task and its lesson starter"


def desired_ui(lesson: dict, scene: dict, steps: list[dict], commands: list[str],
               templates: list[str], windows: list[str], codes: list[tuple[str, list[str]]]) -> str:
    title = clean(scene.get("title"))
    narration = clean(scene.get("narration"))
    role = clean(scene.get("role")).casefold()
    combined = " ".join([title, narration] + [text for step in steps for text in step_text(step)])

    if is_ci_workflow(steps):
        return "**Native UI — VS Code YAML workflow editor.** Show the authored GitHub Actions configuration and highlight the `npm ci`, `npm test`, and `npm run build` lines when each is discussed. Mark that this workflow contains no lint command; do not run commands locally or invent CI pass/fail output."

    if commands:
        language = language_for(scene, steps, codes)
        files = list(dict.fromkeys(FILE_RE.findall(combined)))
        side = " Keep the relevant working directory and project files visible; update the file view only if this command actually changes them."
        if any(command.split(None, 1)[0].casefold() in {"pwd", "ls", "dir", "get-childitem", "get-location"} for command in commands):
            side += " Show only output supported by the source; if a command is silent, show the returned prompt rather than invented output."
        if files:
            side += " Use these authored file names: " + ", ".join(f"`{name}`" for name in files) + "."
        guided_rail = (" Put only the current spoken step in a warm paper-cream instruction rail; advance it with the narration."
                       if role == "guided_practice" or "lv-gp" in templates else "")
        return (f"**Native UI — {language} + project file view.** Use a real terminal window with the prompt, typed command, Enter action, and resulting prompt/output."
                + side + guided_rail)

    heroes = hero_blocks(steps)
    if heroes:
        hero_class = clean(heroes[-1].get("c")) or "authored lesson hero"
        return f"**Native UI — authored `{hero_class}` lesson screen.** Render the plan's actual heading/list structure and reveal its authored items in narration order; do not replace it with a generic title card."

    fragments = authored_fragments(steps)
    if fragments:
        fragment = fragments[0]
        summary, missing, _ = fragment_details(fragment, steps, lesson)
        visual = DESIGN_VISUALS.get(fragment, "Use the matching CodeLaunch design-library composition and bind only values present in this lesson.")
        issue = (" Resolve the missing inputs from the lesson source before rendering; no blank slots or stock example values." if missing else "")
        return f"**Native UI — CodeLaunch design `{fragment}`.** {visual}{issue}"

    if "d-04" in templates:
        data = scene_data(steps)
        snippet = next(("\n".join(map(str, step.get("data", {}).get("s_code_lines", [])))
                        for step in steps if isinstance(step.get("data"), dict) and step["data"].get("s_code_lines")), "")
        authored_attrs = clean(data.get("s_tag_attrs"))
        source_label = snippet or ("<" + clean(data.get("s_tag_name")) + (" " + authored_attrs.strip() if authored_attrs else "") + ">")
        return (f"**Native UI — white HTML tag-anatomy canvas.** Show the exact authored element and attributes at readable size (`{source_label}`). Label the opening tag, tag name, attribute/value, content, and closing-tag status from the lesson; do not route this to a hierarchy tree or substitute sample markup.")

    if is_browser_server_flow(steps):
        return "**Native UI — browser/server concept diagram.** Use the exact actors, request/response labels, and local-versus-web distinction authored in this scene; keep the flow uncluttered and animate each arrow when it is narrated."

    if "d-19" in templates:
        data = scene_data(steps)
        filename = clean(data.get("s_filename")) or "the authored HTML file"
        return (f"**Native UI — VS Code and the same page in a browser.** Show `{filename}` in the real editor with the authored code and readable indentation. At each narration cue, focus the exact line, then switch to its matching browser effect; keep this one project identity throughout and do not use a generic board or unrelated example.")

    if is_next_lesson_scene(scene, templates):
        return "**Native UI — next-lesson closing preview.** Show the authored next-topic list and its first real subject artifact, connect it briefly to the current lesson, then end on the spoken handoff."

    is_task = (role == "independent_practice" or
               ("lv-gp" in templates and bool(re.search(r"independent task|independent practice|guided practice|step \d+|your turn", title, re.I))))
    if is_task:
        surface = task_tool_surface(scene, steps, codes)
        return (f"**Native UI — learner task in {surface}.** Use a warm paper-cream rail for the authored task heading and exact instruction list; show the real starter state beside the active tool. "
                "Keep the solution hidden until its stated reveal point, and do not style this scene as a recap.")

    figure_spec = figure_scene_spec(steps)
    if figure_spec and role not in {"knowledge_check", "question"}:
        return f"**Native UI — {figure_spec[0]}.** {figure_spec[1]}"

    if "live-lab" in templates:
        return "**Native UI — the CodeLaunch live-lab template.** Keep the exact authored source and its matching rendered result together; compare only the stated source differences and preserve the lesson's real content."

    for template in templates:
        if template in TEMPLATE_NOTES and template not in {"lv-gp", "lv-dbg", "lv-recap", "lv-intro", "d-19", "d-04", "tree"}:
            return f"**Native UI — `{template}`.** {TEMPLATE_NOTES[template]}"
    if "dt" in windows:
        tab = "Network" if re.search(r"request|response|http|fetch|network", combined, re.I) else "Console" if re.search(r"console|error|log", combined, re.I) else "Elements"
        if "vs" in windows or "br" in windows:
            return f"**Native UI — one project across VS Code, browser DevTools {tab}, and the browser.** Show the exact source first, switch to the same page and the named DevTools evidence when narrated, then return to the browser result. Use sequential focus in the same project, not unrelated panels or examples."
        return f"**Native UI — Browser DevTools {tab} panel.** Show the lesson's actual request, output, error, or DOM lines in the named panel, then point to the exact evidence described in the narration. Keep the related page in the same browser workspace."
    if "br" in windows and "vs" in windows:
        return "**Native UI — one editor-to-browser workspace.** Start with the exact file and line from the plan in the editor; make only the authored change; save; then switch focus to the same page in the browser and show the described result. Use sequential window focus instead of an unrelated split screen."
    if "wb" in windows and "vs" in windows:
        return "**Native UI — source editor followed by a lesson-specific diagram.** Point to the exact source line in VS Code, then transition to a connected diagram of the relationship the narration explains. Keep the full diagram visible; do not use an unrelated split-screen layout."
    if "vs" in windows:
        filename = codes[0][0] if codes else next(iter(FILE_RE.findall(combined)), "the file named in the source")
        return f"**Native UI — VS Code editor, `{filename}`.** Show the authored source with readable indentation, keep the relevant file selected in Explorer, and highlight only the line or tag the narration is explaining. If the plan includes an edit, animate that exact old-to-new change and save it when spoken."
    if "br" in windows:
        return "**Native UI — browser.** Show the exact page, address, title, control, or visible result supplied by this scene. If no page content is supplied, use only content explicitly named in its narration; do not invent a site or result."
    if "wb" in windows:
        if re.search(r"nest|parent|child|tree|hierarch|document", combined, re.I):
            return "**Native UI — document-structure diagram.** Draw the exact elements and parent/child links named in the source. Reveal one node and its connector as narrated, keep the full tree visible, and place document-level declarations outside the html subtree."
        if re.search(r"flow|process|sequence|request|response|lifecycle|step", combined, re.I):
            return "**Native UI — process diagram.** Use the actual actors and ordered states from the lesson. Animate one labelled transition at a time, retain earlier states for context, and stop on the stated outcome."
        return "**Native UI — lesson board diagram.** Turn the named objects and their stated relationship into a labelled diagram or table. Use values only from the lesson source; reveal and highlight one relationship at a time."
    if "lb" in windows:
        kinds = [clean(step.get("card", {}).get("k")) for step in steps if isinstance(step.get("card"), dict)]
        if any(kind in {"def", "abbr"} for kind in kinds):
            artifact = supporting_code_for_concept(lesson, scene)
            if artifact:
                filename, lines = artifact
                excerpt = " / ".join(lines)
                return (f"**Native UI — royal-blue definition card with a source-matched code example.** Keep the exact term and its full meaning readable, then place the directly related excerpt from `{filename}` beneath it: `{excerpt}`. "
                        "Highlight the corresponding identifier only as it is spoken; retain the term and example together, and do not add an unrelated sidebar example.")
        if role == "knowledge_check" or any(word in title.casefold() for word in ("check", "question", "predict", "quick")):
            return "**Native UI — royal-blue question board.** Show the complete authored question and its actual options or evidence. Hold for the specified thinking pause, then reveal the answer and explanation on the same board."
        if any(kind in {"def", "abbr"} for kind in kinds):
            rows = card_content(steps)
            content = " | ".join(rows[:5])
            return (f"**Native UI — royal-blue definition card.** Keep the exact term and its authored definition together (`{content}`). "
                    "Include a same-lesson code example only when one directly demonstrates this term; otherwise let the source text carry the definition without a fake sidebar example. A separate relationship diagram stays on a white board.")
        if any(kind in {"task", "gp"} for kind in kinds) or role == "guided_practice":
            return "**Native UI — guided workspace.** Show the starter state and the precise learner action from the source. Keep instructions in a compact rail beside the relevant editor, terminal, browser, or data view; show a solution only when the lesson says to reveal it."
        if any(kind in {"rec", "sum"} for kind in kinds) or role in {"recap", "summary"}:
            return "**Native UI — navy recap board.** Revisit this lesson's real artifacts in order and pair each takeaway with its code, command, result, or diagram. Close on the stated learning outcome."
        return "**Native UI — light sky-blue lesson card.** Present the exact authored heading and content as distinct readable lines. If the source contains a relationship that needs a diagram, move to a separate white diagram board; do not place the diagram on the colored card."

    if role in {"hook", "orientation", "intro", "title"}:
        return "**Native UI — lesson-specific opening.** Put the real deliverable or first subject artifact in the foreground. Introduce the lesson title and its purpose without a generic inter-scene title card or an unrequested prediction question."
    if role in {"knowledge_check", "question"}:
        return "**Native UI — royal-blue question board.** Show the complete authored question; pause; reveal its answer on the same screen. Do not insert a question absent from the lesson plan."
    if is_next_lesson_scene(scene, authored_templates(steps)):
        return "**Native UI — light sky-blue next-lesson closing card.** Preview the named next topic using its first real example or interface, and connect it to the artifact made in this lesson."
    if role in {"recap", "summary"} or "covered today" in title.casefold():
        return "**Native UI — navy evidence-based recap.** Reuse actual lesson artifacts and visible results, ordered as taught; show what the learner can now point to or explain."
    if role in {"guided_practice", "worked_example", "independent_practice"} or "lv-gp" in templates:
        surface = lesson_tool_surface(lesson, scene, steps, codes)
        artifact = nearest_lesson_artifact(lesson, scene)
        anchor = f" Reopen the lesson's authored `{artifact[0]}` artifact (`{artifact[1]}`) in its starter context." if artifact else " Use the named starter project and exact task source."
        guided_rail = " Keep the current learner instruction on a warm paper-cream rail and advance it only with the matching narration cue." if role == "guided_practice" or "lv-gp" in templates else ""
        return f"**Native UI — {surface}.** Show the actual starter state and the task's exact source action; keep the learner instruction beside the active area and reveal one action/result at a time.{anchor}{guided_rail} Do not replace the working surface with a generic worksheet."
    if role in {"debug", "misconception"} or "lv-dbg" in templates:
        return "**Native UI — evidence-led debugging workspace.** Use the same application and project through reproduction, inspection, one supported change, and retest; show only the phase this scene narrates."
    if re.search(r"nest|parent|child|tree|hierarch|document structure", combined, re.I):
        return "**Native UI — labelled hierarchy diagram.** Use only the elements and parent/child relationships named by this lesson; build the tree in narration order and keep the complete structure on screen."
    if re.search(r"debug|error|failure|fix|evidence|inspect", combined, re.I):
        return "**Native UI — evidence-led debugging workspace.** Show the actual symptom, source clue, one supported edit, and the same check after repair. Keep the app under investigation visible and do not invent output."
    if codes:
        return f"**Native UI — code editor for `{codes[0][0]}`.** Show the exact source excerpt, highlight the narrated lines in order, and connect the code to its actual output only when that result is supplied."
    return "**Native UI — source-matched board or illustration.** Label the exact objects and relationship in this scene. Use text and numbers alone when that is the clearest teaching surface; add a diagram only when it explains a real relationship stated in the source."


def scene_layout(lesson: dict, scene: dict, steps: list[dict], commands: list[str], templates: list[str],
                 windows: list[str], codes: list[tuple[str, list[str]]]) -> str:
    """Specify a scene's concrete screen arrangement from its authored artifacts."""
    title = clean(scene.get("title"))
    narration = clean(scene.get("narration"))
    role = clean(scene.get("role")).casefold()
    combined = " ".join([title, narration] + [t for step in steps for t in step_text(step)])
    data_items = [step.get("data") for step in steps if isinstance(step.get("data"), dict)]
    data = next((item for item in data_items if item), {})

    if is_ci_workflow(steps):
        source = next((clean(step.get("data", {}).get("src")) for step in steps
                       if isinstance(step.get("data"), dict) and clean(step["data"].get("src"))), "")
        lines = " / ".join(source.splitlines())
        return (f"Open the authored GitHub Actions YAML in VS Code (filename not supplied) and show these exact workflow lines: `{lines}`. Highlight `npm ci`, then `npm test`, then `npm run build` as workflow steps; point out the authored comment that no lint command is present and that `package.json` must be checked before adding one. "
                "Do not switch to a local terminal or invent job results; no CI run output was supplied for this scene.")

    is_attempt = is_attempt_scene(scene, templates)
    if is_attempt:
        surface = task_tool_surface(scene, steps, codes)
        instructions = [row for row in card_content(steps) if not row.startswith("```")]
        task_text = " / ".join(instructions[:8]) or clean(scene.get("narration"))
        starter = ""
        if codes:
            filename, lines = codes[0]
            starter = f" Open the exact starter `{filename}` and show its authored initial code: `{' / '.join(lines[:22])}`."
        elif "terminal" in surface:
            starter_path = re.search(r"\bL\d{3}_starter/?", clean(scene.get("narration")))
            starter = f" Start at `{starter_path.group(0)}` with the prompt ready and show only the files that the starter actually contains; do not pre-create the requested folder or files." if starter_path else " Start at the authored project root with the prompt ready; do not pre-run any task command."
        return (f"Use a warm cream task rail beside {surface}. Show the actual task stages in order: `{task_text}`.{starter} "
                "This is an attempt-before-solution scene: do not type or execute the requested changes, reveal a completed solution, or show results that the learner has not produced. Keep the relevant tool visible and hold each instruction long enough to be read.")

    if role == "hook":
        current_index = int(scene.get("index") or 0)
        for candidate in lesson.get("scenes") or []:
            if int(candidate.get("index") or 0) <= current_index:
                continue
            candidate_role = clean(candidate.get("role")).casefold()
            candidate_title = clean(candidate.get("title"))
            if candidate_role in {"hook", "orientation", "recap", "summary"} or "coming up" in candidate_title.casefold() or "next lesson" in candidate_title.casefold():
                continue
            candidate_steps = flat_steps(candidate)
            candidate_codes = collect_codes(candidate_steps)
            candidate_commands = collect_commands(candidate, candidate_steps, candidate_codes)
            candidate_templates = authored_templates(candidate_steps)
            candidate_windows = authored_windows(candidate_steps)
            has_artifact = bool(candidate_codes or candidate_commands or candidate_templates or any(w in candidate_windows for w in ("tm", "vs", "br", "dt", "wb")))
            if not has_artifact:
                continue
            candidate_layout = scene_layout(lesson, candidate, candidate_steps, candidate_commands, candidate_templates, candidate_windows, candidate_codes)
            return (f"Open with the actual subject title `{clean(lesson.get('title'))}` and a restrained preview of the first real teaching artifact from scene {int(candidate.get('index') or 0)} (`{candidate_title}`). "
                    f"Show that artifact as a brief teaser: {candidate_layout} Do not show a generic title gradient or begin the full demonstration before its scene.")

    if commands:
        command_text = "; then ".join(f"`{command}`" for command in commands)
        files = list(dict.fromkeys(FILE_RE.findall(" ".join([combined] + [line for _, lines in codes for line in lines]))))
        folder = next((name for name in ("codelaunch-site", "my-project") if name in combined), None)
        begins_with_mkdir = commands[0].split(None, 1)[0].casefold() in {"mkdir", "md"}
        if begins_with_mkdir:
            tree = "Start in the authored parent/starter directory; do not show the target folder before `mkdir` runs, then add it to the file pane."
        elif commands[0].split(None, 1)[0].casefold() in {"cd", "set-location", "sl"}:
            tree = "Begin in the current parent directory with the prompt visible. After the `cd` command, update only the prompt/current-folder indicator to the target; keep Explorer showing the same authored project tree."
        else:
            tree = (f"Keep a narrow File Explorer pane beside it with `{folder}/` as the current folder." if folder else "Keep the source-authored current directory visible beside the terminal.")
        creates_files = any(command.split(None, 1)[0].casefold() in {"touch", "new-item", "ni", "mkdir", "md"} for command in commands)
        contents = (("The source-authored names are " + ", ".join(f"`{name}`" for name in files) + "; reveal each only after the command that creates it runs.")
                    if files and creates_files else
                    ("Keep the authored file reference " + ", ".join(f"`{name}`" for name in files) + " visible in context; these commands do not create it.") if files else "")
        effects = []
        for command in commands:
            verb = command.split(None, 1)[0].casefold()
            if verb in {"python", "python3"} and re.search(r"(?:^|\s)-m\s+venv\s+([^\s]+)", command):
                environment = re.search(r"(?:^|\s)-m\s+venv\s+([^\s]+)", command).group(1)
                effects.append(f"create the `{environment}/` virtual-environment folder in the project view after the command; do not invent terminal output")
            elif verb in {"mkdir", "md"}:
                effects.append("add the new folder only after the command runs")
            elif verb in {"cd", "set-location", "sl"}:
                effects.append("change the prompt/current-folder indicator; show no invented output line")
            elif verb in {"touch", "new-item", "ni"}:
                effects.append("add exactly the named empty files after the command runs")
            elif verb in {"pwd", "get-location"}:
                effects.append("show only the path suffix promised by the narration; do not fabricate the learner's absolute path")
            elif verb in {"ls", "dir", "get-childitem"}:
                effects.append("list only the source-authored directory contents, preserving the current-folder context")
            else:
                effects.append("show only output supplied by this lesson; otherwise return to the prompt without a fabricated result")
        effect_text = "; then ".join(effects)
        guided_rail = " Keep the current spoken instruction in a warm paper-cream rail beside the terminal; move to the next step only at its narration cue." if role == "guided_practice" or "lv-gp" in templates else ""
        return (f"Put a readable, native terminal in the main area. Show the learner's current prompt, enter {command_text} in the authored order, and keep the prompt visible after each run. "
                f"{tree} {contents} Update the adjacent file view only at the command that changes or lists it. After each command, {effect_text}.{guided_rail}")

    if is_browser_server_flow(steps):
        return browser_server_layout(steps)

    heroes = hero_blocks(steps)
    if heroes:
        hero_class = clean(heroes[-1].get("c")) or "authored lesson hero"
        content = plain_html(heroes[-1].get("h"))
        if "project-brief" in hero_class:
            all_lesson_text = " ".join(clean(item.get("title")) + " " + clean(item.get("narration")) for item in lesson.get("scenes", []))
            files = list(dict.fromkeys(FILE_RE.findall(content + " " + narration)))
            folder = next((name for name in re.findall(r"[A-Za-z0-9_-]+", all_lesson_text) if name in {"codelaunch-site", "my-project"}), None)
            tree = (f"Show a real mini project tree rooted at `{folder}/` with " if folder else "Show a real mini project tree with ") + ", ".join(f"`{name}`" for name in files) if files else "Show the authored project deliverable"
            return (f"Use the actual `{hero_class}` composition with the heading `{title}`. Put the deliverable in a compact project-tree illustration ({tree}); "
                    "reveal each authored requirement with its narration cue. Keep the list readable and do not fill the screen with the voiceover transcript.")
        return (f"Use the actual `{hero_class}` composition with the authored heading and list: `{content.replace(chr(10), ' / ')}`. "
                "Reveal or highlight one authored item at the matching narration cue while keeping earlier items visible; do not reset to a blank card or print the full voiceover as a paragraph.")

    fragments = authored_fragments(steps)
    if fragments:
        fragment = fragments[0]
        summary, missing, fills = fragment_details(fragment, steps, lesson)
        visual = DESIGN_VISUALS.get(fragment, "Use the exact matching CodeLaunch library composition for this concept.")
        if fragment == "transactions":
            sql = next((" / ".join(lines) for filename, lines in codes if source_language(filename, "\n".join(lines)) == "SQL"), "")
            if not sql:
                sql_lines = [line for step in steps if isinstance(step.get("data"), dict)
                             for line in clean(step["data"].get("src")).splitlines() if line.strip()]
                sql = " / ".join(sql_lines)
            sql = sql or "the exact SQL operations supplied by this scene"
            return (f"Use the transaction illustration with the actual SQL as the main artifact: `{sql}`. Show the transaction boundary and the exact account identifiers/amount from that SQL; animate each UPDATE in order, then show COMMIT or ROLLBACK only when that statement occurs. "
                    "Use a result grid only for values explicitly returned by the source. This lesson does not provide opening balances, so show no invented balance figures or empty balance boxes.")
        if fragment == "dns-lookup" and not (fills.get("domain") and fills.get("ip")):
            records = "; ".join(row for row in card_content(steps) if re.search(r"\b(?:DNS|A/AAAA|CNAME|Domain Name System|Canonical Name)\b", row, re.I))
            return (f"Use a DNS record-flow illustration with only the authored concepts `{records or 'A/AAAA and CNAME record types'}`. Show a domain-name label moving to the resolver and distinguish an address record from a canonical-name record. No concrete domain or IP was authored here, so omit sample values, blank fields, and fake addresses.")
        if fragment == "component-tree-and-rendered-ui":
            app = fills.get("app_name", "the authored root component")
            child = fills.get("child_1", "the authored child component")
            example = "; ".join(f"`{key}` = `{value}`" for key, value in fills.items())
            code = " / ".join(line for _, lines in codes for line in lines)
            return (f"Use the actual React source and rendered page as one coherent lesson artifact. Draw `{app}` → `{child}` from the authored component tree{(' (' + example + ')') if example else ''}; show the actual rendered text only when it is present in the source. "
                    f"Keep the source excerpt visible and highlight the component that owns the rendered content{(': `' + code + '`') if code else ''}. Do not invent child components, props, or UI output.")
        supplied = (" Bind it to the authored values: " + "; ".join(f"`{key}` = `{value}`" for key, value in fills.items()) + ".") if fills else ""
        blank = (" The current storyboard leaves these design inputs empty: " + ", ".join(f"`{key}`" for key in missing) + ". Populate them from this lesson's source before rendering; do not show empty placeholders or substitute template defaults.") if missing else ""
        return f"Use the actual CodeLaunch `{fragment}` composition: {visual}{supplied}{blank} Keep the complete relevant illustration on screen until its explanation ends."

    figure_spec = figure_scene_spec(steps)
    if figure_spec and role not in {"knowledge_check", "question"}:
        return figure_spec[1]

    if "live-lab" in templates:
        html_source = plain_html(data.get("html"))
        css_source = plain_html(data.get("css"))
        pick = clean(data.get("pick"))
        if "same words" in title.casefold() or "different html structure" in title.casefold():
            return (f"Use one editor and its rendered browser page with the exact authored examples `{html_source.replace(chr(10), ' / ')}` and CSS `{css_source.replace(chr(10), ' / ')}`. "
                    f"Keep the two `Projects` lines visually equal in size, then highlight `{pick or 'the semantic heading'}` in the document outline to show the structural difference. Do not use a generic side example or unrelated page.")
        return (f"Use the live-lab's actual source and browser output. Show `{html_source.replace(chr(10), ' / ')}` with its authored styles `{css_source.replace(chr(10), ' / ')}`; "
                f"animate the stated change `{clean(data.get('changes'))}` and highlight `{pick}` only if the source identifies it. Keep editor and rendered result tied to this same example.")

    if "d-19" in templates or any(DESIGN_ALIASES.get(template) == "live-lab" for template in templates):
        data_code = next(("\n".join(map(str, step.get("data", {}).get("s_code_lines", [])))
                          for step in steps if isinstance(step.get("data"), dict) and step["data"].get("s_code_lines")), "")
        source = data_code or next((block for _, block, _ in lesson_source_blocks(lesson) if looks_like_source_code("HTML CODE", block)), "")
        source_lines = " / ".join(source.splitlines()[:14])
        filename = clean(data.get("s_filename")) or "the authored HTML file"
        render_title = clean(data.get("s_render_title"))
        render_h1 = clean(data.get("s_render_h1"))
        render_h2 = clean(data.get("s_render_h2"))
        render_p = clean(data.get("s_render_p"))
        render = "; ".join(part for part in [f"tab title: {render_title}" if render_title else "",
                                              f"visible h1: {render_h1}" if render_h1 else "",
                                              f"h2: {render_h2}" if render_h2 else "",
                                              f"paragraph: {render_p}" if render_p else ""] if part)
        render_note = f" The matching browser page must render only the authored result ({render})." if render else " Reveal only the rendered result authored for this file."
        return (f"Use a real VS Code editor and browser for the same lesson page. Keep `{filename}` and the exact authored HTML visible in the editor (`{source_lines}`); reveal and point to the matching browser result only when its effect is discussed."
                f"{render_note} Move focus between the editor and browser instead of shrinking both into a crowded split screen, and keep the same element/content in both views.")

    if "browser-server" in templates:
        return browser_server_layout(steps)
    if "design-vscode" in templates:
        project = clean(data.get("project")) or "the project named in the lesson"
        file_tree = clean(data.get("files"))
        parts = data.get("parts") or []
        part_names = [clean(str(part).split("|", 1)[0]) for part in parts if clean(part)]
        surfaces = ", ".join(f"{name}" for name in part_names) or "Explorer, selected file tab, editor, and integrated terminal"
        return (f"Recreate a recognizable VS Code application window. In Explorer show `{project}` with the exact authored tree `{file_tree.replace(chr(10), ' / ')}`; select the named example file in its tab and editor. "
                f"Label and reveal only the real workspace areas discussed: {surfaces}. Do not fill the editor or terminal with invented code/output.")
    if "project-folder" in templates:
        project = clean(data.get("project")) or "the authored project folder"
        files_value = data.get("files")
        files = " / ".join(clean(item) for item in files_value if clean(item)) if isinstance(files_value, list) else clean(files_value)
        return (f"Use a native File Explorer window with `{project}` as the root. Draw the exact nested folder/file tree from the lesson (`{files.replace(chr(10), ' / ')}` when supplied), then select the specific path or file being discussed. "
                "Do not replace this with a floating folder icon or an unrelated generic tree.")
    if "tree" in templates:
        trees = [clean(step.get("data", {}).get("tree")) for step in steps
                 if isinstance(step.get("data"), dict) and clean(step["data"].get("tree"))]
        if len(trees) >= 2:
            first = " / ".join(trees[0].splitlines())
            second = " / ".join(trees[1].splitlines())
            return (f"Use one white diagram canvas for `{title}`. First draw the authored project tree exactly: `{first}`. As the narration shifts to HTML, morph the same parent/child levels into the authored element tree: `{second}`. Label the first state `Project folders and files` and the second `HTML elements`; clear the project labels as the HTML tree takes over, then hold only the complete HTML tree through the final explanation. Do not show a generic folder icon or invent nodes.")
        source = clean(data.get("tree")) or clean(data.get("src")) or clean(data.get("files"))
        return (f"Use one white diagram canvas for `{title}`. Draw the exact authored hierarchy `{source.replace(chr(10), ' / ')}` with the named root and parent/child connectors. Reveal nodes in narration order, keep the completed tree visible, and do not add a second tree or stock nodes.")
    if "d-04" in templates:
        snippet = "\n".join(line for _, lines in codes for line in lines) or clean(data.get("src"))
        if not snippet:
            tag = clean(data.get("s_tag_name"))
            attrs = clean(data.get("s_tag_attrs"))
            content = clean(data.get("s_content"))
            attr_name, attr_value = clean(data.get("s_attr_name")), clean(data.get("s_attr_value"))
            alt = clean(data.get("s_alt_text"))
            examples = []
            if tag:
                attr_text = (" " + attrs.strip()) if attrs else ""
                examples.append(f"<{tag}{attr_text}>{content}</{tag}>")
            if attr_name and attr_value:
                examples.append(f"<img {attr_name}=\"{attr_value}\"" + (f" alt=\"{alt}\"" if alt else "") + ">")
            snippet = " then compare ".join(examples)
        return (f"Use one large white editor/diagram canvas for `{title}` with the exact authored markup `{snippet[:900].replace(chr(10), ' / ')}`. "
                "Keep each complete example visible while labeling only its actual tag name, attributes, content, and closing-tag status. When the narration moves from the paragraph to the image, replace the code focus in sequence on the same canvas; do not invent a stock example or imply that the void `img` element has a closing tag.")
    if role in {"knowledge_check", "question"}:
        prompt = " | ".join(card_content(steps)) or clean(scene.get("narration"))
        if codes:
            artifact = " Keep the authored code/source visible as the evidence area; place the question in a compact royal-blue rail beside it."
        else:
            artifact = " Use a royal-blue question card with the exact prompt and any authored choices; leave adequate space for the answer reveal on this same card."
        return (f"Show the source-authored question for `{title}`: `{prompt[:900]}`.{artifact} Hold the question for its authored pause, then reveal only its supported answer and reason on the same screen; do not insert a new quiz or answer before the narration cue.")
    if "lv-dbg" in templates or "debug" in scene.get("role", "").casefold():
        source = clean(data.get("src"))
        fixed = clean(data.get("fix"))
        outcome = plain_html(data.get("out"))
        source_files = list(dict.fromkeys(FILE_RE.findall(source)))
        fixed_files = list(dict.fromkeys(FILE_RE.findall(fixed)))
        affected = next((name for name in source_files if name in fixed_files), None) or next(iter(source_files or fixed_files), "the file named by the lesson")
        phase = title.casefold()
        href_old = re.search(r"href\s*=\s*['\"]([^'\"]+)['\"]", source, re.I)
        href_new = re.search(r"href\s*=\s*['\"]([^'\"]+)['\"]", fixed, re.I)
        correction = (f"change the authored href from `{href_old.group(1)}` to `{href_new.group(1)}`" if href_old and href_new else clean(data.get("fix")))
        is_reproduce = bool(re.search(r"reproduce|show the failure|before editing", phase))
        is_inspect = bool(re.search(r"inspect|evidence|clue|diagnos", phase))
        is_repair = bool(re.search(r"correct|fix|verify|retest|repair|make one change", phase))
        source_language_hint = source_language(data.get("exh"), source)
        if source_language_hint == "SQL":
            surface = "the database client's query editor and result grid"
        elif source_language_hint == "Python":
            surface = "VS Code's Python editor and integrated terminal"
        elif source_language_hint in {"HTML", "CSS", "JavaScript", "TypeScript", "TSX/React"} or ".html" in " ".join(source_files).casefold() or "href" in source.casefold():
            surface = "VS Code and the same project page in a browser"
        elif re.search(r"\bgit\b|\bnpm\b|\bpytest\b|\bpython\s+-", source, re.I):
            surface = "the project's terminal and its actual command output"
        else:
            surface = lesson_tool_surface(lesson, scene, steps, codes)
        tree = ""
        if source_files:
            tree = " Keep the actual project/file list visible: " + ", ".join(f"`{name}`" for name in source_files) + "."
        if is_reproduce:
            return (f"Use {surface}. Show only the initial condition and the observed symptom (`{outcome or 'use the exact observed result supplied by this scene'}`). "
                    f"Keep the source unchanged and do not reveal the cause or fix in this scene.{tree} Hold the symptom until its narration ends.")
        if is_inspect:
            evidence = source.strip() or clean(data.get("out"))
            return (f"Use {surface} to show the source evidence without editing it. Focus the exact authored clue in `{affected}`: `{evidence[:900]}`. "
                    f"Keep the reproduced symptom available for comparison, explain why the evidence supports the stated cause, and do not apply or preview the repair here.{tree}")
        if is_repair and fixed:
            if href_old and href_new:
                change_text = correction
            else:
                change_text = f"apply the exact authored correction: `{fixed[:900]}`"
            return (f"Use {surface}. Begin from the inspected source in `{affected}`; {change_text}. Only after the narrated edit, repeat the original check and show `{outcome or 'the authored post-fix result'}`. "
                    "Do not replay the failure animation; hold the corrected state to the end of this scene.")
        return (f"Use {surface} for the phase named `{title}`. Show only the state and evidence supplied by this lesson, keep the source unchanged unless this phase explicitly says to fix it, and do not introduce a stock bug or invented output.{tree}")
    if "lv-gp" in templates or role in {"guided_practice", "independent_practice"}:
        if "vs" in windows or codes or any(step.get("edit") for step in steps):
            filename = codes[0][0] if codes else next((clean(step.get("edit", {}).get("f")) for step in steps if isinstance(step.get("edit"), dict)), "the starter file")
            return (f"Use the real editor and starter project. Keep `{filename}` open with its surrounding structure visible; show the exact learner instruction in a warm paper-cream rail beside the active line, "
                    "then animate only the authored edit or selection. If a browser or DevTools result is part of this scene, switch to that same project only at its spoken cue.")
        if commands:
            return scene_layout(lesson, scene, steps, commands, [], windows, codes)
        surface = lesson_tool_surface(lesson, scene, steps, codes)
        artifact = nearest_lesson_artifact(lesson, scene)
        anchor = (f" Reuse the exact `{artifact[0]}` artifact from `{artifact[1]}` as context, but keep the starter/attempt state visible." if artifact else " Start from the named lesson starter asset; do not invent a parallel example.")
        instructions = plain_html(data.get("html")) or clean(data.get("src")) or clean(data.get("say")) or clean(scene.get("narration"))
        return (f"Use {surface}. Keep the task headed `{clean(data.get('exh')) or title}` and display its authored instruction as short, separate steps: `{instructions[:1100]}`. "
                f"Show the actual starter state where the learner will act; do not display a solution before the reveal cue.{anchor}")
    if is_next_lesson_scene(scene, templates):
        spec = structured_data(data)
        topics = clean(data.get("src"))
        next_lesson = following_lesson(lesson)
        next_title = clean(spec.get("heading")) or (clean(next_lesson.get("title")) if next_lesson else "the authored next-lesson title")
        artifact = first_teaching_artifact(next_lesson) if next_lesson else None
        preview = (f"Preview the first actual scene `{artifact[0]}` using {artifact[1]}." if artifact else "Show only the first topic's source-authored example.")
        return (f"Use a concise closing screen headed `{next_title}` with the authored topic list `{topics.replace(chr(10), ' / ')}`. {preview} Connect it to today's actual artifact, and keep all topics visible through the final spoken handoff. Do not print a cut-off narration excerpt, add an unrelated diagram, or end on a blank card.")
    if "lv-recap" in templates or role in {"recap", "summary"}:
        rows = card_content(steps)
        sources = lesson_source_blocks(lesson)
        artifact = next((f"`{filename}`" for filename, _, _ in sources if filename != "lesson source"), "the exact code, command, result, and diagram artifacts used in this lesson")
        recap_rows = " | ".join(rows[:6]) if rows else clean(scene.get("narration"))
        return (f"Use one navy recap screen headed `{title}`. Show the authored takeaways as distinct readable rows (`{recap_rows[:1000]}`), each paired with its own evidence from {artifact}. "
                "Reveal each row with its matching summary sentence, retain all earlier rows, and finish on the learner's stated takeaway.")
    if "dt" in windows:
        tab = "Elements" if re.search(r"nest|parent|child|dom|element", combined, re.I) else "Network" if re.search(r"request|response|http|fetch|network", combined, re.I) else "Console"
        source_file = codes[0][0] if codes else next((clean(step.get("edit", {}).get("f")) for step in steps if isinstance(step.get("edit"), dict)), "the named source file")
        evidence = next((" | ".join(clean(line) for line in (step.get("dt") or {}).get("l", [])) for step in steps if isinstance(step.get("dt"), dict) and (step.get("dt") or {}).get("l")), "the exact authored evidence lines")
        result = next((clean((step.get("br") or {}).get("ti")) for step in steps if isinstance(step.get("br"), dict) and clean((step.get("br") or {}).get("ti"))), "the same page")
        if "vs" in windows:
            edit = next((step.get("edit") for step in steps if isinstance(step.get("edit"), dict)), {})
            change = (f" Apply `{clean(edit.get('old'))}` → `{clean(edit.get('text'))}` at the narrated cue." if clean(edit.get("old")) and clean(edit.get("text")) else " Make only the source change authored for this scene.")
            return (f"Show `{source_file}` in the editor first.{change} Save, then switch to the same browser page and its DevTools `{tab}` tab. "
                    f"Keep this exact evidence readable without covering the page: `{evidence}`. Finish on the rendered result for `{result}`; do not use a separate generic example or simultaneous unrelated split screen.")
        return f"Show the lesson's actual page with browser DevTools open to the `{tab}` tab. Keep this exact evidence readable: `{evidence}`; focus the relevant row or node without covering the page."
    if "wb" in windows and "vs" in windows:
        if re.search(r"doctype|documenttype|standards mode|head and body", combined, re.I):
            return ("Start in VS Code at the exact `<!DOCTYPE html>` line above `<html>`. Transition to one document-level diagram showing the declaration outside the `<html>` root, "
                    "then `<html>` containing `<head>` and `<body>`, with a separate arrow to the browser's standards mode. Keep the declaration out of the element tree and do not show it as page text; never split the editor and diagram into unrelated panels.")
        return ("Start in the named source file and point to the exact structure being discussed. Transition to one connected diagram of the source's actual objects and relationships; "
                "retain the full diagram as the narration explains it, with no unrelated split panel.")
    if "vs" in windows and "br" in windows:
        filename = codes[0][0] if codes else next((clean(step.get("edit", {}).get("f")) for step in steps if isinstance(step.get("edit"), dict)), "the authored source file")
        source = " / ".join(codes[0][1][:18]) if codes else "the exact source lines supplied by this scene"
        page = browser_scene_layout(title, steps, narration)
        return (f"Use one coherent editor-to-browser sequence for the same project. Begin in VS Code with `{filename}` open and readable context: `{source}`. "
                f"At the spoken cue, switch focus to the matching browser state: {page} Do not shrink the two applications into an unrelated split screen or change the example between views.")
    if "lv-code" in templates or codes:
        filename = codes[0][0] if codes else "the file named by the lesson"
        return (f"Use the real editor with `{filename}` open and enough surrounding lines to show context. Highlight only the exact authored source line(s), then move to the same lesson's visible result if one is supplied. "
                "Keep a single artifact identity through the transition; do not substitute a generic board.")
    if "vs" in windows:
        filename = codes[0][0] if codes else next(iter(FILE_RE.findall(combined)), "the file named in the scene")
        return f"Show a recognizable VS Code window with the correct project folder in Explorer and `{filename}` selected. Keep the exact authored lines and surrounding structure visible; use the editor's selection/highlight for the narrated part."
    if "br" in windows:
        return browser_scene_layout(title, steps, narration)
    if "wb" in windows or "tree" in templates or re.search(r"nest|parent|child|hierarch|document structure", combined, re.I):
        return "Draw the exact named objects and relationships from this lesson as one connected diagram. Use labels from the source, attach each child to its actual parent, place document-level declarations outside the element tree, and keep previously explained nodes visible."
    card_rows = card_content(steps)
    if card_rows:
        heading = next((clean(step.get("card", {}).get("t")) for step in steps if isinstance(step.get("card"), dict) and clean(step["card"].get("t"))), title)
        kinds = [clean(step.get("card", {}).get("k")) for step in steps if isinstance(step.get("card"), dict)]
        if any(kind in {"def", "abbr"} for kind in kinds):
            artifact = supporting_code_for_concept(lesson, scene)
            if artifact:
                filename, lines = artifact
                excerpt = " / ".join(lines)
                return (f"Use a royal-blue definition card headed `{heading}`. Show the authored definition `{card_rows[0]}` with a matching excerpt from the same lesson's `{filename}`: `{excerpt}`. "
                        "Keep both visible; as each term or abbreviation is explained, highlight only its occurrence in the example. Do not add a generic side example or fill the card with the whole narration.")
        if any(kind in {"def", "abbr"} for kind in kinds):
            rows = " / ".join(card_rows[:5])
            if "next-step plan" in heading.casefold():
                return (f"Use a royal-blue definition card headed `{heading}`. Place the authored milestone as the starting point, then arrange only the named action types from `{card_rows[0]}` as a short sequence. "
                        "Keep the source's criteria `specific`, `time-bound`, and `independently actionable` visible as the qualities of a usable plan. Do not invent dates, sample applications, project names, or contacts.")
            return (f"Use a royal-blue definition card headed `{heading}`. Keep the full authored meaning readable beside the exact term, with these source lines: `{rows}`. "
                    "Use a related example only if this lesson supplies one; never fill empty space with an unrelated illustration.")
        return f"Use a light sky-blue lesson card headed `{heading}`. Show the exact authored points as separate readable lines and animate each with its narration cue. Add no stock example or decorative split panel; move any source-supported relationship diagram to a separate white board."
    return f"Use a scene-specific teaching surface for `{title}`. Put the exact named concept/example from the narration in the foreground, label each relationship clearly, and avoid adding an interface or illustration that is not supported by the lesson source."


def exact_material(lesson: dict, scene: dict, steps: list[dict], commands: list[str], codes: list[tuple[str, list[str]]]) -> list[str]:
    material: list[str] = []
    title_lower = clean(scene.get("title")).casefold()
    is_debug_reproduce = ("lv-dbg" in authored_templates(steps) or clean(scene.get("role")).casefold() == "misconception") and bool(re.search(r"reproduce|show the failure|before editing", title_lower))
    if commands:
        material.extend(f"Command: `{command}`" for command in commands)
    for filename, lines in ([] if is_debug_reproduce else codes):
        snippet = "\n".join(lines[:28])
        if len(lines) > 28:
            snippet += "\n… [remaining authored lines stay available in the editor; do not shrink or replace the example]"
        material.append(f"Source `{filename}`:\n\n```text\n{snippet}\n```")
    for fragment in authored_fragments(steps):
        detail, _, _ = fragment_details(fragment, steps, lesson)
        material.append(detail)
    for step in steps:
        hero = step.get("hero")
        if isinstance(hero, dict) and clean(hero.get("h")):
            hero_text = plain_html(hero.get("h"))
            material.append(f"Authored hero screen `{clean(hero.get('c'))}`: " + " | ".join(hero_text.splitlines()))
        card = step.get("card")
        if isinstance(card, dict) and not commands:
            if clean(card.get("t")):
                material.append("Packed card heading (restyle/reflow as needed): " + clean(card["t"]))
            rows = [clean(row) for row in card.get("r", []) or [] if clean(row)]
            material.extend("Packed card text cue (reflow; do not print narration as a paragraph): " + re.sub(r"^:[A-Za-z0-9_-]+:\s*", "", row) for row in rows)
            figure = card.get("figure")
            if isinstance(figure, dict) and figure.get("lines"):
                figure_lines = [clean(line) for line in figure["lines"] if clean(line)]
                if figure_lines and not figure_is_code(clean(figure.get("file")), figure_lines):
                    material.append(f"Authored visual figure `{clean(figure.get('file')) or 'lesson figure'}`: " + " | ".join(figure_lines))
        for pair in step.get("run") or []:
            if isinstance(pair, (list, tuple)) and len(pair) > 1 and pair[1]:
                output = pair[1] if isinstance(pair[1], list) else [pair[1]]
                material.append("Authored output: " + "; ".join(f"`{clean(line)}`" for line in output if clean(line)))
        edit = step.get("edit")
        if isinstance(edit, dict) and clean(edit.get("old")) and clean(edit.get("text")):
            filename = clean(edit.get("f")) or "the named file"
            material.append(f"Exact edit in `{filename}`: `{clean(edit['old'])}` → `{clean(edit['text'])}`")
            final = clean(edit.get("final"))
            if final:
                final_lines = final.splitlines()
                block = "\n".join(final_lines[:36])
                if len(final_lines) > 36:
                    block += "\n… [remaining final lines retained]"
                material.append(f"Final `{filename}` state:\n\n```html\n{block}\n```")
        browser = step.get("br")
        if isinstance(browser, dict):
            if clean(browser.get("u")):
                material.append("Browser address: `" + clean(browser["u"]) + "`")
            if clean(browser.get("ti")):
                material.append("Browser tab title: `" + clean(browser["ti"]) + "`")
            visible = plain_html(browser.get("h"))
            if visible:
                material.append("Browser visible content: " + " | ".join(visible.splitlines()))
        devtools = step.get("dt")
        if isinstance(devtools, dict):
            if clean(devtools.get("tab")):
                material.append("DevTools tab: `" + clean(devtools["tab"]) + "`")
            lines = devtools.get("l") or []
            if lines:
                material.append("DevTools evidence: `" + " | ".join(clean(line) for line in lines) + "`")

        data = step.get("data")
        if isinstance(data, dict):
            if clean(data.get("title")):
                material.append("Authored visual heading: " + clean(data["title"]))
            if clean(data.get("exh")):
                material.append("Authored label: " + clean(data["exh"]))
            for key, label in (("src", "Authored source/state"), ("out", "Authored expected/result state"), ("fix", "Authored corrected state")):
                value = clean(data.get(key))
                if not value:
                    continue
                if is_debug_reproduce and key in {"src", "fix"}:
                    continue
                if key == "src" and any(value == "\n".join(lines) for _, lines in codes):
                    continue
                if key in {"src", "fix"} and ("\n" in value or "<" in value or value.startswith(("touch ", "mkdir ", "cd "))):
                    block_lines = value.splitlines()
                    language = "bash" if key == "src" and commands and any(command in value for command in commands) else "text"
                    block = "\n".join(block_lines[:36])
                    if len(block_lines) > 36:
                        block += "\n… [remaining authored lines retained]"
                    material.append(f"{label}:\n\n```{language}\n{block}\n```")
                else:
                    material.append(f"{label}: {value}")
            for key, value in data.items():
                if key.startswith("s_") and value not in (None, "", [], {}):
                    if key == "s_code_lines" and isinstance(value, list):
                        material.append(f"Exact structured source `{clean(data.get('s_filename')) or 'lesson source'}`:\n\n```text\n" + "\n".join(map(str, value[:36])) + ("\nâ€¦ [remaining authored lines retained]" if len(value) > 36 else "") + "\n```")
                    elif isinstance(value, (dict, list)):
                        material.append(f"Authored `{key}` detail: " + json.dumps(value, ensure_ascii=False))
                    else:
                        material.append(f"Authored `{key}` detail: {clean(value)}")
            html_data = data.get("html")
            if isinstance(html_data, list):
                source_lines = plain_html(html_data).splitlines()
                if source_lines:
                    material.append("Authored HTML example:\n\n```html\n" + "\n".join(source_lines[:32]) + ("\n… [remaining authored lines retained]" if len(source_lines) > 32 else "") + "\n```")
            else:
                explanation = plain_html(html_data)
                if explanation:
                    material.append("Authored on-screen explanation: " + " | ".join(explanation.splitlines()))
            css_data = data.get("css")
            if isinstance(css_data, list) and css_data:
                material.append("Authored CSS example:\n\n```css\n" + "\n".join(clean(line) for line in css_data[:24]) + "\n```")
            for key in ("url", "req", "work", "res", "client", "server", "resource", "project", "file", "files", "terminal", "page", "head", "tree", "heading", "parts", "values", "mark", "note", "target", "pick", "changes"):
                value = data.get(key)
                if value is None or value == "" or value == [] or value == {}:
                    continue
                if isinstance(value, (dict, list)):
                    rendered = json.dumps(value, ensure_ascii=False, indent=2)
                else:
                    rendered = clean(value)
                if len(rendered) > 1400:
                    rendered = rendered[:1399].rstrip() + "…"
                material.append(f"Authored `{key}` detail: {rendered.replace(chr(10), ' / ')}")
    if not material:
        rows = card_content(steps)
        if rows:
            material.extend("On-screen source text: " + row for row in rows[:8])
        else:
            narration = clean(scene.get("narration"))
            sentence = re.split(r"(?<=[.!?])\s+", narration)[0] if narration else ""
            if sentence:
                material.append("Use this source statement as the visible teaching anchor: “" + sentence + "”")
    return list(dict.fromkeys(material))


def animation_plan(scene: dict, steps: list[dict], commands: list[str], windows: list[str]) -> list[str]:
    title = clean(scene.get("title"))
    role = clean(scene.get("role")).casefold()
    narration = clean(scene.get("narration"))
    combined = title + " " + narration
    if commands:
        result = ["Begin with the correct working directory and prompt; show the command being entered, then press Enter when the narration says to run it."]
        for command in commands:
            verb = command.split(None, 1)[0].casefold()
            if verb in {"mkdir", "md"}:
                result.append(f"After `{command}`, return to the prompt with no fabricated success output; add the named directory to the file view only after the command runs.")
            elif verb in {"touch", "new-item", "ni"}:
                result.append(f"After `{command}`, show the prompt and update the project file view with exactly the created names; do not imply that empty files already contain code.")
            elif verb in {"cd", "set-location", "sl"}:
                result.append(f"After `{command}`, change the terminal prompt/current-directory indicator to the named folder; do not show a made-up stdout line.")
            elif verb in {"pwd", "get-location"}:
                result.append(f"Type `{command}`, then reveal only the path evidence stated by the source. Keep any location-dependent prefix generic if the manuscript gives only the final folder name.")
            elif verb in {"ls", "dir", "get-childitem"}:
                result.append(f"Type `{command}`, then list only the files and folders that the source says are present; preserve the current directory context.")
            else:
                result.append(f"Show the result of `{command}` exactly as authored; if no output is provided, leave output blank and keep the prompt visible.")
        result.append("Hold the final terminal state through the closing narration, then hand off before the next scene begins.")
        return result
    if any(step.get("edit") for step in steps):
        return [
            "Keep the same file and application open while the learner sees the original state.",
            "Highlight and change only the exact old-to-new text supplied in the scene plan; animate the edit when the narrator describes it.",
            "Save and switch to the related browser or DevTools view only when its narration begins; show the exact visible result or evidence supplied.",
            "Hold the final result until this scene's narration ends, then hand off cleanly.",
        ]
    is_debug_scene = role in {"debug", "misconception"} or any(step.get("tpl") == "lv-dbg" for step in steps)
    if "dt" in windows or is_debug_scene or re.search(r"\bdebug(?:ging)?\b|\bfailure\b|\bregression check\b", title, re.I):
        return [
            "Show the initial symptom in the real page or tool before proposing a cause.",
            "Move focus to the exact source line, DOM node, console output, or file evidence named in the narration.",
            "Apply only the single supported fix, then repeat the original check and retain the evidence on screen.",
            "Keep each state until its narration is complete; do not let debug text continue into the next scene.",
        ]
    if role == "knowledge_check" or re.search(r"\b(?:question|predict|pause and think|quick check)\b", title, re.I):
        return [
            "Show the complete authored question and any supplied answer choices before the pause.",
            "Hold the question for the lesson's stated think time (use 3–5 seconds only when no duration is specified).",
            "Reveal the answer and its source-based reason on the same screen; keep the question visible for context.",
        ]
    if "wb" in windows and "vs" in windows:
        if re.search(r"doctype|documenttype|standards mode", combined, re.I):
            return [
                "Begin in VS Code with `<!DOCTYPE html>` visible above `<html>`; reveal and point to this source line as the narration names it.",
                "Switch to one document-level diagram: place the declaration outside the `<html>` root, then show `<html>` containing `<head>` and `<body>`; add the standards-mode effect only when described.",
                "Hold the complete tree and the declaration's separate position through the final explanation; do not place it inside the `<html>` branch or show it as page text.",
            ]
        return [
            "Show the authored source first and focus the exact structure being explained.",
            "Transition to one connected diagram, adding each source-named object and relationship at its narration cue.",
            "Keep the full relationship visible until this scene ends; do not split the source and diagram into unrelated panels.",
        ]
    if "wb" in windows or re.search(r"tree|nest|hierarchy|flow|process|sequence", combined, re.I):
        return [
            "Start with only the first named object or state.",
            "Add each related node, edge, arrow, or value exactly when it is explained; keep earlier relations visible.",
            "Finish with the full diagram and a clearly highlighted relationship; hold it through the explanation.",
        ]
    if "vs" in windows and "br" in windows:
        return [
            "Show the authored file and exact line first.",
            "Animate the source action (edit, save, or selection) at the matching narration cue.",
            "Switch to the same project in the browser and show the described result; use a transition instead of an unrelated split screen.",
            "Hold the result through its explanation and finish before the next scene starts.",
        ]
    if role in {"recap", "summary"} or "covered today" in title.casefold():
        return [
            "Bring back the lesson's actual artifacts in the same order they were taught.",
            "Highlight one artifact and its result per narration beat; retain the whole recap as a readable summary.",
            "End on the source-supported takeaway, not a duplicated objective list.",
        ]
    if is_next_lesson_scene(scene, authored_templates(steps)):
        return [
            "Show the named next topic and its first real artifact.",
            "Connect that preview to one concept or file from this lesson, then close without adding a quiz or new factual claim.",
        ]
    return [
        "Introduce the named object, code, value, or relationship before explaining it.",
        "Reveal or highlight only the part being described; leave previously explained context visible.",
        "Keep the completed visual on screen until the scene narration ends; remove blank tails, repeated loops, and early transitions.",
    ]


def scene_section(lesson: dict, scene: dict) -> list[str]:
    steps = flat_steps(scene)
    codes = collect_codes(steps)
    commands = collect_commands(scene, steps, codes)
    templates = authored_templates(steps)
    windows = authored_windows(steps)
    ui = desired_ui(lesson, scene, steps, commands, templates, windows, codes)
    layout = scene_layout(lesson, scene, steps, commands, templates, windows, codes)
    material = exact_material(lesson, scene, steps, commands, codes)
    animation = animation_plan(scene, steps, commands, windows)
    existing = []
    for template in templates:
        existing.append("template `" + template + "`")
    for fragment in authored_fragments(steps):
        legacy = LEGACY_BY_DESIGN.get(fragment)
        existing.append("design `" + fragment + (f"` / `{legacy}`" if legacy else "`") )
    for hero in hero_blocks(steps):
        if clean(hero.get("c")):
            existing.append("hero `" + clean(hero["c"]) + "`")
    existing.extend("window `" + WINDOWS.get(window, window) + "`" for window in windows)
    planned_route = ", ".join(dict.fromkeys(existing)) if existing else "No native application is currently encoded in the packed scene actions."
    if commands and "tm" not in windows:
        planned_route += " (mismatch: runnable command is packed to a non-terminal surface)"
    display_role = "independent_practice" if is_attempt_scene(scene, templates) else (clean(scene.get("role")) or "unspecified")

    lines = [
        f"### Scene {int(scene.get('index') or 0):02d} — {clean(scene.get('title')) or 'Untitled scene'}",
        "",
        f"- **Role:** `{display_role}` | **Current packed route:** {planned_route}",
        "- **Narration anchor:** “" + clean(scene.get("narration")) + "”",
        "- " + ui,
        "- **Recommended screen layout:** " + layout,
        "- **Exact source artifacts / on-screen labels:**",
    ]
    if material:
        lines.extend("  - " + item.replace("\n", "\n    ") for item in material)
    else:
        lines.append("  - Use the complete narration anchor and no invented example or output.")
    lines.append("- **Animation, in order:**")
    lines.extend("  " + str(index) + ". " + beat for index, beat in enumerate(animation, start=1))
    lines.append("")
    return lines


def build(lessons: list[dict]) -> str:
    global CURRICULUM_LESSONS
    CURRICULUM_LESSONS = lessons
    total = sum(len(lesson.get("scenes") or []) for lesson in lessons)
    route_scenes: dict[str, set[tuple[str, int]]] = {
        name: set() for name in ("Terminal", "VS Code/editor", "Browser", "DevTools", "Concept diagrams", "Guided/independent practice", "Debugging")
    }
    for lesson in lessons:
        lesson_id = clean(lesson.get("lesson_id"))
        for scene in lesson.get("scenes") or []:
            steps = flat_steps(scene)
            codes = collect_codes(steps)
            commands = collect_commands(scene, steps, codes)
            templates = authored_templates(steps)
            windows = authored_windows(steps)
            ui = desired_ui(lesson, scene, steps, commands, templates, windows, codes).casefold()
            key = (lesson_id, int(scene.get("index") or 0))
            if commands or "terminal" in ui:
                route_scenes["Terminal"].add(key)
            if "vs code" in ui or "editor" in ui or "vs" in windows or codes or any(template in templates for template in ("lv-code", "d-19", "design-vscode", "live-lab")):
                route_scenes["VS Code/editor"].add(key)
            if "browser" in ui or "br" in windows:
                route_scenes["Browser"].add(key)
            if "devtools" in ui or "dt" in windows:
                route_scenes["DevTools"].add(key)
            if re.search(r"diagram|hierarchy|tree|flowchart|process flow", ui) or "wb" in windows or "tree" in templates or any(DESIGN_ALIASES.get(template) in {"tree", "dom-tree-and-html-source", "decision-fork-if-else-flowchart"} for template in templates):
                route_scenes["Concept diagrams"].add(key)
            if is_attempt_scene(scene, templates) or clean(scene.get("role")).casefold() == "guided_practice" or "lv-gp" in templates:
                route_scenes["Guided/independent practice"].add(key)
            if clean(scene.get("role")).casefold() in {"debug", "misconception"} or "lv-dbg" in templates:
                route_scenes["Debugging"].add(key)
    lines = [
        "# Production visual specification — all curriculum scenes",
        "",
        f"**Coverage:** {len(lessons)} lessons, {total} scenes. **Factual source:** the current `lesson_plans.json` scene narration and packed actions. **Purpose:** prescribe a concrete, realistic screen and animation for each scene; a sparse current preview is not approval of its design.",
        "",
        "## Production rules",
        "",
        "- Use the real tool named by the lesson: terminal for shell commands, VS Code for source edits, browser for rendered pages, DevTools for inspection, and a diagram board for relationships that need a diagram.",
        "- Preserve authentic native application surfaces. Apply the lesson-card palette only to supporting teaching cards: royal blue for definitions, abbreviations, and thinking questions; warm paper cream for guided steps, navy for recap, and light sky blue for other lesson cards. A diagram lesson board remains white.",
        "- Make text, code, outputs, and highlights readable against each card's background; choose a separate high-contrast highlight treatment per palette. Use only icons that identify a real tool or subject, not filler decoration.",
        "- If an authored action is packed as a text card but the narration teaches a runnable command, the intended screen is the terminal. Do not let a generic card override the subject's native UI.",
        "- Keep code, filenames, commands, outputs, URLs, labels, and values faithful to the current lesson source. Never invent output, sample data, errors, or project files.",
        "- Do not print the full narration as on-screen copy. Use exact code, commands, results, diagram labels, and short lesson terms as the visual; narration stays in voiceover unless the scene is explicitly a reading or guided-task card.",
        "- Keep one coherent workspace. Move focus between its tools in narration order. Use split views only for a direct comparison of the same artifact and state.",
        "- Animate each spoken action at its narration cue. Keep text readable until it has been spoken; hold the finished state through the scene ending and hand off before the next scene.",
        "- A lesson board is appropriate when a concept or number is clearer there. Do not force an interface, icon, diagram, or motion when the source is best taught with clear text and numbers.",
        "- Questions stay visible during the pause and answer reveal. Reveal the answer on the same screen after the authored think time.",
        "- A debug scene must show the actual failure, evidence, one supported change, and a repeat of the original check.",
        "",
        "## Native visual routes represented",
        "",
        "Counts below are distinct scenes inferred from the recommended screen plans and may overlap. The scene entries that follow name the exact artifact, tool surface, visible state, and animation order for each route.",
        "",
        "| Visual route | Scenes |",
        "|---|---:|",
    ]
    lines.extend(f"| {name} | {len(keys)} |" for name, keys in route_scenes.items())
    lines.extend([
        "",
        "## Known routing correction: L001 command demonstration",
        "",
        "The current packed frames for L001 scenes 07–11 use lesson-board demo cards, even though the narration teaches shell commands. Their intended screen is a Bash terminal with a project file view. Each command must execute in the shown working directory; silent commands return to the prompt without fabricated output.",
        "",
        "| Scene | Terminal action | Required visible consequence |",
        "|---|---|---|",
        "| L001-07 | `mkdir codelaunch-site` | Prompt returns; the new folder appears in the file view. |",
        "| L001-08 | `cd codelaunch-site` | Prompt/current directory changes to the project folder. |",
        "| L001-09 | `touch index.html style.css script.js` | Prompt returns; exactly those empty files appear. |",
        "| L001-10 | `pwd` | Show the path evidence described in the narration; do not invent a learner-specific absolute path. |",
        "| L001-11 | `ls` | List the three authored filenames in the current project folder. |",
        "",
        "## Scene index",
        "",
    ])
    for lesson in lessons:
        anchor = re.sub(r"[^a-z0-9-]+", "-", clean(lesson.get("lesson_id")).casefold()).strip("-")
        lines.append(f"- [{clean(lesson.get('lesson_id'))} — {clean(lesson.get('title'))}](#{anchor}) ({len(lesson.get('scenes') or [])} scenes)")
    for lesson in lessons:
        lesson_id = clean(lesson.get("lesson_id"))
        title = clean(lesson.get("title"))
        lines.extend(["", f'<a id="{lesson_id.casefold()}"></a>', "", f"## {lesson_id} — {title}", ""])
        if clean(lesson.get("source_type")):
            lines.append(f"**Plan source:** `{clean(lesson['source_type'])}`. **Course:** `{clean(lesson.get('course'))}`.")
            lines.append("")
        for scene in lesson.get("scenes") or []:
            lines.extend(scene_section(lesson, scene))
    lines.extend([
        "## Review gates before rendering",
        "",
        "- [ ] The application or board matches the scene's real subject and source actions.",
        "- [ ] Every visible command, code line, path, output, and label is supported by the manuscript or lesson plan.",
        "- [ ] Each animation change occurs with the narration that explains it; no text exits early.",
        "- [ ] The final visual is complete, readable, and held until this scene's narration ends.",
        "- [ ] Debug, guided practice, recap, and next-lesson scenes use their lesson-specific artifacts rather than generic filler.",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    lessons = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    BRIEF_PATH.write_text(build(lessons), encoding="utf-8")
    count = sum(len(lesson.get("scenes") or []) for lesson in lessons)
    print(f"Wrote {BRIEF_PATH} — {len(lessons)} lessons, {count} scenes")


if __name__ == "__main__":
    main()
