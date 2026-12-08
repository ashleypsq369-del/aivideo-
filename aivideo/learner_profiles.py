"""Learner profile system for adaptive video generation.

This module defines learner characteristics and profile presets for
generating personalized lesson videos.
"""

from dataclasses import dataclass, field
from typing import Literal
from enum import Enum


class LearningStyle(str, Enum):
    """Primary learning modality"""
    VISUAL = "visual"
    AUDITORY = "auditory"
    KINESTHETIC = "kinesthetic"
    READING_WRITING = "reading_writing"


class SkillLevel(str, Enum):
    """Learner's current skill level"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class PacePreference(str, Enum):
    """Preferred content pacing"""
    SLOW = "slow"
    MODERATE = "moderate"
    FAST = "fast"


@dataclass
class LearnerProfile:
    """Complete learner profile for video adaptation.
    
    Attributes:
        learning_style: Primary learning modality (visual/auditory/kinesthetic/reading)
        skill_level: Current skill level (beginner/intermediate/advanced)
        pace_preference: Preferred content speed (slow/moderate/fast)
        
        secondary_styles: Optional list of secondary learning styles for blending
        style_blend_ratios: Ratios for blending multiple styles (e.g., {"visual": 0.6, "kinesthetic": 0.4})
        
        prefer_animations: Whether to include animated diagrams and transitions
        prefer_live_coding: Whether to include live coding demonstrations
        prefer_analogies: Whether to include real-world analogies
        prefer_quizzes: Whether to include knowledge checks
        
        pause_frequency: How often to suggest pausing for practice
        repetition_level: How much to repeat key concepts
    """
    
    # Primary characteristics
    learning_style: LearningStyle = LearningStyle.VISUAL
    skill_level: SkillLevel = SkillLevel.BEGINNER
    pace_preference: PacePreference = PacePreference.MODERATE
    
    # Secondary learning styles (optional blend)
    secondary_styles: list[LearningStyle] = field(default_factory=list)
    style_blend_ratios: dict[str, float] = field(default_factory=dict)
    
    # Engagement preferences
    prefer_animations: bool = True
    prefer_live_coding: bool = True
    prefer_analogies: bool = True
    prefer_quizzes: bool = True
    
    # Pacing controls
    pause_frequency: Literal["minimal", "moderate", "high"] = "moderate"
    repetition_level: Literal["low", "medium", "high"] = "medium"
    
    # Accessibility
    high_contrast: bool = False
    large_text: bool = False
    
    def to_dict(self):
        """Export profile as dictionary"""
        return {
            "learning_style": self.learning_style.value,
            "skill_level": self.skill_level.value,
            "pace_preference": self.pace_preference.value,
            "secondary_styles": [s.value for s in self.secondary_styles],
            "style_blend_ratios": self.style_blend_ratios,
            "prefer_animations": self.prefer_animations,
            "prefer_live_coding": self.prefer_live_coding,
            "prefer_analogies": self.prefer_analogies,
            "prefer_quizzes": self.prefer_quizzes,
            "pause_frequency": self.pause_frequency,
            "repetition_level": self.repetition_level,
            "high_contrast": self.high_contrast,
            "large_text": self.large_text,
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'LearnerProfile':
        """Create profile from dictionary"""
        return LearnerProfile(
            learning_style=LearningStyle(data.get("learning_style", "visual")),
            skill_level=SkillLevel(data.get("skill_level", "beginner")),
            pace_preference=PacePreference(data.get("pace_preference", "moderate")),
            secondary_styles=[LearningStyle(s) for s in data.get("secondary_styles", [])],
            style_blend_ratios=data.get("style_blend_ratios", {}),
            prefer_animations=data.get("prefer_animations", True),
            prefer_live_coding=data.get("prefer_live_coding", True),
            prefer_analogies=data.get("prefer_analogies", True),
            prefer_quizzes=data.get("prefer_quizzes", True),
            pause_frequency=data.get("pause_frequency", "moderate"),
            repetition_level=data.get("repetition_level", "medium"),
            high_contrast=data.get("high_contrast", False),
            large_text=data.get("large_text", False),
        )


# Profile presets for quick selection
PROFILE_PRESETS = {
    # Visual learners - prefer diagrams, animations, color coding
    "visual_beginner": LearnerProfile(
        learning_style=LearningStyle.VISUAL,
        skill_level=SkillLevel.BEGINNER,
        pace_preference=PacePreference.MODERATE,
        prefer_animations=True,
        prefer_quizzes=True,
        repetition_level="high",
        pause_frequency="moderate",
    ),
    "visual_intermediate": LearnerProfile(
        learning_style=LearningStyle.VISUAL,
        skill_level=SkillLevel.INTERMEDIATE,
        pace_preference=PacePreference.MODERATE,
        prefer_animations=True,
        repetition_level="medium",
        pause_frequency="moderate",
    ),
    "visual_advanced": LearnerProfile(
        learning_style=LearningStyle.VISUAL,
        skill_level=SkillLevel.ADVANCED,
        pace_preference=PacePreference.FAST,
        prefer_animations=True,
        repetition_level="low",
        pause_frequency="minimal",
    ),
    
    # Auditory learners - prefer detailed narration, analogies, discussions
    "auditory_beginner": LearnerProfile(
        learning_style=LearningStyle.AUDITORY,
        skill_level=SkillLevel.BEGINNER,
        pace_preference=PacePreference.SLOW,
        prefer_animations=False,
        prefer_analogies=True,
        repetition_level="high",
        pause_frequency="high",
    ),
    "auditory_intermediate": LearnerProfile(
        learning_style=LearningStyle.AUDITORY,
        skill_level=SkillLevel.INTERMEDIATE,
        pace_preference=PacePreference.MODERATE,
        prefer_analogies=True,
        repetition_level="medium",
    ),
    "auditory_advanced": LearnerProfile(
        learning_style=LearningStyle.AUDITORY,
        skill_level=SkillLevel.ADVANCED,
        pace_preference=PacePreference.MODERATE,
        prefer_analogies=True,
        repetition_level="low",
    ),
    
    # Kinesthetic learners - prefer hands-on, live coding, step-by-step
    "kinesthetic_beginner": LearnerProfile(
        learning_style=LearningStyle.KINESTHETIC,
        skill_level=SkillLevel.BEGINNER,
        pace_preference=PacePreference.MODERATE,
        prefer_live_coding=True,
        prefer_quizzes=True,
        pause_frequency="high",
        repetition_level="high",
    ),
    "kinesthetic_intermediate": LearnerProfile(
        learning_style=LearningStyle.KINESTHETIC,
        skill_level=SkillLevel.INTERMEDIATE,
        pace_preference=PacePreference.MODERATE,
        prefer_live_coding=True,
        pause_frequency="moderate",
        repetition_level="medium",
    ),
    "kinesthetic_advanced": LearnerProfile(
        learning_style=LearningStyle.KINESTHETIC,
        skill_level=SkillLevel.ADVANCED,
        pace_preference=PacePreference.FAST,
        prefer_live_coding=True,
        pause_frequency="minimal",
        repetition_level="low",
    ),
    
    # Reading/Writing learners - prefer text, documentation, annotations
    "reading_beginner": LearnerProfile(
        learning_style=LearningStyle.READING_WRITING,
        skill_level=SkillLevel.BEGINNER,
        pace_preference=PacePreference.SLOW,
        prefer_animations=False,
        repetition_level="high",
    ),
    "reading_intermediate": LearnerProfile(
        learning_style=LearningStyle.READING_WRITING,
        skill_level=SkillLevel.INTERMEDIATE,
        pace_preference=PacePreference.MODERATE,
        repetition_level="medium",
    ),
    "reading_advanced": LearnerProfile(
        learning_style=LearningStyle.READING_WRITING,
        skill_level=SkillLevel.ADVANCED,
        pace_preference=PacePreference.FAST,
        repetition_level="low",
    ),
    
    # Blended profiles - combine multiple styles
    "visual_kinesthetic": LearnerProfile(
        learning_style=LearningStyle.VISUAL,
        secondary_styles=[LearningStyle.KINESTHETIC],
        style_blend_ratios={"visual": 0.6, "kinesthetic": 0.4},
        skill_level=SkillLevel.BEGINNER,
        pace_preference=PacePreference.MODERATE,
        prefer_animations=True,
        prefer_live_coding=True,
        pause_frequency="high",
    ),
}


def get_profile(name: str) -> LearnerProfile:
    """Get a profile preset by name.
    
    Args:
        name: Profile preset name (e.g., "visual_beginner")
    
    Returns:
        LearnerProfile instance
    
    Raises:
        KeyError: If profile name not found
    """
    if name not in PROFILE_PRESETS:
        available = ", ".join(PROFILE_PRESETS.keys())
        raise KeyError(f"Profile '{name}' not found. Available: {available}")
    
    return PROFILE_PRESETS[name]


def list_profiles() -> list[str]:
    """List all available profile preset names."""
    return list(PROFILE_PRESETS.keys())
