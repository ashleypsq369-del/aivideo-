"""Scene adapter – Phase 2 of the adaptive teaching layer.

Transforms a ScenePlan produced by the existing planner into one
tailored for a specific LearnerProfile.  Every transformation:

  - Works on a deep copy.  The original ScenePlan is never mutated.
  - Validates its output before returning it.  If validation fails the
    original scene is returned unchanged.
  - Logs what it changed so the caller can audit the diff.

The adapter deliberately does *not* re-import or monkey-patch any
existing module.  It only reads from aivideo.models (Scene, ScenePlan)
and from aivideo.adaptive.profiles (LearnerProfile).

Usage
-----
    from aivideo.adaptive.scene_adapter import SceneAdapter
    from aivideo.adaptive.profiles import get_profile

    profile = get_profile("auditory_beginner")
    adapter = SceneAdapter(profile)

    base_plan    = planner.plan(text, topic=topic, fmt="deep_dive")
    adapted_plan = adapter.adapt(base_plan)   # original unchanged
    report       = adapter.last_report        # what changed, scene-by-scene
"""

from __future__ import annotations

import copy
import logging
import re
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger(__name__)

# Scene kinds that carry user-visible narration and can be meaningfully adapted.
_CONTENT_KINDS = {"title", "bullets", "summary"}

# Scene kinds that must NOT be touched (structured data, not free prose).
_PRESERVE_KINDS = {"quiz", "flashcard", "dialogue"}

# Minimum narration length (chars) below which we never try to condense.
_MIN_NARRATION = 60


# ── Change record ─────────────────────────────────────────────────────────────

@dataclass
class SceneChange:
    """Record of what changed in a single scene."""
    scene_index:   int
    scene_title:   str
    scene_kind:    str
    narration_before: int        # character count
    narration_after:  int
    visual_hints_added: list = field(default_factory=list)
    quiz_inserted_after: bool = False
    skipped: bool = False
    skip_reason: str = ""


@dataclass
class AdaptationReport:
    """Full report of what the adapter changed across the whole plan."""
    profile_name:    str
    learning_style:  str
    skill_level:     str
    pace_preference: str
    scenes_in:       int
    scenes_out:      int
    changes: list[SceneChange] = field(default_factory=list)

    @property
    def narration_delta_chars(self) -> int:
        return sum(c.narration_after - c.narration_before for c in self.changes)

    @property
    def quizzes_added(self) -> int:
        return sum(1 for c in self.changes if c.quiz_inserted_after)

    def summary(self) -> str:
        lines = [
            f"Adaptive report  ({self.learning_style} / {self.skill_level} / "
            f"pace={self.pace_preference})",
            f"  Scenes in : {self.scenes_in}",
            f"  Scenes out: {self.scenes_out}",
            f"  Narration delta: {self.narration_delta_chars:+d} chars",
            f"  Quizzes added  : {self.quizzes_added}",
        ]
        for c in self.changes:
            if c.skipped:
                lines.append(f"  [{c.scene_index}] {c.scene_title!r} – skipped ({c.skip_reason})")
            elif c.narration_before != c.narration_after or c.visual_hints_added:
                delta = c.narration_after - c.narration_before
                hints = ", ".join(c.visual_hints_added) or "–"
                lines.append(
                    f"  [{c.scene_index}] {c.scene_title!r} "
                    f"narration {c.narration_before}→{c.narration_after} ({delta:+d})  "
                    f"hints: {hints}"
                )
        return "\n".join(lines)


# ── Main adapter ──────────────────────────────────────────────────────────────

class SceneAdapter:
    """Transforms a ScenePlan to match a LearnerProfile.

    Parameters
    ----------
    profile : LearnerProfile
        The target learner profile (from aivideo.adaptive.profiles).
    """

    def __init__(self, profile: Any) -> None:
        self._profile = profile
        self._report: AdaptationReport | None = None

    @property
    def last_report(self) -> AdaptationReport | None:
        """The AdaptationReport from the most recent adapt() call."""
        return self._report

    # ── Public entry point ────────────────────────────────────────────────────

    def adapt(self, plan: Any) -> Any:
        """Return a new ScenePlan adapted for the profile.

        The original *plan* is never modified.  If any scene fails
        adaptation it is returned unchanged (safe fallback).

        Parameters
        ----------
        plan : ScenePlan
            The base plan produced by the existing planner.

        Returns
        -------
        ScenePlan
            A new ScenePlan instance with adapted scenes.
        """
        from aivideo.models import ScenePlan

        profile = self._profile
        report = AdaptationReport(
            profile_name    = f"{profile.learning_style}_{profile.skill_level}",
            learning_style  = profile.learning_style,
            skill_level     = profile.skill_level,
            pace_preference = profile.pace_preference,
            scenes_in       = len(plan.scenes),
            scenes_out      = 0,   # filled below
        )

        adapted_scenes = []
        for idx, scene in enumerate(plan.scenes):
            change = SceneChange(
                scene_index      = idx,
                scene_title      = scene.title,
                scene_kind       = scene.kind,
                narration_before = len(scene.narration),
                narration_after  = len(scene.narration),
            )

            if scene.kind in _PRESERVE_KINDS:
                # Quiz, flashcard, dialogue – copy but do not touch content.
                adapted_scenes.append(copy.deepcopy(scene))
                change.skipped = True
                change.skip_reason = f"kind={scene.kind!r} is preserved"
                report.changes.append(change)
                continue

            try:
                adapted = self._adapt_scene(scene)
                if not _validate_scene(adapted, scene):
                    logger.warning(
                        "Scene %d %r failed validation after adaptation – "
                        "keeping original.", idx, scene.title
                    )
                    adapted = copy.deepcopy(scene)
                    change.skipped = True
                    change.skip_reason = "failed post-adaptation validation"
            except Exception as exc:
                logger.error(
                    "SceneAdapter error on scene %d %r: %s – keeping original.",
                    idx, scene.title, exc,
                )
                adapted = copy.deepcopy(scene)
                change.skipped = True
                change.skip_reason = f"exception: {exc}"

            change.narration_after  = len(adapted.narration)
            change.visual_hints_added = [
                k for k in adapted.visual
                if k not in scene.visual
            ]
            adapted_scenes.append(adapted)
            report.changes.append(change)

            # Optionally insert a knowledge-check scene after explanation scenes.
            if (
                profile.prefer_quizzes
                and profile.skill_level == "beginner"
                and scene.kind == "bullets"
                and len(plan.scenes) > 3        # don't pad tiny plans
            ):
                _quiz_idx = sum(1 for c in report.changes if c.quiz_inserted_after)
                kc = _make_knowledge_check(adapted, _quiz_idx)
                adapted_scenes.append(kc)
                change.quiz_inserted_after = True

        report.scenes_out = len(adapted_scenes)
        self._report = report
        logger.info(report.summary())

        return ScenePlan(
            topic    = plan.topic,
            scenes   = adapted_scenes,
            format   = plan.format,
            length   = plan.length,
            language = plan.language,
            focus    = plan.focus,
        )

    # ── Per-scene adaptation ──────────────────────────────────────────────────

    def _adapt_scene(self, scene: Any) -> Any:
        """Return an adapted deep-copy of *scene*."""
        adapted = copy.deepcopy(scene)
        p = self._profile

        # 1. Narration transformation (style-driven)
        # Authored manuscript scenes are already complete teaching
        # explanations.  Condensing them for visual learners or appending a
        # generic question for auditory learners can delete key steps and make
        # the voice sound mechanical.  Learner style is expressed through the
        # visual/pacing hints below; keep the authored spoken content intact.
        # Manuscript scenes normally carry the explicit marker.  Older
        # authored hooks can still arrive with only lesson/source metadata;
        # treat those as authored too so adaptation never rewrites the
        # teacher's source-grounded voice.
        authored_scene = bool(
            adapted.visual.get("_authored_scene")
            or adapted.visual.get("lesson_id")
            or getattr(adapted, "source_refs", None)
        )
        if authored_scene:
            adapted.narration = adapted.narration
        else:
            adapted.narration = self._adapt_narration(adapted.narration)

        # 2. Bullets transformation (skill-level-driven)
        adapted.bullets = self._adapt_bullets(adapted.bullets)

        # 3. Visual hints (kept in scene.visual so the renderer can read them)
        adapted.visual = self._add_visual_hints(dict(adapted.visual), adapted)

        # Manuscript builds may already contain steps generated for the
        # default learner before this adapter runs.  Keeping those cached
        # steps would make the new profile hints inert because
        # desktop_lesson.py quite correctly gives authored steps priority.
        # Rebuild generated steps after adaptation, while preserving the
        # deliberately authored HTML workshop and any explicitly locked
        # sequence.
        if (
            adapted.visual.get("desktop_steps")
            and not adapted.visual.get("html_workshop")
            and not adapted.visual.get("desktop_steps_authoritative")
        ):
            adapted.visual.pop("desktop_steps", None)

        # 4. Stamp all rendering hints (TTS speed, animation level, font scale)
        try:
            from aivideo.adaptive.renderer_hints import stamp_all
            stamp_all(adapted, self._profile)
        except Exception as exc:
            logger.debug("stamp_all skipped: %s", exc)

        return adapted

    # ── Narration transformers ────────────────────────────────────────────────

    def _adapt_narration(self, text: str) -> str:
        """Route to the right narration strategy for the learning style."""
        style = self._profile.learning_style
        if style == "visual":
            return self._narration_visual(text)
        if style == "auditory":
            return self._narration_auditory(text)
        if style == "kinesthetic":
            return self._narration_kinesthetic(text)
        if style == "reading_writing":
            return self._narration_reading(text)
        return text   # unknown style – no change

    def _narration_visual(self, text: str) -> str:
        """Condense narration: visual learners read diagrams, not prose."""
        if len(text) <= _MIN_NARRATION:
            return text
        sentences = _split_sentences(text)
        if len(sentences) <= 2:
            return text
        # Keep first sentence (the hook) + the richest sentence by word count.
        scored = sorted(sentences[1:], key=lambda s: len(s.split()), reverse=True)
        kept   = [sentences[0], scored[0]]
        result = " ".join(kept)
        # Apply skill-level framing
        if self._profile.skill_level == "beginner":
            result = "Watch the diagram as we explore this. " + result
        return result

    def _narration_auditory(self, text: str) -> str:
        """Expand narration: auditory learners need rich verbal explanation."""
        sentences = _split_sentences(text)
        result    = text

        # Add an analogy bridge for beginners
        if (
            self._profile.prefer_analogies
            and self._profile.skill_level == "beginner"
            and len(sentences) >= 1
        ):
            # Soft bridge – doesn't fabricate content, just signals one is coming
            result = result + (
                " Think about how this connects to something you already know."
            )

        # Insert micro-pauses so TTS has natural breath points
        result = _insert_pauses(result, self._profile.pace_preference)

        # Encourage the listener to reflect
        if not result.rstrip().endswith("?"):
            result = result.rstrip() + " Does that make sense so far?"

        return result

    def _narration_kinesthetic(self, text: str) -> str:
        """Prepend action prompt; keep narration directive."""
        prefix = {
            "beginner":     "Follow along and try this yourself. ",
            "intermediate": "Build this as we go. ",
            "advanced":     "",
        }.get(self._profile.skill_level, "")

        result = prefix + text

        # Tag pause points so the renderer can insert a beat
        if self._profile.pause_frequency == "high":
            result = result + " Pause here and have a go before we continue."

        return result

    def _narration_reading(self, text: str) -> str:
        """Narration stays concise; richness goes into bullets & visual hints."""
        # Reading/writing learners absorb text visually – keep narration tight
        # but add a written summary cue at the end.
        result = text.rstrip()
        if not result.endswith("."):
            result += "."
        result += " See the annotations on screen for the full detail."
        return result

    # ── Bullet transformers ───────────────────────────────────────────────────

    def _adapt_bullets(self, bullets: list) -> list:
        """Adjust bullet density based on skill level."""
        if not bullets:
            return bullets

        level = self._profile.skill_level

        if level == "beginner":
            # Beginners benefit from shorter, clearer bullets.
            return [_shorten_bullet(b, limit=70) for b in bullets]

        if level == "advanced":
            # Advanced learners can handle longer, denser bullets.
            return bullets   # no change

        # intermediate – no change
        return bullets

    # ── Visual hint injection ─────────────────────────────────────────────────

    def _add_visual_hints(self, visual: dict, scene: Any | None = None) -> dict:
        """Add adaptive keys to scene.visual for the renderer to act on.

        These keys follow the same dict convention already used by
        choose_lesson_visuals() – they are advisory, not mandatory.
        The renderer uses them if it understands them; otherwise ignores.
        """
        p = self._profile

        # These two keys are consumed by the v18 design registry.  Keeping
        # them on the scene (rather than passing profile state through every
        # renderer call) makes the learner-specific beat scripts work for
        # manuscript scenes and ordinary planner scenes alike.
        visual["adaptive_learning_style"] = p.learning_style
        visual.setdefault("adaptive_teacher", "guide")

        if p.learning_style == "visual":
            visual["adaptive_prefer_diagram"]    = True
            visual["adaptive_animation_level"]   = "high" if p.prefer_animations else "moderate"
            visual["adaptive_color_coding"]      = True
            # The desktop compiler consumes this explicit route when the
            # planner only produced generic bullet cards.  Authored/native
            # routes remain authoritative in the renderer.
            visual.setdefault("adaptive_visual_route", "whiteboard")

        elif p.learning_style == "auditory":
            visual["adaptive_animation_level"]   = "minimal"
            visual["adaptive_background_simple"] = True

        elif p.learning_style == "kinesthetic":
            if p.prefer_live_coding:
                visual["adaptive_prefer_live_code"] = True
            if p.pause_frequency in ("moderate", "high"):
                visual["adaptive_pause_prompt"]     = True
            visual["adaptive_show_checklist"]       = True
            combined = " ".join([
                str(getattr(scene, "title", "") or "") if scene is not None else "",
                str(getattr(scene, "narration", "") or "") if scene is not None else "",
                " ".join(str(item) for item in (getattr(scene, "bullets", []) or []))
                if scene is not None else "",
                str(visual.get("concept_name") or ""),
                str(visual.get("type") or ""),
            ])
            if re.search(
                r"\b(?:vs\s*code|visual studio code|terminal|command|mkdir|touch|"
                r"cd|pwd|\bls\b|git\s+init|html|css|javascript|python|code|file)\b",
                combined, re.I,
            ):
                visual.setdefault("adaptive_visual_route", "tool")
                commands = re.findall(
                    r"\b(?:mkdir\s+[A-Za-z0-9_.-]+|touch\s+[A-Za-z0-9_. -]+|"
                    r"cd\s+[A-Za-z0-9_./-]+|pwd|\bls\b|git\s+init)\b",
                    combined, re.I,
                )
                if commands:
                    visual.setdefault("terminal_command", "\n".join(dict.fromkeys(commands)))

        elif p.learning_style == "reading_writing":
            visual["adaptive_text_density"]         = "high"
            visual["adaptive_show_annotations"]     = True
            visual["adaptive_animation_level"]      = "none"

        # Skill-level hints
        visual["adaptive_skill_level"]              = p.skill_level
        visual["adaptive_scaffolding"]              = p.scaffolding_level

        # Accessibility
        if p.high_contrast:
            visual["adaptive_high_contrast"]        = True
        if p.large_text:
            visual["adaptive_large_text"]           = True

        return visual


# ── Helpers ───────────────────────────────────────────────────────────────────

def _split_sentences(text: str) -> list[str]:
    """Split text into sentences, keeping them non-empty."""
    raw = re.split(r"(?<=[.!?])\s+", text.strip())
    return [s.strip() for s in raw if s.strip()]


def _shorten_bullet(bullet: str, limit: int = 70) -> str:
    """Trim a bullet to *limit* chars at a word boundary."""
    if len(bullet) <= limit:
        return bullet
    trimmed = bullet[:limit].rsplit(" ", 1)[0].rstrip(",.;:")
    return trimmed + "."


def _insert_pauses(text: str, pace: str) -> str:
    """Insert natural pause markers into narration for auditory learners.

    The TTS wrapper in a later phase will convert these markers into
    actual pauses.  For now they are plain text that reads naturally.
    """
    if pace == "slow":
        # Replace every sentence boundary with a slightly longer pause
        return re.sub(r"(?<=[.!?])\s+", "  ", text)
    return text


def _validate_scene(adapted: Any, original: Any) -> bool:
    """Return True when the adapted scene is structurally valid.

    Checks the minimum invariants the existing renderer requires.
    """
    from aivideo.models import Scene

    if not isinstance(adapted, Scene):
        return False
    if not adapted.kind:
        return False
    # kind must still match the original (we never change kind)
    if adapted.kind != original.kind:
        return False
    if not adapted.title:
        return False
    # narration must be a non-empty string (renderer reads it for TTS)
    if not isinstance(adapted.narration, str) or not adapted.narration.strip():
        return False
    return True


def _make_knowledge_check(scene: Any, quiz_index: int = 0) -> Any:
    """Create a knowledge-check quiz scene following a content scene.

    Rotates through three quiz types so a lesson doesn't have all MCQs:
      0 → multiple_choice  (default, most familiar)
      1 → true_false       (fast, binary)
      2 → fill_in_blank    (recall, highest effort)
    """
    from aivideo.models import Scene

    qt = ["multiple_choice", "true_false", "fill_in_blank"][quiz_index % 3]
    question = f"What is the key idea from: {scene.title}?"
    answer   = scene.takeaway or scene.narration[:80].rstrip() + "…"

    # ── multiple choice ───────────────────────────────────────────────────────
    if qt == "multiple_choice":
        return Scene(
            kind         = "quiz",
            title        = f"Quick check: {scene.title}"[:60],
            narration    = "Let's check your understanding.",
            question     = question,
            options      = [
                answer,
                "It was not covered in this lesson.",
                "The opposite of what was explained.",
                "This applies to a different topic.",
            ],
            answer_index = 0,
            takeaway     = answer,
            icon         = "check",
            teaching_role= "recall",
            visual       = {"adaptive_quiz": True, "quiz_type": "multiple_choice"},
        )

    # ── true / false ──────────────────────────────────────────────────────────
    if qt == "true_false":
        # Build a true statement from the scene takeaway
        statement = scene.takeaway or scene.narration.split(".")[0]
        return Scene(
            kind         = "quiz",
            title        = f"True or False: {scene.title}"[:60],
            narration    = "Is this statement true or false?",
            question     = statement[:120] if statement else question,
            options      = ["TRUE", "FALSE"],
            answer_index = 0,            # answer is TRUE
            takeaway     = answer,
            icon         = "check",
            teaching_role= "recall",
            visual       = {"adaptive_quiz": True, "quiz_type": "true_false"},
        )

    # ── fill in the blank ─────────────────────────────────────────────────────
    # Extract the most significant word from the takeaway as the blank
    words = [w for w in answer.split() if len(w) > 4 and w.isalpha()]
    blank_word = words[0] if words else "concept"
    return Scene(
        kind         = "quiz",
        title        = f"Fill in the blank: {scene.title}"[:60],
        narration    = "Complete the sentence.",
        question     = scene.narration.split(".")[0][:120] + ".",
        options      = [answer],
        answer_index = 0,
        takeaway     = answer,
        icon         = "check",
        teaching_role= "recall",
        visual       = {
            "adaptive_quiz":  True,
            "quiz_type":      "fill_in_blank",
            "blank_word":     blank_word,
            "quiz_hint":      f"Think about {scene.title}",
        },
    )
