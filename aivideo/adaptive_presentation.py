"""Deterministic visual and narration compiler for adaptive lessons.

This is the boundary between lesson evidence and presentation.  It is not a
content generator: every teaching claim remains in the scene's source text.
The compiler only chooses a safe visual grammar, a visual budget, animation
beats, and short learner-facing cues around that source text.

The important invariant is:

    source facts + presentation cues -> spoken script + visual contract

It never silently turns a missing equation, data set, procedure, or source
reference into an invented illustration.  When the evidence is insufficient,
the route is downgraded to a text board and a validation warning is emitted.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Any


_STOPWORDS = {
    "about", "after", "again", "also", "because", "before", "being", "between",
    "can", "could", "does", "from", "have", "here", "into", "just", "like",
    "more", "most", "only", "onto", "should", "some", "such", "than", "that",
    "their", "them", "then", "there", "these", "they", "this", "those", "through",
    "under", "using", "what", "when", "where", "which", "while", "with", "would",
    "your", "you", "will", "from", "one", "two", "first", "next", "last", "step",
    "the", "a", "an", "as", "at", "by", "for", "in", "of", "on", "or", "to",
    "and", "is", "are", "be", "it", "its", "title", "lesson",
    # Generic instructional verbs are not useful visual anchors by themselves.
    # Keep the cue on the lesson object (website, request, folder, command,
    # etc.) instead of producing anchors such as ``How`` or ``Try``.
    "how", "why", "try", "find", "create", "open", "build", "direct", "match",
    "check", "trace", "predict", "follow", "start", "use",
}

# "Sample text" is normal instructional wording (for example, reminding a
# learner to use sample data). Treat only explicit unfinished placeholders as
# defects so valid source narration does not get flagged.
_PLACEHOLDER_RE = re.compile(r"\b(?:todo|tbd|lorem ipsum|insert text|your text here)\b", re.I)


@dataclass(frozen=True)
class VisualContract:
    route: str
    budget: int
    grammar: str
    animation: str
    evidence: tuple[str, ...]
    beats: tuple[dict[str, Any], ...]
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["evidence"] = list(self.evidence)
        data["beats"] = [dict(beat) for beat in self.beats]
        return data


@dataclass(frozen=True)
class NarrationResult:
    text: str
    mode: str
    base_text: str
    added_cues: tuple[str, ...]
    source_terms: tuple[str, ...]
    warnings: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        for key in ("added_cues", "source_terms", "warnings"):
            data[key] = list(data[key])
        return data


def _style(learner: Any) -> str:
    return str(getattr(learner, "learning_style", "visual") or "visual")


def _teacher_id(teacher: Any) -> str:
    return str(getattr(teacher, "id", teacher or "guide") or "guide")


def _subject_id(profile: Any) -> str:
    return str(getattr(profile, "id", "general") or "general")


def _role(scene: Any) -> str:
    return str(getattr(scene, "teaching_role", "") or getattr(scene, "kind", "teaching") or "teaching")


def _sentences(text: str) -> list[str]:
    value = " ".join(str(text or "").split()).strip()
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", value) if part.strip()]


def _scene_text(scene: Any) -> str:
    visual = getattr(scene, "visual", {}) or {}
    parts: list[str] = []
    for value in (
        getattr(scene, "title", ""),
        getattr(scene, "narration", ""),
        getattr(scene, "takeaway", ""),
        getattr(scene, "source_excerpt", ""),
    ):
        if value:
            parts.append(str(value))
    for value in (getattr(scene, "bullets", []) or []):
        if value:
            parts.append(str(value))
    for key in ("labels", "items", "steps", "panels", "parts", "callouts", "code", "source_code", "output"):
        value = visual.get(key)
        if isinstance(value, (list, tuple)):
            parts.extend(str(item) for item in value if str(item).strip())
        elif value:
            parts.append(str(value))
    return " ".join(parts)


def _anchor_terms(scene: Any, limit: int = 3) -> list[str]:
    """Return source words suitable for a cue, preserving source spelling."""
    title = " ".join(str(getattr(scene, "title", "") or "").split()).strip(" .:?")
    title_words = re.findall(r"[A-Za-z][\w'-]{2,}", title)
    title_meaningful = [word for word in title_words if word.casefold() not in _STOPWORDS]
    generic_title = title.casefold() in {"title", "lesson", "scene", "opening"}
    if title and 1 <= len(title.split()) <= 7 and title_meaningful and not generic_title:
        return [title]
    text = _scene_text(scene)
    found: list[str] = []
    seen: set[str] = set()
    # Keep technical tokens, filenames, equations, and ordinary nouns.  Do
    # not use an LLM-like paraphrase here; these are copied source tokens.
    for token in re.findall(r"(?:[A-Za-z][\w./-]*\d[\w./-]*|[A-Za-z][\w'-]{2,})", text):
        normalized = token.casefold()
        if normalized in _STOPWORDS or normalized in seen:
            continue
        seen.add(normalized)
        found.append(token)
        if len(found) >= limit:
            break
    return found or ["the key idea"]


def _has_any(text: str, patterns: tuple[str, ...]) -> bool:
    return any(re.search(pattern, text, re.I) for pattern in patterns)


def _explicit_route(scene: Any) -> str | None:
    visual = getattr(scene, "visual", {}) or {}
    for key in ("visual_route", "presentation_mode", "adaptive_route"):
        value = str(visual.get(key) or "").strip().casefold()
        if value:
            return {
                "text": "text_board", "text_board": "text_board", "board": "text_board",
                "ui": "tool_surface", "tool": "tool_surface", "tool_surface": "tool_surface",
                "fact_grid": "fact_grid", "evidence_grid": "fact_grid",
                "diagram": "diagram", "illustration": "rich_illustration",
                "rich": "rich_illustration", "process": "process_flow",
                "timeline": "timeline", "equation": "equation_board",
                "practice": "practice", "source": "source_native",
            }.get(value, value)
    if visual.get("html_workshop") or visual.get("code") or visual.get("source_code"):
        return "tool_surface"
    return None


def _choose_route(scene: Any, profile: Any = None, contract: Any = None) -> tuple[str, str]:
    visual = getattr(scene, "visual", {}) or {}
    role = _role(scene).casefold()
    text = _scene_text(scene)
    lower = text.casefold()
    contract_layer = str(getattr(contract, "source_layer", "") or
                         (visual.get("presentation_contract") or {}).get("source_layer", ""))
    if (contract_layer in {"v118", "v68", "v41"} or contract_layer.startswith("general_")
            or visual.get("source_design")):
        return "source_native", "An exact supplied HTML scene is authoritative for this slot."
    explicit = _explicit_route(scene)
    if explicit:
        return explicit, "The scene explicitly selected this presentation route."
    if visual.get("facts"):
        return "fact_grid", "The source supplies several independent facts that fit a grouped evidence grid."
    if role in {"quiz", "knowledge_check", "flashcard", "practice", "guided_practice"}:
        return "practice", "The learner must act or retrieve before the answer is shown."
    if role in {"worked_example", "demonstration", "demo"}:
        return "worked_sequence", "The source contains an example that can be revealed as action and result."
    if role in {"misconception", "debug", "diagnosis"}:
        return "diagnostic_board", "The scene names a symptom and a corrective explanation."
    if role in {"recap", "summary", "review", "retrieval"}:
        return "recap", "The scene is a retrieval or compression point, not a new illustration."
    if role in {"hook", "title", "orientation"}:
        return "orientation", "The opening establishes the lesson frame and expected outcome."
    if _has_any(lower, (r"\b(?:equation|formula|solve|derivative|integral|matrix|fraction|=)\b", r"[0-9]\s*[+\-*/=]\s*[0-9]")):
        return "equation_board", "The source contains a mathematical expression or transformation."
    if _has_any(lower, (r"\b(?:graph|plot|axis|distribution|trend|percentage|percent|data set|dataset)\b",)):
        return "graph", "The source names a data or coordinate relationship."
    if _has_any(lower, (r"\b(?:compare|versus|difference|similar|unlike|both|whereas)\b",)):
        return "comparison", "The source explicitly contrasts two or more things."
    if _has_any(lower, (r"\b(?:first|then|next|finally|step|process|cycle|sequence|causes?|leads? to|flows?|converts?|absorbs?|enters?|produces?|releases?|passes? through|breaks? down|combines?|reacts? with|moves? through)\b",)):
        return "process_flow", "The source describes ordered change or causality."
    if _has_any(lower, (r"\b(?:browser|editor|console|terminal|interface|button|panel|html|css|javascript|python|sql|api|code)\b",)):
        return "tool_surface", "The source contains an identifiable software or instrument surface."
    presentation = contract or visual.get("presentation_contract") or {}
    if not isinstance(presentation, dict):
        presentation = getattr(presentation, "__dict__", {}) or {}
    profile_grammars = tuple(str(item).casefold() for item in
                             getattr(profile, "visual_grammars", ()) or ())
    detailed = str(presentation.get("visual_detail") or visual.get("visual_detail") or "detailed").casefold() == "detailed"
    relational_source = _has_any(lower, (
        r"\b(?:between|interacts? with|connected to|consists of|contains|part of|"
        r"moves? through|moves? between|blocks?|causes?|leads? to|forms?|transforms? into)\b",
    ))
    if (detailed and relational_source and profile
            and any("diagram" in item or "map" in item or "cycle" in item
                    for item in profile_grammars)):
        return "diagram", "The detailed treatment and subject grammar support a relationship diagram grounded in source terms."
    if profile and _subject_id(profile) in {"history", "civics_politics", "geography", "literature", "film_media"} and _has_any(lower, (r"\b(?:year|century|era|before|after|timeline|period|location|region)\b",)):
        return "timeline", "The subject profile and source wording support a grounded timeline."
    if len(_sentences(str(getattr(scene, "narration", "") or ""))) <= 2 and not getattr(scene, "bullets", None):
        return "text_board", "The source is short and does not require a relationship diagram."
    if profile and any("diagram" in str(item) or "map" in str(item) or "cycle" in str(item)
                       for item in getattr(profile, "visual_grammars", ())):
        return "diagram", "The subject profile supports a diagram, but the source still supplies its labels."
    return "text_board", "No grounded relationship or tool surface was found; use readable source text."


def _grammar(route: str, profile: Any = None) -> str:
    mapping = {
        "source_native": "source_scene",
        "text_board": "explanation_card",
        "orientation": "orientation",
        "practice": "check_and_feedback",
        "worked_sequence": "worked_example",
        "diagnostic_board": "cause_effect",
        "recap": "recap_card",
        "equation_board": "equation_steps",
        "graph": "graph",
        "comparison": "comparison",
        "process_flow": "process_flow",
        "tool_surface": "tool_surface",
        "timeline": "timeline",
        "diagram": "concept_map",
        "rich_illustration": "annotated_diagram",
        "fact_grid": "evidence_grid",
    }
    wanted = mapping.get(route, route)
    grammars = [str(item) for item in getattr(profile, "visual_grammars", ())] if profile else []
    if wanted in grammars:
        return wanted
    aliases = {
        "graph": ("graph", "graph_plotter", "data_table"),
        "comparison": ("comparison", "before_after"),
        "process_flow": ("process_flow", "process", "sequence", "process_board"),
        "equation_steps": ("equation_steps", "proof_board"),
        "tool_surface": ("code_editor", "browser_flow", "system_diagram"),
        "concept_map": ("concept_map", "system_diagram", "diagram", "diagram_board"),
        "timeline": ("timeline", "chronology"),
    }
    for candidate in aliases.get(wanted, ()):
        if candidate in grammars:
            return candidate
    return wanted


def _budget(route: str, learner: Any = None, teacher: Any = None) -> int:
    base = {
        "source_native": 2, "text_board": 0, "orientation": 1, "practice": 1,
        "worked_sequence": 2, "diagnostic_board": 2, "recap": 1,
        "equation_board": 1, "graph": 2, "comparison": 2, "process_flow": 2,
        "tool_surface": 2, "timeline": 2, "diagram": 2, "rich_illustration": 3,
        "fact_grid": 1,
    }.get(route, 1)
    style = _style(learner)
    if style == "auditory":
        base -= 1
    elif style == "reading_writing":
        base = min(base, 1)
    elif style == "visual" and route in {"diagram", "rich_illustration", "process_flow", "timeline"}:
        base += 1
    if getattr(getattr(teacher, "visual", None), "tokens", None):
        density = str(getattr(teacher.visual.tokens, "density", "medium"))
        if density == "low":
            base -= 1
        elif density == "high":
            base += 1
    return max(0, min(3, base))


def _beats(route: str, evidence: list[str]) -> tuple[dict[str, Any], ...]:
    first = evidence[0] if evidence else "source text"
    if route == "source_native":
        return ({"at": "source", "action": "play_authoritative_scene", "target": first},
                {"at": "cue", "action": "hold_for_spoken_explanation", "target": first})
    if route == "text_board":
        return ({"at": "start", "action": "show_title_and_source_text", "target": first},
                {"at": "hold", "action": "keep_text_readable", "target": first})
    if route == "tool_surface":
        return ({"at": "start", "action": "orient_to_source_tool", "target": first},
                {"at": "cue", "action": "highlight_source_control_or_token", "target": first},
                {"at": "result", "action": "hold_observed_result", "target": first})
    if route in {"worked_sequence", "practice"}:
        return ({"at": "prompt", "action": "show_task_or_input", "target": first},
                {"at": "pause", "action": "hold_for_prediction_or_try", "target": first},
                {"at": "reveal", "action": "show_source_result", "target": first})
    if route in {"equation_board", "graph", "comparison", "process_flow", "timeline", "diagram", "diagnostic_board", "rich_illustration", "fact_grid"}:
        return ({"at": "start", "action": "show_source_labels", "target": first},
                {"at": "cue", "action": "reveal_relation_or_change", "target": first},
                {"at": "hold", "action": "highlight_evidence", "target": first})
    return ({"at": "hold", "action": "keep_source_text_readable", "target": first},)


def compile_visual_contract(scene: Any, *, subject_profile: Any = None,
                            teacher: Any = None, learner: Any = None,
                            presentation_contract: Any = None) -> VisualContract:
    """Choose a safe, source-grounded route and attach it to ``scene``."""
    route, rationale = _choose_route(scene, subject_profile, presentation_contract)
    visual = getattr(scene, "visual", None)
    if not isinstance(visual, dict):
        visual = {}
        scene.visual = visual
    evidence = _anchor_terms(scene, 4)
    warnings: list[str] = []
    lower = _scene_text(scene).casefold()
    if route == "equation_board" and not re.search(r"(?:\d|[A-Za-z])\s*[+\-*/=]\s*(?:\d|[A-Za-z])", lower):
        route = "text_board"
        rationale = "The wording mentioned mathematics but supplied no expression; downgraded to source text."
        warnings.append("equation_route_without_expression")
    graph_fields = any((getattr(scene, "visual", {}) or {}).get(key)
                       for key in ("data", "points", "series", "values", "plot_data"))
    numeric_tokens = re.findall(r"(?<![A-Za-z])[-+]?\d+(?:\.\d+)?%?", _scene_text(scene))
    if route == "graph" and not (graph_fields or len(numeric_tokens) >= 2):
        route = "text_board"
        rationale = "The source supplied no graph values or series; downgraded to source text."
        warnings.append("graph_route_without_graph_evidence")
    grammar = _grammar(route, subject_profile)
    budget = _budget(route, learner, teacher)
    animation = {
        "source_native": "preserve_source_beats",
        "text_board": "quiet_reveal",
        "orientation": "gentle_orientation",
        "practice": "prompt_pause_reveal",
        "worked_sequence": "input_action_result",
        "diagnostic_board": "symptom_evidence_fix",
        "recap": "retrieval_hold",
        "equation_board": "write_transform_verify",
        "graph": "plot_then_highlight",
        "comparison": "left_right_compare",
        "process_flow": "stepwise_flow",
        "tool_surface": "tool_action_result",
        "timeline": "chronology_reveal",
        "diagram": "label_then_relation",
        "rich_illustration": "context_focus_evidence",
    }.get(route, "quiet_reveal")
    contract = VisualContract(route, budget, grammar, animation, tuple(evidence), _beats(route, evidence), rationale)
    visual["visual_design_contract"] = contract.to_dict()
    visual["adaptive_visual_route_detail"] = route
    visual["adaptive_visual_budget"] = budget
    visual["adaptive_animation_plan"] = [dict(beat) for beat in contract.beats]
    visual["adaptive_visual_rationale"] = rationale
    # desktop_lesson.py already has safe native fallbacks for these two
    # compiler routes.  Do not override authored/template/native designs.
    has_authored_visual = any(visual.get(key) for key in (
        "desktop_steps_authoritative", "design_lock", "template_id", "html_workshop",
        "design_id", "dz_design", "auto_design_id", "source_design",
    ))
    # Let the existing vetted design registry win before the adaptive fallback
    # route is exposed to desktop_lesson.py.  Otherwise a new whiteboard hint
    # could mask a registered equation, browser, code, or subject illustration.
    registered_design = False
    if not has_authored_visual:
        try:
            from .scene_visual_router import select_registered_design

            registered_design = bool(select_registered_design(scene))
        except Exception:
            registered_design = False
    visual["adaptive_authoring_eligible"] = bool(
        not has_authored_visual and not registered_design and route != "source_native"
    )
    if (not has_authored_visual and not registered_design and
            route not in {"text_board", "orientation", "recap", "source_native"}):
        visual["adaptive_visual_route"] = "tool" if route == "tool_surface" else "whiteboard"
    if route == "text_board" and not has_authored_visual:
        visual.setdefault("adaptive_background_simple", True)
    if route in {"diagram", "rich_illustration", "process_flow", "timeline", "comparison"}:
        visual.setdefault("adaptive_prefer_diagram", True)
    if route == "tool_surface":
        visual.setdefault("adaptive_prefer_live_code", bool(getattr(learner, "prefer_live_coding", False)))
    if warnings:
        visual["adaptive_visual_warnings"] = warnings
    return contract


def _cue(teacher: Any, learner: Any, route: str, role: str, anchors: list[str], scene: Any) -> list[str]:
    teacher_id = _teacher_id(teacher)
    style = _style(learner)
    anchor = anchors[0]
    base = str(getattr(scene, "narration", "") or "")
    already_prompts = bool(re.search(
        r"\b(?:predict|try it|your turn|pause here|press enter|type |run |what do you expect|before we)\b",
        base, re.I,
    ))
    cues: list[str] = []
    # Persona cues belong at teaching decision points, not at the start of
    # every scene. Guide voice and pacing are already applied by the teacher
    # profile; repeating a verbal "start with..." cue makes a full lesson
    # sound like separate prompts stitched together.
    if teacher_id == "challenger" and role in {"worked_example", "demonstration", "knowledge_check"} and not already_prompts:
        cues.append(f"Before we reveal the result, what do you expect to happen with {anchor}?")
    elif teacher_id == "coach" and role in {"practice", "guided_practice"} and not already_prompts:
        cues.append(f"Try {anchor} yourself first; then check the result against the example.")
    elif style == "kinesthetic" and role in {"practice", "guided_practice"} and not already_prompts:
        cues.append(f"Pause here and try {anchor} in your own project.")
    return cues[:1]


def _append_unique(base: str, additions: list[str]) -> str:
    existing = " ".join(_sentences(base)).casefold()
    result = []
    for addition in additions:
        clean = " ".join(str(addition or "").split()).strip()
        if not clean or clean.casefold() in existing:
            continue
        # Do not stack the same teaching cue on a resumed build.
        if any(clean.casefold() == item.casefold() for item in result):
            continue
        result.append(clean)
    return " ".join(result + ([base.strip()] if base.strip() else []))


def direct_narration(scene: Any, *, teacher: Any = None, learner: Any = None,
                     subject_profile: Any = None, presentation_contract: Any = None,
                     visual_contract: VisualContract | None = None) -> NarrationResult:
    """Create a setting-specific script without adding lesson facts."""
    base = " ".join(str(getattr(scene, "narration", "") or "").split()).strip()
    if not base:
        base = " ".join(str(getattr(scene, "title", "") or "").split()).strip()
    role = _role(scene).casefold()
    visual_contract = visual_contract or compile_visual_contract(
        scene, subject_profile=subject_profile, teacher=teacher, learner=learner,
        presentation_contract=presentation_contract,
    )
    route = visual_contract.route
    anchors = _anchor_terms(scene)
    cues = _cue(teacher, learner, route, role, anchors, scene)
    mode = {
        "text_board": "spoken_text_board",
        "orientation": "orientation_and_outcome",
        "source_native": "source_scene_guided",
        "tool_surface": "tool_action_observation",
        "worked_sequence": "predict_action_observe",
        "practice": "practice_pause_feedback",
        "diagnostic_board": "symptom_evidence_correction",
        "recap": "retrieval_summary",
        "equation_board": "symbol_step_verification",
        "graph": "data_relation_explanation",
        "comparison": "contrast_and_evidence",
        "process_flow": "ordered_cause_and_effect",
        "timeline": "time_and_change",
        "diagram": "label_and_relation",
        "rich_illustration": "context_and_evidence",
    }.get(route, "source_explanation")
    warnings: list[str] = []
    if _PLACEHOLDER_RE.search(base):
        warnings.append("placeholder_text_in_source_narration")
    text = _append_unique(base, cues) if (teacher is not None or learner is not None) else base
    result = NarrationResult(text, mode, base, tuple(cues), tuple(anchors), tuple(warnings))
    visual = getattr(scene, "visual", None)
    if not isinstance(visual, dict):
        visual = {}
        scene.visual = visual
    visual["narration_director"] = result.to_dict()
    visual["adaptive_narration_mode"] = mode
    visual["adaptive_narration_cues"] = list(cues)
    return result


def _sync_action_speech(scene: Any, result: NarrationResult) -> None:
    """Put the setting cue into the first action without duplicating source text."""
    visual = getattr(scene, "visual", {}) or {}
    steps = visual.get("desktop_steps")
    if not isinstance(steps, list) or not steps or not result.added_cues:
        return
    first = next((step for step in steps if isinstance(step, dict)), None)
    if not first:
        return
    cue = " ".join(result.added_cues)
    current = str(first.get("say") or "").strip()
    if cue.casefold() not in current.casefold():
        first["say"] = f"{cue} {current}".strip()
    try:
        current_width = int(float(first.get("w") or 0))
    except (TypeError, ValueError):
        current_width = 0
    first["w"] = max(current_width, 900 + int(len(first["say"].split()) * 360))


def apply_setting_narration(plan: Any, *, teacher: Any = None, learner: Any = None,
                            subject_profile: Any = None) -> dict[str, Any]:
    """Compile all scenes after final action generation and return a QA report."""
    report: dict[str, Any] = {"version": "1.0", "scenes": [], "errors": [], "warnings": []}
    for index, scene in enumerate(getattr(plan, "scenes", []) or [], 1):
        visual = getattr(scene, "visual", {}) or {}
        contract = (visual.get("presentation_contract") or {})
        compiled = compile_visual_contract(
            scene, subject_profile=subject_profile, teacher=teacher, learner=learner,
            presentation_contract=contract,
        )
        result = direct_narration(
            scene, teacher=teacher, learner=learner, subject_profile=subject_profile,
            presentation_contract=contract, visual_contract=compiled,
        )
        scene.narration = result.text
        _sync_action_speech(scene, result)
        scene.visual["adaptive_narration_variant"] = result.mode
        item = {
            "scene": index, "title": getattr(scene, "title", ""),
            "role": _role(scene), "route": compiled.route,
            "budget": compiled.budget, "grammar": compiled.grammar,
            "animation": compiled.animation, "mode": result.mode,
            "source_layer": contract.get("source_layer", "v28"),
            "added_cues": list(result.added_cues),
            "source_terms": list(result.source_terms),
            "warnings": list(result.warnings) + list(visual.get("adaptive_visual_warnings", [])),
        }
        report["scenes"].append(item)
        report["warnings"].extend(f"scene {index}: {warning}" for warning in item["warnings"])
    report["scene_count"] = len(report["scenes"])
    return report


def validate_presentation(plan: Any, *, subject_profile: Any = None) -> dict[str, Any]:
    """Validate route/evidence/narration agreement before audio generation."""
    errors: list[str] = []
    warnings: list[str] = []
    scenes: list[dict[str, Any]] = []
    for index, scene in enumerate(getattr(plan, "scenes", []) or [], 1):
        visual = getattr(scene, "visual", {}) or {}
        contract = visual.get("visual_design_contract") or {}
        route = str(contract.get("route") or "text_board")
        narration = str(getattr(scene, "narration", "") or "").strip()
        director = visual.get("narration_director") or {}
        base = str(director.get("base_text") or "").strip()
        item_errors: list[str] = []
        item_warnings: list[str] = []
        if not narration:
            item_errors.append("empty_narration")
        if _PLACEHOLDER_RE.search(narration):
            item_errors.append("placeholder_narration")
        if base and base.casefold() not in narration.casefold():
            item_errors.append("source_narration_not_preserved")
        if route == "source_native" and not visual.get("source_design"):
            item_errors.append("source_native_route_without_source_design")
        if route == "equation_board" and not re.search(r"(?:\d|[A-Za-z])\s*[+\-*/=]\s*(?:\d|[A-Za-z])", _scene_text(scene)):
            item_errors.append("equation_route_without_expression")
        graph_fields = any((getattr(scene, "visual", {}) or {}).get(key)
                           for key in ("data", "points", "series", "values", "plot_data"))
        numeric_tokens = re.findall(r"(?<![A-Za-z])[-+]?\d+(?:\.\d+)?%?", _scene_text(scene))
        if route == "graph" and not (graph_fields or len(numeric_tokens) >= 2):
            item_errors.append("graph_route_without_source_evidence")
        if route == "text_board" and re.search(r"\b(?:watch the highlighted|follow the diagram|look at the graph)\b", narration, re.I):
            item_errors.append("visual_cue_does_not_match_text_route")
        if getattr(subject_profile, "safety", "standard") == "high_stakes":
            refs = list(getattr(scene, "citations", []) or []) + list(getattr(scene, "source_refs", []) or [])
            if not refs and not getattr(scene, "source_excerpt", ""):
                # A high-stakes scene may still render in normal review mode,
                # but strict production must stop until its evidence is
                # attached.  This is a hard grounding gate, not a visual
                # preference.
                item_errors.append("high_stakes_scene_without_source_reference")
        item = {"scene": index, "title": getattr(scene, "title", ""),
                "route": route, "errors": item_errors, "warnings": item_warnings}
        scenes.append(item)
        errors.extend(f"scene {index}: {error}" for error in item_errors)
        warnings.extend(f"scene {index}: {warning}" for warning in item_warnings)
    return {"version": "1.0", "passed": not errors, "errors": errors,
            "warnings": warnings, "scenes": scenes}


__all__ = [
    "NarrationResult", "VisualContract", "apply_setting_narration",
    "compile_visual_contract", "direct_narration", "validate_presentation",
]
