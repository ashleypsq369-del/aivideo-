"""Difficulty progression bands for the 130-lesson curriculum.

Encodes the spec's difficulty ladder:

  L001-020  Foundation  (assume nothing)
  L021-040  Building    (assume foundations)
  L041-060  Integration (assume JS knowledge)
  L061-080  Systems     (assume programming basics)
  L081-105  Advanced    (assume full-stack basics)
  L106-125  Professional(assume competency)
  L126-130  Mastery     (minimal guidance)

Public API
----------
    band_for_lesson("L023")          -> Band
    scaffold_level_for_lesson("L023") -> "beginner" | "intermediate" | "advanced"
    auto_profile_for_lesson("L023", learning_style="visual")
    apply_difficulty(plan, lesson_id)  — stamps scaffolding hints per band

The bands map to the learner-profile skill levels so a student can be a
*visual* learner at any stage, but the *default* scaffolding tightens as
the curriculum advances: early lessons get beginner treatment even for
self-assessed intermediates, and late lessons trust the learner.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Band:
    name:           str
    first:          int
    last:           int
    assume:         str
    scaffold:       str          # learner skill level to apply
    description:    str


BANDS: tuple[Band, ...] = (
    Band("Foundation",   1,   20,  "nothing",           "beginner",
         "Assume nothing. Every term defined at first use."),
    Band("Building",    21,  40,  "foundations",       "beginner",
         "Assume foundations. Faster pace, fewer hand-holds."),
    Band("Integration", 41,  60,  "JavaScript basics", "intermediate",
         "Assume JS knowledge. Connect concepts across topics."),
    Band("Systems",     61,  80,  "programming basics", "intermediate",
         "Assume programming fluency. Systems-level thinking."),
    Band("Advanced",    81,  105, "full-stack basics", "advanced",
         "Assume full-stack basics. Deep-dive and edge cases."),
    Band("Professional",106, 125, "competency",        "advanced",
         "Assume professional competency. Best-practice focus."),
    Band("Mastery",     126, 130, "strong foundation", "advanced",
         "Minimal guidance. Architecture and trade-offs."),
)

_BY_NUMBER = {}
for _b in BANDS:
    for _n in range(_b.first, _b.last + 1):
        _BY_NUMBER[_n] = _b


def _lesson_number(lesson_id: str) -> int:
    """Extract the numeric part of an id like 'L023', 'L001', 'L23'."""
    m = re.search(r"(\d+)", str(lesson_id))
    if not m:
        return 1
    return max(1, min(130, int(m.group(1))))


def band_for_lesson(lesson_id: str) -> Band:
    """Return the difficulty Band for a lesson id (or plain number)."""
    if isinstance(lesson_id, int):
        n = max(1, min(130, lesson_id))
    else:
        n = _lesson_number(lesson_id)
    return _BY_NUMBER.get(n, BANDS[0])


def scaffold_level_for_lesson(lesson_id: str) -> str:
    """Return the learner skill level ('beginner'|'intermediate'|'advanced')
    appropriate for this point in the curriculum."""
    return band_for_lesson(lesson_id).scaffold


def auto_profile_for_lesson(lesson_id: str, learning_style: str = "visual"):
    """Build a LearnerProfile whose scaffolding matches the curriculum band.

    The learner picks *how* they learn (style); the curriculum decides
    *how much* scaffolding is appropriate at this stage.
    """
    from aivideo.adaptive.profiles import LearnerProfile, LEARNING_STYLES
    style = learning_style if learning_style in LEARNING_STYLES else "visual"
    scaffold = scaffold_level_for_lesson(lesson_id)
    # Early bands are slow-paced, later bands default faster
    pace = "moderate" if scaffold in ("beginner", "intermediate") else "fast"
    return LearnerProfile(
        learning_style  = style,
        skill_level     = scaffold,
        pace_preference = pace,
    )


def apply_difficulty(plan, lesson_id: str):
    """Stamp curriculum-band scaffolding hints onto every scene in a plan.

    Runs AFTER SceneAdapter so band level can tighten (never loosen)
    the scaffolding: a Foundation lesson stays beginner even if the
    learner selected intermediate.
    """
    band = band_for_lesson(lesson_id)
    for scene in getattr(plan, "scenes", []):
        v = scene.visual
        v["curriculum_band"]       = band.name
        v["curriculum_band_assume"] = band.assume
        # Tighten only: beginner band overrides a looser choice
        if band.scaffold == "beginner":
            v["adaptive_scaffolding"] = "maximum"
            v["adaptive_skill_level"] = "beginner"
        elif band.scaffold == "intermediate" and \
                v.get("adaptive_skill_level") == "beginner" and False:
            # never loosen an explicit beginner choice
            pass
        # advanced bands: leave the learner's own level alone
    return plan


def all_bands() -> list[dict]:
    """Serializable list of every band (for the API)."""
    return [
        {
            "name":     b.name,
            "lessons":  f"L{b.first:03d}-L{b.last:03d}",
            "assume":   b.assume,
            "scaffold": b.scaffold,
            "description": b.description,
        }
        for b in BANDS
    ]
