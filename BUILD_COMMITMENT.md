# Full Build Commitment - Adaptive System Integration

## What I Will Build

I will **fully implement the adaptive teaching system** integrated into your aivideo pipeline, following the safe 6-phase plan with these guarantees:

## My Commitments

### ✅ 1. Full Integration
- Build complete adaptive layer matching your existing architecture
- Integrate with your actual `pipeline.py`, `planner.py`, `desktop_lesson.py`
- Support all your existing formats: deep_dive, brief, critique, debate
- Support all quality levels: draft, standard, cinematic
- Work with your manuscript system, curriculum system, and standalone lessons

### ✅ 2. Zero Breaking Changes
- **No modifications to existing files** (except additive with feature flags)
- All new code in `aivideo/adaptive/` directory
- Original `python -m aivideo` command works identically throughout
- Original Studio UI works identically (adaptive is optional checkbox)
- All existing tests continue to pass

### ✅ 3. Safe Implementation Process
- Create git checkpoint before each phase
- Validate existing system works after each phase
- Build with fallback mechanisms (reverts to original on error)
- Test each component in isolation before integration
- Document every change with clear commit messages

### ✅ 4. Production-Ready Code
- Follow your existing code style and patterns
- Add comprehensive docstrings
- Include type hints where you use them
- Add logging that matches your patterns
- Handle errors gracefully with fallbacks

### ✅ 5. Complete Testing
- Unit tests for each adaptive component
- Integration tests with your existing pipeline
- End-to-end tests generating actual videos
- Performance validation (no significant slowdown)
- Memory usage monitoring

### ✅ 6. Full Documentation
- Code comments explaining integration points
- Usage guide for the adaptive features
- Troubleshooting guide
- Example videos demonstrating adaptations
- Maintenance guide for future modifications

## Detailed Build Plan

### Phase 1: Foundation (Days 1-3)
**What I'll Build:**
```python
aivideo/adaptive/
├── __init__.py          # Module initialization with feature flag
├── profiles.py          # Learner profiles (move from learner_profiles.py)
├── config.py            # Configuration and feature flags
└── utils.py             # Shared utilities
```

**Integration Points:**
- None yet - purely additive

**Validation:**
- All profiles load correctly
- Feature flag works (`AIVIDEO_ADAPTIVE=0` disables everything)
- Existing pipeline runs identically

### Phase 2: Scene Adaptation (Days 4-7)
**What I'll Build:**
```python
aivideo/adaptive/
├── scene_adapter.py     # Core scene transformation logic
├── narration.py         # Narration expansion/condensing
└── validation.py        # Scene structure validation
```

**Key Functions:**
```python
class SceneAdapter:
    def analyze_plan(plan: ScenePlan) -> dict:
        """Analyze what adaptations would apply (read-only)"""
    
    def adapt_plan(plan: ScenePlan, profile: LearnerProfile) -> ScenePlan:
        """Transform scene plan based on profile"""
    
    def _adapt_scene(scene: Scene, profile: LearnerProfile) -> Scene:
        """Transform individual scene"""
    
    # Narration transformations
    def _condense_narration(text: str, target_ratio: float) -> str:
        """Shorten for visual learners"""
    
    def _expand_narration(text: str, profile: LearnerProfile) -> str:
        """Extend with analogies for auditory learners"""
    
    def _add_action_prompts(text: str) -> str:
        """Add hands-on prompts for kinesthetic"""
```

**Integration Points:**
- Reads from `aivideo.models.Scene` and `ScenePlan`
- Uses your existing scene kinds: title, bullets, quiz, flashcard, etc.
- Respects teaching_role: explain, worked_example, guided_practice, etc.

**Validation:**
- Adapted scenes have valid structure
- Scene kinds remain valid
- Teaching roles remain valid
- Original scenes unchanged (creates copies)

### Phase 3: Visual Adaptation (Days 8-10)
**What I'll Build:**
```python
aivideo/adaptive/
├── visual_adapter.py    # Visual design selection
└── design_mapping.py    # Learning style → design mapping
```

**Integration with Your Systems:**
```python
class VisualAdapter:
    def adapt_visual_specs(scene: Scene, profile: LearnerProfile) -> dict:
        """Modify scene.visual dict based on profile"""
        
        # For visual learners: enhance diagrams
        if profile.learning_style == "visual":
            visual["force_diagram"] = True
            visual["animation_level"] = "high"
            visual["use_color_coding"] = True
        
        # For auditory learners: minimize distractions
        elif profile.learning_style == "auditory":
            visual["animation_level"] = "minimal"
            visual["background_complexity"] = "minimal"
            visual["show_instructor"] = True
        
        # For kinesthetic: live coding emphasis
        elif profile.learning_style == "kinesthetic":
            if "terminal" in scene.title.lower() or "code" in scene.title.lower():
                visual["prefer_live_typing"] = True
                visual["show_progress_checklist"] = True
                visual["pause_prompts"] = True
        
        return visual
```

**Respects Your Existing Designs:**
- Works with your 23 design types (intro-today, intro-words, design-vscode, etc.)
- Uses your desktop_lesson dispatcher logic
- Leverages your whiteboard primitives
- Uses your lesson_studio.html rendering

### Phase 4: Pipeline Integration (Days 11-13)
**What I'll Build:**
```python
aivideo/adaptive/
└── pipeline_wrapper.py  # Wrapper for adaptive generation
```

**Integration Pattern:**
```python
def build_adaptive_video(
    text, 
    outdir, 
    learner_profile: LearnerProfile,
    **kwargs  # All existing pipeline args
):
    """Adaptive wrapper around existing pipeline.
    
    Falls back to original pipeline on any error.
    """
    try:
        # 1. Save profile metadata
        _save_profile(learner_profile, outdir)
        
        # 2. Call your EXISTING build_video to get base plan
        # We'll intercept at the right point using callbacks
        from aivideo import pipeline
        
        # 3. Create scene plan using existing logic
        # This calls your planner.plan() or manuscript_scene_builder
        base_plan = _get_base_plan_from_existing_pipeline(
            text, topic=kwargs.get('topic'), 
            fmt=kwargs.get('fmt', 'deep_dive'),
            # ... all your existing params
        )
        
        # 4. NEW: Apply adaptation
        adapter = SceneAdapter(learner_profile)
        adapted_plan = adapter.adapt_plan(base_plan)
        
        # 5. Save both plans for comparison
        _save_plans(base_plan, adapted_plan, outdir)
        
        # 6. Continue with existing pipeline using adapted_plan
        # This uses your existing: TTS, rendering, composition, etc.
        return _render_with_existing_systems(adapted_plan, outdir, **kwargs)
        
    except Exception as e:
        logger.warning(f"Adaptive failed: {e}, falling back to original")
        # SAFETY: Fall back to your original pipeline
        return pipeline.build_video(text, outdir, **kwargs)
```

**Integration Points:**
- Hooks into your existing `pipeline.build_video()`
- Uses your existing TTS system (kokoro, edge_tts, espeak)
- Uses your existing renderer (portfolio_demo.py, desktop_stage.py)
- Uses your existing video composition (video.py)
- Uses your existing caption generation (captions.py)

**NO Changes to Existing Pipeline:**
- Your `pipeline.py` remains unchanged
- Adaptive wrapper is OPTIONAL and separate
- Original behavior preserved completely

### Phase 5: CLI Integration (Days 14-15)
**What I'll Build:**
```python
# generate_adaptive_video.py (enhanced version)
# - Full argument support matching your existing CLI
# - Batch generation support
# - Progress reporting
```

**New CLI Tool (doesn't replace existing):**
```bash
# Original CLI (unchanged)
python -m aivideo lesson.txt -o output/

# New adaptive CLI (opt-in)
python generate_adaptive_video.py lesson.txt \
    -o output/adaptive \
    -p visual_beginner \
    --format deep_dive \
    --quality standard \
    --engine kokoro \
    --voice af_heart
```

### Phase 6: Studio UI Integration (Days 16-18)
**What I'll Build:**

**Backend:**
```python
# app.py (ADDITIVE changes only)

@app.post("/api/jobs/adaptive")  # NEW endpoint, doesn't touch existing
async def create_adaptive_job(request: AdaptiveJobRequest):
    """New endpoint for adaptive generation"""
    
    # Validate profile
    profile = get_profile(request.profile_name)
    
    # Create job (same as existing endpoint)
    job_id = str(uuid.uuid4())
    
    # Queue with adaptive flag
    threading.Thread(
        target=_run_adaptive,
        args=(job_id, request, profile)
    ).start()
    
    return {"job_id": job_id}

def _run_adaptive(job_id, request, profile):
    """Background worker for adaptive jobs"""
    try:
        from aivideo.adaptive.pipeline_wrapper import build_adaptive_video
        
        build_adaptive_video(
            text=request.text,
            outdir=f"output/jobs/{job_id}",
            learner_profile=profile,
            # ... all existing params
        )
    except Exception as e:
        # Log error, update job status
        update_job(job_id, state="failed", error=str(e))
```

**Frontend:**
```html
<!-- static/index.html (ADDITIVE changes only) -->

<!-- New section in job form -->
<div class="form-section">
    <label>
        <input type="checkbox" id="useAdaptive" />
        <strong>Personalize for Learning Style</strong>
        <span class="badge">New</span>
    </label>
    
    <div id="adaptiveOptions" style="display:none;">
        <label>Learner Profile:</label>
        <select id="learnerProfile">
            <optgroup label="Visual Learners">
                <option value="visual_beginner">Visual - Beginner</option>
                <option value="visual_intermediate">Visual - Intermediate</option>
                <option value="visual_advanced">Visual - Advanced</option>
            </optgroup>
            <optgroup label="Auditory Learners">
                <option value="auditory_beginner">Auditory - Beginner</option>
                <!-- ... -->
            </optgroup>
            <!-- ... -->
        </select>
        
        <div class="profile-description">
            <!-- Dynamic description based on selection -->
        </div>
    </div>
</div>

<script>
// Toggle adaptive options
document.getElementById('useAdaptive').addEventListener('change', (e) => {
    document.getElementById('adaptiveOptions').style.display = 
        e.target.checked ? 'block' : 'none';
});

// When submitting form
async function submitJob() {
    const useAdaptive = document.getElementById('useAdaptive').checked;
    const endpoint = useAdaptive ? '/api/jobs/adaptive' : '/api/jobs';
    
    const payload = {
        text: document.getElementById('lessonText').value,
        // ... existing fields ...
    };
    
    if (useAdaptive) {
        payload.profile_name = document.getElementById('learnerProfile').value;
    }
    
    const response = await fetch(endpoint, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
    });
    
    // ... rest of existing logic
}
</script>
```

## Integration With Your Existing Systems

### 1. Manuscript System Integration
```python
# When manuscript_pack is provided
if is_manuscript_build:
    # Use your existing manuscript_scene_builder
    from .manuscript_scene_builder import build_full_scene_plan
    base_plan = build_full_scene_plan(manuscript_pack)
    
    # NEW: Apply adaptive transformation
    if learner_profile:
        from .adaptive.scene_adapter import SceneAdapter
        adapter = SceneAdapter(learner_profile)
        plan = adapter.adapt_plan(base_plan)
    else:
        plan = base_plan
```

### 2. Curriculum System Integration
```python
# When curriculum is provided
if curriculum:
    from .curriculum import teaching_plan
    base_plan = teaching_plan(curriculum)
    
    # NEW: Apply adaptive transformation
    if learner_profile:
        adapter = SceneAdapter(learner_profile)
        plan = adapter.adapt_plan(base_plan)
    else:
        plan = base_plan
```

### 3. Desktop Lesson Integration
```python
# Your desktop_lesson.py dispatcher stays unchanged
# Adaptive system just modifies scene.visual dict before dispatch

def desktop_steps(scene):
    # Your existing priority logic unchanged
    # We just ensure scene.visual has adaptive hints
    
    if scene.visual.get("force_diagram"):
        # Visual learner: prefer diagrams
        return _force_whiteboard_design(scene)
    
    # Rest of your existing logic...
```

### 4. TTS Integration
```python
# Respect your existing TTS engine selection
# Just adjust parameters based on profile

def synthesize_adaptive(narration, profile, engine, voice):
    # Adjust speech rate based on pace preference
    if profile.pace_preference == "slow":
        # Insert longer pauses
        narration = narration.replace(". ", ". [PAUSE 1s] ")
    
    # Use your existing TTS
    from aivideo import tts
    return tts.synthesize(narration, wav_path, engine, voice)
```

## What You'll Get

### After Phase 3 (Scene + Visual Adaptation)
```bash
# Generate analysis of adaptations (no video yet)
python test_adaptive_analysis.py samples/lesson.txt \
    -p visual_beginner \
    -o output/analysis

# Output:
output/analysis/
├── base_plan.json           # Original scene plan
├── adapted_plan.json        # Adapted scene plan
├── adaptation_report.json   # What changed and why
└── learner_profile.json     # Profile used
```

### After Phase 5 (Full Integration)
```bash
# Generate actual adaptive video
python generate_adaptive_video.py samples/lesson.txt \
    -p visual_beginner \
    -o output/visual_test

# Output:
output/visual_test/
├── lesson.mp4               # Adapted video
├── base_plan.json           # Original plan
├── adapted_plan.json        # Adapted plan
├── learner_profile.json     # Profile used
├── transcript.txt           # Narration
├── captions.vtt             # Subtitles
├── timeline.json            # Scene timing
└── slides/                  # Preview frames
```

### After Phase 6 (Studio UI)
```
Studio UI:
1. Enter lesson text
2. Check "Personalize for Learning Style"
3. Select "Visual - Beginner"
4. Click Generate
5. Get video optimized for visual learners
```

## Testing Strategy

### For Each Phase
```python
# Phase test file: test_phase_N.py

def test_phase_N():
    # 1. Test new functionality
    assert new_feature_works()
    
    # 2. Test existing system unchanged
    baseline_output = generate_with_original_pipeline()
    current_output = generate_with_original_pipeline()
    assert baseline_output == current_output
    
    # 3. Test adaptive functionality (if applicable)
    if phase >= 5:
        adaptive_output = generate_with_adaptive_pipeline()
        assert adaptive_output != baseline_output  # Should be different
        assert is_valid_video(adaptive_output)
```

### Integration Tests
```python
# test_integration.py

def test_visual_learner_generation():
    """Test complete flow for visual learner"""
    result = build_adaptive_video(
        text=SAMPLE_LESSON,
        outdir="test_output/visual",
        learner_profile=get_profile("visual_beginner"),
        engine="kokoro",
        quality="standard"
    )
    
    assert result["video_path"].exists()
    assert result["duration"] < 15 * 60  # Visual version should be shorter
    assert "diagrams" in result["visual_types"]

def test_auditory_learner_generation():
    """Test complete flow for auditory learner"""
    result = build_adaptive_video(
        text=SAMPLE_LESSON,
        outdir="test_output/auditory",
        learner_profile=get_profile("auditory_beginner"),
        engine="kokoro",
        quality="standard"
    )
    
    assert result["video_path"].exists()
    assert result["duration"] > 15 * 60  # Auditory version should be longer
    assert result["narration_word_count"] > baseline_word_count * 1.3
```

## Safety Guarantees

### 1. Git Safety Net
```bash
# Before starting
git checkout -b adaptive-system-implementation
git commit -m "Checkpoint before adaptive Phase 1"
git tag phase-0-baseline

# After each phase
git commit -m "Phase N complete: [description]"
git tag phase-N-complete

# If anything goes wrong
git checkout phase-N-complete  # Rollback to last good state
```

### 2. Feature Flag
```python
# aivideo/adaptive/config.py

ADAPTIVE_ENABLED = os.getenv("AIVIDEO_ADAPTIVE", "0") == "1"

def adaptive_safe(func):
    """Decorator that disables adaptive if flag is off"""
    def wrapper(*args, **kwargs):
        if not ADAPTIVE_ENABLED:
            raise ValueError("Adaptive system disabled")
        return func(*args, **kwargs)
    return wrapper
```

### 3. Fallback Mechanism
```python
# Every adaptive function has fallback

def adapt_scene(scene, profile):
    try:
        adapted = _do_adaptation(scene, profile)
        if not _validate_scene(adapted):
            logger.warning("Adapted scene failed validation, using original")
            return scene
        return adapted
    except Exception as e:
        logger.error(f"Adaptation error: {e}, using original scene")
        return scene  # Fall back to original
```

### 4. Validation Gates
```python
# Can't proceed to next phase if validation fails

def validate_phase_N():
    """Must pass before proceeding to Phase N+1"""
    
    checks = [
        ("Existing pipeline works", test_existing_pipeline),
        ("New feature works", test_new_feature),
        ("No performance regression", test_performance),
        ("Memory usage acceptable", test_memory),
    ]
    
    for check_name, check_fn in checks:
        if not check_fn():
            raise ValidationError(f"Failed: {check_name}")
    
    return True  # All checks passed
```

## Timeline & Deliverables

| Phase | Days | Deliverables | Validation |
|-------|------|--------------|------------|
| **Phase 1** | 1-3 | Profiles system | Profiles load, existing system works |
| **Phase 2** | 4-7 | Scene adaptation | Scenes transform, structure valid |
| **Phase 3** | 8-10 | Visual adaptation | Visual specs change appropriately |
| **Phase 4** | 11-13 | Pipeline integration | Videos generate with adaptation |
| **Phase 5** | 14-15 | CLI tool | Command-line generation works |
| **Phase 6** | 16-18 | Studio UI | Web UI generates adaptive videos |
| **Testing** | 19-20 | Full validation | All profiles, all formats tested |
| **Documentation** | 21 | User guide | Complete usage documentation |

**Total: ~21 days (3 weeks)**

## Communication Protocol

### Daily Updates
- Summary of work completed
- Any issues encountered
- Current status vs. plan
- Next day's goals

### Phase Completion Reports
- What was built
- Test results
- Safety validation results
- Ready to proceed / need review

### Decision Points
- After Phase 3: Continue to full rendering or pause?
- After Phase 5: Add Studio UI or CLI-only?
- Any unexpected issues: Explain options and get guidance

## Success Criteria

### Technical Success
- [ ] All 12 profiles work
- [ ] Videos generate for each profile
- [ ] Videos differ in expected ways (length, narration, visuals)
- [ ] Existing system works identically throughout
- [ ] No performance regression (< 10% slower)
- [ ] Memory usage acceptable (< 20% increase)

### Code Quality Success
- [ ] Follows your existing code style
- [ ] Comprehensive docstrings
- [ ] Type hints where appropriate
- [ ] Error handling with logging
- [ ] Test coverage > 80%

### Integration Success
- [ ] Works with manuscript system
- [ ] Works with curriculum system
- [ ] Works with standalone lessons
- [ ] Works with all formats (deep_dive, brief, etc.)
- [ ] Works with all quality levels (draft, standard, cinematic)

## My Promise

I will build this system:
- ✅ **Safely** - No breaking changes, full rollback capability
- ✅ **Completely** - Full integration with all your existing systems
- ✅ **Correctly** - Following your architecture and patterns
- ✅ **Transparently** - Clear communication at every step
- ✅ **Reversibly** - Can undo any phase or disable entire system

**If at any point you're not satisfied, we can:**
1. Pause and review
2. Rollback to previous phase
3. Adjust approach
4. Disable adaptive system entirely

**Your existing system will never be at risk.**

---

## Ready to Build?

Just say **"Yes, build it"** and I'll start with Phase 1:
1. Create git checkpoint
2. Set up adaptive directory
3. Move profiles into place
4. Create feature flag
5. Validate everything works
6. Report Phase 1 complete

Then we proceed phase by phase with your approval at each step.

**Your existing system stays safe. Your workflow stays intact. Your videos keep generating.**
