"""Public teaching-format contract for video generation.

The renderer has many historical switches.  This module gives the UI one
small, stable vocabulary while keeping those switches available to older
callers.  A treatment controls presentation, not the facts in the source.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


FORMAT_IDS = ("quick_text", "detailed_text", "visual_summary", "animated_explainer")
# Public video workflow: four teaching approaches. ``storyteller`` remains a
# legacy input alias and is routed to the connector/mapper approach so saved
# jobs and older API callers continue to work.
PERSONA_IDS = ("auto", "guide", "coach", "challenger", "mapper")
VISUAL_DETAIL_IDS = ("basic", "detailed")
THEME_IDS = ("auto", "light", "dark")


@dataclass(frozen=True)
class TeachingTreatment:
    id: str
    label: str
    planner_format: str
    planner_length: str
    presentation: str
    visual_detail: str
    allow_v41: bool
    default_persona: str
    theme: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


_TREATMENTS = {
    "quick_text": TeachingTreatment(
        "quick_text", "Quick Explanation", "brief", "short", "text",
        "basic", False, "guide", "auto",
    ),
    "detailed_text": TeachingTreatment(
        "detailed_text", "Detailed Text Lesson", "deep_dive", "default", "text",
        "detailed", False, "guide", "auto",
    ),
    "visual_summary": TeachingTreatment(
        "visual_summary", "Visual Summary", "brief", "short", "visual",
        "basic", False, "mapper", "auto",
    ),
    "animated_explainer": TeachingTreatment(
        "animated_explainer", "Animated Explainer", "deep_dive", "long", "animated",
        "detailed", True, "guide", "auto",
    ),
}


_FORMAT_ALIASES = {
    "quick": "quick_text", "short": "quick_text", "brief": "quick_text",
    "text": "detailed_text", "text_lesson": "detailed_text",
    "detailed": "detailed_text", "deep_dive": "animated_explainer",
    "visual": "visual_summary", "summary": "visual_summary",
    "animated": "animated_explainer", "explainer": "animated_explainer",
}


def normalize_format(value: str | None) -> str:
    key = str(value or "").strip().casefold()
    key = _FORMAT_ALIASES.get(key, key)
    if key not in FORMAT_IDS:
        raise ValueError("Choose Quick Text Lesson, Detailed Text Lesson, Visual Summary, or Animated Explainer.")
    return key


def normalize_persona(value: str | None) -> str:
    key = str(value or "auto").strip().casefold()
    if key in {"standard", "explain", "explainer", "teacher"}:
        key = "auto"
    if key == "challenge":
        key = "challenger"
    if key in {"connector", "connect", "connections", "story", "storyteller"}:
        key = "mapper"
    if key not in PERSONA_IDS:
        raise ValueError("Choose Recommended, Guide, Coach, Challenger, or Connector.")
    return key


def normalize_visual_detail(value: str | None) -> str:
    key = str(value or "").strip().casefold()
    if key in {"simple", "low", "standard"}:
        key = "basic"
    if key in {"rich", "high", "full"}:
        key = "detailed"
    if key not in VISUAL_DETAIL_IDS:
        raise ValueError("Visual detail must be Basic or Detailed.")
    return key


def normalize_theme(value: str | None) -> str:
    key = str(value or "auto").strip().casefold()
    if key in {"white", "white_theme", "light_theme"}:
        key = "light"
    if key in {"dark_theme", "night"}:
        key = "dark"
    if key not in THEME_IDS:
        raise ValueError("Theme must be Automatic, Light, or Dark.")
    return key


def resolve_treatment(
    teaching_format: str | None = None,
    *,
    explanation_depth: str | None = None,
    visual_detail: str | None = None,
    theme: str | None = None,
    legacy_format: str = "deep_dive",
    legacy_length: str = "default",
    legacy_quality: str = "standard",
) -> TeachingTreatment:
    """Resolve the new contract while preserving historical API callers."""
    if explanation_depth not in (None, "brief", "detailed"):
        raise ValueError("Explanation depth must be Brief or Detailed explainer.")
    if teaching_format:
        format_id = normalize_format(teaching_format)
    elif legacy_format == "brief" or legacy_length == "short":
        format_id = "quick_text"
    elif legacy_quality in {"standard", "cinematic"}:
        format_id = "animated_explainer"
    else:
        format_id = "detailed_text"
    base = _TREATMENTS[format_id]
    planner_format = base.planner_format
    planner_length = base.planner_length
    if explanation_depth == "brief":
        planner_format, planner_length = "brief", "short"
    elif explanation_depth == "detailed":
        planner_format, planner_length = "deep_dive", "long"
    resolved_visual_detail = normalize_visual_detail(visual_detail or base.visual_detail)
    return TeachingTreatment(
        id=base.id,
        label=base.label,
        planner_format=planner_format,
        planner_length=planner_length,
        presentation=base.presentation,
        visual_detail=resolved_visual_detail,
        allow_v41=base.allow_v41 and resolved_visual_detail != "basic",
        default_persona=base.default_persona,
        theme=normalize_theme(theme),
    )


def effective_persona(value: str | None, treatment: TeachingTreatment) -> str:
    """Return a concrete teacher profile for the narration compiler."""
    persona = normalize_persona(value)
    return treatment.default_persona if persona == "auto" else persona


__all__ = [
    "FORMAT_IDS", "PERSONA_IDS", "VISUAL_DETAIL_IDS", "THEME_IDS",
    "TeachingTreatment", "effective_persona", "normalize_format",
    "normalize_persona", "normalize_theme", "normalize_visual_detail",
    "resolve_treatment",
]
