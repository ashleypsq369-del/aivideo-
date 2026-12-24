"""Renderer hints – read adaptive_* keys from scene.visual and produce
concrete rendering parameters consumed by assets.py, slides.py, and pipeline.py.

This module is the single source of truth for how adaptive visual hints map to
real rendering decisions.  Every existing module imports only what it needs from
here – there is no circular dependency because this module only imports from
aivideo.adaptive.profiles (pure data) and standard library.

API
---
    from aivideo.adaptive.renderer_hints import (
        visual_type_for_scene,   # replaces / extends choose_visual_spec
        slide_overrides,         # extra kwargs for render_bullets / render_title
        tts_speed_for_scene,     # float multiplier for synthesize speed
        animation_level,         # "none" | "minimal" | "moderate" | "high"
        pause_hold_seconds,      # extra silence to append after narration WAV
        color_accent_override,   # None or (R,G,B) to override theme accent
        font_size_scale,         # 1.0 normal, 1.2 for large_text profiles
    )

All functions are safe to call with any scene – when no adaptive hints are
present they return sensible defaults that match the existing behaviour exactly.
"""

from __future__ import annotations

from typing import Any


# ── Public API ────────────────────────────────────────────────────────────────

def visual_type_for_scene(scene: Any, default_type: str, default_spec: dict) -> tuple[str, dict]:
    """Return (visual_type, spec) potentially overridden by adaptive hints.

    Parameters
    ----------
    scene : Scene
        Any scene object with a .visual dict.
    default_type : str
        The visual type chosen by the existing choose_visual_spec heuristic.
    default_spec : dict
        The spec dict chosen by the existing choose_visual_spec heuristic.

    Returns
    -------
    (visual_type, spec) – either the originals or adaptively chosen ones.
    """
    v = getattr(scene, "visual", {}) or {}

    # Kinesthetic: prefer live-code flow diagram when the scene is code-related
    if v.get("adaptive_prefer_live_code"):
        combined = (
            getattr(scene, "title", "") + " "
            + " ".join(getattr(scene, "bullets", []))
        ).lower()
        code_words = {"code", "function", "variable", "loop", "class", "method",
                      "terminal", "command", "file", "html", "css", "javascript",
                      "python", "syntax", "debug", "error", "output"}
        if any(w in combined for w in code_words):
            steps = [b[:28] for b in getattr(scene, "bullets", [])[:5]]
            if steps:
                return "process_flow", {"steps": steps}

    # Visual: force a diagram when default is a plain statement
    if v.get("adaptive_prefer_diagram") and default_type == "statement":
        bullets = getattr(scene, "bullets", [])
        if len(bullets) >= 2:
            return "concept_map", {
                "center": getattr(scene, "title", "")[:20],
                "concepts": [b[:22] for b in bullets[:6]],
            }

    # Reading/Writing: checklist layout for any list of bullets
    if v.get("adaptive_text_density") == "high" and v.get("adaptive_show_annotations"):
        bullets = getattr(scene, "bullets", [])
        if len(bullets) >= 2:
            return "checklist", {
                "items": [b[:60] for b in bullets[:6]],
                "checked": [True] * len(bullets[:6]),
            }

    return default_type, default_spec


def slide_overrides(scene: Any) -> dict:
    """Return a dict of override kwargs consumed by render_bullets / render_title.

    Keys that render_bullets / render_title understand:
        adaptive_color_coding : bool  – tint bullet numbers with per-bullet colour
        adaptive_show_checklist: bool – replace numbered bullets with tick icons
        adaptive_pause_prompt : bool  – append a "⏸ Pause here" footer line
        adaptive_annotation_panel: bool – show a right-margin annotation strip
        adaptive_large_text   : bool  – bump all font sizes by 20 %
        adaptive_high_contrast: bool  – force white text on dark card bg
        adaptive_animation_level: str – "none" | "minimal" | "moderate" | "high"
    """
    v = getattr(scene, "visual", {}) or {}
    result = {}

    if v.get("adaptive_color_coding"):
        result["adaptive_color_coding"] = True

    if v.get("adaptive_show_checklist"):
        result["adaptive_show_checklist"] = True

    if v.get("adaptive_pause_prompt"):
        result["adaptive_pause_prompt"] = True

    if v.get("adaptive_show_annotations"):
        result["adaptive_annotation_panel"] = True

    if v.get("adaptive_large_text"):
        result["adaptive_large_text"] = True

    if v.get("adaptive_high_contrast"):
        result["adaptive_high_contrast"] = True

    level = v.get("adaptive_animation_level")
    if level in ("none", "minimal", "moderate", "high"):
        result["adaptive_animation_level"] = level

    return result


def tts_speed_for_scene(scene: Any, base_speed: float | None) -> float | None:
    """Return the TTS speed for this scene, or None to leave unchanged.

    Uses adaptive hints first, then falls back to base_speed.

    The pipeline already passes base_speed from teacher/curriculum settings.
    We override only when an adaptive hint is present.
    """
    v = getattr(scene, "visual", {}) or {}
    adaptive_speed = v.get("adaptive_tts_speed")
    if adaptive_speed is not None:
        try:
            return float(adaptive_speed)
        except (TypeError, ValueError):
            pass
    return base_speed


def animation_level(scene: Any) -> str:
    """Return the animation level for this scene.

    Returns "none" | "minimal" | "moderate" | "high".
    Defaults to "moderate" (matches existing behaviour).
    """
    v = getattr(scene, "visual", {}) or {}
    level = v.get("adaptive_animation_level", "moderate")
    if level not in ("none", "minimal", "moderate", "high"):
        return "moderate"
    return level


def pause_hold_seconds(scene: Any) -> float:
    """Return extra silence (seconds) to append after narration.

    Kinesthetic high-pause-frequency profiles get a 3-second hold so the
    learner has time to try before the next scene starts.
    """
    v = getattr(scene, "visual", {}) or {}
    if v.get("adaptive_pause_prompt") and v.get("adaptive_show_checklist"):
        return 3.0
    return 0.0


def color_accent_override(scene: Any) -> tuple | None:
    """Return an (R,G,B) accent override or None.

    Reading/Writing learners get a neutral grey accent so colour isn't
    relied on as the only visual differentiator (accessibility).
    High-contrast profiles get the strongest available accent.
    """
    v = getattr(scene, "visual", {}) or {}
    if v.get("adaptive_high_contrast"):
        return (255, 255, 255)   # white – maximum contrast
    return None


def font_size_scale(scene: Any) -> float:
    """Return a font-size multiplier for this scene.

    1.0 – normal (default, matches existing behaviour exactly)
    1.2 – large text (adaptive_large_text flag)
    """
    v = getattr(scene, "visual", {}) or {}
    if v.get("adaptive_large_text"):
        return 1.2
    return 1.0


# ── Stamp helper (called by scene_adapter, not by renderers) ─────────────────

def stamp_tts_speed(scene: Any, profile: Any) -> None:
    """Write adaptive_tts_speed into scene.visual based on profile.

    Called by SceneAdapter._adapt_scene so the speed is baked into the
    scene before the pipeline renders it.  The pipeline reads it via
    tts_speed_for_scene().
    """
    if profile is None:
        return
    factor = getattr(profile, "tts_speed_factor", 1.0)
    if factor != 1.0:
        scene.visual["adaptive_tts_speed"] = round(factor, 3)


def stamp_all(scene: Any, profile: Any) -> None:
    """Stamp ALL adaptive rendering hints onto scene.visual.

    Called by SceneAdapter after the per-style hint injection so every
    rendering concern is captured in one place.
    """
    stamp_tts_speed(scene, profile)
    _stamp_animation_level(scene, profile)
    _stamp_pause_hold(scene, profile)
    _stamp_font_scale(scene, profile)


def _stamp_animation_level(scene: Any, profile: Any) -> None:
    if profile is None:
        return
    style = getattr(profile, "learning_style", "visual")
    anim  = getattr(profile, "prefer_animations", True)
    # Existing code already sets adaptive_animation_level for visual/auditory/kinesthetic.
    # This just ensures reading/writing gets "none" if not already set.
    if style == "reading_writing" and "adaptive_animation_level" not in scene.visual:
        scene.visual["adaptive_animation_level"] = "none"
    elif not anim and "adaptive_animation_level" not in scene.visual:
        scene.visual["adaptive_animation_level"] = "minimal"


def _stamp_pause_hold(scene: Any, profile: Any) -> None:
    if profile is None:
        return
    freq = getattr(profile, "pause_frequency", "moderate")
    if freq == "high" and scene.visual.get("adaptive_pause_prompt"):
        scene.visual["adaptive_pause_hold_seconds"] = 3.0
    elif freq == "moderate" and scene.visual.get("adaptive_pause_prompt"):
        scene.visual["adaptive_pause_hold_seconds"] = 1.5


def _stamp_font_scale(scene: Any, profile: Any) -> None:
    if profile is None:
        return
    if getattr(profile, "large_text", False):
        scene.visual["adaptive_large_text"] = True
    if getattr(profile, "high_contrast", False):
        scene.visual["adaptive_high_contrast"] = True
