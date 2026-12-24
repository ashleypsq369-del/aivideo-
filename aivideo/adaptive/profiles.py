"""Learner profile definitions for the adaptive teaching layer.

A LearnerProfile captures *how* a learner prefers to receive content.
It drives the scene-adaptation logic in later phases but carries zero
dependency on any existing aivideo module – it is a plain data class.

Profiles are created either from a named preset (get_profile) or by
constructing LearnerProfile directly with custom values.

Usage
-----
    from aivideo.adaptive.profiles import get_profile, list_profiles

    profile = get_profile("visual_beginner")
    print(profile.learning_style)   # LearningStyle.VISUAL
    print(profile.to_dict())        # serialisable dict
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Literal


# ── Enumerated choices ────────────────────────────────────────────────────────
# Plain string enums (no Enum subclass) so they serialise trivially to JSON
# and stay compatible with the rest of your codebase which avoids Enum classes.

LEARNING_STYLES  = ("visual", "auditory", "kinesthetic", "reading_writing")
SKILL_LEVELS     = ("beginner", "intermediate", "advanced")
PACE_PREFERENCES = ("slow", "moderate", "fast")
PAUSE_FREQUENCIES = ("minimal", "moderate", "high")
REPETITION_LEVELS = ("low", "medium", "high")


# Keep these as lightweight aliases so callers can write
#   profile.learning_style == LearningStyle.VISUAL
# without importing an Enum.
class LearningStyle:
    VISUAL          = "visual"
    AUDITORY        = "auditory"
    KINESTHETIC     = "kinesthetic"
    READING_WRITING = "reading_writing"


class SkillLevel:
    BEGINNER     = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED     = "advanced"


class PacePreference:
    SLOW     = "slow"
    MODERATE = "moderate"
    FAST     = "fast"


# ── Core dataclass ────────────────────────────────────────────────────────────

@dataclass
class LearnerProfile:
    """Describes how a single learner prefers to receive lesson content.

    Attributes
    ----------
    learning_style : str
        Primary learning modality.  One of LEARNING_STYLES.
    skill_level : str
        Current skill level.  One of SKILL_LEVELS.
    pace_preference : str
        Preferred content pacing.  One of PACE_PREFERENCES.

    secondary_styles : list[str]
        Optional secondary learning styles for blended profiles.
    style_blend_ratios : dict[str, float]
        Fractional weights when blending styles, e.g.
        {"visual": 0.6, "kinesthetic": 0.4}.  Must sum to ≤ 1.0.
        Ignored when secondary_styles is empty.

    prefer_animations : bool
        Request animated diagram rendering (Standard / Cinematic quality).
    prefer_live_coding : bool
        Request live-typing code demonstrations over static slides.
    prefer_analogies : bool
        Ask the narration expander to inject real-world analogies.
    prefer_quizzes : bool
        Insert knowledge-check scenes after explanation scenes.

    pause_frequency : str
        How often to suggest pausing for self-practice.
    repetition_level : str
        How much key content is re-stated across scenes.

    high_contrast : bool
        Accessibility flag – passed to the slide renderer.
    large_text : bool
        Accessibility flag – increases minimum font sizes.
    """

    # Primary
    learning_style:  str = LearningStyle.VISUAL
    skill_level:     str = SkillLevel.BEGINNER
    pace_preference: str = PacePreference.MODERATE

    # Blending
    secondary_styles:    list = field(default_factory=list)
    style_blend_ratios:  dict = field(default_factory=dict)

    # Content preferences
    prefer_animations:  bool = True
    prefer_live_coding: bool = True
    prefer_analogies:   bool = True
    prefer_quizzes:     bool = True

    # Pacing
    pause_frequency:  str = "moderate"
    repetition_level: str = "medium"

    # Accessibility
    high_contrast: bool = False
    large_text:    bool = False

    # ── Validation ────────────────────────────────────────────────────────────

    def __post_init__(self) -> None:
        if self.learning_style not in LEARNING_STYLES:
            raise ValueError(
                f"learning_style must be one of {LEARNING_STYLES}, "
                f"got {self.learning_style!r}"
            )
        if self.skill_level not in SKILL_LEVELS:
            raise ValueError(
                f"skill_level must be one of {SKILL_LEVELS}, "
                f"got {self.skill_level!r}"
            )
        if self.pace_preference not in PACE_PREFERENCES:
            raise ValueError(
                f"pace_preference must be one of {PACE_PREFERENCES}, "
                f"got {self.pace_preference!r}"
            )
        for s in self.secondary_styles:
            if s not in LEARNING_STYLES:
                raise ValueError(
                    f"secondary_styles entry must be one of {LEARNING_STYLES}, "
                    f"got {s!r}"
                )
        if self.pause_frequency not in PAUSE_FREQUENCIES:
            raise ValueError(
                f"pause_frequency must be one of {PAUSE_FREQUENCIES}, "
                f"got {self.pause_frequency!r}"
            )
        if self.repetition_level not in REPETITION_LEVELS:
            raise ValueError(
                f"repetition_level must be one of {REPETITION_LEVELS}, "
                f"got {self.repetition_level!r}"
            )
        if self.style_blend_ratios:
            total = sum(self.style_blend_ratios.values())
            if total > 1.0 + 1e-6:
                raise ValueError(
                    f"style_blend_ratios must sum to ≤ 1.0, got {total:.3f}"
                )

    # ── Serialisation ─────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        """Return a JSON-serialisable dict (mirrors pipeline JSON conventions)."""
        return {
            "learning_style":    self.learning_style,
            "skill_level":       self.skill_level,
            "pace_preference":   self.pace_preference,
            "secondary_styles":  list(self.secondary_styles),
            "style_blend_ratios": dict(self.style_blend_ratios),
            "prefer_animations":  self.prefer_animations,
            "prefer_live_coding": self.prefer_live_coding,
            "prefer_analogies":   self.prefer_analogies,
            "prefer_quizzes":     self.prefer_quizzes,
            "pause_frequency":    self.pause_frequency,
            "repetition_level":   self.repetition_level,
            "high_contrast":      self.high_contrast,
            "large_text":         self.large_text,
        }

    @staticmethod
    def from_dict(data: dict) -> "LearnerProfile":
        """Reconstruct a LearnerProfile from a dict (e.g. loaded from JSON)."""
        return LearnerProfile(
            learning_style    = data.get("learning_style",    LearningStyle.VISUAL),
            skill_level       = data.get("skill_level",       SkillLevel.BEGINNER),
            pace_preference   = data.get("pace_preference",   PacePreference.MODERATE),
            secondary_styles  = data.get("secondary_styles",  []),
            style_blend_ratios= data.get("style_blend_ratios",{}),
            prefer_animations = data.get("prefer_animations", True),
            prefer_live_coding= data.get("prefer_live_coding",True),
            prefer_analogies  = data.get("prefer_analogies",  True),
            prefer_quizzes    = data.get("prefer_quizzes",    True),
            pause_frequency   = data.get("pause_frequency",   "moderate"),
            repetition_level  = data.get("repetition_level",  "medium"),
            high_contrast     = data.get("high_contrast",     False),
            large_text        = data.get("large_text",        False),
        )

    # ── Helpers ───────────────────────────────────────────────────────────────

    @property
    def is_blended(self) -> bool:
        """True when the profile combines more than one learning style."""
        return bool(self.secondary_styles)

    @property
    def tts_speed_factor(self) -> float:
        """Multiplicative factor to apply to the TTS speaking rate.

        The existing tts.py uses WORDS_PER_SEC = 2.6 as its baseline.
        Multiply by this factor before passing to any TTS wrapper.
        """
        return {
            PacePreference.SLOW:     0.85,
            PacePreference.MODERATE: 1.00,
            PacePreference.FAST:     1.15,
        }[self.pace_preference]

    @property
    def scene_duration_factor(self) -> float:
        """Multiplicative factor applied to target scene lengths."""
        return {
            PacePreference.SLOW:     1.30,
            PacePreference.MODERATE: 1.00,
            PacePreference.FAST:     0.75,
        }[self.pace_preference]

    @property
    def scaffolding_level(self) -> str:
        """Human-readable scaffolding level derived from skill level."""
        return {
            SkillLevel.BEGINNER:     "maximum",
            SkillLevel.INTERMEDIATE: "moderate",
            SkillLevel.ADVANCED:     "minimal",
        }[self.skill_level]

    def copy(self, **overrides) -> "LearnerProfile":
        """Return a shallow copy with optional field overrides."""
        d = self.to_dict()
        d.update(overrides)
        return LearnerProfile.from_dict(d)

    def __repr__(self) -> str:
        return (
            f"LearnerProfile("
            f"{self.learning_style}, "
            f"{self.skill_level}, "
            f"pace={self.pace_preference})"
        )


# ── Preset library ────────────────────────────────────────────────────────────
# Every preset is defined once and deep-copied on access so callers can
# mutate what get_profile() returns without poisoning the global state.

_PRESETS: dict[str, LearnerProfile] = {

    # ── Visual ────────────────────────────────────────────────────────────────
    "visual_beginner": LearnerProfile(
        learning_style  = LearningStyle.VISUAL,
        skill_level     = SkillLevel.BEGINNER,
        pace_preference = PacePreference.MODERATE,
        prefer_animations = True,
        prefer_quizzes    = True,
        repetition_level  = "high",
        pause_frequency   = "moderate",
    ),
    "visual_intermediate": LearnerProfile(
        learning_style  = LearningStyle.VISUAL,
        skill_level     = SkillLevel.INTERMEDIATE,
        pace_preference = PacePreference.MODERATE,
        prefer_animations = True,
        repetition_level  = "medium",
        pause_frequency   = "moderate",
    ),
    "visual_advanced": LearnerProfile(
        learning_style  = LearningStyle.VISUAL,
        skill_level     = SkillLevel.ADVANCED,
        pace_preference = PacePreference.FAST,
        prefer_animations = True,
        repetition_level  = "low",
        pause_frequency   = "minimal",
    ),

    # ── Auditory ──────────────────────────────────────────────────────────────
    "auditory_beginner": LearnerProfile(
        learning_style  = LearningStyle.AUDITORY,
        skill_level     = SkillLevel.BEGINNER,
        pace_preference = PacePreference.SLOW,
        prefer_animations = False,
        prefer_analogies  = True,
        repetition_level  = "high",
        pause_frequency   = "high",
    ),
    "auditory_intermediate": LearnerProfile(
        learning_style  = LearningStyle.AUDITORY,
        skill_level     = SkillLevel.INTERMEDIATE,
        pace_preference = PacePreference.MODERATE,
        prefer_analogies  = True,
        repetition_level  = "medium",
        pause_frequency   = "moderate",
    ),
    "auditory_advanced": LearnerProfile(
        learning_style  = LearningStyle.AUDITORY,
        skill_level     = SkillLevel.ADVANCED,
        pace_preference = PacePreference.MODERATE,
        prefer_analogies  = True,
        repetition_level  = "low",
        pause_frequency   = "minimal",
    ),

    # ── Kinesthetic ───────────────────────────────────────────────────────────
    "kinesthetic_beginner": LearnerProfile(
        learning_style  = LearningStyle.KINESTHETIC,
        skill_level     = SkillLevel.BEGINNER,
        pace_preference = PacePreference.MODERATE,
        prefer_live_coding = True,
        prefer_quizzes     = True,
        pause_frequency    = "high",
        repetition_level   = "high",
    ),
    "kinesthetic_intermediate": LearnerProfile(
        learning_style  = LearningStyle.KINESTHETIC,
        skill_level     = SkillLevel.INTERMEDIATE,
        pace_preference = PacePreference.MODERATE,
        prefer_live_coding = True,
        pause_frequency    = "moderate",
        repetition_level   = "medium",
    ),
    "kinesthetic_advanced": LearnerProfile(
        learning_style  = LearningStyle.KINESTHETIC,
        skill_level     = SkillLevel.ADVANCED,
        pace_preference = PacePreference.FAST,
        prefer_live_coding = True,
        pause_frequency    = "minimal",
        repetition_level   = "low",
    ),

    # ── Reading / Writing ─────────────────────────────────────────────────────
    "reading_beginner": LearnerProfile(
        learning_style  = LearningStyle.READING_WRITING,
        skill_level     = SkillLevel.BEGINNER,
        pace_preference = PacePreference.SLOW,
        prefer_animations = False,
        prefer_live_coding= False,
        repetition_level  = "high",
        pause_frequency   = "high",
    ),
    "reading_intermediate": LearnerProfile(
        learning_style  = LearningStyle.READING_WRITING,
        skill_level     = SkillLevel.INTERMEDIATE,
        pace_preference = PacePreference.MODERATE,
        prefer_animations = False,
        repetition_level  = "medium",
        pause_frequency   = "moderate",
    ),
    "reading_advanced": LearnerProfile(
        learning_style  = LearningStyle.READING_WRITING,
        skill_level     = SkillLevel.ADVANCED,
        pace_preference = PacePreference.FAST,
        prefer_animations = False,
        repetition_level  = "low",
        pause_frequency   = "minimal",
    ),

    # ── Blended ───────────────────────────────────────────────────────────────
    "visual_kinesthetic_beginner": LearnerProfile(
        learning_style     = LearningStyle.VISUAL,
        secondary_styles   = [LearningStyle.KINESTHETIC],
        style_blend_ratios = {"visual": 0.6, "kinesthetic": 0.4},
        skill_level        = SkillLevel.BEGINNER,
        pace_preference    = PacePreference.MODERATE,
        prefer_animations  = True,
        prefer_live_coding = True,
        pause_frequency    = "high",
        repetition_level   = "high",
    ),
}

# Public alias used by the existing learner_profiles.py reference at the root
PROFILE_PRESETS = _PRESETS


# ── Public helpers ────────────────────────────────────────────────────────────

def list_profiles() -> list[str]:
    """Return all available preset names, sorted alphabetically."""
    return sorted(_PRESETS.keys())


def get_profile(name: str) -> LearnerProfile:
    """Return a copy of the named preset profile.

    Parameters
    ----------
    name : str
        One of the keys returned by list_profiles().

    Raises
    ------
    KeyError
        If the name is not found.  The message lists available names.
    """
    if name not in _PRESETS:
        available = ", ".join(list_profiles())
        raise KeyError(
            f"Profile {name!r} not found. "
            f"Available profiles: {available}"
        )
    return deepcopy(_PRESETS[name])
