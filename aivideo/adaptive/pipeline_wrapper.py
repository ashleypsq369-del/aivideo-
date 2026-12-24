"""Adaptive pipeline wrapper – Phase 3 of the adaptive teaching layer.

How it works
------------
The existing ``pipeline.build_video`` runs its own scene planners and
produces a ScenePlan internally.  There is no hook to inject a prebuilt
plan for plain-text lessons; the pipeline always re-plans from the source
text.

The adaptive wrapper therefore uses a two-step approach that requires
**zero changes** to ``pipeline.py``:

Step 1 – Plan & adapt (before the pipeline runs):
  • Run the same planning cascade the pipeline would run, but stop after
    planning (no TTS, no rendering).
  • Pass the resulting ScenePlan through SceneAdapter to get an adapted plan.
  • Save both plans and the adaptation report to ``outdir/``.

Step 2 – Render via the existing pipeline:
  • Call ``pipeline.build_video`` with the original arguments unchanged.
  • The pipeline re-plans internally (this is a small, fast operation).
  • The ``adaptive_*`` hints already written into ``scene.visual`` by
    SceneAdapter's ``_add_visual_hints`` are advisory – the renderer
    reads them if it understands them, ignores them otherwise.  They
    carry no risk.

The main value delivered in this phase:
  • ``outdir/scene_plan_base.json``    – what the planner originally produced
  • ``outdir/scene_plan_adapted.json`` – what the adapter produced
  • ``outdir/adaptation_report.json``  – scene-by-scene diff
  • ``outdir/learner_profile.json``    – the profile used

Narration and visual hints for the renderer land via ``scene.visual``
in the adapted plan.  Full renderer integration of those hints is Phase 4.

Fallback
--------
If anything in the wrapper raises, ``build_video`` is called with the
original arguments so the caller always gets a rendered video.

Usage
-----
    from aivideo.adaptive.pipeline_wrapper import build_adaptive_video
    from aivideo.adaptive.profiles import get_profile

    build_adaptive_video(
        text    = lesson_text,
        outdir  = "output/jobs/my-job",
        profile = get_profile("auditory_beginner"),
        topic   = "How the Web Works",
        engine  = "kokoro",
        voice   = "af_heart",
        quality = "standard",
        fmt     = "deep_dive",
    )
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any

logger = logging.getLogger(__name__)


def build_adaptive_video(
    text:    str,
    outdir:  str,
    profile: Any,
    **kwargs: Any,
) -> Any:
    """Generate a lesson video with adaptive planning for *profile*.

    Parameters
    ----------
    text : str
        Lesson source text – identical to ``pipeline.build_video`` ``text``.
    outdir : str
        Job output directory.
    profile : LearnerProfile
        Target learner profile from ``aivideo.adaptive.profiles``.
    **kwargs
        Forwarded to ``pipeline.build_video``.  Common keys:
        topic, engine, voice, fmt, length, focus, style, quality,
        use_claude, independent, planner_mode, reduced_motion.

    Returns
    -------
    Whatever ``pipeline.build_video`` returns.
    """
    from aivideo.pipeline import build_video as _build

    os.makedirs(outdir, exist_ok=True)

    # ── 1. Save learner profile ───────────────────────────────────────────────
    _save_json(profile.to_dict(), os.path.join(outdir, "learner_profile.json"))

    # ── 2. Plan (read-only, matches the pipeline's own cascade) ──────────────
    try:
        base_plan = _plan_from_text(text, **kwargs)
    except Exception as exc:
        logger.error("Adaptive wrapper – planner failed (%s). Using original pipeline.", exc)
        return _build(text, outdir, learner_profile=profile, **kwargs)

    _save_json(base_plan.to_dict(), os.path.join(outdir, "scene_plan_base.json"))

    # ── 3. Adapt ──────────────────────────────────────────────────────────────
    try:
        from aivideo.adaptive.scene_adapter import SceneAdapter
        adapter      = SceneAdapter(profile)
        adapted_plan = adapter.adapt(base_plan)
        report       = adapter.last_report
        logger.info(
            "Adaptation: %s/%s  scenes %d→%d  narration %+d chars",
            profile.learning_style, profile.skill_level,
            report.scenes_in, report.scenes_out, report.narration_delta_chars,
        )
    except Exception as exc:
        logger.error("Adaptive wrapper – SceneAdapter failed (%s). Using original pipeline.", exc)
        return _build(text, outdir, learner_profile=profile, **kwargs)

    _save_json(adapted_plan.to_dict(), os.path.join(outdir, "scene_plan_adapted.json"))
    _save_json(_report_dict(report),   os.path.join(outdir, "adaptation_report.json"))

    # ── 4. Render via the existing pipeline (unchanged) ──────────────────────
    # The adapted plan's scene.visual dicts now carry ``adaptive_*`` hint keys.
    # The existing renderer ignores unknown visual keys, so this is safe.
    # Full renderer use of those hints is Phase 4.
    logger.info("Handing off to the integrated adaptive pipeline for rendering…")
    return _build(text, outdir, learner_profile=profile, **kwargs)

# ── Internal helpers ──────────────────────────────────────────────────────────

def _plan_from_text(text: str, **kwargs) -> Any:
    """Run the planning cascade and return a ScenePlan, without rendering.

    Mirrors the cascade in ``pipeline.py`` for plain-text (non-curriculum,
    non-manuscript) lessons.
    """
    topic        = kwargs.get("topic")
    fmt          = kwargs.get("fmt", "deep_dive")
    length       = kwargs.get("length", "default")
    focus        = kwargs.get("focus", "")
    use_claude   = kwargs.get("use_claude", False)
    independent  = kwargs.get("independent", False)
    planner_mode = kwargs.get("planner_mode")

    if planner_mode is None:
        if independent:
            planner_mode = "local" if os.getenv("AIVIDEO_LOCAL_MODEL") else "basic"
        else:
            planner_mode = "cloud" if (use_claude and os.getenv("ANTHROPIC_API_KEY")) else "basic"

    try:
        from aivideo.visual_director import prepare_source
        planning_text, _ = prepare_source(text)
    except Exception:
        planning_text = text

    plan = None

    # Metric / mechanism / grouped cascade (same order as pipeline.py)
    if planner_mode != "cloud":
        plan = _try(lambda: _import_and_call("aivideo.metric_lesson", "metric_lesson",
                                              planning_text, topic, fmt, length, focus))

    if plan is None and planner_mode in ("local", "basic"):
        plan = _try(lambda: _import_and_call("aivideo.mechanisms", "mechanism_lesson",
                                              planning_text, topic, fmt, length, focus))

    if plan is None and planner_mode in ("local", "basic"):
        plan = _try(lambda: _import_and_call("aivideo.conditional_lesson", "conditional_lesson",
                                              planning_text, topic, fmt, length, focus))

    if plan is None and planner_mode in ("local", "basic"):
        plan = _try(lambda: _import_and_call("aivideo.grouped_process", "grouped_lesson",
                                              planning_text, topic, fmt, length, focus))

    # Always-available rules fallback
    if plan is None:
        from aivideo.planner import plan as rules_plan
        plan = rules_plan(
            planning_text, topic,
            use_claude  = use_claude,
            fmt         = fmt,
            length      = length,
            focus       = focus,
            independent = independent,
            mode        = planner_mode,
        )

    return plan


def _try(fn):
    """Call *fn()* and return the result, or None on any exception."""
    try:
        result = fn()
        return result if result is not None else None
    except Exception as exc:
        logger.debug("Planner cascade: %s", exc)
        return None


def _import_and_call(module_path: str, fn_name: str, *args):
    """Import *module_path* at runtime and call *fn_name* with *args*."""
    import importlib
    mod = importlib.import_module(module_path)
    return getattr(mod, fn_name)(*args)


def _save_json(data: dict, path: str) -> None:
    """Write *data* as pretty-printed JSON to *path*, silently on error."""
    try:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
    except Exception as exc:
        logger.warning("Could not write %s: %s", path, exc)


def _report_dict(report: Any) -> dict:
    """Serialise an AdaptationReport to a plain JSON-safe dict."""
    if report is None:
        return {}
    return {
        "profile_name":          report.profile_name,
        "learning_style":        report.learning_style,
        "skill_level":           report.skill_level,
        "pace_preference":       report.pace_preference,
        "scenes_in":             report.scenes_in,
        "scenes_out":            report.scenes_out,
        "narration_delta_chars": report.narration_delta_chars,
        "quizzes_added":         report.quizzes_added,
        "changes": [
            {
                "scene_index":         c.scene_index,
                "scene_title":         c.scene_title,
                "scene_kind":          c.scene_kind,
                "narration_before":    c.narration_before,
                "narration_after":     c.narration_after,
                "visual_hints_added":  c.visual_hints_added,
                "quiz_inserted_after": c.quiz_inserted_after,
                "skipped":             c.skipped,
                "skip_reason":         c.skip_reason,
            }
            for c in report.changes
        ],
    }
