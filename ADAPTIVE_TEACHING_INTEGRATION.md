# Adaptive Teaching System Integration Plan

## Overview

This document details how to extend the existing aivideo engine to support the comprehensive multi-learner teaching system with visual, auditory, kinesthetic, and reading/writing profiles.

## Current System Capabilities

The aivideo engine already has:

1. **Multi-format support**: Deep Dive, Brief, Critique, Debate
2. **Quality levels**: Draft, Standard, Cinematic
3. **Multiple visual designs**: 23 designs (intro slides, hero designs, card types)
4. **Multiple TTS engines**: Kokoro, edge-tts, eSpeak
5. **Animation system**: MoviePy-based animations
6. **Local/cloud planning**: Rules-based, Ollama, llama.cpp, Claude
7. **Scene-based architecture**: Already segments lessons into scenes
8. **Teaching role support**: explain, worked_example, guided_practice, misconception, recap

## Required Extensions

### 1. Learner Profile System

```python
# aivideo/learner_profiles.py

from dataclasses import dataclass, field
from typing import Literal
from enum import Enum

class LearningStyle(str, Enum):
    VISUAL = "visual"
    AUDITORY = "auditory"
    KINESTHETIC = "kinesthetic"
    READING_WRITING = "reading_writing"

class SkillLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class PacePreference(str, Enum):
    SLOW = "slow"
    MODERATE = "moderate"
    FAST = "fast"

@dataclass
class LearnerProfile:
    """Complete learner profile for video adaptation"""
    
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
    
    def to_dict(self):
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
        }


# Profile presets for quick selection
PROFILE_PRESETS = {
    "visual_beginner": LearnerProfile(
        learning_style=LearningStyle.VISUAL,
        skill_level=SkillLevel.BEGINNER,
        pace_preference=PacePreference.MODERATE,
        prefer_animations=True,
        repetition_level="high",
    ),
    "auditory_beginner": LearnerProfile(
        learning_style=LearningStyle.AUDITORY,
        skill_level=SkillLevel.BEGINNER,
        pace_preference=PacePreference.SLOW,
        prefer_analogies=True,
        repetition_level="high",
    ),
    "kinesthetic_beginner": LearnerProfile(
        learning_style=LearningStyle.KINESTHETIC,
        skill_level=SkillLevel.BEGINNER,
        pace_preference=PacePreference.MODERATE,
        prefer_live_coding=True,
        pause_frequency="high",
    ),
    "visual_intermediate": LearnerProfile(
        learning_style=LearningStyle.VISUAL,
        skill_level=SkillLevel.INTERMEDIATE,
        pace_preference=PacePreference.MODERATE,
    ),
    "kinesthetic_advanced": LearnerProfile(
        learning_style=LearningStyle.KINESTHETIC,
        skill_level=SkillLevel.ADVANCED,
        pace_preference=PacePreference.FAST,
        pause_frequency="minimal",
        repetition_level="low",
    ),
}
```

### 2. Adaptive Scene Builder

Extend the existing scene builder to adapt content based on learner profile:

```python
# aivideo/adaptive_planner.py

from aivideo.models import Scene, ScenePlan
from aivideo.learner_profiles import LearnerProfile, LearningStyle, SkillLevel

class AdaptiveSceneBuilder:
    """Adapts scene content and structure based on learner profile"""
    
    def __init__(self, profile: LearnerProfile):
        self.profile = profile
    
    def adapt_scene_plan(self, base_plan: ScenePlan) -> ScenePlan:
        """Transform a base lesson plan for the learner profile"""
        
        adapted_scenes = []
        
        for scene in base_plan.scenes:
            adapted_scene = self._adapt_scene(scene)
            adapted_scenes.append(adapted_scene)
            
            # Add extra scaffolding for beginners
            if self.profile.skill_level == SkillLevel.BEGINNER:
                if scene.teaching_role == "explain":
                    # Add knowledge check after explanation
                    if self.profile.prefer_quizzes:
                        adapted_scenes.append(self._create_knowledge_check(scene))
        
        # Adjust overall structure by learning style
        if self.profile.learning_style == LearningStyle.KINESTHETIC:
            adapted_scenes = self._add_practice_breaks(adapted_scenes)
        
        return ScenePlan(
            topic=base_plan.topic,
            scenes=adapted_scenes,
            format=base_plan.format,
            length=base_plan.length,
            language=base_plan.language,
            focus=base_plan.focus,
        )
    
    def _adapt_scene(self, scene: Scene) -> Scene:
        """Adapt individual scene based on learning style"""
        
        adapted = Scene(**scene.to_dict())  # Copy
        
        # Visual learners: emphasize diagrams
        if self.profile.learning_style == LearningStyle.VISUAL:
            adapted.visual = self._enhance_visual_design(scene)
            adapted.narration = self._condense_narration(scene.narration)
        
        # Auditory learners: expand narration
        elif self.profile.learning_style == LearningStyle.AUDITORY:
            adapted.narration = self._expand_narration(scene)
            adapted.visual = self._simplify_visuals(scene.visual)
        
        # Kinesthetic learners: add interaction prompts
        elif self.profile.learning_style == LearningStyle.KINESTHETIC:
            adapted.narration = self._add_action_prompts(scene.narration)
            adapted.visual = self._add_pause_points(scene.visual)
        
        # Adjust complexity for skill level
        if self.profile.skill_level == SkillLevel.BEGINNER:
            adapted.narration = self._add_scaffolding(adapted.narration)
        elif self.profile.skill_level == SkillLevel.ADVANCED:
            adapted.narration = self._remove_scaffolding(adapted.narration)
        
        return adapted
    
    def _enhance_visual_design(self, scene: Scene) -> dict:
        """Prioritize rich visual content"""
        visual = scene.visual.copy()
        
        # Force whiteboard diagrams for concept scenes
        if scene.teaching_role == "explain" and "desktop_steps" not in visual:
            visual["force_diagram"] = True
            visual["diagram_complexity"] = "detailed"
        
        # Add color coding
        visual["use_color_coding"] = True
        
        # Request animations
        visual["animation_level"] = "high"
        
        return visual
    
    def _expand_narration(self, scene: Scene) -> str:
        """Expand narration with analogies and detailed explanations"""
        
        narration = scene.narration
        
        # Add conversational elements
        if scene.teaching_role == "explain":
            narration = f"Let me explain this in detail. {narration}"
            narration += " Let's think about this another way..."
        
        # Add rhetorical questions
        if "?" not in narration:
            narration += " Does that make sense?"
        
        # Slow down with pauses
        narration = narration.replace(". ", ". [PAUSE] ")
        
        return narration
    
    def _add_action_prompts(self, narration: str) -> str:
        """Add hands-on prompts for kinesthetic learners"""
        
        prompts = [
            "Now you try this yourself. Pause the video and code along.",
            "Open your editor and type this with me.",
            "Let's build this together, step by step.",
        ]
        
        # Insert action prompt at start
        return f"{prompts[0]} {narration}"
    
    def _add_pause_points(self, visual: dict) -> dict:
        """Add interactive pause prompts"""
        visual = visual.copy()
        visual["pause_prompts"] = True
        visual["pause_duration"] = 5  # seconds
        visual["pause_message"] = "⏸ PAUSE HERE: Try it yourself"
        return visual
    
    def _create_knowledge_check(self, source_scene: Scene) -> Scene:
        """Create a quick quiz based on the concept"""
        
        # Extract key concept from narration
        concept = source_scene.title
        
        return Scene(
            kind="quiz",
            title=f"Quick Check: {concept}",
            question=f"What did we just learn about {concept}?",
            options=[
                "Option A (placeholder)",
                "Option B (placeholder)", 
                "Option C (placeholder)",
            ],
            answer_index=0,
            narration="Let's check your understanding with a quick question.",
            teaching_role="recall",
        )
    
    def _add_practice_breaks(self, scenes: list[Scene]) -> list[Scene]:
        """Insert practice opportunities for kinesthetic learners"""
        
        result = []
        for i, scene in enumerate(scenes):
            result.append(scene)
            
            # After every 2-3 concept scenes, add practice
            if scene.teaching_role == "explain" and i % 3 == 2:
                practice_scene = Scene(
                    kind="bullets",
                    title="🎯 Practice Challenge",
                    bullets=[
                        "Pause the video",
                        "Try implementing what you just learned",
                        "Resume when you're ready",
                    ],
                    narration="Your turn! Pause here and practice on your own.",
                    teaching_role="guided_practice",
                    visual={"design": "task", "pause_prompt": True},
                )
                result.append(practice_scene)
        
        return result
    
    def _condense_narration(self, narration: str) -> str:
        """Shorten narration for visual learners (visuals do the talking)"""
        # Keep it concise - visual learners prefer to see, not hear long explanations
        sentences = narration.split(". ")
        if len(sentences) > 3:
            return ". ".join(sentences[:3]) + "."
        return narration
    
    def _simplify_visuals(self, visual: dict) -> dict:
        """Reduce visual complexity for auditory learners"""
        visual = visual.copy()
        visual["animation_level"] = "minimal"
        visual["diagram_complexity"] = "simple"
        return visual
    
    def _add_scaffolding(self, narration: str) -> str:
        """Add beginner-friendly scaffolding"""
        additions = [
            "Don't worry if this seems complex at first.",
            "We'll break this down into small steps.",
            "Remember, everyone starts here.",
        ]
        return f"{additions[0]} {narration}"
    
    def _remove_scaffolding(self, narration: str) -> str:
        """Remove beginner scaffolding for advanced learners"""
        # Remove phrases like "don't worry", "step by step", etc.
        phrases_to_remove = [
            "Don't worry",
            "Let's break this down",
            "step by step",
            "slowly",
        ]
        result = narration
        for phrase in phrases_to_remove:
            result = result.replace(phrase, "")
        return result
```

### 3. Extended Visual Director

Enhance the existing visual director to respect learning styles:

```python
# aivideo/adaptive_visuals.py

from aivideo.learner_profiles import LearnerProfile, LearningStyle

class AdaptiveVisualDirector:
    """Extends visual director with learning-style awareness"""
    
    def __init__(self, profile: LearnerProfile):
        self.profile = profile
    
    def select_design(self, scene, narration: str) -> dict:
        """Choose visual design based on content AND learner profile"""
        
        # Base design from existing dispatcher logic
        from aivideo.desktop_lesson import desktop_steps
        base_visual = scene.visual.copy()
        
        # Override based on learning style
        if self.profile.learning_style == LearningStyle.VISUAL:
            return self._visual_learner_design(scene, narration)
        
        elif self.profile.learning_style == LearningStyle.AUDITORY:
            return self._auditory_learner_design(scene, narration)
        
        elif self.profile.learning_style == LearningStyle.KINESTHETIC:
            return self._kinesthetic_learner_design(scene, narration)
        
        else:  # READING_WRITING
            return self._reading_writing_design(scene, narration)
    
    def _visual_learner_design(self, scene, narration: str) -> dict:
        """Maximize visual content, minimize text"""
        
        return {
            "prefer_diagrams": True,
            "prefer_animations": True,
            "prefer_color_coding": True,
            "text_density": "low",
            "diagram_complexity": "high",
            "animation_speed": "moderate",
            "use_icons": True,
            "use_illustrations": True,
        }
    
    def _auditory_learner_design(self, scene, narration: str) -> dict:
        """Simple visuals, focus on narration"""
        
        return {
            "prefer_diagrams": False,
            "prefer_animations": False,
            "text_density": "low",  # Minimal text, narration is primary
            "background_complexity": "minimal",
            "instructor_presence": True,  # Show instructor
            "diagram_complexity": "simple",
            "animation_speed": "slow",
        }
    
    def _kinesthetic_learner_design(self, scene, narration: str) -> dict:
        """Live coding, step-by-step, interactive"""
        
        return {
            "prefer_live_coding": True,
            "prefer_step_by_step": True,
            "show_terminal": True,
            "show_code_editor": True,
            "pause_prompts": True,
            "progress_indicators": True,
            "checklist_visible": True,
            "animation_speed": "real_time",
        }
    
    def _reading_writing_design(self, scene, narration: str) -> dict:
        """Text-heavy, annotations, documentation style"""
        
        return {
            "text_density": "high",
            "show_code_annotations": True,
            "show_documentation": True,
            "prefer_text_overlays": True,
            "bullet_points": "detailed",
            "diagram_complexity": "moderate",
            "annotation_style": "verbose",
        }
```

### 4. Adaptive Voice and Pacing

```python
# aivideo/adaptive_tts.py

from aivideo.learner_profiles import LearnerProfile, PacePreference, LearningStyle

class AdaptiveTTSConfig:
    """Configure TTS based on learner preferences"""
    
    @staticmethod
    def get_tts_parameters(profile: LearnerProfile) -> dict:
        """Return TTS configuration for profile"""
        
        config = {
            "engine": "kokoro",  # Default
            "voice": "af_heart",
            "speed": 1.0,
            "pause_duration": 0.5,
        }
        
        # Adjust speed for pace preference
        if profile.pace_preference == PacePreference.SLOW:
            config["speed"] = 0.85
            config["pause_duration"] = 1.0
        elif profile.pace_preference == PacePreference.FAST:
            config["speed"] = 1.15
            config["pause_duration"] = 0.3
        
        # Auditory learners need clearer, slower speech
        if profile.learning_style == LearningStyle.AUDITORY:
            config["speed"] = max(0.9, config["speed"] - 0.1)
            config["pause_duration"] *= 1.5
            config["emphasis_enabled"] = True
        
        # Kinesthetic learners need directive, energetic tone
        if profile.learning_style == LearningStyle.KINESTHETIC:
            config["tone"] = "energetic"
            config["directive_style"] = True
        
        return config
    
    @staticmethod
    def adjust_narration_timing(narration: str, profile: LearnerProfile) -> str:
        """Insert pauses based on profile"""
        
        result = narration
        
        # Add strategic pauses for auditory learners
        if profile.learning_style == LearningStyle.AUDITORY:
            # Pause after key concepts
            result = result.replace(". ", ". [PAUSE 1s] ")
            result = result.replace("? ", "? [PAUSE 1.5s] ")
        
        # Add action pauses for kinesthetic learners
        if profile.learning_style == LearningStyle.KINESTHETIC:
            if "try" in result.lower() or "code" in result.lower():
                result += " [PAUSE 3s]"
        
        return result
```

### 5. Update Pipeline Integration

Modify the main pipeline to use adaptive system:

```python
# aivideo/pipeline.py (modifications)

def build_video(
    source: str,
    outdir: str,
    *,
    learner_profile: LearnerProfile = None,  # NEW PARAMETER
    # ... existing parameters
):
    """Main pipeline with adaptive support"""
    
    # Use default profile if none provided
    if learner_profile is None:
        learner_profile = PROFILE_PRESETS["visual_beginner"]
    
    # Save profile to output
    profile_path = os.path.join(outdir, "learner_profile.json")
    with open(profile_path, "w") as f:
        json.dump(learner_profile.to_dict(), f, indent=2)
    
    # ... existing ingestion ...
    
    # Build base scene plan
    base_plan = planner.plan_lesson(source, ...)
    
    # ADAPT scene plan to learner profile
    adaptive_builder = AdaptiveSceneBuilder(learner_profile)
    adapted_plan = adaptive_builder.adapt_scene_plan(base_plan)
    
    # Save both plans for comparison
    with open(os.path.join(outdir, "base_scene_plan.json"), "w") as f:
        json.dump(base_plan.to_dict(), f, indent=2)
    
    with open(os.path.join(outdir, "adapted_scene_plan.json"), "w") as f:
        json.dump(adapted_plan.to_dict(), f, indent=2)
    
    # Use adapted plan for rendering
    plan = adapted_plan
    
    # Configure TTS for profile
    tts_config = AdaptiveTTSConfig.get_tts_parameters(learner_profile)
    
    # ... rest of pipeline with adapted plan ...
```

### 6. Studio UI Updates

Add learner profile selection to the web interface:

```python
# app.py (updates)

from aivideo.learner_profiles import LearnerProfile, PROFILE_PRESETS, LearningStyle, SkillLevel, PacePreference

class JobRequest(BaseModel):
    # ... existing fields ...
    
    # NEW: Learner profile fields
    learning_style: LearningStyle = LearningStyle.VISUAL
    skill_level: SkillLevel = SkillLevel.BEGINNER
    pace_preference: PacePreference = PacePreference.MODERATE
    
    # Or use preset
    profile_preset: str | None = None  # e.g., "visual_beginner"
    
    def get_learner_profile(self) -> LearnerProfile:
        """Get learner profile from request"""
        if self.profile_preset and self.profile_preset in PROFILE_PRESETS:
            return PROFILE_PRESETS[self.profile_preset]
        
        return LearnerProfile(
            learning_style=self.learning_style,
            skill_level=self.skill_level,
            pace_preference=self.pace_preference,
        )

# Update render function
def _render_job(job_id: str, req: JobRequest | None = None) -> None:
    # ... 
    
    learner_profile = req.get_learner_profile() if req else None
    
    build_video(
        source=source_text,
        outdir=outdir,
        learner_profile=learner_profile,
        # ... other params
    )
```

### 7. Batch Generation for All Profiles

For generating multiple versions of the same lesson:

```python
# aivideo/batch_adaptive.py

def generate_all_profile_versions(
    lesson_source: str,
    base_output_dir: str,
    lesson_id: str = "L001",
):
    """Generate lesson for all learner profile combinations"""
    
    profiles_to_generate = [
        ("visual_beginner", PROFILE_PRESETS["visual_beginner"]),
        ("visual_intermediate", PROFILE_PRESETS["visual_intermediate"]),
        ("auditory_beginner", PROFILE_PRESETS["auditory_beginner"]),
        ("kinesthetic_beginner", PROFILE_PRESETS["kinesthetic_beginner"]),
        ("kinesthetic_advanced", PROFILE_PRESETS["kinesthetic_advanced"]),
    ]
    
    results = []
    
    for profile_name, profile in profiles_to_generate:
        print(f"\n{'='*60}")
        print(f"Generating: {lesson_id}_{profile_name}")
        print(f"{'='*60}\n")
        
        output_dir = os.path.join(base_output_dir, lesson_id, profile_name)
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            build_video(
                source=lesson_source,
                outdir=output_dir,
                learner_profile=profile,
                topic=f"{lesson_id} - {profile_name}",
            )
            
            results.append({
                "lesson_id": lesson_id,
                "profile": profile_name,
                "status": "success",
                "output": output_dir,
            })
            
        except Exception as e:
            results.append({
                "lesson_id": lesson_id,
                "profile": profile_name,
                "status": "failed",
                "error": str(e),
            })
    
    # Save generation report
    report_path = os.path.join(base_output_dir, f"{lesson_id}_generation_report.json")
    with open(report_path, "w") as f:
        json.dump(results, f, indent=2)
    
    return results


def generate_full_curriculum(
    manuscripts_dir: str,
    output_base: str,
    lesson_range: tuple[int, int] = (1, 130),
):
    """Generate all 130 lessons × all profiles"""
    
    for lesson_num in range(lesson_range[0], lesson_range[1] + 1):
        lesson_id = f"L{lesson_num:03d}"
        manuscript_path = os.path.join(manuscripts_dir, f"{lesson_id}.docx")
        
        if not os.path.exists(manuscript_path):
            print(f"⚠️  Manuscript not found: {manuscript_path}")
            continue
        
        print(f"\n{'#'*70}")
        print(f"# Processing {lesson_id} ({lesson_num}/{lesson_range[1]})")
        print(f"{'#'*70}\n")
        
        # Read manuscript
        with open(manuscript_path, "rb") as f:
            manuscript_data = f.read()
        
        from aivideo.manuscript_ingest import parse_manuscript_bytes
        lesson_pack = parse_manuscript_bytes(manuscript_data)
        
        # Generate all profile versions
        generate_all_profile_versions(
            lesson_source=lesson_pack,
            base_output_dir=output_base,
            lesson_id=lesson_id,
        )
```

## Implementation Phases

### Phase 1: Foundation (Weeks 1-2)
- [ ] Create learner profile data structures
- [ ] Add profile presets
- [ ] Update JobRequest model
- [ ] Update Studio UI with profile selector

### Phase 2: Adaptive Logic (Weeks 3-4)
- [ ] Build AdaptiveSceneBuilder
- [ ] Build AdaptiveVisualDirector
- [ ] Build AdaptiveTTSConfig
- [ ] Integrate into main pipeline

### Phase 3: Testing & Refinement (Weeks 5-6)
- [ ] Generate test videos for each profile type
- [ ] Compare visual/auditory/kinesthetic outputs
- [ ] Refine adaptation algorithms
- [ ] A/B test with real learners

### Phase 4: Batch Production (Weeks 7-8)
- [ ] Build batch generation scripts
- [ ] Set up parallel rendering infrastructure
- [ ] Generate all 130 lessons × 5 profiles = 650 videos
- [ ] Quality assurance on sample videos

### Phase 5: Analytics & Optimization (Weeks 9-10)
- [ ] Track completion rates per profile
- [ ] Track comprehension scores per profile
- [ ] Gather learner satisfaction data
- [ ] Refine profiles based on data

## Directory Structure for Multi-Profile Output

```
output/
└── lessons/
    ├── L001_How_the_Web_Works/
    │   ├── visual_beginner/
    │   │   ├── lesson.mp4
    │   │   ├── scene_plan.json
    │   │   ├── learner_profile.json
    │   │   ├── transcript.txt
    │   │   └── ...
    │   ├── visual_intermediate/
    │   │   └── ...
    │   ├── auditory_beginner/
    │   │   └── ...
    │   ├── kinesthetic_beginner/
    │   │   └── ...
    │   └── kinesthetic_advanced/
    │       └── ...
    ├── L002_HTML_Structure/
    │   └── [same structure]
    └── ...
```

## Expected Outcomes

With this system integrated, you'll be able to:

1. **Generate targeted videos**: Each learner gets content optimized for how they learn best
2. **Maintain single source of truth**: One lesson manuscript → multiple adapted outputs
3. **Scale efficiently**: Automated batch processing for all 130 lessons
4. **Measure effectiveness**: Track which profiles lead to better learning outcomes
5. **Iterate quickly**: Adjust adaptation logic and regenerate specific profile versions

## Key Advantages Over Manual Creation

- **Consistency**: All adaptations follow the same logic
- **Speed**: Generate 5-10 versions in the time it takes to manually create 1
- **Experimentation**: Easy to test different adaptation strategies
- **Personalization**: Learners get content that matches their style
- **Scalability**: Works for 1 lesson or 1,000 lessons

## Next Steps

1. Review this integration plan
2. Decide which profile types to prioritize (suggest: visual_beginner, kinesthetic_beginner, auditory_beginner)
3. Create sample adaptations for Lesson 1 to validate approach
4. Gather feedback from test learners
5. Refine and scale to full curriculum
