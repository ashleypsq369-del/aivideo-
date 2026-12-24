"""Select a subject-specific visual when a scene would otherwise be generic.

Only registered designs with a specific subject phrase in the scene heading
are selected. Authored editor, browser, terminal, DevTools, SVG, and
named-template demonstrations stay authoritative.
"""

from __future__ import annotations

import re
from typing import Any


_ROLE_ALIASES = {
    "explain": "explain",
    "worked_example": "worked_example",
    "guided_practice": "guided_practice",
    "misconception": "debug",
    "debug": "debug",
}
_CONCRETE_KEYS = {
    "br", "dt", "tm", "vs", "xw", "svg", "hero", "tpl", "design",
    "dz", "html_workshop", "menuPhase", "run", "code", "editor", "bd",
    "design_id", "template_id", "v28_template", "design_template",
    "diagram", "diagram_type",
}
_GENERIC_OPS = {"board", "recall", "question", "card"}
_CONCRETE_WINDOWS = {"br", "dt", "tm", "vs", "xw", "dz", "svg", "tpl"}
_NONVISUAL_STEP_KEYS = {
    "say", "show", "wps", "w", "pause", "pr", "tick", "reveal",
    "caption", "guide", "cue",
}


def is_generic_card_plan(steps: Any) -> bool:
    """Whether a scene plan contains only ordinary lesson-board cards.

    Speech-only continuation beats and card reveal controls do not make the
    scene visually specific. Editor, browser, terminal, diagram, named
    template, and custom-design actions do.
    """
    if not isinstance(steps, list) or not steps:
        return False
    has_card = False
    for step in steps:
        if not isinstance(step, dict):
            return False
        if _CONCRETE_KEYS.intersection(step):
            return False
        op = str(step.get("op") or "").casefold()
        if op:
            if op in _GENERIC_OPS:
                has_card = True
                continue
            return False
        window = str(step.get("win") or "").casefold()
        if window in _CONCRETE_WINDOWS:
            return False
        if window == "lb" and isinstance(step.get("card"), dict):
            has_card = True
            continue
        # These beats alter or hold the current card without introducing a
        # new visual. Ignore them when deciding whether the plan is generic.
        if not window and set(step).issubset(_NONVISUAL_STEP_KEYS):
            continue
        return False
    return has_card
_GENERIC_SUBJECTS = {
    # These words describe many unrelated lessons. They must not select a
    # subject illustration on their own, even when they occur in a filename,
    # an example, or a long narration.
    "find", "main", "element", "elements", "value", "values", "type", "types",
    "build", "state", "network", "input", "output", "tree", "source", "project",
    "file", "files", "folder", "folders", "path", "code", "query", "table",
    "line", "class", "method", "methods", "property", "properties", "work",
    "safe", "title", "head", "body", "html", "css", "javascript", "python",
    "sql", "git", "browser", "server", "client", "terminal", "editor", "website",
    "page", "lesson", "debug", "debugging", "definition", "question", "concept",
    "structure", "tag", "data", "request", "response", "api", "command", "run",
    "review", "branch", "security", "test", "tests", "environment", "dependency",
    "module", "layer", "change", "example", "feature", "component", "loading", "error",
    "viewport", "file path", "web page", "page structure",
}

_SPECIFIC_SINGLE_SUBJECTS = {
    # Exact, standalone names that still identify a particular technical
    # concept. Keep this list intentionally small; broad languages/tools are
    # handled by multi-word subject phrases instead.
    "fastapi", "react", "docker", "flexbox", "grid", "queryselector", "dom",
    "async", "await", "promise", "jwt", "postgresql", "sqlite", "dns",
    "doctype",
}


def _phrase_count(text: str, phrase: str) -> int:
    phrase = str(phrase or "").strip().casefold()
    if not phrase:
        return 0
    tokens = re.findall(r"[a-z0-9]+", phrase)
    if not tokens:
        return 0
    # Allow punctuation between the same subject words (for example,
    # "html, head and body") while still requiring the full named phrase.
    pattern = r"[\W_]+".join(re.escape(token) for token in tokens)
    # A dot, slash, or hyphen is part of common code/path tokens. In
    # particular, "html" in "index.html" is not evidence for an HTML lesson.
    return len(re.findall(r"(?<![\w./-])" + pattern + r"(?![\w./-])", text.casefold()))


def lesson_id_for_scene(scene: Any) -> str:
    visual = getattr(scene, "visual", {}) or {}
    for key in ("lesson_id", "lesson_code", "code"):
        match = re.search(r"\bL\d{3}\b", str(visual.get(key) or ""), re.I)
        if match:
            return match.group(0).upper()
    refs = " ".join(str(ref) for ref in (getattr(scene, "source_refs", []) or []))
    match = re.search(r"\bL\d{3}\b", refs, re.I)
    return match.group(0).upper() if match else ""


def _has_concrete_visual(scene: Any) -> bool:
    visual = getattr(scene, "visual", {}) or {}
    auto_id = visual.get("auto_design_id")
    explicit_keys = (
        "template_id", "v28_template", "design_template", "design_lock",
        "skip_design", "html_workshop", "custom_visual",
    )
    if any(visual.get(key) for key in explicit_keys):
        return True
    if any(visual.get(key) and not (auto_id and visual.get(key) == auto_id)
           for key in ("design_id", "dz_design")):
        return True
    # An automatically assigned design must be rechecked against the scene's
    # title and lesson each time. Its cached steps are not authored evidence.
    if auto_id:
        return False

    steps = visual.get("desktop_steps") or []
    if steps and not is_generic_card_plan(steps):
        return True

    # visual_type describes a topic or teaching activity (for example,
    # `demo`, `html_tree`, or `comparison`); it does not say what is actually
    # on screen. Treat only the authored, renderable payload above as visual
    # evidence. Exact scene-title matching below can then improve stale
    # card-only plans, while unmatched scenes retain their authored cards.
    for step in steps:
        if not isinstance(step, dict):
            return True
        if _CONCRETE_KEYS.intersection(step):
            return True
        if str(step.get("win") or "").casefold() in _CONCRETE_WINDOWS:
            return True
        op = str(step.get("op") or "").casefold()
        if op and op not in _GENERIC_OPS:
            return True
    return False


def select_registered_design(scene: Any) -> str | None:
    """Return a vetted design ID for a generic or absent scene visual."""
    if _has_concrete_visual(scene):
        return None
    visual = getattr(scene, "visual", {}) or {}
    role = _ROLE_ALIASES.get(str(
        getattr(scene, "teaching_role", "") or visual.get("teaching_role", "")
    ))
    if not role:
        return None
    from .design_registry import DESIGNS, canonical_design_id

    visual = getattr(scene, "visual", {}) or {}
    title = " ".join(str(value or "") for value in (
        getattr(scene, "title", ""), visual.get("concept_name"),
        visual.get("lesson_concept"),
    )).casefold()
    # Commands and terminal actions must remain visible as terminal work.
    # A concept diagram cannot stand in for the command the learner is asked
    # to run.
    command_fields = (
        visual.get("terminal_command"), visual.get("command"),
        visual.get("commands"), visual.get("terminal_run"),
    )
    title_text = str(getattr(scene, "title", "") or "")
    if any(command_fields) or re.match(r"\s*(?:command|terminal|run)\s*:", title_text, re.I):
        return None

    # Route against the whole vetted library. Lesson lists are useful editorial
    # hints, but they used to make a correct visual unavailable to a new lesson
    # (or an uploaded manuscript with a different lesson ID). The curated
    # multiword phrases below are the authority; ambiguous ties are rejected.
    candidates = list(DESIGNS.items())

    ranked: list[tuple[int, str]] = []
    for design_id, metadata in candidates:
        if role not in metadata.get("roles", []):
            continue
        # The library's general search subjects include broad words such as
        # "server", "file", and "state". Routing must use its curated exact
        # phrases; older records without that field get only multi-word
        # subjects as a conservative fallback.
        route_phrases = metadata.get("routing_phrases")
        if not isinstance(route_phrases, list):
            route_phrases = []
        # The registry also carries multiword subject aliases for search and
        # authoring. They are precise enough for title-only matching and let
        # newer manuscripts use the library's existing design without adding
        # lesson-ID-specific routing. Single broad nouns remain excluded.
        route_phrases = list(route_phrases) + [
            value for value in metadata.get("subjects", [])
            if len(str(value).strip().split()) > 1
        ]
        strong = [str(value).strip().casefold() for value in route_phrases
                  if str(value).strip()]
        title_hits = sum(min(3, _phrase_count(title, value)) for value in strong)
        name = str(metadata.get("name", "")).casefold()
        # Use full multi-word design names and distinctive subject phrases.
        # Generic single words from names ("server", "tree", "state") never
        # route a design. Narration is deliberately excluded: it often refers
        # to earlier or later scenes and caused visual bleed between topics.
        name_hit = _phrase_count(title, name) if name else 0
        if not title_hits and not name_hit:
            continue
        phrase_score = sum(
            min(3, _phrase_count(title, subject)) * (10 + 2 * len(subject.split()))
            for subject in strong
        )
        score = phrase_score + (40 if name_hit else 0)
        ranked.append((score, design_id))

    if not ranked:
        return None
    ranked.sort(reverse=True)
    best = ranked[0]
    if len(ranked) > 1 and ranked[1][0] == best[0]:
        return None
    return best[1]


def auto_design_steps(scene: Any) -> list[dict] | None:
    """Build and store a matching bespoke scene design."""
    visual = getattr(scene, "visual", None)
    if visual is None:
        scene.visual = visual = {}
    design_id = select_registered_design(scene)
    if not design_id:
        # Remove only the artifacts this router created. This is important
        # when a scene object is revised or reused after its title changes.
        old_auto_id = visual.pop("auto_design_id", None)
        if old_auto_id:
            original = visual.pop("_auto_design_original", {})
            for key in ("design_id", "dz_design", "desktop_steps"):
                if key in original:
                    visual[key] = original[key]
                elif visual.get(key) == old_auto_id or key == "desktop_steps":
                    visual.pop(key, None)
        return None
    if visual.get("auto_design_id") == design_id and visual.get("desktop_steps"):
        return visual["desktop_steps"]
    from .dz_designs import steps_for_design
    steps = steps_for_design(design_id, scene=scene)
    if not steps or not any((step.get("design") or {}).get("frag") for step in steps):
        old_auto_id = visual.pop("auto_design_id", None)
        if old_auto_id:
            original = visual.pop("_auto_design_original", {})
            for key in ("design_id", "dz_design", "desktop_steps"):
                if key in original:
                    visual[key] = original[key]
                elif visual.get(key) == old_auto_id or key == "desktop_steps":
                    visual.pop(key, None)
        return None
    if not visual.get("auto_design_id"):
        # Preserve generic authored actions in case a scene is later edited
        # and no registered visual remains a sound match.
        visual["_auto_design_original"] = {
            key: visual[key] for key in ("design_id", "dz_design", "desktop_steps")
            if key in visual
        }
    else:
        original = visual.get("_auto_design_original", {})
        for key in ("design_id", "dz_design", "desktop_steps"):
            if key in original:
                visual[key] = original[key]
            elif key in {"design_id", "dz_design"} and visual.get(key) == visual.get("auto_design_id"):
                visual.pop(key, None)
        # steps_for_design reads scene data but does not need the old rendered
        # steps; replace them only after the new design has been built.
    visual["design_id"] = design_id
    visual["auto_design_id"] = design_id
    visual["desktop_steps"] = steps
    return steps


__all__ = [
    "auto_design_steps", "is_generic_card_plan", "lesson_id_for_scene",
    "select_registered_design",
]
