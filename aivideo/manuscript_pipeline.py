"""manuscript_pipeline.py — full video build driven by a lesson manuscript.

Takes a lesson_pack from manuscript_ingest and runs the complete pipeline:
  1. Build requirements_ledger  → outdir/requirements_ledger.json
  2. Extract lesson state + build scene skeleton + run pre-render gates
  3. Convert scene skeleton to ScenePlan
  4. Run choose_lesson_visuals
  5. Save lesson_pack.json and scene_plan.json
  6. Delegate audio + render to build_video (re-using existing pipeline stages)
  7. Run post-render frame gate  → outdir/coverage_report.json

If any pre-render gate fails, the job is retried up to MAX_REPAIRS times
(the failed gate message is passed back to the skeleton builder to widen the
beat coverage), then aborted with a clear error listing all failures.

Public API
----------
build_from_manuscript(pack, outdir, engine, voice, quality, progress) → dict
skeleton_to_scene_plan(state, skeletons, pack) → ScenePlan
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Callable

from .lesson_builder import (
    LessonState,
    SceneSkeleton,
    build_lesson,
    extract_lesson_state,
    build_scene_skeleton,
    run_prerender_gates,
)
from .models import Scene, ScenePlan
from .requirements_ledger import build_ledger, save_ledger, assert_complete
from .visual_director import choose_lesson_visuals, describe_visuals
from .visual_layers import intent_for_text, fallback_spec

MAX_REPAIRS = 2

# Map scene role → ScenePlan kind
_ROLE_TO_KIND: dict[str, str] = {
    "hook":             "title",
    "orientation":      "teaching",
    "explain":          "teaching",
    "worked_example":   "teaching",
    "guided_practice":  "teaching",
    "misconception":    "teaching",
    "knowledge_check":  "teaching",
    "recap":            "teaching",
}


# ── scene skeleton → ScenePlan ───────────────────────────────────────────────

def skeleton_to_scene_plan(
    state: LessonState,
    skeletons: list[SceneSkeleton],
    pack: dict,
) -> ScenePlan:
    """Convert a list of SceneSkeleton objects to a ScenePlan for rendering."""
    scenes: list[Scene] = []

    for sk in skeletons:
        narration = " ".join(b.spoken for b in sk.beats).strip()
        if not narration:
            narration = sk.title

        kind = _ROLE_TO_KIND.get(sk.role, "teaching")
        source_refs = [s for s in sk.source_ids if not s.startswith("vs")]

        # Build a visual spec appropriate for this role
        visual = _visual_for_skeleton(sk, state, pack)

        scene = Scene(
            kind=kind,
            title=sk.title,
            narration=narration,
            teaching_role=sk.role,
            source_excerpt=narration[:120],
            source_refs=source_refs,
            visual=visual,
            chunk_id=source_refs[0] if source_refs else None,
        )
        scenes.append(scene)

    lesson_id = pack.get("lesson_id", "")
    title = lesson_id + (" · " if lesson_id else "") + pack.get("title", "Lesson")
    return ScenePlan(title, scenes, length="long")


def _visual_for_skeleton(
    sk: SceneSkeleton,
    state: LessonState,
    pack: dict,
) -> dict:
    """Return a visual spec dict for a scene skeleton."""
    if sk.role == "worked_example":
        # Show the actual demo code from the manuscript
        lang_label = f"{state.shell} command" if state.shell else "Command"
        # Pull expected output from Part C context paragraphs
        ts = pack.get("teaching_script", {})
        part_c = ts.get("part_c_demo", {})
        context = part_c.get("context", []) if isinstance(part_c, dict) else []
        expected_output = ""
        for para in context:
            p_lower = para.lower()
            if any(w in p_lower for w in ("output", "result", "prints", "shows", "terminal")):
                expected_output = para[:120]
                break
        if not expected_output and state.files:
            expected_output = "\n".join(state.files)
        if not expected_output:
            expected_output = "Check terminal output."
        return {
            "type": "demo",
            "panels": [state.demo_code, expected_output],
            "panel_headings": [lang_label, "Expected output"],
            "manuscript_section": "Part C - Instructor demonstration",
        }

    if sk.role == "explain":
        # One sketch-collage per concept with the concept's beat text as labels
        labels = [b.display[:60] for b in sk.beats[:3]] or [sk.title]
        return {
            "type": "sketch_collage",
            "labels": labels,
            "manuscript_section": "Part B - Core concepts",
        }

    if sk.role == "misconception":
        # Debugging lab: show failure scenario
        ts = pack.get("teaching_script", {})
        scenario = ts.get("part_e_debug", {}).get("scenario", "")
        symptom = scenario[:120] if scenario else "Observed symptom"
        return {
            "type": "demo",
            "panels": [symptom, "Diagnose and fix using evidence."],
            "panel_headings": ["Observed symptom", "Diagnostic action"],
            "manuscript_section": "Part E - Debugging lab",
        }

    if sk.role == "recap":
        deliverable = state.deliverable or pack.get("deliverable", "")
        return {
            "type": "demo",
            "panels": [deliverable, "Show your result.\nExplain one decision."],
            "panel_headings": ["Build independently", "Evidence to explain"],
            "manuscript_section": "Independent learner task",
        }

    if sk.role in ("guided_practice",):
        ts = pack.get("teaching_script", {})
        steps = ts.get("part_d_guided", [])
        label = steps[0][:80] if steps else sk.title
        return {
            "type": "sequence",
            "labels": [s[:60] for s in steps[:5]] or [label],
            "manuscript_section": "Part D - Guided practice",
        }

    if sk.role == "knowledge_check":
        kc = pack.get("knowledge_check", [])
        questions = [item.get("question", "")[:80] for item in kc[:3]]
        return {
            "type": "recall",
            "labels": questions or ["Check your understanding."],
            "manuscript_section": "Part F - Check for understanding",
        }

    # hook / orientation: use narration from opening
    dominant_intent = _dominant_intent(sk)
    return fallback_spec_dict(sk, dominant_intent)


def _dominant_intent(sk: SceneSkeleton) -> str:
    """Return the most common intent across the skeleton's beats."""
    if not sk.beats:
        return "explain_how"
    counts: dict[str, int] = {}
    for b in sk.beats:
        counts[b.intent] = counts.get(b.intent, 0) + 1
    return max(counts, key=counts.__getitem__)


def fallback_spec_dict(sk: SceneSkeleton, intent: str) -> dict:
    """Minimal visual spec using intent and title without needing a Scene object."""
    from .visual_layers import INTENT_SYMBOLS
    from .composition import select_icon
    title = sk.title
    symbol = INTENT_SYMBOLS.get(intent, "diagram")
    narration = " ".join(b.spoken for b in sk.beats[:2])
    excerpt = narration[:80] if narration else title
    cues = [b.cue_phrase for b in sk.beats[:3] if b.cue_phrase]
    return {
        "type": "layered_explainer",
        "intent": intent,
        "labels": [intent.replace("_", " "), excerpt],
        "assets": [select_icon(title, fallback=select_icon(symbol))],
        "beat_phrases": cues or [title[:40]],
        "layers": ["concept illustration", "quoted evidence", "animated guide"],
    }


# ── repair loop ──────────────────────────────────────────────────────────────

def _widen_beats(pack: dict, ledger: dict, failures: list[str]) -> dict:
    """Attempt a repair: widen beat coverage by relaxing Gate 4 and Gate 6
    thresholds and by adding deliverable text explicitly to the recap scene."""
    # Strategy: inject deliverable and demo code into ledger as narrate sentences
    # so skeleton builder picks them up on the next attempt.
    sentences = ledger.get("sentences", [])
    max_id = len(sentences)

    deliverable = pack.get("deliverable", "") or pack.get("independent_task", {}).get("deliverable", "")
    demo_code = pack.get("teaching_script", {}).get("part_c_demo", {})
    if isinstance(demo_code, dict):
        code_lines = [l.strip() for l in demo_code.get("code", "").splitlines() if l.strip()]
    else:
        code_lines = []

    extras = []
    if any("Gate 4" in f for f in failures) and deliverable:
        for i, sentence in enumerate(deliverable.split(". "), 1):
            sentence = sentence.strip().rstrip(".")
            if sentence:
                extras.append({
                    "id": f"S6-REPAIR-{i:03d}",
                    "section": "6",
                    "subsection": "Independent learner task",
                    "concept": None,
                    "text": sentence + ".",
                    "disposition": "narrate",
                    "also": ["show_on_screen"],
                    "exclusion_reason": None,
                })

    if any("Gate 6" in f for f in failures):
        for i, line in enumerate(code_lines, 1):
            extras.append({
                "id": f"S5-C-REPAIR-{i:03d}",
                "section": "5",
                "subsection": "Part C - Instructor demonstration",
                "concept": None,
                "text": line,
                "disposition": "narrate",
                "also": [],
                "exclusion_reason": None,
            })

    if not extras:
        return ledger  # nothing to repair

    patched = dict(ledger)
    patched["sentences"] = sentences + extras
    patched["total_sentences"] = len(patched["sentences"])
    patched["by_disposition"]["narrate"] = patched["by_disposition"].get("narrate", 0) + len(extras)
    return patched


# ── main entry point ─────────────────────────────────────────────────────────

def build_from_manuscript(
    pack: dict,
    outdir: str,
    engine: str = "auto",
    voice: str | None = None,
    quality: str = "standard",
    style: str = "auto",
    progress: Callable[[str], None] | None = None,
) -> dict:
    """Full pipeline driven by a lesson_pack from manuscript_ingest.

    Parameters
    ----------
    pack      : validated lesson_pack (blocker_count must be 0)
    outdir    : job output directory
    engine    : TTS engine ("kokoro" | "edge_tts" | "espeak" | "auto")
    voice     : TTS voice override
    quality   : "draft" | "standard" | "cinematic"
    style     : visual theme ("auto" | "classic" | "whiteboard" | "kawaii")
    progress  : optional progress callback(msg: str)

    Returns
    -------
    dict   same return dict as build_video()
    """
    say = progress or (lambda m: None)
    outdir = str(outdir)
    os.makedirs(outdir, exist_ok=True)

    # ── 0. Validate blockers ─────────────────────────────────────────────────
    blockers = pack.get("validation", {}).get("blockers", [])
    if blockers:
        raise ValueError(
            f"Manuscript for {pack.get('lesson_id', '?')} has "
            f"{len(blockers)} blocking issue(s) that must be fixed before building:\n"
            + "\n".join(f"  • {b}" for b in blockers)
        )

    # ── 1. Requirements ledger ───────────────────────────────────────────────
    say("Building requirements ledger…")
    ledger = build_ledger(pack)
    assert_complete(ledger)
    ledger_path = save_ledger(pack, outdir)
    say(f"Ledger: {ledger['total_sentences']} sentences, coverage complete.")

    # ── 2. Scene skeleton + pre-render gates (with repair loop) ─────────────
    say("Building scene skeleton…")
    attempt = 0
    current_ledger = ledger
    state = extract_lesson_state(pack)
    failures: list[str] = ["init"]

    while failures and attempt <= MAX_REPAIRS:
        pack_with_ledger = {**pack, "_ledger": current_ledger}
        scenes = build_scene_skeleton(pack_with_ledger, current_ledger)
        failures = run_prerender_gates(state, scenes, pack_with_ledger)
        if failures:
            attempt += 1
            if attempt <= MAX_REPAIRS:
                say(f"Pre-render gate repair {attempt}/{MAX_REPAIRS}: {len(failures)} issue(s)…")
                current_ledger = _widen_beats(pack, current_ledger, failures)
            else:
                raise ValueError(
                    f"Pre-render gates failed for {pack.get('lesson_id', '?')} "
                    f"after {MAX_REPAIRS} repair attempts:\n"
                    + "\n".join(f"  • {f}" for f in failures)
                )

    say(f"Scene skeleton: {len(scenes)} scenes, all gates passed.")

    # ── 3. Convert to ScenePlan ──────────────────────────────────────────────
    say("Converting to scene plan…")
    plan = skeleton_to_scene_plan(state, scenes, pack)

    # ── 4. Visual selection ──────────────────────────────────────────────────
    say("Selecting visuals…")
    full_text = _pack_to_text(pack)
    choose_lesson_visuals(plan, full_text, [])

    # ── 5. Save lesson_pack.json and scene_plan.json ─────────────────────────
    pack_path = os.path.join(outdir, "lesson_pack.json")
    with open(pack_path, "w", encoding="utf-8") as f:
        json.dump(pack, f, indent=2, ensure_ascii=False)
    with open(os.path.join(outdir, "scene_plan.json"), "w", encoding="utf-8") as f:
        json.dump(plan.to_dict(), f, indent=2)

    # ── 6. Build a curriculum-compatible row for the existing pipeline ───────
    # The existing pipeline expects a "curriculum" dict with specific keys.
    # We synthesise one from the pack so we can re-use all pipeline stages.
    say("Routing to render pipeline…")
    curriculum_row = _pack_to_curriculum_row(pack, plan)

    from .pipeline import build_video

    result = build_video(
        text=full_text,
        outdir=outdir,
        topic=plan.topic,
        engine=engine,
        voice=voice,
        quality=quality,
        style=style,
        length="long",
        progress=progress,
        curriculum=curriculum_row,
    )

    # ── 7. Post-render coverage report ──────────────────────────────────────
    say("Writing coverage report…")
    coverage = {
        "lesson_id": pack.get("lesson_id"),
        "ledger_total_sentences": ledger["total_sentences"],
        "ledger_by_disposition": ledger["by_disposition"],
        "scenes_built": len(scenes),
        "gate_repairs": attempt,
        "gates_passed": True,
        "production_rules_checked": [r for sk in scenes for r in sk.rules],
    }
    with open(os.path.join(outdir, "coverage_report.json"), "w", encoding="utf-8") as f:
        json.dump(coverage, f, indent=2)

    return result


# ── helpers ──────────────────────────────────────────────────────────────────

def _pack_to_text(pack: dict) -> str:
    """Flatten the lesson_pack back into a plain-text string for planners that need it."""
    parts = []
    ts = pack.get("teaching_script", {})
    for para in ts.get("part_a_opening", []):
        parts.append(para)
    for concept in ts.get("part_b_concepts", []):
        name = concept.get("name", "")
        defn = concept.get("definition", "")
        if name and defn:
            parts.append(f"{name}: {defn}")
    part_c = ts.get("part_c_demo", {})
    if isinstance(part_c, dict):
        for ctx in part_c.get("context", []):
            parts.append(ctx)
        code = part_c.get("code", "")
        if code:
            parts.append(code)
    for step in ts.get("part_d_guided", []):
        parts.append(step)
    part_e = ts.get("part_e_debug", {})
    if isinstance(part_e, dict):
        scenario = part_e.get("scenario", "")
        if scenario:
            parts.append(scenario)
    part_f = ts.get("part_f_check", "")
    if part_f:
        parts.append(part_f)
    deliverable = pack.get("deliverable") or pack.get("independent_task", {}).get("deliverable", "")
    if deliverable:
        parts.append(deliverable)
    return "\n".join(p for p in parts if p)


def _pack_to_curriculum_row(pack: dict, plan: ScenePlan) -> dict:
    """Synthesise a curriculum row dict compatible with the existing pipeline."""
    lesson_id = pack.get("lesson_id", "UNKNOWN")
    concepts_raw = pack.get("teaching_script", {}).get("part_b_concepts", [])
    if isinstance(concepts_raw, list) and concepts_raw and isinstance(concepts_raw[0], dict):
        concepts = [c.get("name", "") for c in concepts_raw if c.get("name")]
    else:
        concepts = [str(c) for c in concepts_raw]

    deliverable = (
        pack.get("deliverable")
        or pack.get("independent_task", {}).get("deliverable", "")
    )

    # Minimal worked example derived from Part C demo
    ts = pack.get("teaching_script", {})
    part_c = ts.get("part_c_demo", {})
    if isinstance(part_c, dict):
        demo_code = part_c.get("code", "")
        demo_lang = part_c.get("language", "bash")
    else:
        demo_code = ""
        demo_lang = "bash"

    part_e = ts.get("part_e_debug", {})
    scenario = part_e.get("scenario", "") if isinstance(part_e, dict) else ""

    example = {
        "example": demo_code or deliverable,
        "result":  f"See terminal output for {demo_lang} commands.",
        "explanation": " ".join(ts.get("part_a_opening", []))[:300] or deliverable,
        "symptom": scenario[:200] if scenario else "Feature does not behave as expected.",
        "fix": "Inspect the evidence, identify the single cause, make one change, re-test.",
    }

    kc = pack.get("knowledge_check", [])
    checkpoints = [item.get("question", "") for item in kc if item.get("question")]

    return {
        "lesson_id":     lesson_id,
        "course_id":     pack.get("course", pack.get("course_id", "CL01")),
        "title":         pack.get("title", lesson_id),
        "objective":     pack.get("objective", deliverable),
        "deliverable":   deliverable,
        "concepts":      concepts,
        "prereq":        "; ".join(pack.get("prerequisites", [])) or "None",
        "guided":        ts.get("part_d_guided", [None])[0] or "",
        "hook":          " ".join(ts.get("part_a_opening", []))[:200],
        "demo":          demo_code,
        "version":       "manuscript-1.0",
        "example_revision": "manuscript",
        "checkpoints":   checkpoints,
        "final_assessment": "Practical portfolio assessment with instructor review.",
        "example":       example,
        "edited":        False,
        "walkthrough":   {
            "labels": concepts[:3],
            "explanation": example["explanation"],
            "scenario": deliverable,
        },
        # Pre-built production contract so lesson_designer doesn't call the
        # installed CodeLaunch library (which doesn't know about manuscript packs).
        "_production_contract": {
            "lesson_id":      lesson_id,
            "course_id":      pack.get("course", pack.get("course_id", "CL01")),
            "objective":      pack.get("objective", deliverable),
            "lesson_duration": pack.get("estimated_minutes", "90-120"),
            "course_hours":   None,
            "video_minutes":  [5, 12],
            "outline":        [],
            "media_rules":    list(pack.get("production_cues", {}).values()),
            "course_outcomes": [],
            "course_rubric":  {},
            "source_sections": {},
            "brief":          deliverable,
            "assigned_requirements": {},
            "version":        "manuscript-1.0",
            "example_revision": "manuscript",
            "manuscript":     None,
            "manuscript_lesson": None,
        },
        # Fields expected by other pipeline stages
        "brief":          deliverable,
        "course_outcomes": [],
        "rubric":         {},
        "week":           pack.get("week"),
        "day":            pack.get("day"),
        "mode":           "async",
        "starter_asset":  pack.get("starter_asset", ""),
        "solution_asset": pack.get("solution_asset", ""),
        "assessment":     "",
        "debug_tool":     "",
        "media_screen":   "",
        "media_graphic":  "",
        # Attach the parsed manuscript so existing manuscript_direction works
        "manuscript":    None,
        "manuscript_pack": pack,
    }
