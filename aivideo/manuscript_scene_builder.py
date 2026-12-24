"""manuscript_scene_builder.py
Builds a ScenePlan from a lesson_pack following every manuscript rule exactly.

Segment time allocations (from Section 4 of every manuscript):
  Opening and retrieval practice  10 min  → 1 scene
  Concept explanation             20-25 min → 1 scene per concept
  Instructor demonstration        20-25 min → 1 scene per demo command
  Guided practice                 20-25 min → 1 scene per guided step
  Debugging lab                   15-20 min → 3 scenes (fail / evidence / fix)
  Independent task and review     20-30 min → 2 scenes (check / handoff)

Section 12 production rules enforced:
  opening_visual        ≤30 s, show project + final behaviour before code
  concept_graphic       labelled diagram per concept, no decorative animation
  screen_demonstration  real terminal, narrate intent before command
  prediction_pause      3–5 s pause before each command run
  debugging_segment     show FAILURE first, then evidence, then fix
  practice_handoff      end BEFORE solution, show task + starter location
  solution_review_clip  flagged, not generated here

Visual rules (every scene):
  - ≥3 visual frames that change through the scene
  - Icons and visual types matched to the actual words being said
  - Beat cues from sentence starts, not fixed fractions
  - No static slides – every scene animates through its content
"""
from __future__ import annotations
import ast
import re
from typing import Any
from functools import lru_cache
from html import escape as _escape_html
from dataclasses import dataclass, field

from .models import Scene, ScenePlan
from .debug_scenarios import resolve_authored_debug_guide, resolve_debug_case
from .visual_engine import build_visual_spec, beat_cues_from_narration, hint_for_text
from .tts import RECALL_PAUSE_SECONDS

WPS = 2.6   # words per second for pacing estimates

# Minimum narration words per segment.
# Target: total video ~10 min (1560 words at 2.6 wps).
# The manuscript's 90-120 min is the full class; the video is a ~10% summary.
MIN_WORDS = {
    "hook":             130,   # 10 min segment → ~50s video introduction
    "explain":           75,   # 20-25 min ÷ 4 concepts → ~30s each
    "worked_example":    60,   # per command step → ~23s each
    "guided_practice":   55,   # per guided step → ~21s each
    "misconception":     70,   # per debug sub-scene → ~27s each
    "knowledge_check":   55,
    "recap":             80,
}


# ── helpers ───────────────────────────────────────────────────────────────────

# Sentences that should NEVER appear in learner-facing narration
# because they are instructor-only instructions from the manuscript.
_INSTRUCTOR_PATTERNS = re.compile(
    r"^(ask (the learner|two|them)|tell (me|the learner)|require the learner|"
    r"the learner should|instructor (prompt|note|response)|"
    r"demonstrate\b|narrate (your|the) intent\b|narrate intent\b|"
    r"the demonstration should\b|do not ask the learner\b|"
    r"introduce a .* defect\b|the learner must\b|the instructor must\b|"
    r"required debugging record\b|"
    r"if the learner cannot|do not reveal|repair the missing|"
    r"suggested instructor narration)",
    re.I
)

_NON_TEACHABLE_SOURCE_PHRASES = (
    "is treated as a practical design or implementation concept",
    "the emphasis is on observable behaviour, correct terminology",
    "this concept concerns",
)

# These sentence starters should be rewritten from "tell them" to "you"
_REWRITE_MAP = [
    (re.compile(r"^ask the learner to\s+", re.I),      "Can you "),
    (re.compile(r"^ask the learner\s+", re.I),          "Think: "),
    (re.compile(r"^tell the learner\s+", re.I),         ""),
    (re.compile(r"^the learner should\s+", re.I),       "You should "),
    (re.compile(r"^learner\s+", re.I),                  "You "),
    (re.compile(r"^then ask\s+", re.I),                 "Think about: "),
    (re.compile(r"^ask (what|how|why|where|which)\s+", re.I), ""),
]


def _filter_narration(text: str) -> str:
    """Remove instructor-only sentences and rewrite second-person instructions.
    
    Takes the raw manuscript text and returns clean learner-facing narration.
    """
    sentences = _sentences(_repair_mojibake(text))
    cleaned = []
    for sent in sentences:
        if any(phrase in sent.casefold() for phrase in _NON_TEACHABLE_SOURCE_PHRASES):
            continue
        # One installed manuscript describes the browser/server model as a
        # database data model. Replace that known cross-topic error before it
        # reaches the narration track.
        if ("browser/server mental model" in sent.casefold()
                and re.search(r"a data model defines the entities", sent, re.I)):
            sent = _CONCEPT_REPAIRS["browser/server mental model"]
        # Drop instructor-only lines
        if _INSTRUCTOR_PATTERNS.match(sent.strip()):
            continue
        # Drop lines that are purely meta-instructions
        if re.match(
            r"^(suggested |reference demonstration |do not ask the learner to memorise|"
            r"do not allow random edits|required debugging record)",
            sent,
            re.I,
        ):
            continue
        # Rewrite second-person instructional language
        result = sent
        for pattern, replacement in _REWRITE_MAP:
            if pattern.match(result.strip()):
                result = pattern.sub(replacement, result.strip()).strip()
                result = result[:1].upper() + result[1:] if result else result
                break
        if result.strip():
            cleaned.append(result)
    return " ".join(cleaned)


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if len(s.strip()) > 4]


def _join(*parts: str) -> str:
    return " ".join(p.strip() for p in parts if p and p.strip())


def _repair_mojibake(text: str) -> str:
    """Repair common UTF-8-as-Windows-1252 text before it reaches TTS."""
    result = str(text or "")
    for _ in range(2):
        if not any(marker in result for marker in ("Ã", "Â", "â", "ð", "ï", "�")):
            break
        try:
            candidate = result.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            break
        if candidate == result:
            break
        result = candidate
    return result.replace("\ufffd", "")


def _pad(text: str, min_words: int, extras: list[str]) -> str:
    """Extend text with supplement sentences until it reaches min_words."""
    for extra in extras:
        if len(text.split()) >= min_words:
            break
        if extra.strip() and extra.strip() not in text:
            text = text.rstrip() + " " + extra.strip()
    return text.strip()


_CONCEPT_REPAIRS = {
    "browser/server mental model": (
        "When you type a URL, the browser sends an HTTP request to a server. "
        "The server finds the file and sends it back. "
        "This request-response cycle explains why files must exist at the right path "
        "and why the browser address bar shows a URL while your terminal shows a local path."
    ),
    # A number of source manuscript packs contain answer-key boilerplate that
    # was copied across unrelated concepts. These definitions are deliberately
    # short and concrete so the visual can teach the term instead of repeating
    # a plausible-sounding but incorrect subject label.
    "css custom properties": "A CSS custom property is a reusable value declared with a name beginning `--` and read with `var(--name)`. It follows CSS inheritance and the cascade, so a value can be set once and reused across rules.",
    "queryselector": "`document.querySelector()` takes a CSS selector and returns the first matching element, or `null` when nothing matches.",
    "queryselectorall": "`querySelectorAll()` takes a CSS selector and returns a static `NodeList` containing every matching element present when the call runs.",
    "preventdefault": "`event.preventDefault()` cancels the browser's default action for that event, such as submitting a form or following a link. It does not stop the event from bubbling.",
    "split/join": "JavaScript `split()` separates a string into an array using a separator; `join()` combines array items into one string with a chosen separator. The value returned by one can be passed to the other.",
    "production checklist": "A production checklist is a repeatable set of release checks. It should name the build, required configuration, security-sensitive settings, health checks, and a way to verify the deployed behavior.",
    "problem decomposition": "Problem decomposition means dividing a large problem into smaller parts with clear inputs, outputs, and responsibilities, then checking how those parts fit together.",
    "functions": "A function is a named, reusable block of code. Calling it runs its body; parameters can receive inputs, and `return` can send a result back to the caller.",
    "properties": "In a JavaScript object, a property is a named value stored on the object. Read it with dot or bracket notation; a method is a property whose value is a function.",
    "simple statements": "A JavaScript statement is an instruction the program executes, such as declaring a variable, calling a function, or updating a value. A statement is different from the data (state) it reads or changes.",
    "python interpreter": "The Python interpreter reads and executes Python code, reporting its output or errors. The selected interpreter also determines which Python environment and installed packages a project uses.",
    "project folder": "A project folder groups the files that belong to one project. Running a command from that folder makes it the current working directory, which affects relative paths.",
    "print": "Python's `print()` writes text to the output stream, usually the terminal. It displays a value; it does not send that value back to the caller like `return` does.",
    "regular-expression introduction": "A regular expression is a pattern used to find or validate text. The pattern's symbols have defined meanings, so escape characters that should be matched literally and test the pattern against representative inputs.",
    "selection": "Selection is the process of choosing one item or a subset of items from available data using a stated condition. The condition determines which items are kept.",
    "project planning": "Project planning turns a goal into a small set of user-visible outcomes, constraints, and ordered tasks. A plan should be specific enough to guide the next step and revisable when evidence changes.",
    "project structure": "Project structure is how a codebase's files and folders are arranged. A clear structure groups related responsibilities and makes the location and role of each file easier to find.",
    "protected routes": "A protected route restricts access based on a trusted server-side identity or permission check. Hiding a link or setting a client-side flag alone does not secure the underlying data or action.",
    "production config": "Production configuration supplies the settings needed by the deployed application, such as service URLs and feature settings. Sensitive values belong in protected environment configuration, not committed source code.",
    "preview/production": "A preview environment lets a team inspect a proposed build before release; production is the live environment used by real users. Check configuration and behavior in the intended environment before treating a preview as proof of production health.",
    "regression protection": "Regression protection is a repeatable check that previously working behavior still works after a change. A useful check reproduces the important user action and verifies its expected result.",
    "reproduction": "Reproduction means repeating the same steps and conditions that cause a defect, so the unexpected behavior can be observed and investigated reliably.",
    "branches": "A Git branch is a movable name for a line of commits. It lets work proceed separately; merging later combines that work with another branch.",
    "prs": "A pull request (PR) proposes changes for review before they are merged. Reviewers can inspect the diff, discuss it, and check required automation; the PR itself does not prove the change is correct.",
    "merge/conflicts": "A Git merge combines histories from branches. A merge conflict means Git cannot automatically reconcile overlapping changes; a person must choose and verify the intended combined content.",
    "licensing/provenance awareness": "Licensing and provenance awareness means checking where code or assets came from, which license applies, and what attribution or usage conditions must be followed before reuse.",
    "prioritisation": "Prioritisation orders work by its value, urgency, dependencies, and risk. State the reason for the order so a team can revisit it when constraints or evidence change.",
    "breakpoints": "In a JavaScript debugger, a breakpoint marks a point where execution pauses so you can inspect the current line, call stack, and variable values. It is different from a CSS responsive breakpoint, which is a viewport condition in a media query.",
    "render functions": "A React function component returns the elements that describe its UI for the current props and state. React may call it again after an update, so rendering should calculate UI rather than perform side effects.",
    "rendering": "In React, rendering means calling components to calculate the UI for the current props and state. React then commits the necessary changes to the browser DOM; a render does not necessarily mean every DOM node is replaced.",
    "component tree": "A React component tree shows which components render other components, from the app's root down to its descendants. It describes UI composition, not the DOM's exact element structure.",
    "semantic components": "A semantic component exposes a clear responsibility and meaningful interface, and uses native HTML elements whose meaning and behavior fit the content. Component boundaries should help explain and reuse the interface.",
    "rendering choices": "A rendering choice determines where and when UI is produced, such as on the server or in the browser. Choose based on data access, interactivity, performance, and the framework's constraints.",
    "query parameters": "URL query parameters are key-value pairs after `?` in a URL, commonly used for optional filters, searches, or pagination. They are input and must be parsed and validated before use.",
    "path/query/body parameters": "An API path parameter identifies a resource in the route, a query parameter adds optional filters or controls after `?`, and a body carries data for the request. The server must validate all three before relying on them.",
    "group by": "SQL `GROUP BY` partitions rows that share the listed column values so aggregate functions, such as `COUNT()` or `SUM()`, can calculate a result for each group.",
    "query plans": "A query plan is the database planner's chosen sequence of operations for executing a query, such as scanning a table, using an index, and joining rows. `EXPLAIN` displays the plan; estimates are not the same as measured runtime.",
    "dependency updates": "A dependency update changes a project package to a newer version. Review the release changes, update the lockfile through the package manager, and run relevant checks because new versions can change behavior or security exposure.",
    "api documentation": "API documentation describes available endpoints or operations, their inputs, authentication requirements, responses, and errors so a caller can use the interface correctly.",
    "api keys": "An API key is a credential used to identify or authorize a client. Treat it as a secret when it grants access: keep it out of public client code and source control, restrict its permissions, and rotate it if exposed.",
    "api loops": "When code processes several API results, a loop handles one item or page at a time. It needs a clear stopping condition and must handle failed requests, empty results, and any pagination or rate limits the API specifies.",
    "openapi": "OpenAPI is a format for describing an HTTP API's paths, operations, parameters, request bodies, responses, and security requirements in a machine-readable document.",
    "api client": "An API client sends requests to a server endpoint and exposes the response, including its status and data, to the calling code. The caller must still handle unsuccessful responses and network errors.",
    "component api": "A component API is the public interface a component exposes, often through props, events, or documented methods. Keep it small and make its inputs and behavior clear to callers.",
    "api client layer": "An API client layer centralizes request construction and response handling, such as the base URL, headers, parsing, and errors, so UI components do not each reimplement those details.",
    "function/api design": "Function and API design define what inputs an operation accepts, what result it returns, and how errors are reported. A clear contract lets callers use it without relying on hidden side effects.",
    "api/ui boundaries": "The UI gathers user intent and presents results; the API boundary validates requests, enforces authorization, and returns data or errors. Security-sensitive rules must be enforced at the server boundary.",
    "hallucinated apis": "A hallucinated API is a method, option, or endpoint that generated code claims exists but may not exist in the actual library or service. Verify its name and behavior against the installed version's official documentation or a working check before relying on it.",
    "select": "SQL `SELECT` reads columns from rows in a table or query result. Use `WHERE` to filter rows and select only the columns needed.",
    "insert": "SQL `INSERT` adds a row to a table. Naming the target columns makes clear which value corresponds to each column.",
    "update": "SQL `UPDATE` changes values in existing rows. Check the `WHERE` condition carefully; without a limiting condition, every row may be changed.",
    "delete": "SQL `DELETE` removes rows from a table. Check the `WHERE` condition carefully; without a limiting condition, every row may be removed.",
    "secret management": "Secret management covers creating, storing, granting access to, rotating, and revoking credentials such as API keys. Keep secrets out of source control and expose only the minimum access each service needs.",
    "security checklist": "A security checklist is a repeatable set of checks, such as server-side authorization, input validation, safe secret storage, and least privilege. It helps catch omissions but does not replace threat analysis or testing.",
    "security checks": "Security checks look for risks such as unauthorized access, unsafe input handling, exposed secrets, and vulnerable dependencies. Combine automated checks with review of the actual trust boundaries and behavior.",
    "security defects": "A security defect lets an attacker cross a trust boundary, access data or actions they should not, or affect system integrity. Explain the threat, the affected behavior, and the evidence that a fix blocks it.",
    "owasp awareness": "OWASP publishes practical security guidance and project resources. Use a relevant checklist or vulnerability category to guide review, then verify the application's own code and configuration rather than treating a checklist as proof of safety.",
    "risk": "Risk is the possibility that an event will cause harm, considered alongside how likely it is and how serious its impact would be. A risk assessment states the threat, affected asset, likelihood, impact, and mitigation.",
    "ethical/risk considerations": "Ethical and risk review asks who may be affected, what data or decisions are involved, what harm could occur, and which safeguards, transparency, or human review are needed.",
    "readme": "A README is a project's entry-point document. It should tell a new reader what the project does, how to install or configure it, how to run and test it, and where to find important limitations or usage details.",
    "documentation": "Documentation records information people need to use, run, maintain, or review a system. Good documentation gives verified steps and names assumptions that are not obvious from the code.",
    "logging": "Logging records events while a program runs. Useful logs identify what happened and enough context to investigate it, while excluding credentials and other sensitive data.",
    "logs": "Logs are records of events emitted by a running program. A timestamp, severity, and relevant request or operation identifier can help trace what happened without exposing sensitive values.",
    "structured logging": "Structured logging stores each event as fields, often JSON, so tools can filter and group records by values such as timestamp, level, and request ID. Do not put secrets or unnecessary personal data in those fields.",
    "render profiling": "Render profiling measures component render activity and duration so you can identify an actual expensive update. First reproduce and measure the slow interaction, then change one cause and measure again.",
    "profiling": "Profiling measures how a program uses time or other resources during a representative task. Use the measurements to locate a bottleneck before changing code, then measure again to check the effect.",
    "latency": "Latency is the elapsed time between an operation being requested and its result becoming available. Measure it with a clearly defined start and end point, and distinguish it from throughput.",
    "planning": "Planning converts a goal into observable requirements, constraints, and ordered work. A plan reduces uncertainty about the next step and can be revised when new evidence appears.",
    "requirements": "A requirement states a need or constraint the system must satisfy. A useful requirement is specific enough to check against an observable result.",
    "user stories": "A user story describes a capability from a user's point of view, often naming the user, their goal, and why it matters. Add acceptance criteria to make the expected behavior testable.",
    "variants": "A component variant is a documented choice in how a component is presented or behaves, such as size or emphasis. Variants should be explicit inputs with consistent meaning, not unrelated special cases.",
    "variables": "A variable is a named binding that lets code refer to a value. In JavaScript, `let` allows reassignment, `const` prevents rebinding the name, and neither makes an object's contents automatically immutable.",
    "environment variables": "Environment variables are named values provided to a process by its runtime environment. Applications commonly read them for environment-specific settings; credentials still need restricted storage and access.",
    "configuration": "Configuration is the set of values that controls how an application runs, such as service addresses or logging levels. Separate environment-specific settings from program logic and protect secrets.",
    "workflow yaml": "A workflow YAML file declares automation configuration as structured key-value data and lists the jobs or steps a runner should perform. Indentation and field names affect how it is parsed.",
    "pipeline stages": "A pipeline stage groups related automated work, such as building, testing, or deploying. Each stage should consume known inputs, report failures, and make its outputs clear to the next stage.",
    "scheduled workflow concepts": "A scheduled workflow starts automation on a defined schedule. Its result should be logged and observable, and the workflow must handle failures without assuming a person is watching it run.",
    "deployment": "Deployment makes a particular build available in a target environment. Verify the build, required configuration, health, and user-visible behavior in that environment after release.",
    "static deployment": "Static deployment publishes files such as HTML, CSS, JavaScript, and images to a host that serves them to browsers. It does not provide server-side application code unless a separate service is configured.",
    "deployment checks": "Deployment checks verify that the intended build is running with the expected configuration and that key user-facing routes or health endpoints respond correctly.",
    "deployment evidence": "Deployment evidence is a verifiable record that the intended version was released and works in its target environment, such as a deployment identifier, health response, and checked user journey.",
    "production deployment": "Production deployment releases a tested build into the live environment. Confirm the target version, configuration, health, and recovery path rather than assuming a successful build means the release is healthy.",
    "error handling": "Error handling defines how code detects, reports, and recovers from failures. Show a useful message for expected failures and preserve enough diagnostic information to investigate unexpected ones.",
    "error messages": "An error message tells a user or developer what failed and, when possible, what action can resolve it. It should be accurate, specific, and avoid exposing secrets or internal details to an untrusted user.",
    "error schemas": "An error schema defines the fields and meaning of an error response, such as a stable code and a safe message. Consistent schemas let clients handle failures without guessing from free-form text.",
    "error boundaries concepts": "In React, an error boundary catches certain errors thrown while rendering descendant components and displays fallback UI. It does not catch every asynchronous error or event-handler error.",
    "error propagation": "Error propagation is how a failure moves from the code that detects it toward a caller or handler. Handle it at a boundary that can respond meaningfully, and do not silently replace failure with success.",
    "logic errors": "A logic error occurs when code runs without a syntax or runtime failure but produces the wrong result because its steps or conditions are incorrect. Compare expected and actual values to locate the faulty reasoning.",
    "json.stringify/parse": "`JSON.stringify()` converts a JavaScript value into JSON text, while `JSON.parse()` reads JSON text and creates a JavaScript value. Parsing can fail when the text is not valid JSON.",
    "json": "JSON is a text format for representing structured data with objects, arrays, strings, numbers, booleans, and `null`. It does not represent every JavaScript value, such as functions or `undefined`.",
    "http methods": "HTTP methods describe the intended action for a request, such as retrieving a representation with `GET` or submitting data with `POST`. The server's status and response still determine whether the operation succeeded.",
    "http client": "An HTTP client constructs a request with a method, URL, headers, and sometimes a body, then exposes the server's response. It must distinguish network failures from HTTP error statuses.",
    "http lifecycle": "The HTTP request-response lifecycle starts when a client sends a request and ends when it receives a response or a connection failure. The request and response carry details such as method, URL, headers, status, and body.",
    "network/performance inspection": "Network performance inspection measures requests in the browser's Network panel, including start time, duration, transferred size, and status. Use the evidence to identify a specific slow or oversized request.",
    "feature integration": "Feature integration combines a change with the rest of the application and checks that the combined behavior works. Resolve conflicts deliberately, run relevant tests, and verify existing user journeys as well as the new feature.",
    "edge cases": "An edge case is a boundary or unusual input that can expose a defect, such as an empty collection, missing value, maximum length, or repeated submission. Choose cases that follow from the feature's requirements.",
    "identity state": "Identity state represents what the system has verified about the current user, such as an authenticated account. Authorization must still check what that identity is allowed to do, especially on the server.",
    "state/error handling": "State represents the current values a feature depends on; error handling represents what the program and interface do when an operation fails. Keep failure distinct from success, show useful feedback, and preserve evidence to investigate the cause.",
    "review defence": "Review defence means explaining an engineering decision with evidence: connect it to a requirement, show the relevant implementation or test result, name a tradeoff, and state any limitation that remains.",
    "layers/modules": "A module is a unit of code with a defined responsibility and interface. Layers group modules by role, such as UI, service, and data access, and should keep dependencies flowing in an intentional direction.",
    "models": "A model is a simplified representation of a system or domain that keeps the details needed for a particular task. State what the model includes and what it leaves out.",
    "identity": "Identity is the account or principal the system has established for a user or service. Authentication establishes identity; authorization decides which actions that identity may take.",
    "data model": "A data model describes the entities or records an application stores, their fields, constraints, and relationships. It should reflect the domain and the operations the application must support.",
    "data integrity": "Data integrity means keeping stored data accurate and consistent with the rules the application and database enforce. Constraints such as `NOT NULL`, `UNIQUE`, and foreign keys protect specific rules, but they do not prevent every application defect.",
    "image optimisation": "Image optimization reduces unnecessary image bytes while preserving the visual quality needed for the page. Choose dimensions close to the displayed size, use an appropriate format and compression, and verify the actual transferred resource in the browser.",
    "keyboard navigation": "Tab moves keyboard focus forward through focusable controls and Shift+Tab moves it backward. Enter or Space activates a focused control when that control's native behavior supports it; they do not move focus through the page.",
    "keyboard interaction": "Keyboard interaction means reaching and operating controls with keys. Tab and Shift+Tab move focus; Enter, Space, and arrow keys operate controls according to their expected native or documented behavior.",
    "iteration": "An iteration is one pass through a loop body. The loop's condition or sequence determines whether another pass follows.",
    "loop control": "Loop control determines how execution enters, repeats, skips, or exits a loop. The condition, iteration step, `break`, and `continue` affect that path.",
    "testing by examples": "Testing by examples checks selected concrete inputs and expected outputs. Include ordinary cases and relevant boundaries; a few examples can reveal defects but do not prove correctness for every possible input.",
    "hypothesis testing": "In debugging, a hypothesis is a possible explanation for an observed failure. Choose a check that could distinguish it from alternatives, inspect the result, and revise the explanation when evidence disagrees.",
    "test organisation": "Test organization groups checks by the behavior and system boundary they cover, making failures easier to locate and the suite easier to run and maintain.",
    "tests": "A test runs a defined input or user action and compares the observed behavior with an expected result. A useful test is repeatable and checks behavior that matters to the requirements.",
    "test cases": "A test case states the conditions or input, the action to perform, and the result expected. A set of cases should cover important normal and boundary behavior.",
    "test database": "A test database is an isolated database used by tests. Keep it separate from production data and reset or seed it in a predictable way so tests are repeatable.",
    "api tests": "An API test sends a request to an endpoint and checks its status, response body, and relevant effects. Include unsuccessful and invalid requests where the contract defines them.",
    "test data": "Test data is the controlled input a test uses to exercise expected and boundary behavior. Keep it representative, reproducible, and free of real secrets or unnecessary personal data.",
    "ci-friendly tests": "CI-friendly tests run predictably in an automated environment, report failures clearly, and do not depend on unrecorded local state or manual steps.",
    "test/lint/build jobs": "A test job runs checks of behavior, a lint job reports code-pattern or style problems, and a build job checks that the project can be compiled or packaged. Passing each job is evidence for those checks, not proof that every defect is absent.",
    "secrets": "A secret is a credential or sensitive value, such as a password, API token, or private key. Store it in a protected secret manager or environment configuration, limit access, and rotate it if exposed; do not commit it to source control.",
    "function declarations": "A JavaScript function declaration gives a function a name and body, with optional parameters for inputs. The function runs when it is called; its body can return a result to the caller.",
    "pure functions": "A pure function returns the same result for the same inputs and has no observable side effects. It does not change outside state or depend on hidden mutable values.",
    "state": "State is information a program keeps because it can change and affect later behavior or displayed output. In an interface, update state through the framework's supported mechanism so the view can reflect the new value.",
    "a11y audit": "An accessibility audit checks whether people can perceive, understand, and operate an interface. Inspect semantic structure, keyboard operation and visible focus, labels, text contrast, and text alternatives for meaningful images.",
    "form state": "Form state is the current input and status of a form, such as field values, validation messages, and whether submission is in progress. Keep it synchronized with the user's actions and show errors next to the relevant fields.",
    "loading/error states": "A loading state tells the user that work is in progress; an error state explains that the request failed and offers a safe next step when possible. Neither state should be confused with successful data.",
    "derived state": "Derived state is calculated from existing state, such as filtered results from a search query. If it can be computed reliably, avoid storing a second copy that can become inconsistent.",
    "state updates": "A React state update uses the state setter to request a render with a new value. Do not mutate the existing state object or array in place; create an updated value instead.",
    "query state": "Query state is interface state encoded in URL query parameters, such as a search term or page number. Parse and validate it, then keep the URL and displayed results in sync.",
    "url state": "URL state stores shareable choices in the address, often as query parameters, so reloading or sharing a link can preserve them. Treat URL values as untrusted input and validate them.",
}

_UNUSABLE_ANSWER = re.compile(
    r"a data model defines the entities|"
    r"is treated as a practical design or implementation concept|"
    r"this concept concerns how the operating system|"
    r"the learner should run or inspect|"
    r"the emphasis is on observable behaviour|"
    r"^this (?:sql|git|react) concept\b|"
    r"^security is treated as a set of concrete trust|"
    r"^functions package behaviour behind a name|"
    r"^documentation explains how to use, run, maintain|"
    r"^an api is a defined interface through which|"
    r"^this react concept helps organise ui|"
    r"^logging records structured evidence about what|"
    r"^performance work begins with measurement|"
    r"^planning converts an idea into a bounded|"
    r"^testing compares actual behaviour with expected|"
    r"^modules split a programme into units|"
    r"^a workflow or pipeline expresses a repeatable sequence|"
    r"^configuration separates environment-specific values|"
    r"^deployment moves a tested build into an environment|"
    r"^json is a text format for structured data|"
    r"^http is the request-response protocol|"
    r"^an api is a defined interface|"
    r"^error handling makes failure explicit|"
    r"^a data model defines the entities, fields, constraints|"
    r"^next\.js image component automatically serves images|"
    r"^state is data that changes over time and affects|"
    r"^accessibility means designing interfaces that people|"
    r"^iteration repeats work over a sequence",
    re.I,
)


def _clean_concept_definition(name: str, definition: str, pack: dict | None = None) -> str:
    """Return a learner-facing definition, repairing known cross-topic text."""
    key = name.strip().casefold()
    context = " ".join((
        str((pack or {}).get("title", "")),
        str((pack or {}).get("course", "")),
        " ".join(str(item) for item in ((pack or {}).get("learning_outcomes") or [])),
        " ".join(str(item.get("name", "")) for item in
                 (((pack or {}).get("teaching_script") or {}).get("part_b_concepts", []) or [])
                 if isinstance(item, dict)),
    )).casefold()
    demo_language = str(
        (((pack or {}).get("teaching_script") or {}).get("part_c_demo") or {}).get("language", "")
    ).casefold()
    if key == "pwd and ls" and str((pack or {}).get("lesson_id") or "").upper() == "L001":
        return (
            "`pwd` means print working directory; it shows the full path of the folder "
            "the terminal is currently using. `ls` lists the visible files and folders "
            "in that location. Use `pwd` to confirm where you are, then `ls` to check "
            "which project files are there."
        )
    if key == "split/join" and (demo_language in {"python", "py"} or re.search(r"\bpython\b", context)):
        return (
            "In Python, `text.split(separator)` returns a list of pieces. "
            "`separator.join(pieces)` combines strings from an iterable, placing the separator between them."
        )
    # The manuscript uses "breakpoints" for both responsive CSS and debugger
    # pause points. Resolve that ambiguity using this lesson's actual context.
    debugger_breakpoint = key in {"breakpoints", "breakpoint"} and bool(
        re.search(r"debug|stack trace|console inspection|javascript", context)
    )
    if debugger_breakpoint:
        return _CONCEPT_REPAIRS["breakpoints"]
    breakpoint_css_definition = key in {"breakpoints", "breakpoint"} and bool(
        re.search(r"viewport width|media quer(?:y|ies)|responsive", definition or "", re.I)
    )
    if _UNUSABLE_ANSWER.search(definition or "") and not breakpoint_css_definition:
        repaired = _CONCEPT_REPAIRS.get(key) or _DUPLICATE_CONCEPT_DEFINITIONS.get(key, "")
        if repaired:
            return repaired
    # Remove generic answer-key boilerplate while keeping any useful preceding text.
    cleaned = re.sub(
        r"\s*In this lesson,.*?rather than memorising a definition in isolation\.?",
        "",
        definition or "",
        flags=re.I,
    )
    cleaned = re.sub(
        r"\s*This concept concerns how the operating system and project structure identify resources\.?",
        "",
        cleaned,
        flags=re.I,
    )
    if _UNUSABLE_ANSWER.search(cleaned):
        return ""
    return cleaned.strip()


def _usable_concept_answer(answer: str) -> bool:
    """Reject answer-key prose before it can be spoken as lesson narration."""
    return bool(answer and not _UNUSABLE_ANSWER.search(answer))


def _short_title(text: str, limit: int = 72) -> str:
    """Keep generated scene titles readable without cutting words in half."""
    first = re.split(r"(?<=[.!?])\s+", text.strip(), maxsplit=1)[0].rstrip(".")
    if len(first) <= limit:
        return first
    return first[:limit].rsplit(" ", 1)[0].rstrip(".,:;") + "..."


def _learner_step(text: str) -> str:
    """Turn manuscript production shorthand into direct learner guidance."""
    replacements = (
        (r"^Open the starter project and locate the part most closely related to (.+?)\. "
         r"Explain why that is the correct file/module before editing\.?$",
         r"Open the starter project and find the part connected to \1. Before editing, identify the evidence that makes this the right place."),
        (r"^Implement a smaller parallel version of the demonstrated behaviour using (.+?)\.?$",
         r"Now try a small version of the same idea in your project, using \1. Keep the change small so you can see exactly what it affects."),
        (r"^Run or render the project and record what changed\. If the result differs from the prediction, inspect evidence before editing again\.?$",
         "Run or render the project and record the visible result. If it differs from your prediction, inspect the relevant evidence before making another edit."),
        (r"^Extend the change so that it contributes directly to the required deliverable: (.+?)\.?$",
         r"Now complete the deliverable: \1. Check each named requirement against the project as you go."),
        (r"^Explain the completed change in your own words without reading the code line by line\.?$",
         "Now explain what you built in your own words. Point to the relevant line, element, or terminal result as evidence."),
    )
    result = text.strip()
    for pattern, replacement in replacements:
        result = re.sub(pattern, replacement, result, flags=re.I)
    return _filter_narration(result)


def _javascript_function_facts(pack: dict) -> dict | None:
    """Extract a small, verifiable function example from the lesson's own demo."""
    script = pack.get("teaching_script", {})
    demo = script.get("part_c_demo", {}) if isinstance(script, dict) else {}
    if not isinstance(demo, dict) or str(demo.get("language", "")).casefold() not in {"js", "javascript"}:
        return None
    code = str(demo.get("code") or "")
    declaration = re.search(
        r"^\s*function\s+([A-Za-z_$][\w$]*)\s*\(([^)]*)\)\s*\{([\s\S]*?)^\s*\}",
        code, re.M,
    )
    if not declaration:
        return None
    name = declaration.group(1)
    params = [item.strip() for item in declaration.group(2).split(",") if item.strip()]
    body = declaration.group(3)
    if not params or not re.fullmatch(r"[A-Za-z_$][\w$]*", params[0]):
        return None
    return_rows = re.findall(r"\breturn\s+([^;\n]+)\s*;", body)
    expression = next(
        (item.strip() for item in reversed(return_rows)
         if any(re.search(rf"\b{re.escape(param)}\b", item) for param in params)),
        "",
    )
    if not expression:
        return None

    calls = re.findall(rf"\b{re.escape(name)}\s*\(([^()]*)\)", code)
    if len(calls) < 2:
        return None
    args = [item.strip() for item in calls[-1].split(",")]
    if len(args) != len(params) or not all(re.fullmatch(r"-?\d+(?:\.\d+)?", item) for item in args):
        return None

    def result_for(values: list[str]):
        bindings = {param: float(value) if "." in value else int(value)
                    for param, value in zip(params, values)}
        tree = ast.parse(expression, mode="eval").body

        def evaluate(node):
            if isinstance(node, ast.Name) and node.id in bindings:
                return bindings[node.id]
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in {
                ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod,
            }:
                left, right = evaluate(node.left), evaluate(node.right)
                return {
                    ast.Add: lambda: left + right,
                    ast.Sub: lambda: left - right,
                    ast.Mult: lambda: left * right,
                    ast.Div: lambda: left / right,
                    ast.Mod: lambda: left % right,
                }[type(node.op)]()
            raise ValueError("unsupported function expression")

        return evaluate(tree)

    try:
        original_result = result_for(args)
        changed_args = list(args)
        first_value = float(changed_args[0])
        changed_args[0] = str(int(first_value - 1 if first_value >= 1 else first_value + 1))
        changed_result = result_for(changed_args)
    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError):
        return None

    guard = re.search(r"if\s*\(\s*([A-Za-z_$][\w$]*)\s*={2,3}\s*0\s*\)\s*return\s+0\s*;", body)
    zero_args = None
    zero_param = None
    if guard and guard.group(1) in params:
        zero_param = guard.group(1)
        zero_args = list(args)
        zero_args[params.index(zero_param)] = "0"
    pure = not re.search(
        r"\b(?:console\.|document\.|window\.|fetch\s*\()|(?<![=<>!])=(?!=)", body
    )
    return {
        "name": name, "params": params, "body": body.strip(), "expression": expression,
        "args": args, "result": original_result, "changed_args": changed_args,
        "changed_result": changed_result, "zero_args": zero_args, "zero_param": zero_param,
        "pure": pure,
        "code": code.strip(),
    }


def _function_concept_definition(name: str, facts: dict | None) -> str:
    """Give repeated function glossary text distinct meanings grounded in demo code."""
    term = name.strip().casefold()
    if not facts:
        return _DUPLICATE_CONCEPT_DEFINITIONS.get(term, "")
    fn = facts["name"]
    params = facts["params"]
    values = facts["args"]
    if re.search(r"function declarations?", name, re.I):
        return f"A function declaration names reusable code and its body. Here, `function {fn}({', '.join(params)})` declares the operation."
    if re.search(r"parameters?", name, re.I):
        pairs = ", ".join(f"`{param}` receives {value}" for param, value in zip(params, values))
        return f"Parameters are the named inputs in a function declaration. In this call, {pairs}."
    if re.search(r"\breturn(?: values?)?\b", name, re.I):
        return f"`return {facts['expression']}` sends the calculated value back to the caller; `console.log` displays the value returned by `{fn}`."
    if re.search(r"scope", name, re.I):
        return f"Scope is where a name is available. `{', '.join(params)}` are local parameter names inside `{fn}`; the call supplies their values from outside its body."
    if re.search(r"pure functions?", name, re.I) and facts.get("pure"):
        return f"`{fn}` is pure: its result depends on its inputs and it changes no outside state, so the same inputs return the same value."
    return _DUPLICATE_CONCEPT_DEFINITIONS.get(term, "")


# Some source manuscripts reuse a broad introductory definition for several
# distinct terms. These short glossary repairs are term-based (not lesson-ID
# routes) and run only when the supplied definitions are duplicates. Lesson
# narration and examples still come from that lesson's own manuscript.
_DUPLICATE_CONCEPT_DEFINITIONS = {
    "keyboard navigation": "Keyboard navigation means reaching and operating interface controls with keys such as Tab, Shift+Tab, Enter, and Space, without relying on a mouse.",
    "accessibility inspection": "An accessibility inspection checks whether people can understand and operate the page, including its headings, keyboard path, focus indicator, and image alternatives.",
    "iteration": "An iteration is one pass through a loop. A loop repeats its body for each item or until its stopping condition is met.",
    "loop control": "Loop control determines when a loop starts, advances, continues, or stops; break and continue can change the normal path through a loop.",
    "export/import": "In JavaScript modules, export makes a value available to another file, and import brings that exported value into the current file.",
    "module boundaries": "A module boundary separates a file's internal work from the names it exposes; other files should depend on that public interface.",
    "derived state": "Derived state is a value calculated from existing state, such as the filtered items produced from a search query; it need not be stored a second time.",
    "empty states": "An empty state is what the interface shows when there is no data or no matching result; it should explain what happened and what the learner can do next.",
    "keyboard interaction": "Keyboard interaction means using keys to reach and operate controls. The page should support expected keys and keep the current target visible.",
    "focus": "Focus identifies the control that currently receives keyboard input. A visible focus indicator helps the user see where they are.",
    "aria restraint": "ARIA adds accessibility roles or states when native HTML is not enough; use the smallest needed addition and preserve the element's native meaning.",
    "manual test cases": "A manual test case is a person-followed set of steps with an expected result, used to check behavior that a person can observe.",
    "basic automated tests": "An automated test runs code that checks actual behavior against an expected result, so the same check can be repeated consistently.",
    "python interpreter": "The Python interpreter runs Python code and reports its output or errors; the selected interpreter also determines which installed packages the project can use.",
    "project folder": "A project folder groups the source files and project-specific settings. Commands run from it use that folder as their starting location.",
    "range": "Python's range produces a sequence of integers for a loop; its stop value is excluded, so range(3) gives 0, 1, and 2.",
    "def": "In Python, def begins a function definition. The name identifies the function, its parameters receive inputs, and the indented body contains its work.",
    "parameters": "Parameters are the names in a function definition that receive values when the function is called.",
    "return": "In Python, return sends a value back to the caller and ends that function call; print displays text but does not return it.",
    "imports": "An import makes a module or a name from another module available in the current Python file.",
    "modules": "A Python module is a file of Python code that can be imported by another file.",
    "packages": "A Python package groups related modules under an import path so code can be organized into subpackages.",
    "configuration": "Configuration is the set of settings that controls how an application runs, such as its service address or logging level.",
    "environment variables": "Environment variables are named values supplied to a running process from its environment; programs can read them for deployment-specific settings.",
    "select": "SQL SELECT reads chosen columns from rows in a table; WHERE can filter which rows are returned.",
    "insert": "SQL INSERT adds a new row to a table, with values supplied for the selected columns.",
    "update": "SQL UPDATE changes values in existing rows. A WHERE condition limits which rows are changed.",
    "delete": "SQL DELETE removes rows from a table. A WHERE condition limits which rows are removed.",
    "openapi": "OpenAPI is a standard description of an HTTP API's paths, operations, inputs, and responses, which tools can use to document or test it.",
    "api client": "An API client sends requests to an API and lets you inspect the returned status and data.",
    "unit/integration tests": "A unit test checks one small piece in isolation; an integration test checks that multiple parts work together.",
    "test database": "A test database is an isolated database used by tests so they do not read or change production data.",
    "api tests": "An API test sends a request to an endpoint and checks the status, response data, and relevant side effects.",
    "rendering": "Rendering turns a component and its current inputs into the interface shown on screen; changed props or state can cause a new render.",
    "component tree": "A component tree shows which interface components contain or render other components, from the top-level app down to its children.",
    "state updates": "A state update asks React to use a new state value and render the affected interface again; state should not be changed by direct mutation.",
    "query state": "Query state is the current search, filter, or page selection that determines which results the interface shows.",
    "url state": "URL state stores shareable interface choices in the address, often as query parameters, so reloading or sharing the link can preserve them.",
    "component tests": "A component test renders one interface component, performs an interaction, and checks the result a user can observe.",
    "user-event style tests": "A user-event style test simulates ordinary user actions such as typing and clicking instead of calling component internals directly.",
    "requirements": "A requirement states an observable need or constraint the finished product must satisfy.",
    "user stories": "A user story describes a goal from a user's point of view, commonly as a role, an action, and a reason.",
    "test pyramid concepts": "The test pyramid uses many fast, focused checks, fewer integration checks, and a small number of end-to-end journeys.",
    "risk-based testing": "Risk-based testing gives priority to behavior whose failure is more likely or would cause greater harm.",
    "logs": "Logs are records of events from a running program; they help explain what happened when a feature ran.",
    "structured logging": "Structured logging records events with named fields, such as a request ID and status, so software can filter and analyze them reliably.",
    "branches": "A Git branch is a named line of work that lets changes develop separately before they are combined.",
    "prs": "A pull request (PR) proposes changes from one branch for review and discussion before they are merged.",
    "merge/conflicts": "A merge combines work from branches. A merge conflict occurs when Git cannot safely choose between overlapping edits, so a person must resolve them.",
    "profiling": "Profiling measures where a program spends time or other resources so you can locate a real bottleneck before changing code.",
    "latency": "Latency is the time between starting an operation, such as a request, and receiving its result.",
}


def _guided_function_demo_steps(pack: dict) -> list[dict]:
    """Turn a numeric JavaScript function demo into a concrete guided rehearsal."""
    facts = _javascript_function_facts(pack)
    script = pack.get("teaching_script", {})
    concept_names = [str(item.get("name", "")) for item in
                     (script.get("part_b_concepts", []) if isinstance(script, dict) else [])
                     if isinstance(item, dict)]
    deliverable = str(pack.get("deliverable") or "")
    if (not facts or not facts.get("pure")
            or not re.search(r"pure function|reusable function|local.*scope", " ".join(concept_names) + " " + deliverable, re.I)
            or len(facts["params"]) != 2):
        return []

    fn, params = facts["name"], facts["params"]
    first_call = f"{fn}({', '.join(facts['args'])})"
    second_call = f"{fn}({', '.join(facts['changed_args'])})"
    fmt = lambda value: str(int(value)) if isinstance(value, float) and value.is_integer() else str(value)
    first_output, second_output = fmt(facts["result"]), fmt(facts["changed_result"])
    d18_say = [
        f"Start with the lesson's `{fn}` function and its two parameters, `{params[0]}` and `{params[1]}`.",
        f"Inside the function, the body calculates `{facts['expression']}` and returns the result.",
        f"In `{first_call}`, the arguments {facts['args'][0]} and {facts['args'][1]} supply the values for those parameter names.",
        f"The function returns {first_output}; `console.log` displays the value that came back.",
        f"With `{second_call}`, the same function returns {second_output}. We changed an input and reused the code.",
    ]
    function_template = {
        "template_id": "d-18",
        "template_data": {
            "s_fn_name": fn,
            "s_params": ", ".join(params),
            "s_process": facts["expression"],
            "s_input_a": f"{params[0]} = {facts['args'][0]}",
            "s_input_b": f"{params[1]} = {facts['args'][1]}",
            "s_output_1": first_output,
            "s_call_2": second_call,
            "s_output_2": second_output,
            "say": "\n".join(d18_say),
        },
    }
    steps = [{
        "title": "Trace and reuse the demonstrated function",
        "say": " ".join(d18_say),
        "example": facts["code"],
        "example_label": "LESSON CODE",
        "check": f"Confirm `{first_call}` returns {first_output} and `{second_call}` returns {second_output}.",
        "takeaway": f"`{fn}` reuses one calculation with different parameter values and returns a result to its caller.",
        **function_template,
    }]
    if facts.get("zero_args"):
        zero_call = f"{fn}({', '.join(facts['zero_args'])})"
        steps.append({
            "title": "Check the zero-input guard",
            "say": (
                f"Now test the boundary case `{zero_call}`. The code checks whether `{facts['zero_param']}` is zero "
                "before it divides. That branch returns 0, so the function avoids dividing by zero."
            ),
            "example": f"console.log({zero_call});  // 0",
            "example_label": "EDGE CASE FROM THE LESSON",
            "check": "Confirm the zero check runs before the division and the console shows 0.",
            "takeaway": "The zero-input guard returns 0 before the function divides.",
        })
    steps.extend([
        {
            "title": "Refactor repeated logic in your project",
            "say": (
                "Open the lesson starter and find two places that repeat the same calculation. "
                f"Move that calculation into one named function, give changing values parameters, and return the result. "
                f"Then replace each repeated calculation with a call, adapting the `{fn}` pattern to your project."
            ),
            "example": "",
            "example_label": "YOUR PROJECT",
            "check": "The repeated calculation has one function body, and each use passes its own inputs.",
            "takeaway": "Move repeated work into one reusable function; its parameter names are local, and calls supply values from outside the function.",
        },
        {
            "title": "Verify the result and explain scope",
            "say": (
                "Run the project and test at least two sets of inputs, including the zero case if it applies. "
                f"Point to `{params[0]}` and `{params[1]}` inside `{fn}`; those parameter names are local to the function. "
                "Then point to a call outside the function body and explain which values it supplies."
            ),
            "example": "\n".join([first_call + f"  // {first_output}", second_call + f"  // {second_output}"]),
            "example_label": "RETEST THE CALLS",
            "check": "The returned values match the predicted results, and you can identify local parameters and the outside call site.",
            "takeaway": "Refactor repeated work into one reusable function; its parameter names are local, while arguments are supplied from outside at the call site.",
        },
    ])
    return steps


def _guided_shell_project_steps(pack: dict) -> list[dict]:
    """Build guided actions from an authored folder-and-files shell demo.

    This path is deliberately data-driven: it only activates when the lesson's
    own demonstration contains mkdir, cd, touch, pwd, and ls, and it uses the
    exact project and filenames authored there.
    """
    script = pack.get("teaching_script", {})
    demo = script.get("part_c_demo", {}) if isinstance(script, dict) else {}
    if not isinstance(demo, dict):
        return []
    language = str(demo.get("language") or "").strip().casefold()
    if language not in {"bash", "sh", "shell", "zsh", "terminal"}:
        return []
    code = demo.get("code") or ""
    lines = code.splitlines() if isinstance(code, str) else list(code)
    commands: dict[str, tuple[str, list[str]]] = {}
    for raw in lines:
        parts = str(raw).strip().split()
        if parts and parts[0].casefold() in {"mkdir", "cd", "touch", "pwd", "ls"}:
            commands[parts[0].casefold()] = (str(raw).strip(), parts[1:])
    if not all(command in commands for command in ("mkdir", "cd", "touch", "pwd", "ls")):
        return []
    directory = " ".join(commands["mkdir"][1]).strip()
    files = commands["touch"][1]
    if not directory or not files:
        return []
    file_list = ", ".join(files)
    tree = "\n".join([directory.rstrip("/") + "/", *("  " + name for name in files)])
    flow = (
        "Browser --request for a page--> Server\n"
        "Browser <--page response------ Server\n"
        f"Local project files: {directory.rstrip('/')}/"
    )
    return [
        {
            "title": "Create the project folder",
            "say": (
                f"Let's create the project folder in your own terminal. Enter `{commands['mkdir'][0]}` and press Enter. "
                "Bash returns to the prompt without a success message; that is expected. "
                "Next, we'll move into the folder and verify the location."
            ),
            "example": commands["mkdir"][0],
            "example_label": "BASH COMMAND",
            "check": f"The command names the new folder `{directory}`.",
            "takeaway": f"`mkdir` creates the named project folder, `{directory}`.",
        },
        {
            "title": "Move into the project folder",
            "say": (
                f"Enter `{commands['cd'][0]}` to move into the project folder. Then run `{commands['pwd'][0]}` and check the path once it appears. "
                f"It should end in `{directory}`; the earlier folders depend on where you saved the project. "
                "That path confirms where the next commands will run."
            ),
            "example": commands["cd"][0] + "\n" + commands["pwd"][0],
            "example_label": "COMMANDS AND CHECK",
            "check": f"The path printed by `pwd` should end with `{directory}`.",
            "takeaway": f"`cd` moves into `{directory}`; `pwd` prints the terminal's current path.",
        },
        {
            "title": "Create and verify the files",
            "say": (
                f"With the terminal in `{directory}`, run `{commands['touch'][0]}` to create the three files. "
                f"Then run `{commands['ls'][0]}` to confirm all three appear. Their order can vary."
            ),
            "example": commands["touch"][0] + "\n" + commands["ls"][0],
            "example_label": "CREATE, THEN LIST",
            "check": "Confirm that every filename from the command appears in the listing.",
            "takeaway": (
                f"The `{directory}` project contains {file_list}; verify its location with `pwd` "
                "and confirm those files with `ls`."
            ),
        },
        {
            "title": "Find the same files in VS Code",
            "say": (
                f"Open `{directory}` as the project folder in Visual Studio Code. Check Explorer for the same three files. "
                f"Select `{files[0]}` to open it in a tab. The editor is empty because we have not added any code yet. "
                "Compare Explorer with the terminal listing; both should show the same set."
            ),
            "example": tree,
            "example_label": "PROJECT FILES",
            "check": f"Explorer lists {file_list}; the selected `{files[0]}` tab is open in the empty editor, and the terminal listing matches Explorer.",
            "takeaway": "Visual Studio Code (VS Code) shows the same project in Explorer, the selected file in the editor, and commands in its integrated terminal.",
            "template_id": "design-vscode",
            "template_data": {
                "title": "The same project in VS Code",
                "project": directory,
                "file": files[0],
                "files": tree,
                "code": "",
                "terminal": "$ ls\n" + "  ".join(files),
                "parts": [
                    f"Explorer | explorer | Lists {file_list} in {directory}.",
                    f"Tabs | tabs | Selecting {files[0]} opens it in a file tab.",
                    f"Editor | editor | {files[0]} is empty because it has not been written yet.",
                    f"Terminal | terminal | The ls output lists the same {len(files)} project files.",
                ],
            },
        },
        {
            "title": "Connect the project to the browser and server",
            "say": (
                "We've created a local project. Its folder path tells us where files live on this computer; a web address tells the browser which page to request. "
                "When that page is hosted, the browser sends a request and the server returns a response. The two arrows show that exchange."
            ),
            "example": flow,
            "example_label": "REQUEST AND RESPONSE",
            "check": "A local path identifies files on this computer; a URL identifies a web address.",
            "takeaway": "A browser requests a page from a server; the local project path is different from the page's web address.",
        },
    ]


def _frame(label: str, progress: float, role: str, title: str,
           narration_slice: str, extra: dict | None = None) -> dict:
    """Build one frame spec using visual_engine for content-matched visuals."""
    spec = build_visual_spec(role, title, narration_slice, extra)
    spec["_frame_label"] = label
    spec["_frame_progress"] = progress
    # Also store as top-level 'progress' for video.make_clip_animated
    spec["progress"] = progress
    return spec


def _make_scene(role: str, title: str, narration: str,
                frames: list[dict], section: str) -> Scene:
    """Convert to a models.Scene with the frame list stored in visual.

    The primary visual spec (what the slide renderer uses as the base) is
    chosen by role – not blindly taken from the first frame, which is often
    an intent/prediction card rather than the main visual.
    """
    title = _repair_mojibake(title)
    narration = _repair_mojibake(narration)

    # Role → preferred primary visual type
    ROLE_PREFERRED_TYPE = {
        "hook":             "local_cover",
        "orientation":      "sequence",
        "explain":          "sketch_collage",
        "worked_example":   "demo",
        "guided_practice":  "sequence",
        "misconception":    "demo",
        "knowledge_check":  "recall",
        "recap":            "demo",
    }
    preferred = ROLE_PREFERRED_TYPE.get(role)

    # Find the frame whose type matches the preferred type
    primary = None
    if preferred and frames:
        primary = next((dict(f) for f in frames if f.get("type") == preferred), None)
    # Fall back to first frame or build a fresh spec
    if primary is None:
        primary = dict(frames[0]) if frames else build_visual_spec(role, title, narration)

    # Always store the full frames list
    primary["_frames"] = frames
    primary["_authored_scene"] = True
    primary.setdefault("manuscript_section", section)

    # Ensure layered_explainer has all required fields
    if primary.get("type") == "layered_explainer":
        from .composition import select_icon
        from .visual_layers import INTENT_SYMBOLS
        if not primary.get("labels") or len(primary["labels"]) < 2:
            primary["labels"] = [title[:60], narration[:60]]
        if not primary.get("assets"):
            intent = primary.get("intent", "explain_how")
            primary["assets"] = [select_icon(title,
                                             fallback=select_icon(INTENT_SYMBOLS.get(intent, "diagram")))]
        if not primary.get("layers") or len(set(primary.get("layers", []))) < 3:
            primary["layers"] = ["concept illustration", "quoted evidence", "animated guide"]
        primary.setdefault("evidence_origin", "Narration excerpt")

    if not primary.get("beat_phrases"):
        primary["beat_phrases"] = beat_cues_from_narration(narration)

    kind = "title" if role == "hook" else "teaching"
    return Scene(
        kind=kind,
        title=title,
        narration=narration,
        teaching_role=role,
        source_excerpt=narration[:120],
        source_refs=[section],
        visual=primary,
        chunk_id=None,
    )


# ── segment 1: opening and retrieval (10 min) ─────────────────────────────────

def _build_hook(pack: dict) -> list[Scene]:
    """Use the manuscript title, outcomes and deliverable for the opening."""
    from .intro_stage import intro_course
    from .lesson_with_intro import manuscript_opening

    title = pack.get("title") or "Lesson"
    cover = intro_course(pack.get("course") or "", pack.get("lesson_id") or "",
                         title, "", "", title)
    scene = Scene("title", title, narration=title, teaching_role="hook",
                  visual={"desktop_steps": [cover]}, source_refs=["Lesson title"])
    opening = manuscript_opening(ScenePlan(title, [scene]), pack)
    return opening.scenes


# ── segment 2: concept explanation (20–25 min) ───────────────────────────────

def _build_concept_scenes(pack: dict) -> list[Scene]:
    """One scene per concept. Each gets ≥3 frames matched to the concept words.

    Section 12 concept_graphic rule: labelled diagram, no decorative animation.
    """
    ts = pack.get("teaching_script", {})
    concepts = ts.get("part_b_concepts", [])
    demo = ts.get("part_c_demo", {})
    demo_code = demo.get("code", "") if isinstance(demo, dict) else ""
    if isinstance(demo_code, (list, tuple)):
        demo_code = "\n".join(str(line) for line in demo_code)
    demonstrated_commands = {
        line.strip().split(maxsplit=1)[0].casefold()
        for line in str(demo_code or "").splitlines() if line.strip()
    }
    common_errors = pack.get("common_errors", [])
    kc = pack.get("knowledge_check", [])
    kc_map = {q["question"].lower()[:40]: q["answer"]
              for q in kc if q.get("question")}
    cleaned_definitions = {
        str(item.get("name", "")): _clean_concept_definition(
            str(item.get("name", "")), str(item.get("definition", "")), pack
        )
        for item in concepts if isinstance(item, dict)
    }
    definition_counts: dict[str, int] = {}
    for definition in cleaned_definitions.values():
        key = re.sub(r"\W+", " ", definition.casefold()).strip()
        definition_counts[key] = definition_counts.get(key, 0) + 1
    function_facts = _javascript_function_facts(pack)
    scenes = []

    for concept in concepts:
        name = concept["name"]
        # When Part C teaches a command by actually running it, don't add a
        # second glossary scene that repeats the same definitions immediately
        # before the demonstration. The command scene below is the lesson.
        if (re.search(r"\bpwd\b.*\bls\b|\bls\b.*\bpwd\b", name, re.I)
                and {"pwd", "ls"}.issubset(demonstrated_commands)):
            continue
        defn = cleaned_definitions.get(name, "")
        definition_key = re.sub(r"\W+", " ", defn.casefold()).strip()
        definition_was_specialized = False
        if definition_counts.get(definition_key, 0) > 1:
            specialized = _function_concept_definition(name, function_facts)
            if specialized:
                defn = specialized
                definition_was_specialized = True
        prompt = concept.get("instructor_prompt", "").strip('"').strip()

        # Find relevant knowledge check answer for this concept
        kc_answer = ""
        for qk, qa in kc_map.items():
            if name.lower() in qk:
                if _usable_concept_answer(qa):
                    kc_answer = qa[:120]
                break
        if not defn and len(kc_answer.split()) >= 10:
            defn = kc_answer
        if not defn:
            # Do not pad a missing definition with generic narration and then
            # report the concept as taught. The coverage gate will surface it.
            continue

        # Find relevant common error
        err_text = ""
        for err in common_errors:
            if name.lower() in err.get("error", "").lower():
                err_text = f"Common mistake: {err['error']} How to fix it: {err['response']}"
                break

        # Keep the explanation to facts and examples supplied by this lesson.
        # Repeated minimum-length filler made definitions sound mechanical.
        narration = _filter_narration(_join(defn, err_text))

        # Determine best icons for this concept from the actual words
        hint1 = hint_for_text(name + " " + defn[:60])
        hint2 = hint_for_text(defn[60:] + " " + prompt[:40])

        # Frame 1 (0.08): Concept name + definition – the "concept graphic" rule
        # Display text is a SHORT version (max 12 words); full definition is narrated
        defn_display = " ".join(defn.split()[:12]) + ("…" if len(defn.split()) > 12 else "")
        f1 = _frame("concept_definition", 0.08, "explain", name, defn, {
            "type": "sketch_collage",
            "labels": [name, defn_display],
            "assets": [hint1.icon, hint2.icon],
            "intent": "define",
            "explains_concepts": [name],
            "layers": ["concept name", "definition", "icon"],
        })
        # Frame 2 (0.42): show the concept in context; don't turn every term
        # into an unrequested quiz prompt.
        f2 = _frame("concept_diagram", 0.42, "explain", name,
                    f"Example from this lesson: {name}", {
            "type": "layered_explainer",
            "labels": ["Example in the editor", name, defn[:80]],
            "assets": [hint1.icon],
            "intent": hint1.intent,
            "explains_concepts": [name],
            "beat_phrases": beat_cues_from_narration(defn),
            "layers": ["concept illustration", "quoted evidence", "animated guide"],
        })
        # Frame 3 (0.76): leave the lesson's concrete meaning visible.
        example = str(concept.get("example") or "").strip()
        if not example and kc_answer and kc_answer.casefold() not in defn.casefold():
            example = kc_answer
        if example:
            narration = _join(narration, example)
        f3 = _frame("concept_application", 0.76, "explain", name,
                    example or defn, {
            "type": "demo",
            "panels": [name, example or defn],
            "panel_headings": ["Concept", "Example from this lesson" if example else "Meaning"],
            "labels": [name, example or defn[:100]],
            "intent": "real_example",
            "explains_concepts": [name],
            "layers": ["concept", "lesson example", "meaning"],
        })

        scene = _make_scene("explain", name, narration, [f1, f2, f3],
                            "Part B - Core concepts")
        scene.visual["concept_name"] = name
        scene.visual["beat_phrases"] = beat_cues_from_narration(narration, 3)
        if re.search(r"browser\s*/\s*server", name, re.I):
            scene.takeaway = (
                "A browser requests a web page from a server; the server sends a response "
                "for the browser to display."
            )
        elif definition_was_specialized:
            scene.takeaway = defn
        elif re.search(r"\bVS\s*Code\b", name, re.I):
            scene.takeaway = (
                "Visual Studio Code (VS Code) has an Explorer for files, tabs for open files, "
                "an editor for their contents, and an integrated terminal for commands."
            )
        elif re.search(r"\bpwd\b", name, re.I) and re.search(r"\bls\b", name, re.I):
            scene.takeaway = (
                "A URL, or Uniform Resource Locator, is a web address. `pwd` means print "
                "working directory and shows the local folder path; `ls` lists files there. "
                "A local path is not a web address."
            )
        else:
            scene.takeaway = next(iter(_sentences(defn)), "")
        scenes.append(scene)
    return scenes


# ── segment 3: instructor demonstration (20–25 min) ──────────────────────────

def _build_demo_scenes(pack: dict) -> list[Scene]:
    """One scene per demo command.

    Section 12 screen_demonstration rule: narrate intent before typing.
    Section 12 prediction_pause rule: 3–5 s pause before running.
    """
    ts = pack.get("teaching_script", {})
    demo = ts.get("part_c_demo", {})
    if not isinstance(demo, dict):
        return []
    code = demo.get("code", "")
    language = demo.get("language", "bash")
    # Filter instructor-only context paragraphs from Part C
    context_paras = [
        _filter_narration(p) for p in demo.get("context", [])
        if not re.match(r"^reference demonstration", p, re.I)
        and len(p.split()) > 6
    ]
    context_paras = [p for p in context_paras if p.strip()]

    # A source-code block is not a list of terminal commands. Earlier builds
    # split HTML, JavaScript, Python, SQL, and CSS into lines and narrated each
    # line as something to type at a shell prompt. Keep authored code intact
    # and pair it with the manuscript's explanation instead.
    shell_languages = {"bash", "sh", "shell", "zsh", "powershell", "cmd", "terminal"}
    language_key = str(language or "").strip().casefold()
    if language_key not in shell_languages:
        code_text = "\n".join(code) if isinstance(code, (list, tuple)) else str(code or "")
        code_text = code_text.strip()
        if not code_text:
            return []
        concept_rows = [
            item for item in ts.get("part_b_concepts", [])
            if isinstance(item, dict) and item.get("name")
        ]
        focus = ", ".join(str(item["name"]) for item in concept_rows[:2])
        if context_paras:
            narration = _join(*context_paras)
        else:
            focus_line = (
                f" I'll point out where {focus} appears and explain what each part contributes."
                if focus else
                " I'll trace the relevant lines and explain what each part contributes."
            )
            narration = (
                f"Keep the {language_key or 'source-code'} example on screen while we work through it."
                + focus_line
                + " We will describe only results that the example actually shows."
            )
        title = f"Demonstration: follow the {language_key or 'lesson'} example"
        hint = hint_for_text(f"{language_key} source code demonstration")
        frame_data = {
            "type": "demo",
            "labels": ["Lesson source code", language_key.upper() or "SOURCE CODE"],
            "panels": [code_text, "Follow the relevant lines and connect them to the lesson explanation."],
            "panel_headings": ["Code from this lesson", "What to notice"],
            "intent": "code_or_commands",
            "assets": [hint.icon],
            "code": code_text,
            "language": language_key,
            "layers": ["source code", "lesson explanation", "visible example"],
        }
        frames = [
            _frame("source_code_intro", 0.12, "worked_example", title,
                   narration[:100], frame_data),
            _frame("source_code_focus", 0.48, "worked_example", title,
                   context_paras[0][:100] if context_paras else narration[:100],
                   {**frame_data, "labels": ["Follow the source", focus or "Lesson concept"]}),
            _frame("source_code_review", 0.82, "worked_example", title,
                   context_paras[-1][:100] if context_paras else narration[-100:],
                   {**frame_data, "labels": ["Keep the example visible", "Check the lesson evidence"]}),
        ]
        scene = _make_scene(
            "worked_example", title, narration, frames,
            "Part C - Instructor demonstration",
        )
        scene.visual.update({
            "template_id": "lv-code",
            "code": code_text,
            "source_code": code_text,
            "demo_language": language_key,
            "output": "",
            "fix_code": "",
            "template_data": {
                "title": title,
                "html": "".join(f"<p>{_escape_html(part)}</p>" for part in context_paras)
                        or f"<p>{_escape_html(narration)}</p>",
                "exh": f"LESSON {language_key.upper()} CODE" if language_key else "LESSON CODE",
                "src": code_text,
                "out": "",
                "fix": "",
                "say": narration,
            },
        })
        return [scene]

    # Command meanings are stable; names, predictions, and outputs below are
    # derived from this lesson's actual command sequence.
    CMD_INFO: dict[str, dict] = {
        "mkdir": {"icon": "tabler/folder-plus"},
        "cd": {"icon": "tabler/folder-open"},
        "touch": {"icon": "bootstrap/file-earmark-plus"},
        "pwd": {"icon": "tabler/map-pin"},
        "ls": {"icon": "bootstrap/list-ul"},
    }

    lines = [l.strip() for l in code.splitlines() if l.strip()]
    scenes = []
    project_directory = ""
    current_directory = ""
    project_files: list[str] = []

    # Do not spend a separate scene showing a generic overview of the entire
    # command block immediately before replaying each command. The first real
    # command scene introduces the purpose and then demonstrates it in context.

    # One scene per command
    for i, line in enumerate(lines):
        # Every captured lesson scene starts with a clean simulated desktop.
        # Preserve the shell state established by the earlier commands so a
        # later command is shown in the folder and with the files it actually
        # acts on, even when the renderer captures that command on its own.
        prior_project_directory = project_directory
        prior_current_directory = current_directory
        prior_project_files = list(project_files)
        parts = line.split()
        cmd_word = parts[0].lower() if parts else ""
        arguments = parts[1:]
        target = " ".join(arguments).strip()
        info = dict(CMD_INFO.get(cmd_word, {"icon": "tabler/terminal"}))

        if cmd_word == "mkdir":
            info.update({
                "intent": "First, we need one named place to keep this website's files together.",
                "prediction": (f"`mkdir` is short for make directory. It creates the folder `{target}`."
                               if target else "`mkdir` is short for make directory; it creates a folder."),
                "run": "Now press Enter. The command runs in the current location.",
            })
        elif cmd_word == "cd":
            info.update({
                "intent": "The folder exists. To put the new files in the right place, the terminal must work inside it.",
                "prediction": (f"`cd` is short for change directory. It moves the terminal into `{target}`."
                               if target else "`cd` is short for change directory; it moves the terminal into a folder you name."),
                "run": "Press Enter to apply that change.",
            })
        elif cmd_word == "touch":
            names = ", ".join(arguments)
            info.update({
                "intent": "Now that the terminal is in the project folder, we can create the files the website needs.",
                "prediction": (f"In Bash, `touch` creates a new, empty file if the name does not exist; it leaves existing file contents alone. Here, the names are {names}."
                               if arguments else "In this Bash terminal, `touch` creates each named file if it does not already exist."),
                "run": "Press Enter to create them.",
            })
        elif cmd_word == "pwd":
            info.update({
                "intent": "Before we trust the file list, let's confirm which folder the terminal is using.",
                "prediction": "`pwd` stands for print working directory. It displays the terminal's current folder path.",
                "run": "Run `pwd` and follow the path as it appears.",
            })
        elif cmd_word == "ls":
            info.update({
                "intent": "The three files are in place; now we can verify the folder contents.",
                "prediction": "`ls` lists the names in the current directory.",
                "run": "Enter `ls` and press Enter.",
            })
        else:
            info.update({
                "intent": f"This command is {line}. Let's identify what it changes before we run it.",
                "prediction": "The terminal output shows the result of this command.",
                "run": "Enter the command shown here and press Enter.",
            })

        if cmd_word == "mkdir" and arguments:
            project_directory = arguments[0]
            output = "Prompt returns; Bash prints no confirmation"
            result = "The prompt returns without a success message. That's normal for this command."
        elif cmd_word == "cd" and arguments:
            current_directory = target
            output = f"Current directory: {target}"
            result = f"The prompt returns. In the next step, `pwd` will confirm that the path ends in {target}."
        elif cmd_word == "touch" and arguments:
            project_files.extend(name for name in arguments if name not in project_files)
            output = "Prompt returns; touch prints no confirmation"
            result = "The prompt returns without a message. That's normal; `ls` will verify the file names next."
        elif cmd_word == "pwd":
            output = "The full path printed by this terminal"
            example_tail = prior_current_directory or "the current folder"
            result = (f"Here, the path ends with {example_tail}. The earlier folders depend on where you saved the project.")
        elif cmd_word == "ls":
            output = "  ".join(sorted(project_files)) if project_files else "Directory listing depends on the files actually in this folder"
            result = ("The listing shows " + ", ".join(sorted(project_files)) + ". Their order can vary."
                      if project_files else "The output lists the names present in this directory.")
        else:
            output = "Result depends on the command and environment"
            run = f"Let's enter {line} now."
            result = "Check the terminal result against the command's purpose."
        info.update({"output": output, "result": result})

        # Three spoken beats match the three visible states: purpose, command,
        # then result. Combining definition and Enter avoids repeating the
        # same command explanation in consecutive narration cues.
        narration = "\n".join((
            info["intent"],
            _join(info["prediction"], info["run"]),
            info["result"],
        ))

        icon = info["icon"]
        # Three clear states: purpose, command, and observed result.
        f1 = _frame("intent", 0.08, "worked_example", f"Command: {line}",
                    info["intent"], {
            "type": "layered_explainer",
            "labels": [f"Step {i+1}: {cmd_word}", info["intent"][:80]],
            "assets": [icon],
            "intent": "code_or_commands",
            "beat_phrases": beat_cues_from_narration(info["intent"], 2),
            "layers": ["intent explanation", "command preview", "guide"],
        })
        f2 = _frame("command_on_screen", 0.42, "worked_example", f"Command: {line}",
                    info["prediction"], {
            "type": "demo",
            "panels": [line, info["prediction"]],
            "panel_headings": [f"{language} command", "What this command does"],
            "intent": "code_or_commands",
            "layers": ["purpose", "command", "meaning"],
        })
        f3 = _frame("output_revealed", 0.76, "worked_example", f"Command: {line}",
                    f"Result: {info['output']}", {
            "type": "demo",
            "panels": [line, info["output"]],
            "panel_headings": [f"{language} command", "Result to check"],
            "intent": "code_or_commands",
            "highlight_lines": [0, 0],
            "layers": ["command", "actual output", "highlight"],
        })
        action_titles = {
            "mkdir": "Create the project folder",
            "cd": "Move into the project folder",
            "touch": "Create the project files",
            "pwd": "Confirm the working folder",
            "ls": "List the project files",
        }
        scene_title = action_titles.get(cmd_word, f"Run {line}")
        scene = _make_scene("worked_example", scene_title,
                            narration, [f1, f2, f3],
                            "Part C - Instructor demonstration")
        scene.visual["beat_phrases"] = [
            " ".join(beat.split()[:5]) for beat in narration.splitlines() if beat.strip()
        ]
        if cmd_word == "ls" and project_directory and project_files:
            scene.takeaway = (
                f"In {project_directory}, `ls` lists the visible files: "
                + ", ".join(f"`{name}`" for name in sorted(project_files)) + "."
            )
        if cmd_word in {"mkdir", "cd", "touch", "pwd", "ls"}:
            scene.visual["terminal_context"] = {
                "directories": [prior_project_directory] if prior_project_directory else [],
                "cwd": [prior_current_directory] if prior_current_directory else [],
                "files": sorted(prior_project_files),
            }
            if cmd_word == "pwd":
                example_path = "/home/learner"
                if prior_current_directory:
                    example_path += "/" + prior_current_directory
                scene.visual["terminal_run"] = [[line, [example_path]]]
            elif cmd_word == "ls":
                scene.visual["terminal_run"] = [[line, sorted(prior_project_files)]]
        scenes.append(scene)
    return scenes


# ── segment 4: guided practice (20–25 min) ───────────────────────────────────

def _guided_example_excerpt(pack: dict, focus: str, limit: int = 900) -> tuple[str, str]:
    """Return a focus-matched excerpt or a clearly labelled concept note."""
    demo = (pack.get("teaching_script", {}).get("part_c_demo") or {})
    if not isinstance(demo, dict):
        return "", ""
    source = str(demo.get("code") or "").strip()
    if not source:
        return "", ""
    language = str(demo.get("language") or "example").strip().casefold()
    labels = {
        "html": "LESSON HTML", "css": "LESSON CSS", "javascript": "LESSON JAVASCRIPT",
        "typescript": "LESSON TYPESCRIPT", "tsx": "LESSON TSX", "python": "LESSON PYTHON",
        "sql": "LESSON SQL", "bash": "LESSON COMMANDS", "sh": "LESSON COMMANDS",
        "shell": "LESSON COMMANDS", "yaml": "LESSON YAML", "dockerfile": "LESSON DOCKERFILE",
        "text": "LESSON EXAMPLE",
    }
    label = labels.get(language, "LESSON EXAMPLE")
    lines = source.splitlines()
    if (re.search(r"split\s*/\s*join", focus, re.I)
            and language in {"python", "py"}
            and not re.search(r"\.join\s*\(", source)):
        split_line = next((line for line in lines if re.search(r"\.split\s*\(", line)), "")
        if split_line:
            variable = re.search(r"\b([A-Za-z_]\w*)\s*=", split_line)
            list_name = variable.group(1) if variable else "parts"
            return (
                split_line + f'\njoined = ", ".join({list_name})',
                "PYTHON SPLIT AND JOIN PATTERN",
            )
    stop = {"the", "and", "for", "are", "from", "into", "with", "that", "this",
            "you", "your", "can", "will", "what", "when", "where", "before", "after",
            "each", "then", "now", "one", "our", "same", "more", "than", "only",
            "not", "does", "have", "which", "all", "using", "use", "used", "lesson",
            "project", "correctly", "working", "example", "explain", "complete", "within",
            "plain", "technical", "language", "purpose", "directly", "required", "step",
            "practise", "find", "connect", "correctly"}
    tokens = {word for word in re.findall(r"[a-z0-9_#.-]+", focus.casefold())
              if len(word) > 2 and word not in stop}
    tokens |= {word[:-1] for word in tuple(tokens) if word.endswith("s") and len(word) > 4}
    scores = [sum(token in line.casefold() for token in tokens) for line in lines]
    if any(scores):
        best = max(scores)
        selected = {index for index, score in enumerate(scores) if score == best}
        # Keep nearby syntax with a matching line so the excerpt remains
        # understandable, while avoiding unrelated portions of the demo.
        chosen = set(selected)
        for index in selected:
            if index > 0:
                chosen.add(index - 1)
            if index + 1 < len(lines):
                chosen.add(index + 1)
        excerpt = "\n".join(lines[index] for index in sorted(chosen))
        if len(excerpt) > limit:
            excerpt = excerpt[:limit].rsplit("\n", 1)[0]
        return excerpt, label

    # If the demonstration does not actually contain this idea, do not pass
    # unrelated code off as its example. Show the lesson's own cleaned
    # definition under an explicit label instead.
    focus_terms = {word.rstrip("s") for word in tokens if len(word) > 3}
    concepts = (pack.get("teaching_script", {}).get("part_b_concepts") or [])
    ranked = []
    for concept in concepts:
        if not isinstance(concept, dict):
            continue
        name = str(concept.get("name") or "")
        name_terms = {word.rstrip("s") for word in re.findall(r"[a-z0-9_-]+", name.casefold())
                      if len(word) > 2 and word not in stop}
        overlap = len(focus_terms & name_terms)
        if overlap:
            definition = _clean_concept_definition(
                name, str(concept.get("definition") or ""), pack
            )
            if definition:
                ranked.append((overlap, name, definition))
    if ranked:
        max_overlap = max(item[0] for item in ranked)
        notes = [f"{name}: {definition}" for score, name, definition in ranked
                 if score == max_overlap][:2]
        return "\n\n".join(notes)[:limit], "CONCEPT NOTE"

    if len(source) <= limit:
        return source, "LESSON DEMONSTRATION"
    excerpt = "\n".join(lines[:6])
    return excerpt[:limit], "LESSON DEMONSTRATION"


def _outcome_focus(value: str) -> str:
    """Keep the topic from an outcome while dropping rubric-style wording."""
    text = str(value or "").strip().rstrip(".")
    text = re.sub(r"^complete and explain the lesson deliverable:\s*", "", text, flags=re.I)
    text = re.sub(r"^(?:explain the purpose of|explain|use|connect|diagnose|complete)\s+", "", text, flags=re.I)
    text = re.sub(
        r"\s+(?:in plain technical language|in a working example|correctly in a working example|"
        r"within the lesson project|within lesson project|using evidence instead of random trial and error)$",
        "", text, flags=re.I,
    )
    return text.strip()


def _is_stock_guided_sequence(source_steps: list) -> bool:
    if len(source_steps) < 4:
        return False
    text = [str(item).casefold() for item in source_steps]
    return (
        "locate the part most closely related" in text[0]
        and "smaller parallel version" in text[1]
        and "record what changed" in text[2]
        and "required deliverable" in text[3]
        and "without reading the code line by line" in text[-1]
    )


def _stock_guided_specs(pack: dict, source_steps: list) -> list[dict]:
    """Replace the shared manuscript placeholder with lesson-derived coaching."""
    outcomes = pack.get("learning_outcomes") or []
    if isinstance(outcomes, str):
        outcomes = [outcomes]
    focuses = [_outcome_focus(value) for value in outcomes[:3]]
    while len(focuses) < 3:
        focuses.append(str(pack.get("title") or "the lesson idea"))
    deliverable = str(pack.get("deliverable") or "complete the lesson task").strip().rstrip(".")
    starter = str(pack.get("starter_asset") or "the lesson starter").strip()
    demo = pack.get("teaching_script", {}).get("part_c_demo", {})
    language = str(demo.get("language") or "").strip().casefold() if isinstance(demo, dict) else ""
    # Concept records are stored at the teaching_script level, alongside the
    # demo. Keep that source as the explanation behind each guided instruction.
    concepts = [item for item in (pack.get("teaching_script", {}).get("part_b_concepts") or [])
                if isinstance(item, dict)]
    stop = {"the", "and", "for", "are", "from", "into", "with", "that", "this", "you", "your",
            "can", "will", "what", "when", "where", "before", "after", "each", "then", "now",
            "one", "our", "same", "more", "than", "only", "not", "does", "have", "which",
            "all", "using", "use", "used", "lesson", "project", "correctly", "working",
            "example", "explain", "complete", "within", "plain", "technical", "language",
            "purpose", "directly", "required", "step", "practise", "connect", "correctly"}

    def words(text: str) -> set[str]:
        values = {word for word in re.findall(r"[a-z0-9_#.-]+", text.casefold())
                  if len(word) > 2 and word not in stop}
        return values | {word[:-1] for word in values if word.endswith("s") and len(word) > 4}

    def concept_for(focus: str) -> tuple[str, str]:
        focus_words = words(focus)
        ranked = []
        for concept in concepts:
            name = str(concept.get("name") or "").strip()
            definition = _clean_concept_definition(
                name, str(concept.get("definition") or ""), pack
            )
            overlap = len(focus_words & words(name))
            if name.casefold() in focus.casefold():
                overlap += 5
            if overlap and definition:
                ranked.append((overlap, name, definition))
        if not ranked:
            return focus, ""
        _score, name, definition = max(ranked, key=lambda row: row[0])
        return name, definition

    focus_name, focus_definition = concept_for(focuses[0])
    practice_name, practice_definition = concept_for(focuses[1])
    examples = [
        _guided_example_excerpt(pack, focuses[0]),
        _guided_example_excerpt(pack, focuses[1]),
        ("CHECK THE RESULT\nRun the same action.\nCompare what happened with your prediction.\nRecord the first useful output or error.",
         "VERIFICATION CHECK"),
        ("LESSON DELIVERABLE\n" + deliverable, "YOUR TASK"),
        ("EVIDENCE TO EXPLAIN\nPoint to the change.\nName the result it produced.\nSay which check supports your conclusion.",
         "SUCCESS CRITERIA"),
    ]

    connection = _outcome_focus(outcomes[2]) if len(outcomes) > 2 else focuses[2]
    linked = re.match(r"^(.+?)\s+to\s+(.+)$", connection, re.I)
    if linked:
        connection_say = (
            f"Now connect {linked.group(1).strip()} with {linked.group(2).strip()}. "
            "Use both ideas in the lesson project, then check the result to see how they support the same task."
        )
    else:
        connection_say = (
            f"Now bring {connection} into the lesson project. "
            "Use the example and its result to explain how this idea helps complete the task."
        )

    task = pack.get("independent_task") or {}
    task_conditions = task.get("conditions", []) if isinstance(task, dict) else []
    task_condition = next((str(item).strip() for item in task_conditions
                           if str(item).strip() and re.search(r"test|check|evidence|result", str(item), re.I)), "")
    if task_condition:
        examples[3] = (examples[3][0] + "\n\nCHECK\n" + task_condition, "YOUR TASK")

    review_items = [str(item).strip() for item in (pack.get("review_checklist") or []) if str(item).strip()]
    evidence_terms = words(focuses[0] + " " + focuses[1])
    relevant_check, relevant_score = max(
        ((item, len(evidence_terms & words(item))) for item in review_items),
        key=lambda pair: pair[1],
        default=("", 0),
    )
    if relevant_score and relevant_check:
        implementation_match = re.match(
            r"^The implementation demonstrates (.+?) correctly\.?$", relevant_check, re.I
        )
        explanation_match = re.match(
            r"^The learner can explain (.+?)(?: without relying on vague language)?\.?$",
            relevant_check, re.I,
        )
        if implementation_match:
            relevant_check = f"Verify {implementation_match.group(1)} in the example."
        elif explanation_match:
            relevant_check = f"Explain {explanation_match.group(1)} in your own words and point to evidence."
        examples[4] = (examples[4][0] + "\n\nLESSON CHECK\n" + relevant_check,
                       "SUCCESS CRITERIA")

    # Use this lesson's own review criterion for the result check. The old
    # stock paragraph was repeated verbatim in nearly every course lesson and
    # did not tell learners what evidence to look for in this topic.
    if relevant_check:
        result_check = relevant_check.strip()
        result_narration = (
            f"Now verify {practice_name}. {result_check} Use the visible result as evidence."
        )
    else:
        expected = ""
        if isinstance(demo, dict):
            expected = str(demo.get("expected_result") or demo.get("expected_output")
                           or demo.get("output") or "").strip()
        if expected:
            result_check = f"Expected result: {expected}"
            result_narration = (
                f"Run the {practice_name} example again. Compare the visible result with the expected result: {expected}."
            )
        else:
            result_check = (
                f"Return to the {practice_name} example. State what you expected, then point to the output or page detail that supports your answer."
            )
            result_narration = (
                f"Repeat the same action in the {practice_name} example. Compare the result with what you expected, then use the exact output or page detail as evidence."
            )
    examples[2] = ("CHECK THIS LESSON'S RESULT\n" + result_check,
                   "LESSON-SPECIFIC CHECK")

    # A visible concept card should also be taught in the narration. These
    # lines name the term, explain it in plain language, and tell the learner
    # what to locate before making a change.
    if focus_definition:
        first_say = (
            f"Let's start with {focus_name}. {focus_definition} In {starter}, find the part that uses this idea. "
            "Point to the relevant line or project area and tell me what it does; for now, leave it unchanged."
        )
    else:
        first_say = (
            f"Let's start with {focuses[0]}. I'll walk through the example on screen, then we'll locate the matching part in "
            f"{starter}. Identify what that part does before changing it."
        )

    if "security" in focuses[1].casefold():
        security_definition = f" {practice_definition}" if practice_definition else ""
        second_say = (
            f"Let's inspect {practice_name}.{security_definition} In {starter}, trace who controls the input, "
            "what data or action it can reach, and where permission is checked. Point to the relevant check "
            "and explain what it protects, or what could go wrong if it is missing."
        )
    elif any(word in focuses[1].casefold() for word in ("audit", "hallucinated", "provenance")):
        second_say = (
            f"Now let's examine {focuses[1]}. {practice_definition} In {starter}, check one specific claim against "
            "the installed code, official documentation, test output, or license record that can verify it. "
            "Tell me which evidence supports the claim before you keep or change that line."
        )
    elif re.search(r"test/lint/build jobs", focuses[1], re.I):
        examples[1] = (
            examples[1][0] + "\n\n# This example has no lint command. Check package.json before adding one.",
            "GITHUB ACTIONS EXAMPLE + LINT NOTE",
        )
        second_say = (
            "On screen, `npm test` runs the project's tests and `npm run build` builds it. A lint job checks "
            "code patterns; this example does not include a lint command. Before adding one, check `package.json` "
            "to confirm the project defines that script. Now trace which command makes each job pass or fail."
        )
    elif practice_definition:
        second_say = (
            f"Now let's practise {practice_name}. {practice_definition} Use the matching example on screen to find "
            f"the corresponding line in {starter}. Make one small change, predict its effect first, then run it and "
            "compare the result with your prediction."
        )
    else:
        second_say = (
            f"Now let's practise {focuses[1]}. Use the example on screen as a pattern, make one small related "
            f"change in {starter}, and predict what should happen before you run it. Then compare the actual result."
        )

    narration = [
        first_say,
        second_say,
        result_narration,
        (f"Now bring this into the actual lesson task: {deliverable}. Work from {starter}. Use the task card to "
         "keep the requirement in view, then make the smallest change that meets it. Run the relevant check and "
         "save a version whose result you can show."),
        connection_say,
    ]

    # A manuscript can name an operation as a learning outcome without showing
    # its syntax in the short demo. Supply a clearly labelled pattern only when
    # the task requires that operation and the authored example omits it.
    if (language == "sql" and re.search(r"\binsert\b", focuses[1], re.I)
            and not re.search(r"\binsert\b", examples[1][0], re.I)):
        examples[1] = (
            "INSERT INTO table_name (column_name)\nVALUES (value);",
            "SQL PATTERN - replace placeholders",
        )
        narration[1] = (
            "Now let's practise INSERT, which adds a row to a table. In the pattern on screen, "
            "replace `table_name` and `column_name` with names from your actual table, then put "
            "the matching value in VALUES. The column and value must line up in the same order. "
            "Before running it, predict which row will be added."
        )
    if re.search(r"split\s*/\s*join", focuses[1], re.I) and language in {"python", "py"}:
        narration[1] = (
            "Here, `split` turns the cleaned text into a list called `parts`. "
            "The `join` line combines those pieces, placing a comma and space between them. "
            "Predict the exact text it will produce, then run it and compare the output."
        )
    if (re.search(r"keyboard", focuses[1], re.I)
            or re.search(r"navigate with keyboard only", str(demo.get("code") or ""), re.I)):
        narration[1] = (
            "Let's test the page without a mouse. Start at the top and press Tab one step at a time; "
            "watch for a visible focus outline and note which link or control receives focus. "
            "Use Shift+Tab to move backward, and press Enter to open the focused link. "
            "This tells us whether the page can be operated with a keyboard and whether the focus "
            "position is clear. Record anything you cannot reach or see."
        )
    if (language == "html" and "external link" in deliverable.casefold()
            and "image" in deliverable.casefold()):
        examples[3] = (
            '<nav>\n  <a href="#about">About</a>\n'
            '  <a href="https://example.com/">External site</a>\n</nav>\n\n'
            '<section id="about">\n'
            '  <img src="images/profile.jpg" alt="Portrait of the site owner">\n</section>',
            "HTML PATTERN - replace the URL and image",
        )
        narration[3] = (
            "Now bring the pieces together for the lesson task. The first link uses `#about`, "
            "so its destination needs a matching `id=\"about\"`. The second link uses a full "
            "web address; `example.com` is a placeholder, so replace it with the site you intend "
            "to link to. The image `src` must name a file that exists in the images folder, and "
            "the `alt` text should describe this image's useful content. Check all three in the browser."
        )
    titles = [
        f"Find {focuses[0]}", f"Practise {focuses[1]}", "Check the result",
        "Complete the lesson task", "Explain your evidence",
    ]
    specs = []
    for index, (title, say) in enumerate(zip(titles, narration)):
        example, example_label = examples[index]
        specs.append({
            "title": title,
            "say": say,
            "example": example,
            "example_label": example_label,
            "check": (
                "Point to the code or result that supports your explanation."
                if index == 4 else
                "Compare the visible result with your prediction before changing anything else."
                if index == 2 else
                "Keep the change tied to the requirement and example shown on screen."
            ),
            "takeaway": "",
        })
    return specs


def _build_guided_scenes(pack: dict) -> list[Scene]:
    """Build guided cards from the authored task, not generic coaching labels."""
    ts = pack.get("teaching_script", {})
    source_steps = ts.get("part_d_guided", [])
    specific_steps = _guided_shell_project_steps(pack) or _guided_function_demo_steps(pack)
    if specific_steps:
        step_specs = specific_steps
    elif _is_stock_guided_sequence(source_steps):
        step_specs = _stock_guided_specs(pack, source_steps)
    else:
        step_specs = []
        for raw in source_steps:
            learner_text = _learner_step(str(raw))
            if not learner_text:
                continue
            example, example_label = _guided_example_excerpt(pack, learner_text)
            step_specs.append({
                "title": _short_title(learner_text, 44),
                "say": learner_text,
                "example": example,
                "example_label": example_label,
                "check": "",
                "takeaway": "",
            })

    scenes: list[Scene] = []
    all_labels = [str(spec["title"]) for spec in step_specs]
    total = len(step_specs)
    for i, spec in enumerate(step_specs):
        narration = str(spec["say"]).strip()
        title = str(spec["title"]).strip() or f"Guided step {i + 1}"
        example_code = str(spec.get("example") or "").strip()
        example_label = str(spec.get("example_label") or "").strip()
        if not example_code:
            # When the learner must work in their own starter, show the
            # narrated action as a task card instead of leaving a blank panel.
            action_lines = [
                part.strip() for part in re.split(r"(?<=[.!?])\s+", narration)
                if part.strip()
            ]
            example_code = "YOUR STARTER\n" + "\n".join(
                f"{number}. {line}" for number, line in enumerate(action_lines[:4], start=1)
            )
            example_label = example_label or "GUIDED ACTIONS"
        hint = hint_for_text(title + " " + narration)
        metadata = {
            "_step_num": i + 1,
            "_total_steps": total,
            "_all_steps": list(all_labels),
            "example_code": example_code,
            "example_label": example_label,
            "authored_guided_step": True,
        }
        if spec.get("template_id"):
            metadata["template_id"] = str(spec["template_id"])
            metadata["template_data"] = dict(spec.get("template_data") or {})
        f1 = _frame("step_instruction", 0.10, "guided_practice", title, narration, {
            "type": "layered_explainer",
            "labels": [f"Step {i + 1} of {total}", title],
            "assets": [hint.icon],
            "intent": "sequence",
            "beat_phrases": beat_cues_from_narration(narration, 2),
            "layers": ["current action", "lesson example", "verification"],
            **metadata,
        })
        progress_labels = (
            [f"Done: {label}" for label in all_labels[:i]]
            + [f"Now: {title}"]
            + [f"Next: {label}" for label in all_labels[i + 1:i + 2]]
        )[:4]
        f2 = _frame("step_in_context", 0.48, "guided_practice", title, narration, {
            "type": "sequence",
            "labels": progress_labels,
            "intent": "sequence",
            "assets": [hint.icon],
            "active_step": i,
            "layers": [f"step {j + 1}" for j in range(len(progress_labels))],
        })
        check = str(spec.get("check") or "Explain what this step confirms.")
        f3 = _frame("step_check", 0.82, "guided_practice", title, check, {
            "type": "layered_explainer",
            "labels": ["Check the result", check],
            "assets": [hint.icon],
            "intent": "check_understanding",
            "layers": ["action", "visible evidence", "what it confirms"],
        })
        scene = _make_scene(
            "guided_practice", f"Step {i + 1}: {title}", narration,
            [f1, f2, f3], "Part D - Guided practice",
        )
        scene.visual.update(metadata)
        scene.takeaway = str(spec.get("takeaway") or "")
        scenes.append(scene)
    return scenes


def _build_lesson_specific_debug_scenes(pack: dict, case: dict,
                                        record_fields: list[str]) -> list[Scene]:
    """Teach a source-anchored bug on the editable v28 debugging design."""
    lesson_id = str(pack.get("lesson_id") or "lesson")
    title = str(case["title"])

    def document(*rows: tuple[str, ...]) -> str:
        rendered = []
        for index, row in enumerate(rows, start=1):
            label, text = row[0], row[1]
            marker = f" {row[2]}" if len(row) > 2 and row[2] else ""
            rendered.append(
                f"<p><strong>{_escape_html(label)}:</strong> "
                f"{_escape_html(text)} [{index}]{_escape_html(marker)}</p>"
            )
        return "".join(rendered)

    record = "; ".join(str(item).rstrip(".") for item in record_fields)
    stages = [
        {
            "phase": "failure",
            "scene_title": f"Reproduce the failure: {title}",
            "badge": "01 | REPRODUCE THE FAILURE",
            "exh": "REPRODUCE BEFORE EDITING",
            "rows": [
                ("Reproduce", case["reproduce"]),
                ("Expected", case["expected"]),
                ("Observed", case["symptom"], "[output]"),
            ],
            "beats": [
                f"First, reproduce the issue: {str(case['reproduce']).rstrip(' .') }.",
                f"Expected result: {str(case['expected']).rstrip(' .')}. Actual result: {str(case['symptom']).rstrip(' .')}.",
                "Leave the source unchanged while we inspect the cause. Then we can compare the same check after the repair.",
            ],
            "source": case["broken"],
            "output": case["symptom"],
            "fix": "",
            "takeaway": "The same reproducible failure gives us a fair before-and-after check.",
        },
        {
            "phase": "evidence",
            "scene_title": f"Inspect the source evidence: {title}",
            "badge": "02 | FIND THE CLUE",
            "exh": "INSPECT THE SOURCE",
            "rows": [
                ("Observed output", case["symptom"], "[output]"),
                ("Evidence in the source", case["evidence"]),
                ("What it means", case["diagnosis"]),
            ],
            "beats": [
                "Now compare the source with the files in the project folder.",
                f"{str(case['evidence']).rstrip(' .')}. {str(case['diagnosis']).rstrip(' .')}.",
                "That evidence points to one specific cause. We'll change only that in the next step.",
            ],
            "source": case["broken"],
            "output": case["symptom"],
            "fix": "",
            "takeaway": f"{case['diagnosis']} {case['fix']}",
        },
        {
            "phase": "fix",
            "scene_title": f"Correct and verify: {title}",
            "badge": "03 | CHANGE ONE THING",
            "exh": "ONE CHANGE, THEN RETEST",
            "rows": [
                ("One change", case["fix"], "[fixed]"),
                ("Retest", case["verify"], "[output]"),
                ("Debug record", "Symptom; expected result; evidence; hypothesis; one change; retest; regression check"),
            ],
            "beats": [
                f"Now make the one change our evidence supports: {case['fix']}",
                f"Repeat the original check: {case['verify']}",
                "If the result now matches what we expected, the repair addressed the cause.",
            ],
            "source": case["broken"],
            "output": case["expected"],
            "fix": case["corrected"],
            "takeaway": f"{case['fix']} {case['verify']}",
        },
    ]

    scenes: list[Scene] = []
    for stage in stages:
        narration = " ".join(stage["beats"])
        frame = _frame(
            f"debug_{stage['phase']}", 0.12, "misconception", title,
            narration, {
                "type": "demo",
                "intent": "cause_and_effect",
                "labels": [stage["badge"], case["symptom"], case["verify"]],
                "layers": ["reproduce", "inspect evidence", "change and retest"],
                "assets": ["tabler/bug", "tabler/eye", "tabler/tool"],
                "code": stage["source"],
                "fix_code": stage["fix"],
                "output": stage["output"],
                "debug_case_id": lesson_id,
                "debug_phase": stage["phase"],
            },
        )
        scene = _make_scene(
            "misconception", stage["scene_title"], narration,
            [frame], "Part E - Debugging lab",
        )
        scene.takeaway = stage["takeaway"]
        if stage["phase"] == "fix":
            scene.takeaway = f"{case['fix']} {case['verify']}"
        if stage["phase"] == "evidence":
            filename_change = re.search(
                r"\bfrom\s+[`\"']?([A-Za-z0-9_.-]+)[`\"']?\s+to\s+[`\"']?([A-Za-z0-9_.-]+)",
                str(case.get("fix") or ""), re.I,
            )
            if filename_change and re.search(r"\bhref\b", str(case.get("fix") or ""), re.I):
                missing, present = filename_change.groups()
                missing = missing.rstrip(".,;:)")
                present = present.rstrip(".,;:)")
                scene.takeaway = (
                    f"The evidence shows the link asks for `{missing}`, but the project contains "
                    f"`{present}`. Match the link to the existing filename, then reload to verify the styling."
                )
        scene.source_excerpt = f"{lesson_id} demo anchor: {case['anchor']}"
        scene.source_refs = [
            "Part E - Debugging lab",
            f"{lesson_id} lesson-specific illustrative case",
        ]
        scene.visual.update({
            "template_id": "lv-dbg",
            "debug_case_id": lesson_id,
            "debug_phase": stage["phase"],
            "source_code": stage["source"],
            "error_code": stage["source"],
            "fix_code": stage["fix"],
            "output": stage["output"],
            "template_data": {
                "title": title,
                "html": document(*stage["rows"]),
                "exh": stage["exh"],
                "src": stage["source"],
                "out": stage["output"],
                "fix": stage["fix"],
                "say": "\n".join(stage["beats"]),
            },
        })
        scenes.append(scene)
    return scenes


def _build_authored_debug_scenes(pack: dict, guide: dict,
                                 record_fields: list[str]) -> list[Scene]:
    """Animate a source-matched curriculum debug guide on the editable debug page.

    These guides do not always provide a literal broken/fixed code sample. In
    that case the video teaches the actual investigation and makes the learner
    confirm the repair in the real project instead of inventing code.
    """
    authored_cases = guide.get("cases") or []
    if authored_cases:
        scenes: list[Scene] = []
        for authored_case in authored_cases:
            if not isinstance(authored_case, dict):
                continue
            case_guide = {**guide, **authored_case, "cases": []}
            scenes.extend(_build_authored_debug_scenes(pack, case_guide, record_fields))
        return scenes

    lesson_id = str(guide.get("lesson_id") or pack.get("lesson_id") or "lesson")
    raw_guide_title = str(guide.get("title") or "Debug the lesson example")
    sentences = _sentences(_repair_mojibake(str(guide.get("narration") or "")))
    generic_verify = re.compile(
        r"^repeat the original test to verify the repair\.?$", re.I
    )
    verify_sentences = [sentence for sentence in sentences if generic_verify.match(sentence)]
    core = [sentence for sentence in sentences if not generic_verify.match(sentence)]
    incident = core[0] if core else raw_guide_title.rstrip(".") + "."
    next_steps = core[1:]
    guide_context = (raw_guide_title + " " + " ".join(sentences)).casefold()
    if re.search(r"certificate warning|custom name", guide_context):
        incident = "The custom domain displays a certificate warning."
    elif re.search(r"database code|confirmed write", guide_context):
        incident = "The database write succeeds, but the response-to-interface mapping has not yet been checked."

    inspect_start = re.compile(
        r"^(?:open|inspect|check|compare|read|trace|review|look|find|put|set a breakpoint|"
        r"turn on|measure|reproduce|verify|confirm|test)\b", re.I
    )
    fix_start = re.compile(
        r"^(?:use|set|add|remove|replace|move|clear|match|convert|enforce|return|correct|make|ensure|"
        r"change|update|reset|derive|apply|keep|store|install|configure|declare|revoke|"
        r"require|raise|pass|handle|preserve|announce|wait|assert|split|route|restore|"
        r"limit|protect|save|write|delete|filter|hash|commit|rollback|prevent|disable|"
        r"enable|promote|reject|focus|sort|record|document|align|implement|rebuild)\b", re.I
    )
    # A few authored guides begin with an investigation instruction rather
    # than naming the failure. Use the guide's named incident plus the observed
    # outcome that follows, without presenting the instruction as the symptom.
    if inspect_start.match(incident):
        if "unexpected pass" in raw_guide_title.casefold() and any(
            "undefined" in sentence.casefold() for sentence in sentences
        ):
            incident = "The loop reaches an unexpected pass, and an indexed value becomes undefined."
        else:
            incident = raw_guide_title.rstrip(".") + "."
        next_steps = sentences
    guide_title = (
        raw_guide_title
        if re.sub(r"[^a-z0-9]+", " ", raw_guide_title.casefold()).strip()
        not in {"diagnose the mistake", "debugging lab"}
        else _short_title(incident, 68)
    )
    inspect_steps = [step for step in next_steps if inspect_start.match(step)]
    fix_steps = [step for step in next_steps
                 if fix_start.match(step) and not inspect_start.match(step)]
    prescribed_fix = fix_steps[-1] if fix_steps else ""
    if inspect_steps:
        inspection = inspect_steps[0]
    elif prescribed_fix and re.search(r"lookup misses BLUE|same case and whitespace", incident + " " + prescribed_fix, re.I):
        inspection = (
            "Compare the lookup value with the stored value before changing either one. "
            "`BLUE` and `blue` differ in case, and leading or trailing spaces can create another mismatch."
        )
    elif prescribed_fix and re.search(r"cross-user cache|private data", incident + " " + prescribed_fix, re.I):
        inspection = (
            "Repeat the same request as two different users and compare the cached response. "
            "If one user can receive the other's private data, the cache key or cache policy is unsafe."
        )
    elif prescribed_fix and re.search(r"prints an error but exits successfully|failing exit code", incident + " " + prescribed_fix, re.I):
        inspection = (
            "Check the command's exit code and the workflow conclusion. An error message by itself does not "
            "tell us whether the automation detected a failure."
        )
    else:
        inspection = next((step for step in next_steps if step != prescribed_fix), "")
        if not inspection:
            incident_reference = _short_title(incident, 72).rstrip(".")
            inspection = (
                f"Reproduce this case: {incident_reference}. Compare the result with what you expected, "
                "and record the first visible difference before editing."
            )

    incident_reference = _short_title(incident, 72).rstrip(".")
    hypothesis_question = f"What could cause this result: {incident_reference}?"

    if ("logging labels inside the loop" in incident.casefold()
            and "whole array" in incident.casefold()):
        prescribed_fix = (
            "Inside the loop, log the singular item for the current pass, not the full labels array."
        )

    repair_action = prescribed_fix
    missing_return_case = bool(
        re.search(r"\b(?:prints|logs|displays)\b.*\bcaller\b.*\bundefined\b", incident, re.I)
        and re.search(r"\breturn\b", " ".join(sentences), re.I)
    )
    if missing_return_case:
        inspection = (
            "The function displays 12 inside its body, but the caller receives undefined. "
            "Displaying a value does not return it."
        )
        repair_action = "Return the product from the function, then log the returned value at the call site."
        prescribed_fix = repair_action
    embedded_verification = ""
    if prescribed_fix:
        # Split only an actual verification clause from the repair. Matching
        # the word "test" anywhere truncates instructions such as
        # "Make the test command return a failing exit code" to "Make the".
        split_verify = re.search(
            r",?\s+(?:and\s+|then\s+)?"
            r"(retest|reload|repeat|confirm|verify|check whether|check that|"
            r"run the original|run the same)\b.+$",
            prescribed_fix, re.I,
        )
        if split_verify:
            embedded_verification = prescribed_fix[split_verify.start(1):].rstrip(" .") + "."
            repair_action = re.sub(
                r"[\s,]+(?:and|then)\s*$", "",
                prescribed_fix[:split_verify.start(1)], flags=re.I,
            ).rstrip(" ,;.")
    repair_action = repair_action.strip().rstrip(".")
    debug_context = (incident + " " + guide_title + " " + " ".join(sentences)).casefold()

    if embedded_verification:
        verification = embedded_verification
    elif verify_sentences:
        verification = verify_sentences[-1]
        if generic_verify.match(verification) and re.search(
            r"lookup misses BLUE|same case and whitespace", debug_context, re.I
        ):
            verification = (
                "Run the lookup again with both `BLUE` and `blue`; confirm each matches the intended item "
                "after the same normalization."
            )
        elif generic_verify.match(verification):
            verification = (
                "Repeat the same input and action, compare the observed result with the expected result, "
                "and check one nearby behavior that should still work."
            )
    else:
        verification_parts = [
            sentence for sentence in next_steps
            if re.search(r"\b(?:retest|reload|verify|confirm|check|test|repeat)\b", sentence, re.I)
            or re.search(r"\brun\s+(?:the\s+)?(?:original|same|empty)\b", sentence, re.I)
        ]
        verification = " ".join(
            sentence for sentence in verification_parts if sentence != prescribed_fix
        )
        if embedded_verification:
            verification = " ".join(part for part in (embedded_verification, verification) if part)
    if not verification:
        verification = "Repeat the same action and compare the result with the behavior we wanted."

    if not repair_action and re.search(r"script (?:path|loading)|no console output", debug_context):
        repair_action = (
            "If the script request is missing or returns 404, correct the HTML `src` path; otherwise, follow the first console error."
        )
        verification = (
            "Reload and confirm the script request succeeds and the expected console output appears."
        )
    elif not repair_action and re.search(r"database code|confirmed write", debug_context):
        repair_action = (
            "Leave the database write unchanged; compare the response field with the interface field, correcting the mapping only if they differ."
        )
        verification = (
            "Repeat the request and confirm the value matches in the response and interface."
        )
    elif not repair_action and re.search(r"certificate warning|custom domain", debug_context):
        repair_action = (
            "At the host, confirm the custom domain is configured and its certificate is valid for that name."
        )
        verification = (
            "Reload the domain and confirm the warning is gone while its links, styles, and images still load."
        )

    if repair_action:
        repair = repair_action
    else:
        repair = (
            "Use the evidence in the real project to correct only the detail responsible for this observed behavior."
        )

    case_context = " ".join((incident, guide_title, inspection, repair_action)).casefold()
    if re.search(r"certificate warning|custom domain", case_context):
        failure_opening = "The host's built-in address works. Let's check why the custom domain behaves differently."
    elif re.search(r"script (?:request|path|loading)|no console output", case_context):
        failure_opening = "Let's reload the page and follow the script request and console together."
    elif re.search(r"caller.*undefined|undefined.*caller|return value", case_context):
        failure_opening = "Let's compare what the function displays with what it gives back to its caller."
    elif re.search(r"lookup misses|case and whitespace|stored value", case_context):
        failure_opening = "Let's run the same lookup with the exact value and spelling that failed."
    elif re.search(r"database|confirmed write", case_context):
        failure_opening = "Let's trace the value from the confirmed write through the response to the interface."
    elif re.search(r"exit code|workflow|command.*error", case_context):
        failure_opening = "Let's run the command and look at both its error message and its exit status."
    elif re.search(r"cross-user cache|private data|two different users", case_context):
        failure_opening = "Let's repeat the request as two users and compare what each one receives."
    else:
        failure_opening = "Before editing, repeat the same action and note exactly what happens."

    def spoken_sentence(text: str) -> str:
        text = re.sub(r"\s+", " ", str(text or "")).strip()
        if text and text[0].islower():
            text = text[0].upper() + text[1:]
        return text if not text or text[-1] in ".!?" else text + "."

    repair = spoken_sentence(repair)
    verification = spoken_sentence(verification)

    source_code = ""
    check_rows = [str(item) for item in record_fields if str(item).strip()]
    record_summary = "; ".join(check_rows) or (
        "observed symptom; expected behavior; evidence; hypothesis; one change; retest; regression check"
    )
    phases = [
        {
            "phase": "failure",
            "title": f"Reproduce: {_short_title(incident, 52)}",
            "badge": "01 | REPRODUCE THE ISSUE",
            "exh": "BEFORE THE CHANGE",
            "rows": [
                ("Observed behavior", incident, "[output]"),
                ("Repeat", "Try the same action from this lesson with the source unchanged."),
                ("Record", "What happened, and what did you expect to happen?"),
            ],
            "beats": [
                failure_opening,
                incident,
                "Leave the source unchanged for now so we have a fair comparison.",
            ],
            "out": incident,
        },
        {
            "phase": "evidence",
            "title": f"Inspect the clue: {guide_title}",
            "badge": "02 | FOLLOW THE EVIDENCE",
            "exh": "WHAT TO INSPECT",
            "rows": [
                ("Lesson-specific clue", inspection),
                ("Question", hypothesis_question),
                ("Before editing", "Record one hypothesis that fits the evidence."),
            ],
            "beats": [
                inspection,
                f"Which cause could explain {incident_reference}? Point to one clue supporting your hypothesis before we edit.",
            ],
            "out": inspection,
        },
        {
            "phase": "fix",
            "title": f"Make one change: {_short_title(guide_title, 52)}",
            "badge": "03 | FIX AND RETEST",
            "exh": "ONE TARGETED CHANGE",
            "rows": [
                ("Repair direction", repair, "[fixed]"),
                ("Retest", verification, "[output]"),
                ("Regression check", "Confirm a nearby working behavior still works."),
                ("Debug record", record_summary),
            ],
            "beats": [
                f"For this issue, the clue is {inspection.rstrip('.')}.",
                repair,
                verification,
            ],
            "out": verification,
        },
    ]

    scenes: list[Scene] = []
    for phase in phases:
        html_rows = []
        for index, row in enumerate(phase["rows"], start=1):
            label, text = row[0], row[1]
            marker = f" {row[2]}" if len(row) > 2 else ""
            html_rows.append(
                f"<p><strong>{_escape_html(label)}:</strong> "
                f"{_escape_html(text)} [{index}]{_escape_html(marker)}</p>"
            )
        narration = " ".join(phase["beats"])
        frame = _frame(
            f"authored_debug_{phase['phase']}", 0.12, "misconception", guide_title,
            narration, {
                "type": "demo",
                "intent": "cause_and_effect",
                "labels": [phase["badge"], incident, guide_title],
                "layers": ["reproduce", "inspect evidence", "change and retest"],
                "assets": ["tabler/bug", "tabler/eye", "tabler/tool"],
                "output": phase["out"],
                "debug_case_id": lesson_id,
                "debug_phase": phase["phase"],
            },
        )
        scene = _make_scene(
            "misconception", phase["title"], narration, [frame],
            "Part E - Debugging lab",
        )
        scene.takeaway = phase["out"]
        if missing_return_case and phase["phase"] == "evidence":
            scene.takeaway = (
                "The evidence shows the function displays 12 but returns undefined. "
                "Logging displays a value; `return` sends a value back to the caller."
            )
        elif missing_return_case and phase["phase"] == "fix":
            scene.takeaway = (
                "Returning the product gives the caller a value; repeating the same test verifies the repair."
            )
        elif phase["phase"] == "fix" and repair_action:
            scene.takeaway = f"{repair} {verification}"
        scene.source_excerpt = f"{lesson_id} authored debugging guide: {guide_title}"
        scene.source_refs = list(guide.get("source_refs") or [])
        scene.visual.update({
            "template_id": "lv-dbg",
            "debug_case_id": lesson_id,
            "debug_phase": phase["phase"],
            "source_code": source_code,
            "error_code": source_code,
            "fix_code": "",
            "output": phase["out"],
            "debug_guide_origin": "source-matched generated lesson storyboard",
            "debug_guide_matched_terms": list(guide.get("matched_terms") or []),
            "template_data": {
                "title": guide_title,
                "html": "".join(html_rows),
                "exh": phase["exh"],
                "src": "",
                "out": phase["out"],
                "fix": repair_action if phase["phase"] == "fix" else "",
                "say": "\n".join(phase["beats"]),
            },
        })
        scenes.append(scene)
    return scenes


def _build_general_debug_scenes(pack: dict | None = None) -> list[Scene]:
    """Teach debugging with this lesson's example, without inventing a bug."""
    pack = pack or {}
    script = pack.get("teaching_script", {})
    demo = script.get("part_c_demo", {}) if isinstance(script, dict) else {}
    demo = demo if isinstance(demo, dict) else {}
    example = demo.get("code") or ""
    if isinstance(example, (list, tuple)):
        example = "\n".join(str(line) for line in example)
    example = str(example).strip()
    language = str(demo.get("language") or "").strip().casefold()
    concepts = script.get("part_b_concepts", []) if isinstance(script, dict) else []
    prose_example = ""
    if not example:
        for concept in concepts:
            if isinstance(concept, dict) and concept.get("example"):
                prose_example = str(concept["example"]).strip()
                break
    lesson_context = str(pack.get("deliverable") or pack.get("title") or "").strip()

    # When there is no authored broken case, use a lesson's own common-error
    # note as a possibility to investigate. Keep it explicitly hypothetical:
    # the learner must verify it in the real example before changing anything.
    common_errors = pack.get("common_errors") or []
    if isinstance(common_errors, dict):
        common_errors = [common_errors]
    relevant_terms = [
        str(item.get("name", "")).casefold().strip()
        for item in concepts if isinstance(item, dict) and item.get("name")
    ]
    candidates = []
    for item in common_errors:
        if isinstance(item, str):
            error_text, response_text = item.strip(), ""
        elif isinstance(item, dict):
            error_text = str(item.get("error") or item.get("mistake") or "").strip()
            response_text = str(item.get("response") or item.get("fix") or "").strip()
        else:
            continue
        if not error_text:
            continue
        text_key = (error_text + " " + response_text).casefold()
        score = sum(1 for term in relevant_terms if term and term in text_key)
        candidates.append((score, error_text, response_text))
    _, common_error, common_response = max(candidates, default=(0, "", ""), key=lambda row: row[0])

    shown_example = example[:1800]
    example_label = (
        "LESSON COMMANDS" if language in {"bash", "shell", "powershell", "cmd"}
        else "LESSON CODE" if shown_example
        else "LESSON FOCUS"
    )
    stages = [
        (
            "Debugging: check the result",
            ("Let's return to the example from this lesson, shown on the right. " if shown_example
             else f"Let's use this lesson's focus, {lesson_context}. ")
            + "We have not found a defect yet, so we will not pretend that one occurred. First, say what result you expect. Then run or inspect the lesson material and describe what you actually observe. Leave it unchanged so the comparison stays fair.",
            [("Expected", "Say what you thought would happen."),
             ("Observed", "Record the result from this lesson's example."),
             ("Before editing", "Keep the example unchanged while you compare.")],
        ),
        (
            "Debugging: find evidence",
            ("Now trace the actual lines or steps shown on the right and compare them with the result you expected. " if shown_example
             else "Now review the lesson focus and the observation you recorded. ")
            + "If the two differ, point to the exact line or observation that supports your explanation. A possible cause is only a hypothesis until a check confirms it.",
            [("Inspect", "Trace the lesson example that is on screen." if shown_example else "Review the lesson material and your observation."),
             ("Evidence", "Name the exact line or result you can verify."),
             ("Hypothesis", "Choose one cause that fits that evidence.")],
        ),
        (
            "Debugging: verify the result",
            "Only change something if the evidence shows a mismatch. Make one small, relevant edit, then repeat the same check and compare the result. If the example already behaves as expected, keep it unchanged and explain the evidence. That way, we can tell whether a repair helped.",
            [("One change", "Edit one detail only when the evidence supports it."),
             ("Retest", "Repeat the same check so the comparison is fair."),
             ("Record", "Note what changed and what the retest showed.")],
        ),
    ]
    scenes = []
    for title, narration, rows in stages:
        rows = list(rows)
        if title == "Debugging: find evidence" and common_error:
            narration += (
                " The lesson notes mention one possible mistake: "
                f"{common_error[:280]} "
                "That is a lead to check, not proof that this example contains the mistake."
            )
            rows.append(("Possible lesson mistake", common_error[:320]))
            if common_response:
                rows.append(("If evidence confirms it", common_response[:320]))
        elif title == "Debugging: verify the result" and common_error:
            if common_response:
                narration += (
                    " If your check confirms that lesson-specific mistake, "
                    f"the notes suggest this correction: {common_response[:240]} "
                    "Otherwise, leave the example unchanged."
                )
            else:
                narration += " Check the lesson's common-mistake note against the actual evidence before making any change."
        text = "".join(
            f"<p><strong>{_escape_html(label)}:</strong> {_escape_html(detail)}</p>"
            for label, detail in rows
        )
        if not shown_example and lesson_context:
            text = (f"<p><strong>Lesson focus:</strong> "
                    f"{_escape_html(lesson_context[:240])}</p>" + text)
        if not shown_example and prose_example:
            text += ("<p><strong>Example from this lesson:</strong> "
                     f"{_escape_html(prose_example[:500])}</p>")
        labels = [label for label, _ in rows]
        scene = _make_scene(
            "misconception", title, narration,
            [_frame("debug_method", 0.15, "misconception", title, narration, {
                "type": "sequence",
                "labels": labels,
                "assets": ["tabler/eye", "tabler/search", "tabler/check"],
                "intent": "cause_and_effect",
                "layers": labels,
            })],
            "Part E - Debugging lab",
        )
        scene.visual.update({
            "template_id": "lv-dbg",
            "source_code": shown_example,
            "error_code": "",
            "fix_code": "",
            "output": "",
            "template_data": {
                "title": title,
                "html": text,
                "exh": example_label,
                "src": shown_example,
                "out": "",
                "fix": "",
                "say": narration,
            },
            "evidence": [],
            "common_error_note": common_error,
        })
        scenes.append(scene)
    return scenes


def _build_debug_scenes(pack: dict) -> list[Scene]:
    """3 scenes: show failure → evidence/hypothesis → fix/verify.

    Section 12 debugging_segment rule:
    - Show FAILURE first (no jump cuts)
    - Capture the evidence used to localise the cause
    - No jump cuts that make the diagnosis look magical
    """
    ts = pack.get("teaching_script", {})
    part_e = ts.get("part_e_debug", {})
    record_fields = part_e.get("record_fields", [
        "Observed symptom", "Expected behaviour", "Evidence inspected",
        "Hypothesis", "Single change made", "Result after re-test", "Regression check",
    ])
    case = resolve_debug_case(pack)
    if case:
        return _build_lesson_specific_debug_scenes(pack, case, record_fields)
    authored_guide = resolve_authored_debug_guide(pack)
    if authored_guide:
        return _build_authored_debug_scenes(pack, authored_guide, record_fields)

    # A generic teacher directive is not evidence of a real defect. Use a
    # lesson-neutral investigation method and leave the code/example panel
    # empty until the lesson supplies an actual, source-backed case.
    return _build_general_debug_scenes(pack)


def _build_recap_scenes(pack: dict) -> list[Scene]:
    """Section 12 practice_handoff rule:
    - End BEFORE the full solution
    - Show task + success criteria + starter location
    """
    ts = pack.get("teaching_script", {})
    part_f = ts.get("part_f_check", "")
    kc = pack.get("knowledge_check", [])
    concepts = [item for item in ts.get("part_b_concepts", []) if isinstance(item, dict)]
    kc = [dict(item) for item in kc if isinstance(item, dict)]

    def question_concept(question: str) -> dict | None:
        match = re.search(r"what does (.+?) mean(?: in the context of this lesson)?\??$", question, re.I)
        if not match:
            return None
        term = match.group(1).strip()
        normalized = re.sub(r"[^a-z0-9]+", " ", term.casefold()).strip()
        normalized_words = {word[:-1] if word.endswith("s") and len(word) > 4 else word
                            for word in normalized.split()}
        ranked = []
        for concept in concepts:
            name = str(concept.get("name") or "").strip()
            name_key = re.sub(r"[^a-z0-9]+", " ", name.casefold()).strip()
            if not name_key:
                continue
            name_words = {word[:-1] if word.endswith("s") and len(word) > 4 else word
                          for word in name_key.split()}
            score = 10 if normalized == name_key else 0
            if not score and (normalized in name_key or name_key in normalized):
                score = 8
            if not score and normalized_words == name_words:
                score = 7
            if score:
                ranked.append((score, concept))
        return max(ranked, key=lambda item: item[0])[1] if ranked else None

    cleaned_kc = []
    for item in kc:
        raw_question = str(item.get("question") or "").strip()
        concept = question_concept(raw_question)
        answer = str(item.get("answer") or "").strip()
        generated_concept_prompt = False
        if concept:
            name = str(concept.get("name") or "").strip()
            definition = _clean_concept_definition(
                name, str(concept.get("definition") or ""), pack
            )
            answer = _clean_concept_definition(name, answer, pack) or definition
            if re.search(r"what does .+ mean(?: in the context of this lesson)?\??$", raw_question, re.I):
                generated_concept_prompt = True
        else:
            answer = _filter_narration(answer)
            raw_question = _filter_narration(raw_question)
        if re.search(r"debugging record.*assessment", raw_question, re.I):
            # This line is repeated verbatim in the source packs; the specific
            # lesson objective and worked example provide a better knowledge check.
            continue
        if raw_question and answer and _usable_concept_answer(answer):
            cleaned_kc.append({**item, "question": raw_question, "answer": answer,
                               "_concept_name": str((concept or {}).get("name") or ""),
                               "_generated_concept_prompt": generated_concept_prompt})
    kc = cleaned_kc
    deliverable = pack.get("deliverable", "")
    ind = pack.get("independent_task", {})
    conditions = ind.get("conditions", [])
    starter = pack.get("starter_asset", "starter/")
    review_checklist = pack.get("review_checklist", [])
    outcomes = pack.get("learning_outcomes", [])

    # ── Scene 1: knowledge check (Part F) ─────────────────────────────────────
    # Filter Part F – it often says "Ask the learner to explain..." which is
    # instructor language. Convert to learner-facing questions.
    # Turn the manuscript answer key into a short, direct teaching recap.
    # Quiz prompts and timed pauses belong in a separate assessment, not an
    # exported lesson that should guide a beginner through the ideas.
    takeaways: list[str] = []
    for item in kc:
        answer = re.sub(r"^\s*Answer\s*:\s*", "", str(item.get("answer") or ""), flags=re.I).strip()
        if answer and _usable_concept_answer(answer) and answer not in takeaways:
            takeaways.append(answer)
        if len(takeaways) == 4:
            break

    if (str(pack.get("lesson_id") or "").upper() == "L001" and
            "how the web works" in str(pack.get("title") or "").casefold()):
        takeaways = [
            "Opening a saved HTML file makes the browser read that local file. An HTTP web address sends a request to a server, which returns a response.",
            "`pwd` prints the terminal's current folder path. `ls` lists the files and folders in that folder.",
            "The stylesheet link must match the real filename: this project contains `style.css`, with one s. After correcting it, reload and check that the heading turns green.",
        ]

    if not takeaways:
        for concept in concepts:
            name = str(concept.get("name") or "").strip()
            definition = _clean_concept_definition(name, str(concept.get("definition") or ""), pack)
            if name and _usable_concept_answer(definition):
                takeaways.append(definition)
            if len(takeaways) == 4:
                break
    if not takeaways:
        takeaways = [str(pack.get("deliverable") or "The lesson ideas come together in the example and the finished task.")]

    recap_narration = "Before we finish, let's bring the main ideas together. " + " ".join(takeaways)
    recap_narration += " These are the points to carry into your independent task."
    recap_frames = [_frame(
        "key_ideas", 0.35, "recap", "Key ideas to carry forward", " ".join(takeaways), {
            "type": "sequence",
            "labels": takeaways,
            "intent": "teach",
            "assets": ["tabler/list-check"],
            "layers": takeaways,
        },
    )]

    task_text = deliverable.strip().rstrip(". ")
    task_text = task_text[:1].lower() + task_text[1:] if task_text else "complete the lesson task"
    task_spoken_beats = [
        "We've brought the main ideas together. Now let's use them in a small project of your own.",
        f"Start from {starter} and work toward this result: {task_text}.",
        "Make one change at a time, run a check that proves the result, and explain what you changed and what the evidence shows.",
    ]
    if (str(pack.get("lesson_id") or "").upper() == "L001" and
            "how the web works" in str(pack.get("title") or "").casefold()):
        task_spoken_beats = [
            "Now let's apply those ideas in your own project. Start from L001_starter/ and keep the solution closed for now.",
            "Create a folder named codelaunch-site and move into it. Use pwd to confirm the current folder, then ls to inspect its contents.",
            "Create index.html, style.css, and script.js there. Run ls again, then explain how the path and file list show the files are in the right place.",
        ]
    handoff_narration = " ".join(task_spoken_beats)

    checklist_labels = review_checklist[:4] if review_checklist else [
        "Implementation is correct and matches the deliverable",
        "You can explain the main design choices",
        "At least one failure was diagnosed and fixed",
        "The deliverable reproduces from a clean start",
    ]
    condition_labels = [c[:60] for c in (conditions[:4] if conditions else [
        "Work from the starter asset",
        "Do not copy the full solution",
        "Create at least one deliberate test",
        "Commit or save a final state",
    ])]

    handoff_frames = [
        _frame("deliverable", 0.08, "recap", "Your task", deliverable[:80], {
            "type": "demo",
            "panels": [deliverable, "Work from the starter project. Attempt before solution."],
            "panel_headings": ["Your task", "Rule: attempt before solution"],
            "intent": "practice_handoff",
            "layers": ["deliverable", "attempt rule", ""],
        }),
        _frame("conditions", 0.42, "recap", "Conditions",
               " ".join(conditions[:3]), {
            "type": "sequence",
            "labels": condition_labels,
            "intent": "sequence",
            "assets": ["tabler/clipboard-check"],
            "layers": condition_labels,
        }),
        _frame("checklist", 0.76, "recap", "Review checklist",
               " ".join(checklist_labels), {
            "type": "sequence",
            "labels": checklist_labels,
            "intent": "review",
            "assets": ["tabler/list-check"],
            "layers": checklist_labels,
        }),
    ]

    # The final lesson recap is appended once, after the independent task.
    # Repeating the same takeaways here made the close feel like two endings.
    scenes = [
        _make_scene("recap", "Independent task: attempt before solution",
                    handoff_narration, handoff_frames, "Independent learner task"),
    ]
    scenes[0].visual["task_phases"] = [
        {
            "label": "Start from the lesson project",
            "guide": task_spoken_beats[0],
        },
        {
            "label": "Create and check the folder",
            "guide": task_spoken_beats[1],
        },
        {
            "label": "Verify the files",
            "guide": task_spoken_beats[2],
        },
    ]
    scenes[0].visual["task_spoken_beats"] = task_spoken_beats
    return scenes


# ── public entry point ────────────────────────────────────────────────────────

def _guided_html_examples(pack: dict, scene: Scene) -> list[str] | None:
    """Derive a practice-side code example from this lesson's own HTML sample."""
    context = f"{scene.title or ''} {scene.narration or ''}".casefold()
    if not re.search(r"paragraph|nest(?:ed|ing)?|section|parent|child", context):
        return None
    demo = (pack.get("teaching_script", {}).get("part_c_demo") or {})
    source = str(demo.get("code") or "")
    if "<html" not in source.casefold():
        return None
    main = re.search(r"<main\b[^>]*>.*?</main\s*>", source, re.I | re.S)
    section = re.search(r"<section\b[^>]*>.*?</section\s*>",
                        main.group(0) if main else source, re.I | re.S)
    if not section:
        return None
    fragment = main.group(0) if main else section.group(0)
    if not re.search(r"<p\b", fragment, re.I):
        return None

    def format_html(value: str) -> str:
        rows = [part.strip() for part in re.sub(r">\s*<", ">\n<", value.strip()).splitlines()
                if part.strip()]
        rendered = []
        depth = 0
        void = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
        for row in rows:
            closing = bool(re.match(r"</", row))
            if closing:
                depth = max(0, depth - 1)
            rendered.append("  " * depth + row)
            tags = list(re.finditer(r"<([A-Za-z][\w:-]*)\b[^>]*>", row))
            for tag in tags:
                name = tag.group(1).casefold()
                tail = row[tag.end():]
                has_close = re.search(r"</\s*" + re.escape(name) + r"\s*>", tail, re.I)
                if name not in void and not row[tag.start():tag.end()].rstrip().endswith("/>") and not has_close:
                    depth += 1
        return "\n".join(rendered)

    before = format_html(fragment)
    after_fragment, count = re.subn(
        r"</section\s*>", "<p>A second paragraph.</p></section>", fragment,
        count=1, flags=re.I,
    )
    if not count:
        return None
    after = format_html(after_fragment)
    return [before, after, after]

_L002_SOURCE_FIELDS = (
    "title", "deliverable", "learning_outcomes", "prerequisites", "lesson_flow",
    "teaching_script", "independent_task", "review_checklist", "assessment",
    "common_errors", "knowledge_check", "glossary", "production_cues",
    "production_assets", "end_of_lesson_record",
)


def _is_canonical_l002_pack(pack: dict) -> bool:
    """Use L002's authored demo only for the exact manuscript it was built for."""
    if (str(pack.get("lesson_id", "")).upper() != "L002" or
            "html" not in str(pack.get("title", "")).casefold()):
        return False
    try:
        from .curriculum import lesson
        canonical = lesson("L002").get("manuscript_pack")
    except Exception:
        return False
    if not isinstance(canonical, dict):
        return False
    return all(
        field in pack and field in canonical and pack[field] == canonical[field]
        for field in _L002_SOURCE_FIELDS
    )


def build_full_scene_plan(pack: dict) -> ScenePlan:
    from .desktop_lesson import desktop_steps
    from .manuscript_examples import example_steps
    from .lesson_action_compiler import sanitize_video_teaching

    # curriculum/generated_lessons/*.json is a supported, already-authored
    # scene-plan format. Do not let it fall through _manuscript_plan(), which
    # expects a manuscript_pack with teaching_script and would otherwise emit
    # a generic one-scene plan while silently discarding the authored scenes.
    if _is_generated_lesson_plan(pack):
        canonical_pack = _canonical_manuscript_pack(str(pack.get("lesson_id") or ""))
        if canonical_pack:
            return build_full_scene_plan(canonical_pack)
        return _generated_lesson_scene_plan(pack)

    plan = _manuscript_plan(pack)
    lesson_id = str(pack.get("lesson_id") or pack.get("lesson_code") or "").strip().upper()
    if lesson_id:
        # Scene-specific design routing must be scoped to this manuscript.
        # Without this, an exact-looking term could select a registered design
        # from a different lesson or subject area.
        for scene in plan.scenes:
            if isinstance(scene.visual, dict):
                scene.visual.setdefault("lesson_id", lesson_id)
    if _is_canonical_l002_pack(pack):
        # L002 supplies a complete, manuscript-specific screen action sequence.
        # Keep those steps intact; the generic guided/example adapters replace
        # them with an unrelated About-page exercise and make the narration lie
        # about what the learner sees.
        return sanitize_video_teaching(plan)

    # Carry the manuscript's real project tree into the editor-tour scene.
    # The display is built from the current lesson pack, so a new manuscript
    # cannot inherit another lesson's sample files or workspace.
    script = pack.get("teaching_script", {})
    demo = script.get("part_c_demo", {}) if isinstance(script, dict) else {}
    demo = demo if isinstance(demo, dict) else {}
    demo_source = demo.get("code", "")
    if isinstance(demo_source, (list, tuple)):
        demo_source = "\n".join(str(line) for line in demo_source)
    demo_source = str(demo_source or "")
    project_match = re.search(
        r"(?im)^\s*(?:mkdir|md)\s+(?:-p\s+)?[\"']?([\w.-]+)", demo_source
    )
    project_name = project_match.group(1) if project_match else ""
    file_text = " ".join((str(pack.get("deliverable") or ""), demo_source))
    project_files = list(dict.fromkeys(re.findall(
        r"(?<![\w./-])([A-Za-z0-9_-]+\.(?:html?|css|scss|js|jsx|ts|tsx|py|json|md|sql|ya?ml|toml|sh|txt))\b",
        file_text, re.I,
    )))[:10]
    workspace_context = {
        "project": project_name,
        "files": project_files,
        "language": str(demo.get("language") or ""),
    }
    if project_name or project_files:
        for scene in plan.scenes:
            visual = scene.visual if isinstance(scene.visual, dict) else {}
            topic = " ".join((str(scene.title or ""),
                              str(visual.get("concept_name") or "")))
            shell_context = (
                scene.teaching_role in {"worked_example", "guided_practice"}
                and re.search(
                    r"\b(?:mkdir|md|cd|pwd|ls|touch|new-item|get-childitem|npm|git)\b",
                    topic + " " + str(scene.narration or ""), re.I,
                )
            )
            interface_context = (
                scene.teaching_role == "explain" and re.search(
                    r"\bvs\s*code\b|\bvisual studio code\b|\bcode editor interface\b"
                    r"|\bfolders?\s+and\s+files?\b|\bproject folder and files\b",
                    topic, re.I,
                )
            )
            if shell_context or interface_context:
                visual["lesson_context"] = dict(workspace_context)
                scene.visual = visual

    for scene in plan.scenes:
        if scene.kind == "title":
            continue
        if scene.visual.get("html_workshop") and scene.teaching_role != "guided_practice":
            continue
        if (scene.teaching_role == "guided_practice" and
                not (scene.visual or {}).get("template_id") and
                (scene.visual or {}).get("type") != "recall"):
            from .desktop_lesson import _scene_terminal_steps, _steps_guided_video
            guided_examples = _guided_html_examples(pack, scene)
            if guided_examples:
                scene.visual["guided_examples"] = guided_examples
            terminal_steps = _scene_terminal_steps(scene)
            if terminal_steps:
                scene.visual["desktop_steps"] = terminal_steps
                continue
            guided_steps = _steps_guided_video(scene)
            if guided_steps:
                scene.visual["desktop_steps"] = guided_steps
                continue
        actions = desktop_steps(scene)
        if (scene.teaching_role == "guided_practice" and
                (scene.visual or {}).get("type") != "recall" and
                any(step.get("tpl") == "lv-gp" for step in actions)):
            # Preserve the spacious two-column guided-practice page selected
            # by the lesson renderer. The example adapter can otherwise
            # replace it with a generic board after the layout was chosen.
            scene.visual["desktop_steps"] = actions
            continue
        replacement = example_steps(scene, pack, actions)
        if replacement or any("menuPhase" in step for step in actions):
            steps = replacement or actions
            scene.visual["desktop_steps"] = steps
            # Keep the authored manuscript narration as the source of truth.
            # Desktop step cues describe what the visual runtime does; they
            # must not silently replace the learner-facing lesson script.
        elif actions:
            scene.visual["desktop_steps"] = actions
    # Compile every manuscript-authored action before it reaches capture.
    # The generic path can contain semantic operations too (diagrams, tools,
    # boards and editable templates); the native runtime only understands
    # visible ``win``/``tpl`` actions. Without this final adapter pass those
    # scenes keep their narration but render as a blank screen.
    from .lesson_action_compiler import compile_authored_operations
    for scene in plan.scenes:
        visual = scene.visual or {}
        operations = visual.get("desktop_steps") or []
        if operations and any(isinstance(step, dict) and "op" in step for step in operations):
            visual["desktop_steps"] = compile_authored_operations(scene, operations)
            visual["desktop_steps_authoritative"] = True
            visual["operation_actions_compiled"] = True
            scene.visual = visual
    return sanitize_video_teaching(plan)


def _is_generated_lesson_plan(value: Any) -> bool:
    return bool(
        isinstance(value, dict)
        and value.get("lesson_id")
        and isinstance(value.get("stages"), list)
        and not isinstance(value.get("teaching_script"), dict)
        and any(isinstance(stage, dict) and isinstance(stage.get("video_scenes"), list)
                for stage in value["stages"])
    )


@lru_cache(maxsize=256)
def _canonical_manuscript_pack(lesson_id: str) -> dict | None:
    """Load the current authored pack for a legacy generated-plan reference."""
    key = str(lesson_id or "").strip().upper()
    if not key:
        return None
    try:
        from .curriculum import lesson
        value = lesson(key).get("manuscript_pack")
        return value if isinstance(value, dict) and value else None
    except (KeyError, ValueError, OSError):
        return None


def _generated_lesson_scene_plan(data: dict) -> ScenePlan:
    """Materialize the existing generated-lesson scene contract without loss."""
    from .lesson_action_compiler import sanitize_video_teaching

    lesson_id = str(data.get("lesson_id") or "").strip().upper()
    lesson_title = str(data.get("title") or lesson_id or "Lesson").strip()
    topic = f"{lesson_id} · {lesson_title}" if lesson_id else lesson_title
    scenes: list[Scene] = []
    stage_roles = {
        "opening and retrieval practice": "orientation",
        "concept explanation": "explain",
        "instructor demonstration": "worked_example",
        "guided practice": "guided_practice",
        "debugging lab": "misconception",
        "independent task and review": "recap",
    }

    for stage in data.get("stages", []):
        if not isinstance(stage, dict):
            continue
        stage_name = str(stage.get("name") or "Teaching").strip()
        stage_key = stage_name.casefold()
        role = next((value for key, value in stage_roles.items() if key in stage_key), "explain")
        frames = stage.get("video_scenes", [])
        if not isinstance(frames, list):
            continue
        for frame in frames:
            if not isinstance(frame, dict):
                continue
            title = str(frame.get("title") or stage_name).strip()
            narration = str(frame.get("narration") or "").strip()
            if not title or not narration:
                continue
            is_cover = not scenes and (
                title.casefold() == lesson_title.casefold()
                or "opening" in stage_key
            )
            source_refs = frame.get("source_refs", [])
            if not isinstance(source_refs, list):
                source_refs = [str(source_refs)] if source_refs else []
            visual = {
                "_authored_scene": True,
                "authored_scene_format": "generated_lesson_v1",
                "lesson_id": lesson_id,
                "stage": stage_name,
                "type": str(frame.get("visual_type") or "statement"),
            }
            for key in ("visual_spec", "on_screen_text", "beats", "assets", "duration"):
                if key in frame:
                    visual[key] = frame[key]
            scenes.append(Scene(
                kind="title" if is_cover else "teaching",
                title=title,
                narration=narration,
                teaching_role="hook" if is_cover else role,
                source_refs=[str(ref) for ref in source_refs if str(ref).strip()],
                visual=visual,
            ))

    if not scenes:
        raise ValueError(
            f"Generated lesson {lesson_id or '<unknown>'} has no usable video_scenes."
        )
    return sanitize_video_teaching(ScenePlan(topic, scenes, format="deep_dive", length="long"))


def _manuscript_plan(pack: dict) -> ScenePlan:
    """Build a complete ScenePlan from a lesson_pack.

    Follows all manuscript rules:
    - 6 segments with time-appropriate narration length
    - ≥3 visual frames per scene, matched to the words being said
    - All Section 12 production cues enforced
    - No static slides – every scene animates through its content
    """
    lesson_id = pack.get("lesson_id", "")
    title_str = pack.get("title", "Lesson")
    topic = f"{lesson_id} · {title_str}" if lesson_id else title_str

    # L002 has one authored sequence built directly from its manuscript pack.
    # Keep it out of the older portfolio/concept splice below, which repeated
    # whole concepts and let the demo's screen state drift away from narration.
    if _is_canonical_l002_pack(pack):
        from .l002_scene_plan import build_l002_scene_plan
        return build_l002_scene_plan(pack)

    # ── L002 HTML workshop fast path ──────────────────────────────────────────
    if _is_canonical_l002_pack(pack):
        from .html_workshop import HTML_DOCUMENT
        from .portfolio_demo import portfolio_scenes
        from .intro_stage import intro_today
        from .lesson_with_intro import ensure_video_intro

        demo = pack.get("teaching_script", {}).get("part_c_demo", {})
        source = demo.get("code", "")
        if "<html" not in source.lower():
            source = HTML_DOCUMENT
        workshop = portfolio_scenes(pack, source)

        deliverable_stmt = (pack.get("deliverable") or
                            "Build a valid single-page HTML document with header, "
                            "main, sections, headings and paragraphs.").rstrip(".")

        def checkpoint(title, actions, role, visual_type=None, **visual_extra):
            visual = {"desktop_steps": actions, **visual_extra}
            if visual_type:
                visual["type"] = visual_type
            return Scene("teaching", title, teaching_role=role,
                         narration=" ".join(a["say"] for a in actions),
                         source_refs=["L002: " + title],
                         visual=visual)

        # ── Part B concept scenes ─────────────────────────────────────────────
        concept_by_key = {c["name"].strip().lower(): c
                          for c in pack.get("teaching_script", {})
                          .get("part_b_concepts", [])}
        CONCEPT_ORDER = [
            ("doctype",             "DOCTYPE",             ["<!doctype"]),
            ("html/head/body",      "html, head and body", ["<html", "<head", "<body"]),
            ("elements and tags",   "Elements and tags",   ["<p", "</p", "<h1", "<h2"]),
            ("semantic hierarchy",  "Semantic hierarchy",  ["<header", "<main", "<section"]),
            ("nesting",             "Nesting",             ["<section", "</section"]),
        ]
        walkthrough = {
            "doctype": ("DOCTYPE stands for Document Type Declaration. The browser needs to know which layout rules to use before it draws the page.",
                        "Now we will see that same first line in the editor before doing anything. The declaration selects standards mode. It is visible in the source, but the browser draws no page text for it.",
                        "If you change the page heading, should you change the declaration too?",
                        "Keep the declaration. The heading changes what readers see. The declaration still selects the same layout rules."),
            "html/head/body": ("Think of the browser tab and the page as two places you can put a name.",
                               "Before we change anything, we will see this structure in the editor. The title inside head names the tab. A heading inside body appears on the page. Both sit inside the html element.",
                               "Which part would you edit to rename just the tab?", "Edit the title in head. The heading in body can stay as it is."),
            "elements and tags": ("Find the paragraph in the source. Where does its content begin and end?",
                                  "We will first see the example in the editor. The opening tag starts the paragraph. The closing tag ends it. Those tags and the words between them form one element.",
                                  "How would you change the sentence and keep it a paragraph?", "Edit the words between the two tags. Leave the tags in place."),
            "semantic hierarchy": ("Imagine reading just the headings to find your way around this page.",
                                   "We will see the sample page in the editor before we change it. The main heading names the page. A second-level heading introduces a section within it. Their levels tell readers how the topics fit together.",
                                   "Would making a paragraph bold give it a heading level?", "Bold changes its appearance. A heading element gives it a level in the document."),
            "nesting": ("Find the opening section tag, then follow it down to its closing tag.",
                        "We will see this sample in the editor before we move anything. The heading and paragraph inside that pair belong to the section. Their position between the tags establishes the relationship.",
                        "What happens if you move the paragraph below the closing section tag?", "The paragraph can still appear on the page, but it is now outside that section."),
        }
        example_snippets = {
            "doctype": (
                "Example: <!DOCTYPE html>",
                "Notice: it comes before <html>; it does not become visible page text."),
            "html/head/body": (
                "Example: <html> contains <head> and <body>.",
                "Notice: <title> belongs to the tab; <h1> belongs to the page."),
            "elements and tags": (
                "Example: <p>My first website.</p>",
                "Notice: opening tag + content + closing tag form one element."),
            "semantic hierarchy": (
                "Example: <h1>Portfolio</h1> then <h2>Projects</h2>.",
                "Notice: the heading level communicates structure, not just size."),
            "nesting": (
                "Example: <section> → <h2>Projects</h2> → <p>...</p> → </section>.",
                "Notice: both children sit between the section's opening and closing tags."),
        }
        concept_visual_types = {
            "doctype": "doctype_declaration",
            "html/head/body": "html_tree",
            "elements and tags": "html_anatomy",
            "semantic hierarchy": "html_semantics",
            "nesting": "html_tree",
        }
        # Each concept needs its own diagram cue. Reusing one sentence made
        # five explain scenes sound identical and drift from the animation.
        diagram_say = {
            "doctype": (
                "Now follow the sky blue arrow. The DOCTYPE declaration appears before "
                "the html element. The browser uses it to select standards mode. It is "
                "a declaration, not a node in the Elements tree."
            ),
            "html/head/body": (
                "The editor shows head and body in the source. The diagram maps that "
                "source into a tree: html owns both branches, so the tab title and the "
                "visible page content stay in different places."
            ),
            "elements and tags": (
                "The editor highlights the paragraph tags. The diagram shows that same "
                "paragraph as one node – opening tag, text, and closing tag travel together."
            ),
            "semantic hierarchy": (
                "The editor shows the headings in place. The diagram makes their levels "
                "visible: h1 names the whole page, and h2 names a section beneath it."
            ),
            "nesting": (
                "The editor keeps the section pair in view. The diagram shows why the "
                "heading and paragraph belong to that section – they sit between its "
                "opening and closing tags."
            ),
        }
        document_tree = {
            "n": "html",
            "c": [
                {"n": "head", "c": [{"n": "title"}]},
                {"n": "body", "c": [
                    {"n": "header", "c": [{"n": "h1"}]},
                    {"n": "main", "c": [
                        {"n": "section", "c": [{"n": "h2"}, {"n": "p"}]}
                    ]}
                ]}
            ]
        }
        concept_scenes = []
        for key, label, tokens in CONCEPT_ORDER:
            c = concept_by_key.get(key)
            if not c or not (c.get("definition") or "").strip():
                continue
            name = c["name"]
            raw_defn = c["definition"].strip()
            # Strip template boilerplate ("In this lesson X is treated as...")
            defn = re.sub(
                r"In this lesson,.*?learner must be able.*?$", "",
                raw_defn, flags=re.I | re.S).strip()
            defn = re.sub(
                r"This concept concerns.*?identify resources\.?", "",
                defn, flags=re.I | re.S).strip()
            defn = defn or raw_defn  # fall back if stripping removed everything
            if not defn or len(defn.split()) < 6:
                continue
            prompt = (c.get("instructor_prompt") or "").strip().strip('"').strip()
            # Show the complete small page in the editor. A fragment without
            # its parent elements makes nesting harder to understand.
            code_text = source
            lead, explanation, question, answer = walkthrough[key]
            sample, notice = example_snippets[key]
            if key == "doctype" and "DOCTYPE stands for" not in lead:
                lead = "DOCTYPE stands for Document Type Declaration. " + lead
            diagram_step = (
                dict(op="diagram", heading="Declaration selects browser mode",
                     diagram_type=["f", 220, ["<!DOCTYPE html>", "Standards mode"], "#38BDF8"],
                     labels=["<!DOCTYPE html>", "Browser uses standards mode"],
                     say=diagram_say[key])
                if key == "doctype" else
                dict(op="diagram", heading="How the page is nested",
                     diagram_type=["tr", 300, 40, document_tree, "#0F766E"],
                     labels=["DOCTYPE → html → head/body → section → heading/paragraph"],
                     say=diagram_say[key])
            )
            question_steps = (
                [
                    dict(op="recall", question=question, answer="", say=question),
                    dict(op="board", heading="The answer", values=[answer], say=answer),
                ]
                if key == "doctype" else
                [dict(op="board", heading=question, values=["Think first", answer],
                      say=question + " " + answer)]
            )
            actions = [
                dict(op="board", heading=label,
                     values=[defn, sample, notice], say=lead),
                dict(op="type", file="index.html", text=code_text, say=explanation),
                diagram_step,
                *question_steps,
            ]
            concept_scenes.append(checkpoint(
                f"Concept: {label}", actions, "explain",
                concept_visual_types.get(key, "html_tree"),
                concept_name=label,
            ))

        # ── Enrich thin workshop scenes ───────────────────────────────────────
        EXTRA_SAY = {
            "give the page a heading":
                "Before changing the first line, predict what the tree will look like "
                "once My Portfolio is a heading. Say the prediction out loud.",
            "start a standards-mode document":
                "Predict what the browser would do without the declaration, then add it "
                "and reload to compare. Write the prediction down first.",
            "separate the tab from the page":
                "Name one item that belongs in head and one that belongs in body before "
                "you type either line.",
            "read a paragraph element":
                "Point to the opening tag, the content, and the closing tag, and say "
                "which part of the element each one is.",
            "give about a heading level":
                "Say which level the About heading should be and why before switching "
                "the div. Level one names the whole page; level two names a section.",
            "predict the next paragraph":
                "Predict the parent of the new paragraph before inserting it, then "
                "verify it in Elements. Trust the tree if your prediction differs.",
            "find the misplaced heading":
                "Trace the parents first. The tree decides the fix, not the visual "
                "order alone. Evidence before edits is the core debugging habit.",
            "repair and verify the tree":
                "Expand the section in Elements and confirm both children are inside it. "
                "Then reload and confirm the reading order matches the repaired tree.",
            "build a notes section":
                f"Your deliverable: {deliverable_stmt}.",
        }
        for sc in workshop:
            if sc.visual.get("desktop_steps"):
                continue  # already word-rich
            extra = EXTRA_SAY.get(sc.title.strip().lower()) or \
                f"Keep the deliverable in view: {deliverable_stmt}."
            actions = sc.visual.get("actions") or []
            if len(actions) >= 2:
                say, code, sel = actions[-1]
                actions[-1] = (f"{say} {extra}", code, sel)
                sc.narration = " ".join(a[0] for a in actions)

        # ── Retrieval, mode-check, void-elements scenes ───────────────────────
        retrieval = checkpoint("Recall how the page opens", [
            dict(op="board", heading="Before editing",
                 values=["Example file: index.html", "Browser: the visible page",
                         "Elements: the parent-and-child tree"],
                 say="Which project file opens the page? Where can you inspect its "
                     "elements after the browser loads it?"),
            dict(op="board", heading="Check your prediction",
                 values=["Open: index.html", "Observe: the page in the browser",
                         "Verify: DevTools, then Elements"],
                 say="Open index.html from the project. The browser displays the "
                     "page. The Elements panel shows the tree the browser built."),
            dict(op="board", heading="From last lesson",
                 values=["L001: project folder and files",
                         "Today: valid page structure",
                         "Example: a page with head, body, header, main and section"],
                 say="Yesterday you created the project folder from the terminal. "
                     "Today you open index.html and give the page valid structure."),
        ], "orientation", "html_tree")

        prediction = checkpoint("Predict the document tree", [
            dict(op="recall",
                 question="Where will the h2 heading appear in the document tree if it stays between the section tags?",
                 answer="The h2 will be a child of section, beside the paragraph. Check the Elements panel to verify that parent-child relationship.",
                 say="Where will the h2 heading appear in the document tree if it stays between the section tags? The h2 will be a child of section, beside the paragraph. Check the Elements panel to verify that parent-child relationship."),
        ], "guided_practice", "recall")

        mode = checkpoint("Test the DOCTYPE prediction", [
            dict(op="type", file="index.html", text=source,
                 say="Look above the opening HTML tag. Predict how you could check "
                     "that the browser used standards mode even if the page looks unchanged."),
            dict(op="devtools", tab="Console",
                 lines=["document.compatMode", "+CSS1Compat"],
                 say="Inspect document.compatMode in the Console. CSS1Compat "
                     "confirms standards mode. The declaration selects a parsing mode; "
                     "the placement of the section tags determines which children belong to it."),
        ], "worked_example")

        void = checkpoint("Which tags wrap content?", [
            dict(op="type", file="index.html",
                 text='<p>My first website.</p>\n<meta charset="UTF-8">',
                 say="The paragraph has an opening tag, text, and a closing tag. "
                     "The element includes all three. The meta element is void – "
                     "its attribute is part of the opening tag and it has no closing tag."),
            dict(op="type", file="index.html",
                 text='<img src="images/profile.jpg" alt="Portrait of the site owner">',
                 say="The image element is also void. Predict which elements in your "
                     "page are void before checking the tree in Elements."),
        ], "explain")

        record = checkpoint("Record the debugging evidence", [
            dict(op="board", heading="Before the change",
                 values=["Observed: h2 is a child of main",
                         "Expected: h2 belongs to section",
                         "Evidence: Elements shows the parent relationship"],
                 say="Write down the observed parent and the expected parent. "
                     "The page can display About in both cases, so appearance alone "
                     "cannot establish the relationship."),
            dict(op="board", heading="After the change",
                 values=["Move the heading inside section",
                         "Inspect its parent",
                         "Check the paragraph and page heading",
                         "Record: one change, one retest, one regression check"],
                 say="Record one change. Move the heading inside section and inspect "
                     "its parent again. Verify the paragraph remains its sibling and "
                     "the page heading still appears. Save the evidence with your work."),
        ], "misconception", "html_tree")

        handoff = checkpoint("Independent build and evidence", [
            dict(op="board", heading="Build independently",
                 values=[pack.get("deliverable") or "Build a valid single-page document.",
                         "Start from L002_starter/index.html",
                         "Example target: header → main → section → heading + paragraph"],
                 say="Build a fresh single-page document with a header, main content, "
                     "sections, headings and paragraphs. Start from the lesson starter."),
            dict(op="board", heading="Show your evidence",
                 values=["Tab title and page heading",
                         "Section with heading and paragraph",
                         "Elements tree showing the parent relationship",
                         "Saved source and debugging record"],
                 say="Open the saved page. Show the title in the tab and the page "
                     "heading. In Elements, expand a section and explain why its "
                     "heading and paragraph are children of that section."),
        ], "recap", "html_tree", starter_asset="L002_starter/")

        # ── Spoken objectives scene ───────────────────────────────────────────
        workshop.insert(0, retrieval)
        for k, cs in enumerate(concept_scenes):
            workshop.insert(1 + k, cs)
        prediction_index = 1 + len(concept_scenes)
        workshop.insert(prediction_index, prediction)
        shift = len(concept_scenes) + 1
        workshop.insert(3 + shift, mode)
        workshop.insert(6 + shift, void)
        workshop.insert(-1, record)

        all_scenes = workshop[:-1] + workshop[-1:] + [handoff]

        plan = ScenePlan(topic, all_scenes, length="long")
        plan = ensure_video_intro(plan, title=title_str)
        from .lesson_with_intro import manuscript_opening
        return manuscript_opening(plan, pack)

    # ── Generic path ─────────────────────────────────────────────────────────
    scenes: list[Scene] = []
    scenes.extend(_build_hook(pack))
    scenes.extend(_build_concept_scenes(pack))
    scenes.extend(_build_demo_scenes(pack))
    scenes.extend(_build_guided_scenes(pack))
    scenes.extend(_build_debug_scenes(pack))
    scenes.extend(_build_recap_scenes(pack))

    plan = ScenePlan(topic, scenes, length="long")
    # Add short spoken bridges between authored scenes so the lesson sounds
    # like one patient teacher guiding the learner, not a list of labels.
    from .lesson_with_intro import add_scene_transitions
    return add_scene_transitions(plan)
