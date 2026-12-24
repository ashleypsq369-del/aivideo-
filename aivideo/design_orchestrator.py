"""Resolve the supplied design layers into one adaptive scene contract.

The project has three complementary design systems, not three competing
lesson sources:

``v68``
    A hand-built scene override.  It wins when the exact lesson/scene exists.
``general_subject_v26`` / ``general_basic_v26``
    The reusable subject-custom and basic scene/type/theme players.  They
    supply repeatable scenes when a bespoke override is absent.
``v28``
    The production animation and template runtime.  It supplies the adaptive
    presentation envelope for both source layers and is the safe fallback for
    a scene that has no supplied HTML frame.

This module is deliberately content conservative. It chooses a visual
route, density, motion profile, and narration *shape* from the teacher and
learner settings, but it does not invent lesson facts or copy a similar source
scene into the current lesson.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Any

from .source_design_bridge import source_scene_for_scene
from .v28_designs import resolve_scene_template
from .design_registry import resolve_scene_design


@dataclass(frozen=True)
class PresentationContract:
    lesson_id: str
    scene_number: int | None
    source_layer: str
    source_scene_id: str | None
    source_player: str | None
    source_title: str | None
    source_path: str | None
    v28_template: str | None
    v28_design: str | None
    visual_density: str
    illustration_level: str
    animation_profile: str
    narration_variant: str
    pace_scale: float
    hold_scale: float
    emphasis: str
    rationale: str
    teaching_format: str = "animated_explainer"
    visual_detail: str = "detailed"
    theme: str = "auto"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _style(learner: Any) -> str:
    return str(getattr(learner, "learning_style", "visual") or "visual")


def _teacher_id(teacher: Any) -> str:
    return str(getattr(teacher, "id", teacher or "guide") or "guide")


def _scene_number(scene: Any, fallback: int | None = None) -> int | None:
    visual = getattr(scene, "visual", {}) or {}
    for key in ("source_scene_number", "scene_number", "lesson_scene_number"):
        try:
            if visual.get(key) is not None:
                return int(visual[key])
        except (TypeError, ValueError):
            pass
    for ref in getattr(scene, "source_refs", []) or []:
        match = re.search(r"\bS(\d{2})\b", str(ref), re.I)
        if match:
            return int(match.group(1))
    return fallback


def _density(teacher: Any, learner: Any, visual_detail: str = "detailed") -> str:
    if visual_detail == "basic":
        return "balanced"
    style = _style(learner)
    teacher_density = str(getattr(getattr(teacher, "visual", None), "tokens", None)
                          and getattr(teacher.visual.tokens, "density", "medium")
                          or "medium")
    if style == "auditory":
        return "sparse"
    if style == "reading_writing":
        return "dense"
    if style == "visual":
        return "rich" if teacher_density in {"medium", "high"} else "balanced"
    return "balanced"


def _illustration_level(teacher: Any, learner: Any, source_layer: str,
                       visual_detail: str = "detailed") -> str:
    if visual_detail == "basic":
        return "basic_anchor"
    style = _style(learner)
    if style == "visual":
        return "rich"
    if style == "reading_writing":
        return "annotated"
    if style == "kinesthetic":
        return "supporting_tool_state"
    # Auditory learners still need an anchor; avoid filling the frame with
    # decorative motion that competes with the voice.
    return "supporting_anchor" if source_layer != "v28" else "minimal_anchor"


def _animation(source_layer: str, teacher: Any, learner: Any) -> tuple[str, float, float]:
    style = _style(learner)
    teacher_motion = getattr(getattr(teacher, "visual", None), "motion", None)
    speed = float(getattr(teacher_motion, "speed_scale", 1.0) or 1.0)
    hold = float(getattr(teacher_motion, "hold_scale", 1.0) or 1.0)
    if style == "auditory":
        return "steady_cue_reveal", round(min(speed, 1.0), 2), round(max(hold, 1.15), 2)
    if style == "reading_writing":
        return "quiet_annotated_reveal", 0.7, round(max(hold, 1.1), 2)
    if style == "kinesthetic":
        return "action_then_result", round(max(speed, 1.0), 2), round(max(hold, 1.0), 2)
    if source_layer in {"v118", "v68", "v41"}:
        return "live_action_cue_matched", round(speed, 2), round(hold, 2)
    if source_layer.startswith("general_"):
        return "guided_reveal_cue_matched", round(speed, 2), round(hold, 2)
    return "v28_adaptive_reveal", round(speed, 2), round(hold, 2)


def _narration_variant(teacher: Any, learner: Any, source_layer: str) -> str:
    teacher_id = _teacher_id(teacher)
    style = _style(learner)
    if teacher_id == "challenger":
        lead = "predict_then_reveal"
    elif teacher_id == "mapper":
        lead = "connect_to_the_map"
    elif teacher_id == "coach":
        lead = "key_point_then_recall"
    elif teacher_id == "storyteller":
        lead = "context_then_concept"
    else:
        lead = "small_steps_and_checkins"
    tail = {
        "visual": "name_the_highlighted_change",
        "auditory": "verbalise_the_cause_and_result",
        "kinesthetic": "prompt_a_try_before_continuing",
        "reading_writing": "pair_voiceover_with_on_screen_annotations",
    }.get(style, "match_voice_to_visual_cues")
    source = {
        "v118": "preserve_custom_scene_beats",
        "v68": "preserve_legacy_scene_beats",
        "v41": "preserve_custom_scene_beats",
        "general_subject_v26": "preserve_subject_custom_scene_beats",
        "general_basic_v26": "preserve_basic_reusable_scene_beats",
        "general_v26.1": "preserve_legacy_reusable_scene_beats",
        "v28": "compose_from_source_and_template_contract",
    }.get(source_layer, "preserve_source_facts")
    return f"{lead}; {tail}; {source}"


def resolve_presentation(
    scene: Any,
    lesson_id: str,
    *,
    teacher: Any = None,
    learner: Any = None,
    scene_number: int | None = None,
    prefer_runtime: bool = False,
    teaching_format: str = "animated_explainer",
    visual_detail: str = "detailed",
    theme: str = "auto",
    allow_v41: bool = True,
) -> PresentationContract:
    """Resolve source precedence and adaptive presentation for one scene.

    An explicit source scene ID is authoritative.  A scene number is accepted
    for authored curriculum/source-player slots (the frame-review builder uses
    it); ordinary generated scenes remain on v28 unless they carry an exact
    source reference.
    """
    lesson_id = str(lesson_id or "").upper()
    number = _scene_number(scene, scene_number)
    source = source_scene_for_scene(
        scene, lesson_id, prefer_runtime=prefer_runtime,
        visual_detail=visual_detail, allow_v41=allow_v41,
    )
    from .source_design_bridge import public_player_name

    source_layer = public_player_name(source.player, source.path) if source else "v28"
    source_id = source.scene_id if source else None
    template, _ = resolve_scene_template(scene)
    named, _ = resolve_scene_design(scene)
    animation, pace, hold = _animation(source_layer, teacher, learner)
    density = _density(teacher, learner, visual_detail)
    illustration = _illustration_level(teacher, learner, source_layer, visual_detail)
    rationale = {
        "v118": "Exact custom v118 scene override; narration timing, pacing, and emphasis follow its authored beats.",
        "v68": "Legacy v68 scene override; narration timing, pacing, and emphasis follow its authored beats.",
        "v41": "Legacy exact custom scene override; v28 adapts narration timing, pacing, and emphasis around its authored beats.",
        "general_subject_v26": "No custom v68 override; reuse the subject-custom general scene/type/theme player.",
        "general_basic_v26": "No higher-precedence source; reuse the basic general scene/type player.",
        "general_v26.1": "No custom v68 override for this scene; reuse the general player scene/type/theme.",
        "v28": "No exact supplied HTML scene; render from the v28 animated library and subject contract.",
    }[source_layer]
    return PresentationContract(
        lesson_id=lesson_id,
        scene_number=number,
        source_layer=source_layer,
        source_scene_id=source_id,
        source_player=source_layer if source else None,
        source_title=source.title if source else None,
        source_path=source.path if source else None,
        v28_template=template,
        v28_design=named,
        visual_density=density,
        illustration_level=illustration,
        animation_profile=animation,
        narration_variant=_narration_variant(teacher, learner, source_layer),
        pace_scale=pace,
        hold_scale=hold,
        emphasis=("source-native" if source else "subject-native")
        + ":" + ("visual" if _style(learner) == "visual" else _style(learner)),
        rationale=rationale,
        teaching_format=teaching_format,
        visual_detail=visual_detail,
        theme=theme,
    )


def narration_for_setting(text: str, *, teacher: Any = None, learner: Any = None,
                          source_layer: str = "v28") -> str:
    """Compatibility wrapper for the source-grounded narration director.

    Older callers only provide text, so this creates a lightweight scene.  It
    deliberately does not use the old generic prefix/suffix pair; the route
    and cue are selected from the actual words in ``text`` and the source
    layer.
    """
    from .adaptive_presentation import direct_narration
    from .models import Scene

    value = str(text or "").strip()
    if not value:
        return value
    # Leave the title empty so cue anchors are extracted from the supplied
    # narration rather than from a synthetic label.
    scene = Scene("teaching", "", narration=value)
    scene.visual["presentation_contract"] = {"source_layer": source_layer}
    return direct_narration(
        scene, teacher=teacher, learner=learner,
        presentation_contract=scene.visual["presentation_contract"],
    ).text


def stamp_presentation(
    plan: Any,
    lesson_id: str,
    *,
    teacher: Any = None,
    learner: Any = None,
    rewrite_narration: bool = False,
    map_by_position: bool = False,
    prefer_runtime: bool = False,
    subject_profile: Any = None,
    teaching_format: str = "animated_explainer",
    visual_detail: str = "detailed",
    theme: str = "auto",
    allow_v41: bool = True,
) -> list[dict[str, Any]]:
    """Stamp presentation contracts onto a plan and optionally vary narration."""
    contracts: list[dict[str, Any]] = []
    for index, scene in enumerate(getattr(plan, "scenes", []) or [], 1):
        contract = resolve_presentation(scene, lesson_id, teacher=teacher,
                                        learner=learner,
                                        scene_number=index if map_by_position else None,
                                        prefer_runtime=prefer_runtime,
                                        teaching_format=teaching_format,
                                        visual_detail=visual_detail,
                                        theme=theme,
                                        allow_v41=allow_v41)
        from .adaptive_presentation import compile_visual_contract, direct_narration

        visual_contract = compile_visual_contract(
            scene, subject_profile=subject_profile, teacher=teacher,
            learner=learner, presentation_contract=contract,
        )
        contract_data = contract.to_dict()
        contract_data.update({
            "visual_route": visual_contract.route,
            "visual_budget": visual_contract.budget,
            "visual_grammar": visual_contract.grammar,
            "visual_animation": visual_contract.animation,
            "visual_rationale": visual_contract.rationale,
            "narration_strategy": (
                f"{_teacher_id(teacher)}:{_style(learner)}:"
                f"{visual_contract.route}"
            ),
        })
        scene.visual["presentation_contract"] = contract_data
        if contract.source_scene_id:
            scene.visual.setdefault("source_design", {
                "lesson_id": lesson_id,
                "scene_id": contract.source_scene_id,
                "player": contract.source_player,
                "source_path": contract.source_path,
                "source_title": contract.source_title,
                "native": False,
            })
            scene.visual["source_design"].setdefault("source_narration", "")
        scene.visual["source_layer"] = contract.source_layer
        scene.visual["adaptive_visual_density"] = contract.visual_density
        scene.visual["adaptive_illustration_level"] = contract.illustration_level
        scene.visual["adaptive_animation_profile"] = contract.animation_profile
        scene.visual["adaptive_narration_variant"] = visual_contract.animation
        scene.visual["teaching_format"] = teaching_format
        scene.visual["visual_detail"] = visual_detail
        scene.visual["theme"] = theme
        if rewrite_narration and (teacher is not None or learner is not None):
            scene.narration = direct_narration(
                scene, teacher=teacher, learner=learner,
                subject_profile=subject_profile,
                presentation_contract=contract,
                visual_contract=visual_contract,
            ).text
        contracts.append(contract_data)
    return contracts


__all__ = [
    "PresentationContract", "narration_for_setting", "resolve_presentation",
    "stamp_presentation",
]
