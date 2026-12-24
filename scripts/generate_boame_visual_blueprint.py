"""Generate a concept-level visual blueprint from the requested DOCX library."""
from __future__ import annotations

import csv
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = Path(r"C:\Users\User\Downloads\boame\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0")
OUTPUT = ROOT / "BOAME_VISUAL_BLUEPRINT.md"
sys.path.insert(0, str(ROOT))

from aivideo.manuscript_ingest import load_library
from aivideo.manuscript_scene_builder import _clean_concept_definition, _repair_mojibake


def tidy(value: object) -> str:
    text = _repair_mojibake(str(value or ""))
    return re.sub(r"\s+", " ", text.replace("\ufffd", "").replace("\u00a0", " ")).strip()


def md(value: object) -> str:
    return tidy(value).replace("|", r"\|")


def sentences(value: object) -> list[str]:
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", tidy(value)) if len(x.strip()) > 3]


def short(value: object, limit: int = 360) -> str:
    text = tidy(value)
    return text if len(text) <= limit else text[:limit - 1].rsplit(" ", 1)[0] + "…"


def key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def family_for(name: str, title: str, course: str) -> str:
    concept_text = key(name)
    context_text = key(" ".join((title, course)))
    groups = {
        "html": ("html", "doctype", "element", "nesting", "semantic", "landmark", "heading", "article", "section"),
        "path": ("path", "folder", "file", "directory", "relative", "navigation", "href", "src", "image", "media", "domain", "dns", "https"),
        "css": ("css", "selector", "cascade", "inherit", "box model", "flex", "grid", "responsive", "viewport", "breakpoint", "typography", "colour", "color", "token"),
        "dom": ("dom", "queryselector", "textcontent", "classlist", "event", "listener", "click", "submit", "form", "input"),
        "javascript": ("javascript", "variable", "type", "expression", "condition", "truth", "loop", "array", "object", "function", "scope", "module", "storage", "fetch", "async", "promise", "search", "sort", "filter"),
        "git": ("git", "repository", "commit", "branch", "remote", "pull request", "merge", "github"),
        "python": ("python", "interpreter", "virtual", "list", "tuple", "dictionary", "set", "string", "pandas", "pytest", "exception", "class", "filesystem", "csv", "requests", "cli", "logging"),
        "http_api": ("http", "api", "request", "response", "fastapi", "openapi", "endpoint", "crud", "cors", "json"),
        "database": ("sql", "database", "postgres", "table", "join", "query", "index", "transaction", "migration", "relational", "schema", "aggregate"),
        "security": ("auth", "password", "role", "permission", "authori", "secret", "threat", "vulnerab", "supply chain", "trust", "security"),
        "react": ("react", "jsx", "component", "props", "state", "effect", "controlled", "render", "routing", "next", "design system"),
        "testing": ("test", "assert", "coverage", "ci", "cd", "pipeline", "github actions", "end to end"),
        "operations": ("container", "docker", "runtime", "monitor", "observability", "reliability", "performance", "profil", "production", "deployment", "configuration", "environment"),
        "architecture": ("architecture", "separation", "layer", "refactor", "technical debt", "readable", "interface", "documentation", "planning", "scope", "review", "portfolio"),
        "capstone": ("capstone", "product", "problem framing", "prototype", "defence", "defense", "assessment"),
    }
    # The concept name is authoritative.  Otherwise a title such as
    # "JavaScript and the DOM" can incorrectly route every concept in that
    # lesson to the same renderer.
    if any(term in concept_text for term in ("browser/server", "browser server", "http", "request", "response", "server")):
        return "http_api"
    if any(term in concept_text for term in ("vs code", "visual studio", "editor", "terminal")):
        return "system"
    for family, terms in groups.items():
        if any(term in concept_text for term in terms):
            return family
    # If the concept is unusually abstract, use the lesson context as a
    # fallback rather than forcing it into an unrelated specific renderer.
    for family, terms in groups.items():
        if any(term in context_text for term in terms):
            return family
    return "system"


FAMILY = {
    "html": ("browser/source split with an expanding DOM or semantic tree", "Add the tag or region, indent it under its parent, then render the matching page block.", "browser preview, editor, Elements/Accessibility inspector, and document outline", "malformed nesting or wrong role -> inspector evidence -> one-tag repair -> keyboard/outline retest", "<section class='html-source'><pre>…</pre></section><aside class='dom-tree'></aside><iframe></iframe>"),
    "path": ("project file tree, path ruler, and arrow resolving href/src or a domain", "Move through path segments one at a time; replay with one missing segment so the arrow ends at a 404 or missing asset.", "Explorer, browser address bar, terminal, and Network request row with the exact filename visible", "requested versus actual path -> first differing character -> repair -> successful response", "<div class='file-tree'></div><div class='path-ruler'></div><div class='network-row'></div>"),
    "css": ("rule cards feeding a page mockup with selector, property, value, cascade, dimensions, and breakpoint labels", "Let a declaration enter the cascade, rank competing rules, then update the page; resize the viewport for layout concepts.", "browser preview, DevTools Styles/Computed panels, measured box, token rail, or breakpoint rail", "losing rule or overflow -> computed/box evidence -> one declaration change -> before/after", "<div class='style-lab'><pre>…</pre><div class='computed-panel'></div><div class='responsive-canvas'></div></div>"),
    "dom": ("live DOM tree with a glowing selector path and before/after element state", "Run the event or script, resolve the selector, pause on the matched node, mutate one property, and update the preview.", "browser UI, Elements panel, Console, event-listener marker, and focus/validation state", "null selector or wrong listener -> console/DOM evidence -> one-line repair -> same-action retest", "<div class='dom-lab'><pre>…</pre><ol class='dom-tree'></ol><div class='ui-state'></div></div>"),
    "javascript": ("runtime board with memory slots, typed value chips, expression arrows, and output console", "Execute one statement/callback at a time; show bindings, operator/condition decision, loop/function path, and result.", "editor, browser preview, DevTools Console/Debugger, and a small interactive app with visible inputs/output", "wrong type, stale state, off-by-one loop, missing return, rejected Promise, or wrong filter -> runtime evidence -> repair -> rerun", "<div class='runtime-lab'><pre>…</pre><div class='memory-slots'></div><div class='trace-lane'></div><output></output></div>"),
    "git": ("three-zone board and commit graph: working tree, staging, commit history, remote", "Animate an edit, stage selected lines, commit a snapshot, then push/merge; for conflicts show both lines before choosing.", "terminal, source-control sidebar, diff viewer, remote repository, and deployed URL", "unstaged file, wrong remote, rejected push, or conflict -> status/diff/log evidence -> correction -> recheck", "<div class='git-board'><div class='zone working'></div><div class='zone staged'></div><div class='commit-graph'></div></div>"),
    "python": ("Python execution board: code cell/script, interpreter, values/stack, and output", "Run the smallest statement, reveal output or traceback, and animate file/API/data input through parse/transform/write stages.", "terminal/notebook, virtual-environment prompt, editor, file tree, test runner, or DataFrame table", "traceback, wrong data shape, missing file, failed assertion, or inactive environment -> evidence line -> fix -> rerun", "<div class='python-lab'><div class='env-prompt'></div><pre>…</pre><div class='stack-or-data'></div></div>"),
    "http_api": ("request/response swimlane through client, router, validation, service, database, and JSON result", "Animate the request across boundaries; pause at validation/authorization; return a typed payload or structured error.", "API client, OpenAPI endpoint panel, server log, JSON cards, status, latency, and request ID", "invalid request, network failure, 4xx/5xx, CORS denial, or schema mismatch -> rejecting boundary -> repair -> repeat", "<div class='api-lane'><div class='request-card'></div><div class='server-pipeline'></div><pre>…</pre></div>"),
    "database": ("schema-and-query board with tables, keys, rows, result grid, and optional query plan", "Animate SQL into filter/join/aggregate operations; for transactions show begin -> writes -> commit or rollback.", "SQL editor, table viewer, migration log, EXPLAIN-style plan, and API result with row counts", "constraint violation, wrong join, unsafe update, slow scan, or migration mismatch -> query/plan evidence -> repair -> rerun", "<div class='db-lab'><div class='schema-canvas'></div><pre>…</pre><table></table></div>"),
    "security": ("trust-boundary map with user, browser, API, database, secret store, and attacker paths", "Animate identity/request crossing the boundary, show authentication/authorization/validation, then allow or reject.", "login/API client, middleware panel, masked token/cookie, secret store, audit log, and safe error response", "exposed secret, missing authorization, unsafe input, permissive CORS, or weak password flow -> abstract exploit -> block/rotate -> retest", "<div class='trust-map'><div class='boundary'></div><div class='policy-check'></div><div class='audit-event'></div></div>"),
    "react": ("component tree with props down, events/state up, and browser preview", "Animate action/data into state, re-render the affected branch, and commit the visible UI change; show effect cleanup.", "component editor/tree, props/state panel, browser UI, Network panel, and loading/error/success snapshots", "stale state, uncontrolled input, missing key, effect loop, route mismatch, or loading/error bug -> evidence -> repair -> journey retest", "<div class='react-lab'><div class='component-tree'></div><div class='props-state'></div><div class='react-preview'></div></div>"),
    "testing": ("test pyramid/pipeline connecting cases to unit, integration, end-to-end, lint, build, and CI checks", "Animate setup -> input/action -> assertion -> report; for CI move a commit through jobs and expose fail-fast evidence.", "test runner, test file, fixture, CI check, exact assertion, duration, and result summary", "failing/flaky check -> actual versus expected -> isolate boundary -> fix -> focused and regression rerun", "<div class='test-pipeline'><div class='test-case'></div><div class='assertion'></div><div class='result-summary'></div></div>"),
    "operations": ("production map from source to build artifact, runtime/container, dependencies, telemetry, and runbook", "Move a known build through environments and animate request -> metric threshold -> logs -> recovery.", "terminal, container/process panel, deployment dashboard, logs, metrics, health endpoint, and runbook", "failed build, unhealthy instance, missing configuration, latency spike, or regression -> version/log/metric evidence -> recovery", "<div class='ops-map'><div class='artifact-flow'></div><div class='telemetry'></div><div class='runbook'></div></div>"),
    "architecture": ("bounded-context/component map with responsibilities, inputs, outputs, dependencies, and user outcome", "Animate requirement -> design decision -> affected boundary -> testable result; for refactoring show before/after dependency graphs.", "repository tree, architecture diagram, issue/review panel, diff, test result, and README", "tangled dependency, unclear interface, duplicated logic, undocumented assumption, or review objection -> impact trace -> bounded change -> evidence", "<div class='architecture-canvas'><div class='boundary-map'></div><div class='decision-card'></div><div class='evidence'></div></div>"),
    "capstone": ("product-to-system storyboard: problem -> acceptance -> prototype -> architecture -> implementation -> deployment -> defence", "Move one user journey through each stage and carry its requirement ID and evidence to every handoff.", "product canvas, wireframe, API/database map, working UI, test/deployment panel, and portfolio evidence board", "scope drift, untestable requirement, missing relationship, failed integration, deployment gap, or weak evidence -> risk -> correction -> acceptance check", "<div class='capstone-board'><div class='journey'></div><div class='artifact-lane'></div><div class='acceptance'></div></div>"),
    "system": ("labelled input -> process -> state -> output diagram using the lesson artifact", "Reveal one state transition at a time and keep cause, evidence, and result connected.", "the actual editor, terminal, browser, API client, database, test runner, or deployment panel", "wrong result -> evidence that localises it -> one cause changed -> original action retested", "<div class='system-lab'><div class='input'></div><div class='process'></div><div class='state'></div><div class='output'></div></div>"),
}


def load_walkthroughs() -> dict[str, tuple[str, str]]:
    result: dict[str, tuple[str, str]] = {}
    with (ROOT / "curriculum" / "concept-walkthroughs.tsv").open(encoding="utf-8") as handle:
        for row in csv.reader(handle, delimiter="\t"):
            if len(row) >= 3 and re.fullmatch(r"L\d{3}", row[0]):
                result[row[0]] = (tidy(row[1]), tidy(row[2]))
    return result


def source_groups(pack: dict) -> dict[str, int]:
    script = pack.get("teaching_script") or {}
    concept_text = " ".join(f"{x.get('name', '')}. {x.get('definition', '')}. {x.get('prompt', '')}" for x in script.get("part_b_concepts") or [] if isinstance(x, dict))
    values = {
        "purpose/outcomes": " ".join([pack.get("lesson_purpose", ""), *(pack.get("learning_outcomes") or [])]),
        "opening": " ".join(script.get("part_a_opening") or []),
        "concepts": concept_text,
        "demonstration": " ".join((script.get("part_c_demo") or {}).get("context") or []),
        "guided practice": " ".join(script.get("part_d_guided") or []),
        "debugging": (script.get("part_e_debug") or {}).get("scenario", ""),
        "understanding check": script.get("part_f_check", ""),
        "task/review": " ".join([pack.get("independent_task", {}).get("deliverable", ""), *(pack.get("independent_task", {}).get("conditions") or []), *(pack.get("review_checklist") or [])]),
        "knowledge/glossary/cues": " ".join([*(f"{x.get('question', '')}. {x.get('answer', '')}" for x in pack.get("knowledge_check") or [] if isinstance(x, dict)), *(f"{x.get('term', '')}. {x.get('definition', '')}" for x in pack.get("glossary") or [] if isinstance(x, dict)), *((pack.get("production_cues") or {}).values())]),
    }
    return {name: len(sentences(text)) for name, text in values.items()}


def concept_card(pack: dict, concept: dict, walkthrough: tuple[str, str] | None, debug: str, task: str) -> list[str]:
    name = tidy(concept.get("name"))
    family = family_for(name, tidy(pack.get("title")), tidy(pack.get("course")))
    diagram, mechanism, system, failure_shape, shell = FAMILY[family]
    definition = _clean_concept_definition(name, tidy(concept.get("definition")), pack) or tidy(concept.get("definition"))
    prompt = tidy(concept.get("prompt")) or f"Where can you see {name} in the current project, and what observable change would prove it is working?"
    trace = walkthrough[0] if walkthrough else "input/action -> mechanism or boundary -> observable result"
    example = walkthrough[1] if walkthrough else "Use the lesson's own smallest demonstration and show its first visible result."
    failure = short(debug) if debug else f"Create a small {name} defect: wrong input, missing connection, invalid state, or incorrect output."
    return [
        f"### Concept: {name}", "",
        f"**Definition to narrate.** {definition}", "",
        "**Visual set — use all eight treatments.**", "",
        f"1. **Definition visual.** Draw a {diagram}. Put {name} in a persistent label, reveal the definition in two lines, and finish with one project example.",
        f"2. **Mechanism animation.** {mechanism} Apply this lesson trace: {trace}. Pause at every arrow so the narrator can name the state.",
        f"3. **Real system/UI.** Use {system}. Bind the exact file, command, request, row, component, test, or deployment record named by this lesson.",
        f"4. **Worked demonstration.** Reveal the manuscript demo one meaningful line/command at a time, keep an active-line highlight, and show immediate output beside it. Content cue: {example}",
        f"5. **Learner action/prediction.** Show: {prompt} Dim the next state for 3–5 seconds, then reveal expected evidence and let the learner perform the action.",
        f"6. **Failure/evidence/repair/retest.** Start with: {failure}. Use symptom -> expected result -> evidence -> hypothesis -> one change -> retest -> regression. The failure pattern is: {failure_shape}.",
        f"7. **Task transfer.** Put this concept inside the deliverable: {md(task)}. Animate the starter artifact becoming a checkable result and attach a green acceptance badge to the exact proof.",
        f"8. **Editable HTML.** Use {shell} with data-lesson={pack.get('lesson_id')}, data-concept={html.escape(name, quote=True)}, data-state=definition|mechanism|before|active|after|prediction|error|evidence|task, and data-beat so the editor can retime/reorder the visual.",
        "",
    ]


def lesson_section(pack: dict, walkthroughs: dict[str, tuple[str, str]]) -> list[str]:
    lid = tidy(pack.get("lesson_id"))
    title = tidy(pack.get("title"))
    script = pack.get("teaching_script") or {}
    concepts = [x for x in script.get("part_b_concepts") or [] if isinstance(x, dict)]
    task = tidy(pack.get("independent_task", {}).get("deliverable")) or tidy(pack.get("deliverable"))
    demo = script.get("part_c_demo") or {}
    debug = tidy((script.get("part_e_debug") or {}).get("scenario"))
    groups = source_groups(pack)
    trace = walkthroughs.get(lid)
    lines = [
        f"<a id={lid.casefold()}></a>", f"## {lid} — {title}", "",
        f"**Source manuscript:** {md(pack.get('source_file'))}  ",
        f"**Course/week/day:** {md(pack.get('course'))} / {pack.get('week')} / {pack.get('day')}  ",
        f"**Estimated time:** {md(pack.get('estimated_minutes'))}  ",
        f"**Sentence-level reference:** CODELAUNCH_SCENES.md#{lid.casefold()}",
        "", "### Intent and final evidence", "",
        f"**Purpose:** {md(pack.get('lesson_purpose'))}", "",
        f"**Objective:** {md(pack.get('objective'))}", "",
        f"**Deliverable:** {md(pack.get('deliverable'))}", "",
        "**Final frame.** Show the finished artifact in the relevant real tool, acceptance checks beside it, and the learner explanation prompt. The ending must prove the deliverable, not merely display attractive code.",
        "", "### Sentence-to-visual routing ledger", "",
        "Keep every source sentence as narration, but pair it with the state below. Merge only adjacent sentences that share the same visual state.",
        "", "| Source sentence group | Count | Visual treatment | Required state change |", "|---|---:|---|---|",
        f"| Purpose/outcomes | {groups['purpose/outcomes']} | title, outcome checklist, final deliverable card | blank workspace -> target artifact |",
        f"| Opening | {groups['opening']} | retrieval prompt and prediction pause | recall -> prediction -> reveal |",
        f"| Concept definitions/prompts | {groups['concepts']} | eight visual treatments per concept below | term -> mechanism -> result |",
        f"| Demonstration | {groups['demonstration']} | editor/terminal/browser/API/database/test simulation | before -> action -> after |",
        f"| Guided practice | {groups['guided practice']} | starter asset, editable action, live result, success criteria | starter -> learner edit -> evidence |",
        f"| Debugging | {groups['debugging']} | failure board and evidence-led repair | error -> evidence -> fix -> pass |",
        f"| Understanding check | {groups['understanding check']} | question, pause, answer, reason | question -> answer -> why |",
        f"| Task/review and knowledge material | {groups['task/review'] + groups['knowledge/glossary/cues']} | task brief, rubric, glossary, captions, solution handoff | brief -> work -> evidence -> reflection |",
        "", f"**Minimum source sentence groups counted:** {sum(groups.values())}",
        "", "### Lesson-wide storyboard spine", "",
    ]
    for i, stage in enumerate(pack.get("lesson_flow") or [], 1):
        lines.append(f"{i}. **{md(stage.get('segment', stage.get('name', '')))}** — {md(stage.get('suggested_time', ''))}. Evidence: {md(stage.get('evidence', ''))}")
    if trace:
        lines.extend(["", f"**Canonical trace:** {md(trace[0])}", "", f"**Canonical explanation cue:** {md(trace[1])}"])
    lines.extend([
        "", "### Demonstration, actions, task, and debug", "",
        f"**Demo language:** {md(demo.get('language'))}", "", "~~~text",
        tidy(demo.get("code")) or "Use the manuscript's smallest working example here.", "~~~", "",
        "**Demo direction.** State intent before syntax. Reveal one line/command at a time, show the immediate output, then connect it to the deliverable.",
        "", "**Guided action.** Turn each manuscript instruction into an editable card with a starting state, action target, expected result, and evidence marker.",
        "", f"**Debug scenario:** {md(debug) or 'Create one reproducible, lesson-specific defect and show the failure before the repair.'}",
        "", "**Debug board fields:** observed symptom -> expected behaviour -> evidence inspected -> hypothesis -> single change -> retest -> regression check.",
        "", f"**Independent task:** {md(task)}", "",
        "Show starter assets and constraints first. Let the learner act or predict before revealing the reference solution. End with rubric, reflection, and solution-review handoff.", "",
    ])
    for concept in concepts:
        lines.extend(concept_card(pack, concept, trace, debug, task))
    return lines


def main() -> None:
    if not SOURCE_ROOT.exists():
        raise SystemExit(f"Source folder not found: {SOURCE_ROOT}")
    library = load_library(SOURCE_ROOT, SOURCE_ROOT / "00_manifest.json")
    if len(library) != 130:
        raise SystemExit(f"Expected 130 lessons, found {len(library)}")
    walkthroughs = load_walkthroughs()
    lessons = [library[f"L{i:03d}"] for i in range(1, 131)]
    concept_count = sum(len(x.get("teaching_script", {}).get("part_b_concepts") or []) for x in lessons)
    lines = [
        "# Boame / Mayoba CodeLaunch 130 — visual design blueprint", "",
        "This is the production-facing visual specification for the 130 primary lesson manuscripts in C:\\Users\\User\\Downloads\\boame. It was generated by reading the primary DOCX lessons; _originals_backup is excluded.",
        "",
        "The purpose is to make every concept, definition, demonstration, learner action, task, mechanism, UI, system state, and debug explanation drawable and editable in HTML. It does not replace narration: it tells the visual editor what must be on screen while each sentence is spoken.",
        "",
        "## How to use this file", "",
        "- Use each lesson section as the content source for that lesson.",
        "- Use every concept card as a minimum package: definition, mechanism animation, real system/UI, worked example, action/prediction, failure/retest, task transfer, and HTML binding.",
        "- Use CODELAUNCH_SCENES.md for the exact sentence-level narration and playback order; every lesson points to its matching section.",
        "- Keep screenshots fictional/local. Mask secrets, tokens, personal data, and private URLs.",
        "- Use data-lesson, data-concept, data-state, and data-beat so a visual can be edited, retimed, or swapped without rewriting narration.",
        "",
        "## Global visual grammar", "",
        "| Meaning | Visual treatment |", "|---|---|",
        "| Input / learner action | blue control, cursor, typed value, or highlighted source line |",
        "| Processing / mechanism | amber moving arrow, active step, or staged pipeline |",
        "| Output / evidence | teal result panel, rendered UI, response, row, or assertion |",
        "| Error / risk | red state with symptom and evidence, never only a red icon |",
        "| Success / acceptance | green check beside exact observable proof |",
        "| Context / definition | neutral labelled card or diagram with persistent term label |",
        "| Pause / prediction | dimmed next state, question card, and 3–5 second pause marker |",
        "",
        "### Reusable HTML scene contract", "",
        "~~~html",
        "<article class='lesson-visual' data-lesson='L001' data-beat='concept-01'>",
        "  <header><span data-bind='term'></span><span data-bind='state'></span></header>",
        "  <div class='visual-canvas' data-bind='diagram'></div>",
        "  <pre class='source-panel' data-bind='code-or-command'></pre>",
        "  <div class='evidence-panel' data-bind='result'></div>",
        "  <button data-action='predict'>Predict</button><button data-action='replay'>Replay mechanism</button>",
        "</article>",
        "~~~",
        "",
        "Use states definition, mechanism, before, active, after, prediction, error, evidence, fixed, and task. Use CSS transitions for movement, SVG/DOM nodes for diagrams, and fictional but realistic system data.",
        "",
        "## Coverage", "",
        f"- Primary lessons read from the requested folder: **{len(lessons)}**",
        f"- Concept-level visual packages: **{concept_count}**",
        f"- Lesson walkthrough traces available: **{sum(1 for x in lessons if x.get('lesson_id') in walkthroughs)}**",
        "- Existing sentence-level scene reference: 130 lesson sections in CODELAUNCH_SCENES.md.",
        "",
    ]
    for pack in lessons:
        lines.extend(lesson_section(pack, walkthroughs))
    scene_file = ROOT / "CODELAUNCH_SCENES.md"
    if scene_file.exists():
        lines.extend([
            "## Appendix — complete sentence-level narration and visual beat reference",
            "",
            "The complete sentence-level scene script is included below so this file is self-contained. It preserves the exact lesson narration and the visual beat assigned to each narrated section.",
            "",
        ])
        lines.extend(scene_file.read_text(encoding="utf-8").splitlines())
    lines.extend([
        "## Production handoff checklist", "",
        "- [ ] Pair every source sentence with an intentional visual state.",
        "- [ ] Confirm every concept has all eight visual treatments.",
        "- [ ] Keep code/commands readable and highlight only the active lines.",
        "- [ ] Show mechanisms and evidence, not decorative icons alone.",
        "- [ ] Show error before repair and retest after it.",
        "- [ ] Pause learner actions before answers and gate solution review until after the attempt.",
        "- [ ] Check captions, labels, focus, contrast, and non-colour error/success cues.",
        "- [ ] Mask secrets and personal data.",
        "- [ ] End with the deliverable and the evidence that proves it works.",
        "",
    ])
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUTPUT} ({len(lessons)} lessons, {concept_count} concept packages)")


if __name__ == "__main__":
    main()
