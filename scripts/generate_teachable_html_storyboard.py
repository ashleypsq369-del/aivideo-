"""Turn the complete CodeLaunch scene script into an HTML-first teaching storyboard.

The scene script is already sourced from all 130 manuscripts.  This pass adds
one implementable HTML teaching beat for every narrated sentence.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "CODELAUNCH_SCENES.md"
OUTPUT = ROOT / "BOAME_TEACHABLE_HTML_STORYBOARD.md"


def tidy(value: object) -> str:
    text = str(value or "").replace("\ufffd", "")
    return re.sub(r"\s+", " ", text).strip()


def repair(value: object) -> str:
    text = tidy(value)
    for _ in range(2):
        if not any(mark in text for mark in ("Ã", "Â", "â", "ð", "ï")):
            break
        try:
            candidate = text.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            break
        if candidate == text:
            break
        text = candidate
    return text


def split_sentences(value: str) -> list[str]:
    text = repair(value)
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if len(part.strip()) > 2]


def safe(value: object) -> str:
    return repair(value).replace("|", r"\|")


def family(text: str) -> str:
    value = repair(text).casefold()
    rules = [
        ("html", ("html", "doctype", "element", "nesting", "heading", "semantic", "dom tree", "tag", "paragraph")),
        ("terminal", ("terminal", "mkdir", "touch", "pwd", "ls", "cd ", "shell", "command", "working directory")),
        ("path", ("path", "href", "src", "relative", "folder", "file", "navigation", "image", "domain", "dns", "https")),
        ("css", ("css", "selector", "cascade", "inherit", "box model", "flex", "grid", "responsive", "viewport", "breakpoint", "typography", "colour", "color")),
        ("javascript", ("javascript", "variable", "type coercion", "operator", "condition", "truthy", "loop", "array", "object", "function", "scope", "module", "fetch", "async", "promise", "localstorage", "event", "listener", "form")),
        ("git", ("git", "repository", "commit", "branch", "remote", "pull request", "merge", "github", "staging")),
        ("python", ("python", "interpreter", "virtual environment", "list", "tuple", "dictionary", "set", "string", "pandas", "pytest", "exception", "class", "filesystem", "csv", "requests")),
        ("api", ("api", "http", "request", "response", "fastapi", "openapi", "endpoint", "crud", "cors", "json")),
        ("database", ("sql", "database", "postgres", "table", "join", "query", "index", "transaction", "migration", "schema", "aggregate")),
        ("security", ("authentication", "authorisation", "authorization", "password", "role", "permission", "secret", "threat", "vulnerab", "cors", "trust boundary")),
        ("react", ("react", "jsx", "component", "props", "state", "effect", "controlled input", "render", "routing", "next.js", "design system")),
        ("testing", ("test", "assertion", "coverage", "ci", "cd", "pipeline", "github actions", "end-to-end")),
        ("operations", ("container", "docker", "runtime", "monitor", "observability", "reliability", "performance", "profiling", "production", "deployment", "configuration")),
        ("architecture", ("architecture", "separation", "layer", "refactor", "technical debt", "readable", "interface", "documentation", "planning", "review")),
        ("capstone", ("capstone", "product", "problem framing", "prototype", "portfolio", "defence", "defense", "assessment")),
    ]
    for name, terms in rules:
        if any(term in value for term in terms):
            return name
    return "system"


RENDER = {
    "html": {
        "frame": "Three synchronized panes: HTML source editor on the left, DOM/semantic tree in the middle, browser preview on the right.",
        "seed": "Show the current source and a neutral page before the new element or relationship is added.",
        "animate": "Highlight the exact tag, draw a nesting guide to its parent, add the node at the correct indentation, then render only the affected page region.",
        "code": "Keep the exact HTML line large in a monospace editor; show opening tag, content, closing tag, and attributes as separate highlighted tokens.",
        "evidence": "The DOM tree indentation, browser output, document outline, or computed role must change in the way the narration predicts.",
        "learner": "Pause with the next node or tag hidden. Ask the learner to predict its parent, visible result, or accessibility role, then reveal and let them compare.",
        "shell": "<article class='beat html-beat'><pre class='source-code'></pre><ol class='dom-tree'></ol><iframe class='browser-preview'></iframe></article>",
    },
    "terminal": {
        "frame": "Terminal on the left, project file tree above or beside it, and the real browser/editor result on the right.",
        "seed": "Show the current prompt, working directory, and file tree before the command is typed.",
        "animate": "Type the command character by character, submit it, update the prompt or file tree, and keep success silence or the exact error visible.",
        "code": "Use a terminal-style code panel with shell name, prompt, command, cursor, and output rows. Never replace a command with an unexplained finished screenshot.",
        "evidence": "The prompt path, file list, exit/error row, or browser/editor state proves exactly what the command changed.",
        "learner": "Pause before Enter. Ask what will appear, how many files will exist, or which directory the prompt will show. Reveal the output only after the prediction.",
        "shell": "<article class='beat terminal-beat'><div class='terminal'><pre class='command-line'></pre><pre class='terminal-output'></pre></div><div class='file-tree'></div><div class='result-preview'></div></article>",
    },
    "path": {
        "frame": "File tree and current-page marker on the left, path segments and resolving arrow in the middle, browser/Network result on the right.",
        "seed": "Show the current document path and the target resource as separate nodes.",
        "animate": "Move the current-page marker through each segment, resolve the link, then show the loaded resource; for an error, stop the arrow at the first missing segment.",
        "code": "Display href/src/URL text and the exact path beside a monospace file tree. Highlight only the segment being discussed.",
        "evidence": "A successful resource row, browser page, image, or a reproducible missing-resource error must match the resolved path.",
        "learner": "Ask the learner to choose the next path segment or identify the first mismatch before the arrow resolves.",
        "shell": "<article class='beat path-beat'><div class='file-tree'></div><div class='path-ruler'></div><pre class='source-code'></pre><div class='network-result'></div></article>",
    },
    "css": {
        "frame": "CSS editor on the left, cascade/computed/measurement panel in the middle, rendered page and responsive viewport on the right.",
        "seed": "Show the unstyled or incorrectly styled element with its current computed values.",
        "animate": "Reveal selector, property, and value; rank competing rules; update the computed value; then animate the measured visual change or responsive reflow.",
        "code": "Keep the active declaration visible with selector, property, value, custom property, media query, or layout track highlighted.",
        "evidence": "Computed style, box dimensions, alignment, contrast, line wrapping, or viewport layout visibly confirms the rule.",
        "learner": "Pause before applying the declaration and ask which element changes, which rule wins, or where the item moves at the next width.",
        "shell": "<article class='beat css-beat'><pre class='css-source'></pre><div class='computed-styles'></div><div class='rendered-page'></div></article>",
    },
    "javascript": {
        "frame": "JavaScript editor on the left, runtime memory/DOM/event/network trace in the middle, browser UI and Console on the right.",
        "seed": "Show initial values, DOM state, or pending request before the statement/event executes.",
        "animate": "Highlight one line, move values through bindings or callbacks, update the runtime/DOM state, and print or render the result.",
        "code": "Show the exact statement, function, callback, selector, condition, or async branch. Keep source and live value visible together.",
        "evidence": "Console value, breakpoint state, changed DOM, visible UI state, network response, or Promise status must be observable.",
        "learner": "Pause before execution and ask for the output, selected element, branch, or next state. Let the learner change one input and rerun.",
        "shell": "<article class='beat javascript-beat'><pre class='js-source'></pre><div class='runtime-trace'></div><div class='browser-ui'></div><pre class='console'></pre></article>",
    },
    "git": {
        "frame": "Editor/diff on the left, Git three-zone status and commit graph in the middle, remote/review/deployed page on the right.",
        "seed": "Show branch, working-tree status, and current commit before the action.",
        "animate": "Make one edit, show it as unstaged, stage selected lines, create a commit node, push/merge, and refresh the remote or deployed result.",
        "code": "Display the exact command or diff lines with prompt, branch, commit ID, and changed file name.",
        "evidence": "Status, diff, log, branch graph, review check, remote commit, or deployed URL must verify the action.",
        "learner": "Pause before staging/committing/merging and ask what is included, which branch changes, or what conflict will appear.",
        "shell": "<article class='beat git-beat'><pre class='git-command'></pre><pre class='diff'></pre><div class='commit-graph'></div><div class='remote-result'></div></article>",
    },
    "python": {
        "frame": "Python editor/notebook on the left, interpreter/stack/data transformation in the middle, terminal/test/data output on the right.",
        "seed": "Show interpreter/environment and input values before execution.",
        "animate": "Run one statement or cell, trace values through the operation, reveal output or traceback, and update the file/table/API result.",
        "code": "Show the exact Python line with active indentation, variable values, exception line, DataFrame column, or test assertion.",
        "evidence": "Output, traceback, test result, file contents, request response, or data shape must visibly match the narrated result.",
        "learner": "Pause before running and ask for the value/type/exception or resulting rows. Let the learner edit one input and rerun.",
        "shell": "<article class='beat python-beat'><pre class='python-source'></pre><div class='python-runtime'></div><pre class='python-output'></pre><div class='data-result'></div></article>",
    },
    "api": {
        "frame": "API client/request on the left, server/router/validation/service pipeline in the middle, response/log/database result on the right.",
        "seed": "Show method, URL, headers/body, and idle server before the request.",
        "animate": "Send the request across each boundary, pause at validation/authentication, then return status, headers, JSON, and timing.",
        "code": "Keep request method/path/body, route handler, model/schema, and response JSON readable and synchronized.",
        "evidence": "Status, response body, server log, request ID, database effect, or OpenAPI contract proves the outcome.",
        "learner": "Pause before sending and ask which route/status/body will result. Let the learner alter one field and compare the response.",
        "shell": "<article class='beat api-beat'><pre class='request'></pre><div class='server-pipeline'></div><pre class='response-json'></pre><pre class='server-log'></pre></article>",
    },
    "database": {
        "frame": "SQL editor on the left, schema/plan/transaction flow in the middle, table rows and API result on the right.",
        "seed": "Show the relevant tables, constraints, rows, and database state before the query or migration.",
        "animate": "Highlight SQL clauses, move rows through filter/join/aggregate operations, then render result rows or commit/rollback state.",
        "code": "Show exact SQL, table/column names, key connectors, query plan node, migration step, and row count.",
        "evidence": "Result grid, changed rows, constraint error, query plan, migration state, or API response must verify the claim.",
        "learner": "Pause before running and ask which rows survive, how many groups appear, or whether the transaction commits.",
        "shell": "<article class='beat database-beat'><pre class='sql-source'></pre><div class='schema-canvas'></div><div class='query-plan'></div><table class='result-grid'></table></article>",
    },
    "security": {
        "frame": "User/browser on the left, trust boundary and policy checks in the middle, API/database/secret store/audit result on the right.",
        "seed": "Show the request and masked identity/configuration before the policy decision.",
        "animate": "Trace identity and input across the boundary, reveal authentication/authorization/validation, then allow or reject with a safe result.",
        "code": "Show middleware/policy/configuration with secrets masked; highlight the exact check or unsafe line.",
        "evidence": "Allowed/denied response, audit event, masked configuration, validation message, or blocked exploit path proves the behavior.",
        "learner": "Pause before the boundary decision and ask whether the action is allowed, what evidence is needed, or what must be rotated.",
        "shell": "<article class='beat security-beat'><div class='trust-boundary'></div><pre class='policy-code'></pre><div class='decision'></div><pre class='audit-log'></pre></article>",
    },
    "react": {
        "frame": "Component tree and source on the left, props/state/effect/network trace in the middle, browser UI on the right.",
        "seed": "Show current props/state and the corresponding rendered UI before the event or data change.",
        "animate": "Move the event/data into state, re-render the affected component branch, and update loading/error/success UI; show cleanup for effects.",
        "code": "Keep component, JSX, props, state setter, effect dependency, route, or form value visible beside the live component.",
        "evidence": "Component tree, state value, rendered UI, request status, focus, or test assertion must prove the transition.",
        "learner": "Pause before the setter/effect/navigation and ask which component changes and what the next UI state is.",
        "shell": "<article class='beat react-beat'><pre class='component-source'></pre><div class='component-tree'></div><div class='props-state'></div><div class='react-preview'></div></article>",
    },
    "testing": {
        "frame": "Test source and fixture on the left, execution/assertion trace in the middle, runner/CI result on the right.",
        "seed": "Show setup/input and expected result before execution.",
        "animate": "Run setup, perform action, capture actual result, compare to expected, and reveal pass/fail with the exact assertion.",
        "code": "Show test name, input, action, assertion, fixture, and job command with the failing line highlighted when needed.",
        "evidence": "Actual-versus-expected output, test duration, coverage/job status, and regression result must be readable.",
        "learner": "Pause before running and ask what the test protects or which assertion fails. Let the learner change one input or repair one cause.",
        "shell": "<article class='beat testing-beat'><pre class='test-source'></pre><div class='execution-trace'></div><div class='assertion'></div><div class='test-result'></div></article>",
    },
    "operations": {
        "frame": "Source/build on the left, runtime/container/dependency map in the middle, deployment dashboard/logs/metrics/health on the right.",
        "seed": "Show version, environment, configuration labels, and healthy baseline before the operational action.",
        "animate": "Move a known artifact through the runtime, emit logs/metrics, cross a threshold, then follow the recovery/runbook path.",
        "code": "Show deployment/config/container/workflow commands and keep secrets masked.",
        "evidence": "Version ID, health response, log fields, metric change, alert, rollback, or smoke-test result proves the state.",
        "learner": "Pause before promotion/rollback/recovery and ask which evidence to inspect first and what healthy state looks like.",
        "shell": "<article class='beat operations-beat'><div class='artifact-flow'></div><pre class='ops-command'></pre><div class='runtime'></div><div class='telemetry'></div></article>",
    },
    "architecture": {
        "frame": "Requirement and user outcome on the left, bounded architecture/dependencies in the middle, code diff/test/documentation evidence on the right.",
        "seed": "Show current responsibility boundaries and the requirement before the design/refactor decision.",
        "animate": "Trace requirement to decision, affected module/interface, and resulting behavior; for refactoring compare before/after graphs.",
        "code": "Show relevant interface/module/diff/documentation lines with ownership and dependency direction labelled.",
        "evidence": "Test result, review comment, changed dependency graph, README step, or measurable behavior proves the decision.",
        "learner": "Pause before the design choice and ask which responsibility owns the change, what trade-off exists, and how it will be checked.",
        "shell": "<article class='beat architecture-beat'><div class='requirement'></div><div class='boundary-map'></div><pre class='diff'></pre><div class='evidence'></div></article>",
    },
    "capstone": {
        "frame": "User problem and acceptance criteria on the left, product/technical artifact pipeline in the middle, working system and evidence board on the right.",
        "seed": "Show the current milestone, requirement ID, risk, and artifact status before the next step.",
        "animate": "Move one user journey through problem, prototype, architecture, implementation, testing, deployment, and defence; carry the requirement ID along.",
        "code": "Show the exact artifact being built: wireframe, API, schema, component, test, deployment record, or portfolio evidence.",
        "evidence": "Acceptance result, working user journey, test/deployment proof, decision record, or defence answer must remain visible.",
        "learner": "Pause before the milestone transition and ask what is ready, what evidence is missing, and what bounded next action closes the gap.",
        "shell": "<article class='beat capstone-beat'><div class='user-journey'></div><div class='artifact-lane'></div><div class='working-result'></div><div class='evidence'></div></article>",
    },
    "system": {
        "frame": "The real tool implied by the sentence on the left, a labelled mechanism/state diagram in the middle, and the observable result on the right.",
        "seed": "Show the current state before the action.",
        "animate": "Highlight the cause, move through each state transition, and stop on the result long enough to compare it with the prediction.",
        "code": "Show the exact source line, command, configuration, or UI control named by the narration.",
        "evidence": "Use the real output, UI change, status, log, test, or artifact as proof.",
        "learner": "Pause before the action and ask for a prediction, then reveal and compare.",
        "shell": "<article class='beat system-beat'><div class='source-ui'></div><div class='mechanism'></div><div class='result-ui'></div></article>",
    },
}


def classify(sentence: str, scene_title: str, role: str) -> str:
    text = repair(" ".join((sentence, scene_title, role))).casefold()
    if "?" in sentence or any(word in text for word in ("predict", "pause and decide", "which command", "what will", "where can you", "try this from memory")):
        return "prediction"
    if any(word in text for word in ("error", "fail", "failure", "wrong", "broken", "missing", "bug", "debug", "rejected", "invalid", "incorrect", "does not", "cannot")):
        return "failure"
    if "task" in text or "deliverable" in text or "independent" in text or "complete the" in text:
        return "task"
    if any(word in text for word in ("type ", "click", "open ", "select ", "run ", "create ", "add ", "write ", "enter ", "press ", "save ", "use ", "inspect ", "make ", "build ", "move ", "choose ")):
        return "action"
    if any(word in text for word in ("sends", "receives", "flows", "moves", "returns", "becomes", "then", "after", "inside", "between", "across", "changes")):
        return "mechanism"
    if role.casefold() in ("knowledge_check", "check"):
        return "prediction"
    return "explanation"


def parse_scenes(text: str) -> list[dict]:
    # A few early generated lesson sections do not have an anchor, so the
    # lesson heading is the authoritative boundary.
    lesson_matches = list(re.finditer(r"(?m)^## L(\d{3}) [^\n]*\n", text))
    lessons: list[dict] = []
    for index, match in enumerate(lesson_matches):
        start = match.end()
        end = lesson_matches[index + 1].start() if index + 1 < len(lesson_matches) else len(text)
        block = text[start:end]
        heading = match.group(0).strip()
        title = repair(heading.split(" ", 2)[-1])
        manuscript = re.search(r"(?m)^Manuscript:\s*(.+)$", block)
        scene_matches = list(re.finditer(r"(?m)^(?:##|###) (\d{2})\. ([^\n]+)\n", block))
        scenes: list[dict] = []
        for scene_index, scene_match in enumerate(scene_matches):
            scene_start = scene_match.end()
            scene_end = scene_matches[scene_index + 1].start() if scene_index + 1 < len(scene_matches) else len(block)
            scene_block = block[scene_start:scene_end]
            role_match = re.search(r"(?m)^Role:\s*(.+)$", scene_block)
            narration_match = re.search(r"(?ms)(?:\*\*Narration\*\*|^#### Narration)\s*\n+(.*?)(?=\n\s*(?:\*\*Visual design and animation\*\*|#### Visual design and animation))", scene_block)
            visual_match = re.search(r"(?ms)(?:\*\*Visual design and animation\*\*|#### Visual design and animation)\s*\n+(.*?)(?=\n\s*(?:\*\*Manuscript reference\*\*|---\s*$|###?\s+\d{2}\.)|\Z)", scene_block)
            narration = repair(narration_match.group(1)) if narration_match else ""
            visual = repair(visual_match.group(1)) if visual_match else ""
            if not narration:
                continue
            cues = [repair(x) for x in re.findall(r"(?m)^(?:\s*(?:\d+\.|- Run [^\n]+)\s+)(.*)$", visual) if tidy(x)]
            if not cues:
                cues = [visual.strip()]
            scenes.append({
                "number": scene_match.group(1),
                "title": repair(scene_match.group(2)),
                "role": repair(role_match.group(1)) if role_match else "teaching",
                "narration": narration,
                "visual": visual,
                "cues": cues,
            })
        lessons.append({"id": f"L{match.group(1)}", "title": title, "manuscript": repair(manuscript.group(1)) if manuscript else "", "scenes": scenes})
    return lessons


def beat_markdown(lesson: dict, scene: dict, sentence: str, sentence_index: int, cue: str) -> list[str]:
    # Do not classify from the full visual cue: a cue may mention a future
    # file name such as index.html while the current sentence is teaching a
    # terminal action.  The lesson, scene, and sentence are the teaching
    # context; the cue is the implementation detail.
    combined = " ".join((lesson["title"], scene["title"], scene["role"], sentence))
    fam = family(combined)
    spec = RENDER[fam]
    mode = classify(sentence, scene["title"], scene["role"])
    words = max(1, len(sentence.split()))
    duration = max(3.0, round(words * 0.34 + (3.0 if mode == "prediction" else 1.0), 1))
    sentence_id = f"{lesson['id'].lower()}-{scene['number']}-{sentence_index:02d}"
    state = {"explanation": "definition", "mechanism": "mechanism", "action": "active", "prediction": "prediction", "failure": "error", "task": "task"}[mode]
    if mode == "prediction":
        action = "Hold the answer/result hidden for 3–5 seconds, then reveal it and let the learner compare the prediction."
    elif mode == "failure":
        action = "Show the failure first, then reveal only the evidence needed to locate it; apply one repair and replay the same action."
    elif mode == "action":
        action = "Animate the pointer/keyboard/typed command or code line exactly when the narration names the action, then hold the result."
    elif mode == "mechanism":
        action = "Animate each causal transition in order; never cut from the starting state directly to the finished result."
    elif mode == "task":
        action = "Show the task brief and starter state, pause before the solution, then show the acceptance evidence."
    else:
        action = "Reveal the label, diagram, code, and result progressively so the learner can connect the words to the visible system."
    return [
        f"#### {sentence_id} — sentence {sentence_index:02d} ({mode})",
        "",
        f"**Narration (speak exactly):** {sentence}",
        "",
        f"**Base scene cue:** {cue}",
        "",
        f"**HTML frame:** {spec['frame']}",
        "",
        f"**Starting state:** {spec['seed']}",
        "",
        f"**What appears in the code/UI:** {spec['code']}",
        "",
        f"**Animation / timing ({duration}s minimum):** 0.00s set data-state={state}; 0.35s highlight the source token or control named in the sentence; 0.80s {action} 1.80s {spec['animate']} Hold the final state for the remainder of the sentence, then leave the result visible for the next beat.",
        "",
        f"**What the learner must notice:** {spec['evidence']}",
        "",
        f"**Learner action:** {spec['learner']}",
        "",
        f"**HTML structure to implement:**",
        "",
        "~~~html",
        spec["shell"],
        f"<!-- data-lesson={lesson['id']} data-scene={scene['number']} data-sentence={sentence_index:02d} data-mode={mode} -->",
        "~~~",
        "",
        f"**Sync rule:** The active source line, moving pointer/arrow, UI change, and narrated sentence must share data-beat={sentence_id}. Do not advance the visual until the result/evidence named above is visible.",
        "",
    ]


def lesson_markdown(lesson: dict) -> list[str]:
    scenes = lesson["scenes"]
    lines = [
        f"<a id={lesson['id'].lower()}></a>",
        f"## {lesson['id']} — {lesson['title']}",
        "",
        f"**Source manuscript:** {lesson['manuscript']}",
        f"**Scenes:** {len(scenes)}",
        "",
        "**Teaching rule for this lesson:** every narrated sentence below is a separate audiovisual beat. The HTML implementation must keep the source/code panel, mechanism diagram, real UI state, and result/evidence synchronized with that sentence.",
        "",
    ]
    sentence_total = 0
    for scene in scenes:
        scene_sentences = split_sentences(scene["narration"])
        lines.extend([
            f"### Scene {scene['number']} — {scene['title']}",
            "",
            f"**Role:** {scene['role']}",
            "",
            f"**Visual source plan:** {scene['visual']}",
            "",
            f"**Sentence beats:** {len(scene_sentences)}",
            "",
        ])
        for i, sentence in enumerate(scene_sentences, 1):
            cue = scene["cues"][min(i - 1, len(scene["cues"]) - 1)] if scene["cues"] else scene["visual"]
            lines.extend(beat_markdown(lesson, scene, sentence, i, cue))
            sentence_total += 1
    lines.extend([f"**Lesson sentence beats:** {sentence_total}", ""])
    return lines


def main() -> None:
    lessons = parse_scenes(SOURCE.read_text(encoding="utf-8"))
    if len(lessons) != 130:
        raise SystemExit(f"Expected 130 lessons in scene source, found {len(lessons)}")
    sentence_count = sum(len(split_sentences(scene["narration"])) for lesson in lessons for scene in lesson["scenes"])
    scene_count = sum(len(lesson["scenes"]) for lesson in lessons)
    lines = [
        "# Boame / Mayoba CodeLaunch 130 — teachable HTML audiovisual storyboard",
        "",
        "This is the authoritative teaching storyboard for the 130 lessons. It is written for implementation as editable HTML/CSS/JavaScript scenes, not as a generic asset list.",
        "",
        "Every beat below contains the exact narration sentence, its source visual cue, the realistic UI/system frame, the code panel, the mechanism animation, learner action, evidence, timing, HTML structure, and synchronization key. A beginner should be able to see the action happen, hear the explanation, predict the next state, perform it, and verify the result.",
        "",
        "## Coverage",
        "",
        f"- Lessons: **{len(lessons)}**",
        f"- Scenes: **{scene_count}**",
        f"- Sentence teaching beats: **{sentence_count}**",
        "- Implementation target: HTML/CSS/JavaScript with DOM/SVG/canvas as needed.",
        "- Every scene uses fictional/local data; mask credentials, tokens, personal data, and private URLs.",
        "",
        "## Non-negotiable synchronisation contract",
        "",
        "1. The narration sentence is never spoken over a blank or unrelated screen.",
        "2. Every action is shown in the actual interface it teaches: terminal commands appear in a terminal, HTML appears in an editor and DOM tree, Git appears in status/diff/graph/review UI, SQL appears in a query editor and result grid, and API actions appear in request/response/server panels.",
        "3. The code/source state, animated mechanism, resulting UI/system state, and narration share one data-beat identifier.",
        "4. Predictions pause before the answer. Errors appear before the repair. The original action is repeated after the repair.",
        "5. The learner sees what to click/type/change, why it changes the system, and what evidence proves success.",
        "",
        "## Shared HTML beat contract",
        "",
        "~~~html",
        "<article class='teaching-beat' data-lesson='L002' data-scene='08' data-sentence='02' data-mode='mechanism' data-beat='l002-08-02'>",
        "  <header><span data-bind='lesson'></span><span data-bind='concept'></span><span data-bind='state'></span></header>",
        "  <section class='source-ui' data-bind='source-code-or-command'></section>",
        "  <section class='mechanism-ui' data-bind='tree-flow-or-system'></section>",
        "  <section class='result-ui' data-bind='rendered-page-or-output'></section>",
        "  <section class='evidence' data-bind='proof'></section>",
        "  <button data-action='predict'>Predict</button>",
        "  <button data-action='replay'>Replay</button>",
        "</article>",
        "~~~",
        "",
        "Use CSS variables for the shared input/processing/output/error/success colours, CSS transitions for state changes, SVG for arrows/trees/graphs, DOM panels for code and UI, and accessible text labels for every visual relationship.",
        "",
    ]
    for lesson in lessons:
        lines.extend(lesson_markdown(lesson))
    lines.extend([
        "## Final implementation QA",
        "",
        "- [ ] All 130 lesson sections are present.",
        "- [ ] Every sentence beat has a narration string and data-beat key.",
        "- [ ] Every code/action sentence shows the actual UI in which the learner performs it.",
        "- [ ] Every mechanism has visible intermediate states, not only before/after screenshots.",
        "- [ ] Every question has a pause and delayed answer.",
        "- [ ] Every failure has symptom → evidence → repair → retest.",
        "- [ ] Every task has starter state → learner action → acceptance evidence.",
        "- [ ] Focus, captions, labels, contrast, and non-colour status cues work in the HTML implementation.",
        "",
    ])
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUTPUT} ({len(lessons)} lessons, {scene_count} scenes, {sentence_count} sentence beats)")


if __name__ == "__main__":
    main()
