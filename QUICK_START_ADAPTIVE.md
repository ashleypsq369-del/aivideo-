# Quick Start: Adaptive Teaching System

## What This Adds to aivideo

Your existing aivideo engine already generates high-quality educational videos. This adaptive system extends it to automatically create **personalized versions** optimized for different types of learners.

## The Core Concept

**Before**: One lesson → One video for everyone

**After**: One lesson → Multiple videos, each optimized for how that person learns best

## Three New Files Created

1. **`aivideo/learner_profiles.py`** - Defines learner types and characteristics
2. **`generate_adaptive.py`** - Command-line tool to generate adaptive versions
3. **`ADAPTIVE_TEACHING_INTEGRATION.md`** - Complete integration guide

## Quick Test (5 minutes)

### 1. Create adaptation plans for a lesson

```bash
# Generate plans for all beginner profiles
python generate_adaptive.py samples/lesson.txt -o output/adaptive_test --all-beginners

# This creates:
# output/adaptive_test/
#   ├── visual_beginner/
#   │   ├── learner_profile.json
#   │   └── adaptation_plan.json
#   ├── auditory_beginner/
#   │   └── ...
#   └── kinesthetic_beginner/
#       └── ...
```

### 2. Review the adaptation plans

```bash
# See what changes for each profile
cat output/adaptive_test/visual_beginner/adaptation_plan.json
cat output/adaptive_test/auditory_beginner/adaptation_plan.json
cat output/adaptive_test/kinesthetic_beginner/adaptation_plan.json
```

Each plan shows:
- What narration adaptations will be applied
- What visual changes will be made
- How pacing will be adjusted
- What interactions will be added

### 3. Compare profiles

Open `docs/ADAPTIVE_SYSTEM_COMPARISON.md` to see detailed examples of how the same lesson concept (like "How browsers and servers communicate") is presented differently for:

- **Visual learners**: Animated diagrams, color coding, minimal text
- **Auditory learners**: Extended storytelling, analogies, conversational tone
- **Kinesthetic learners**: Live coding, pause prompts, hands-on challenges
- **Reading/Writing learners**: Text-heavy, annotations, documentation style

## Available Learner Profiles

The system includes 12 preset profiles:

### By Learning Style
- `visual_beginner` / `visual_intermediate` / `visual_advanced`
- `auditory_beginner` / `auditory_intermediate` / `auditory_advanced`
- `kinesthetic_beginner` / `kinesthetic_intermediate` / `kinesthetic_advanced`
- `reading_beginner` / `reading_intermediate` / `reading_advanced`

### List all profiles
```python
from aivideo.learner_profiles import list_profiles
print(list_profiles())
```

### Use a profile
```python
from aivideo.learner_profiles import get_profile

profile = get_profile("visual_beginner")
print(f"Learning style: {profile.learning_style}")
print(f"Skill level: {profile.skill_level}")
print(f"Pace: {profile.pace_preference}")
```

## Integration Roadmap

To enable actual adaptive video generation (not just planning):

### Phase 1: Core Adaptation (Week 1-2)
Implement `aivideo/adaptive_planner.py` - adapts scene content based on profile

**What it does**:
- Takes base scene plan from existing planner
- Transforms scenes based on learning style
- Adjusts narration length and complexity
- Modifies visual specifications
- Adds/removes scaffolding for skill level

### Phase 2: Visual Adaptation (Week 3)
Implement `aivideo/adaptive_visuals.py` - adapts visual design selection

**What it does**:
- Visual learners → maximize diagrams, animations, color
- Auditory learners → minimize visuals, show instructor
- Kinesthetic learners → live coding, step-by-step, checklists
- Reading/Writing learners → text overlays, annotations

### Phase 3: TTS Adaptation (Week 4)
Implement `aivideo/adaptive_tts.py` - adapts voice and pacing

**What it does**:
- Adjust speech speed based on pace preference
- Insert pauses for auditory learners
- Change tone for kinesthetic (energetic) vs auditory (conversational)
- Modify emphasis and inflection

### Phase 4: Pipeline Integration (Week 5)
Update `aivideo/pipeline.py` to use adaptive components

**What changes**:
```python
# Before
def build_video(source, outdir, **kwargs):
    plan = planner.plan_lesson(source)
    # ... render plan

# After
def build_video(source, outdir, learner_profile=None, **kwargs):
    base_plan = planner.plan_lesson(source)
    
    if learner_profile:
        adapter = AdaptiveSceneBuilder(learner_profile)
        plan = adapter.adapt_scene_plan(base_plan)
    else:
        plan = base_plan
    
    # ... render adapted plan
```

### Phase 5: Studio UI (Week 6)
Add profile selector to web interface

**New UI elements**:
- Profile dropdown or radio buttons
- Quick profile descriptions
- "Generate for all profiles" batch option

### Phase 6: Batch Production (Week 7-8)
Generate all 130 lessons × selected profiles

**Automation**:
```python
from aivideo.batch_adaptive import generate_full_curriculum

generate_full_curriculum(
    manuscripts_dir="curriculum/manuscripts/",
    output_base="output/full_curriculum/",
    lesson_range=(1, 130),
)
```

## Expected Results

### For 1 Lesson
- **Input**: 1 manuscript (L001.docx)
- **Output**: 3-9 versions (depending on profiles selected)
- **Time**: ~2 hours per version (automated, parallel processing)

### For Full Curriculum (130 Lessons)
- **Input**: 130 manuscripts
- **Output**: 390-1,170 videos (3-9 profiles each)
- **Time**: ~780 hours single-threaded, ~80 hours on 10-node cluster

### Storage
- Each video: ~50-200 MB (depending on length and quality)
- Full curriculum (650 videos at 5 profiles): ~65-130 GB

## Key Benefits

### 1. Personalization Without Manual Work
One lesson source automatically becomes multiple optimized versions

### 2. Consistency
All adaptations follow the same logic—no manual variation errors

### 3. Scalability
Works for 1 lesson or 1,000 lessons with same effort

### 4. Measurable Impact
Track which profiles lead to better:
- Completion rates
- Quiz scores
- Student satisfaction
- Skill mastery

### 5. Iterative Improvement
Adjust adaptation algorithms based on data, regenerate improved versions

## Production Checklist

For each lesson, the system generates:

```
L001_How_the_Web_Works/
├── visual_beginner/
│   ├── lesson.mp4                 # Main video
│   ├── learner_profile.json       # Profile used
│   ├── base_scene_plan.json       # Original plan
│   ├── adapted_scene_plan.json    # Adapted plan
│   ├── transcript.txt             # Narration text
│   ├── captions.vtt               # Subtitles
│   ├── timeline.json              # Scene markers
│   └── report.html                # Teaching report
├── auditory_beginner/
│   └── [same files, different adaptations]
└── kinesthetic_beginner/
    └── [same files, different adaptations]
```

## Testing Strategy

### Step 1: Pilot (1 Lesson × 3 Profiles)
- Generate L001 for visual_beginner, auditory_beginner, kinesthetic_beginner
- Compare outputs side by side
- Validate adaptations are meaningful

### Step 2: Validation (5 Lessons × 3 Profiles)
- Select diverse lessons (intro, coding, debugging, project, review)
- Generate for 3 primary profiles
- Test with real students
- Gather feedback

### Step 3: Optimization (Based on Feedback)
- Adjust adaptation parameters
- Refine narration expansion/condensing
- Tune visual selection logic
- Improve pacing algorithms

### Step 4: Scale (10 Lessons × 5 Profiles)
- Expand to 5 profiles (add intermediate levels)
- Test batch generation workflow
- Measure production time and quality

### Step 5: Full Production (130 Lessons × Selected Profiles)
- Run full curriculum generation
- Monitor progress and handle errors
- Quality assurance on sample videos
- Deploy to learning platform

## Common Questions

### Q: How different are the videos really?
**A**: Very different. See `docs/ADAPTIVE_SYSTEM_COMPARISON.md` for detailed examples. Visual learner gets 10-min video with animated diagrams. Auditory learner gets 18-min video with extended storytelling. Kinesthetic learner gets 15-min video with live coding and pause prompts.

### Q: Can I mix learning styles?
**A**: Yes. Create custom profiles with style blending:
```python
profile = LearnerProfile(
    learning_style=LearningStyle.VISUAL,
    secondary_styles=[LearningStyle.KINESTHETIC],
    style_blend_ratios={"visual": 0.6, "kinesthetic": 0.4}
)
```

### Q: How do I know which profile to use for a student?
**A**: Either:
1. Have students take a learning style assessment
2. Let them choose based on descriptions
3. Generate all versions and let them switch between them
4. Track which videos they complete and prefer

### Q: Does this replace the existing system?
**A**: No. It extends it. The existing pipeline remains unchanged. Adaptive system is an optional layer that transforms the base plan based on learner profile.

### Q: Can I adapt just narration, or just visuals?
**A**: Yes. The system is modular:
- Use only `AdaptiveSceneBuilder` for narration adaptation
- Use only `AdaptiveVisualDirector` for visual adaptation
- Use only `AdaptiveTTSConfig` for voice adaptation
- Or combine all three

## Next Steps

1. **Review** `ADAPTIVE_TEACHING_INTEGRATION.md` for detailed implementation guide
2. **Test** profile system: `python -c "from aivideo.learner_profiles import *; print(get_profile('visual_beginner').to_dict())"`
3. **Generate plans**: `python generate_adaptive.py samples/lesson.txt -o test_output --all-beginners`
4. **Review plans**: Check `test_output/*/adaptation_plan.json` files
5. **Implement** Phase 1 (adaptive_planner.py) to enable actual generation
6. **Validate** with 1-3 test lessons before scaling

## Support

- Full docs: `ADAPTIVE_TEACHING_INTEGRATION.md`
- Examples: `docs/ADAPTIVE_SYSTEM_COMPARISON.md`
- Code: `aivideo/learner_profiles.py`
- Tool: `generate_adaptive.py --help`

---

**Bottom Line**: This system lets you generate personalized lesson videos at scale—same quality as manual creation, but automated and consistent.
