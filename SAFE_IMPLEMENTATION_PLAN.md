# Safe Implementation Plan: Adaptive System

## Core Principle: **ZERO RISK TO EXISTING SYSTEM**

The adaptive system will be built as a **separate, optional layer** that:
- ✅ Does NOT modify existing core files
- ✅ Does NOT change existing behavior when not used
- ✅ Can be disabled with a single flag
- ✅ Can be tested in isolation
- ✅ Can be removed completely without breaking anything

---

## Safety Strategy: Parallel Development

### Current System (UNTOUCHED)
```
aivideo/
├── pipeline.py          ← NO CHANGES
├── planner.py           ← NO CHANGES
├── desktop_lesson.py    ← NO CHANGES
├── tts.py               ← NO CHANGES
└── ...                  ← ALL EXISTING FILES REMAIN UNCHANGED
```

### New Adaptive Layer (SEPARATE)
```
aivideo/
├── adaptive/            ← NEW DIRECTORY (isolated)
│   ├── __init__.py
│   ├── profiles.py      ← Learner profiles (already created as learner_profiles.py)
│   ├── scene_adapter.py ← Scene transformation logic
│   ├── visual_adapter.py← Visual adaptation logic
│   ├── tts_adapter.py   ← TTS adaptation logic
│   └── pipeline.py      ← Adaptive pipeline wrapper
└── ...                  ← Existing files unchanged
```

---

## Implementation: 6 Safe Phases

### Phase 0: Setup & Validation (Week 1 - Days 1-2)

**Goal**: Verify existing system works, create safety nets

**Actions**:
1. ✅ **Backup everything**
   ```bash
   # Create clean backup
   git add -A
   git commit -m "Pre-adaptive-system checkpoint"
   git tag backup-before-adaptive
   ```

2. ✅ **Document current behavior**
   ```bash
   # Generate baseline video
   python -m aivideo samples/lesson.txt -o output/baseline_test
   
   # Document exact output
   # - Video duration
   # - Scene count
   # - File sizes
   # - Scene plan structure
   ```

3. ✅ **Create rollback script**
   ```bash
   # rollback_adaptive.sh
   git checkout backup-before-adaptive
   rm -rf aivideo/adaptive/
   ```

4. ✅ **Set up isolated testing**
   ```bash
   # Test in separate output directory
   mkdir -p output/adaptive_tests/
   # Never touch existing output/ folders
   ```

**Validation Checkpoint**: ✋ STOP if baseline video generation fails

**Success Criteria**:
- [ ] Baseline video generates successfully
- [ ] Baseline output documented
- [ ] Git backup created
- [ ] Rollback script tested

---

### Phase 1: Profiles Only (Week 1 - Days 3-5)

**Goal**: Add learner profiles WITHOUT touching existing code

**Actions**:

1. **Move existing learner_profiles.py into adaptive/ directory**
   ```bash
   mkdir -p aivideo/adaptive
   mv aivideo/learner_profiles.py aivideo/adaptive/profiles.py
   touch aivideo/adaptive/__init__.py
   ```

2. **Test profiles in isolation**
   ```python
   # test_profiles.py (new file, doesn't affect system)
   from aivideo.adaptive.profiles import get_profile, list_profiles
   
   def test_profiles():
       # Test each profile loads
       for name in list_profiles():
           profile = get_profile(name)
           assert profile is not None
           print(f"✅ {name}: {profile.learning_style}")
   
   if __name__ == "__main__":
       test_profiles()
   ```

3. **Run test**
   ```bash
   python test_profiles.py
   ```

**Validation Checkpoint**: ✋ STOP if profiles don't load correctly

**Success Criteria**:
- [ ] All 12 profiles load without errors
- [ ] Existing system still generates videos
- [ ] No imports of adaptive in existing code

**Safety Check**:
```bash
# Verify existing system unaffected
python -m aivideo samples/lesson.txt -o output/safety_check_phase1
diff output/baseline_test/lesson.mp4 output/safety_check_phase1/lesson.mp4
# Should produce same output
```

---

### Phase 2: Read-Only Scene Adapter (Week 2 - Days 1-3)

**Goal**: Create adapter that READS scenes but doesn't change generation yet

**Actions**:

1. **Create scene_adapter.py (read-only mode)**
   ```python
   # aivideo/adaptive/scene_adapter.py
   
   from aivideo.models import Scene, ScenePlan
   from aivideo.adaptive.profiles import LearnerProfile
   import copy
   
   class SceneAdapter:
       """PHASE 2: Read-only - analyzes but doesn't modify"""
       
       def __init__(self, profile: LearnerProfile):
           self.profile = profile
       
       def analyze_plan(self, plan: ScenePlan) -> dict:
           """Analyze what WOULD change, but don't change it"""
           
           analysis = {
               "original_scene_count": len(plan.scenes),
               "adaptations": [],
           }
           
           for scene in plan.scenes:
               scene_analysis = self._analyze_scene(scene)
               analysis["adaptations"].append(scene_analysis)
           
           return analysis
       
       def _analyze_scene(self, scene: Scene) -> dict:
           """Document what adaptations would be applied"""
           
           return {
               "scene_title": scene.title,
               "original_narration_length": len(scene.narration),
               "would_expand_narration": self._would_expand(scene),
               "would_add_pause_prompts": self._would_add_pauses(scene),
               "would_simplify_visuals": self._would_simplify_visuals(scene),
               # Document changes without making them
           }
       
       def _would_expand(self, scene: Scene) -> bool:
           return (self.profile.learning_style.value == "auditory" 
                   and len(scene.narration) < 500)
       
       def _would_add_pauses(self, scene: Scene) -> bool:
           return (self.profile.learning_style.value == "kinesthetic"
                   and scene.teaching_role == "explain")
       
       def _would_simplify_visuals(self, scene: Scene) -> bool:
           return self.profile.learning_style.value == "auditory"
   ```

2. **Create test that uses existing pipeline**
   ```python
   # test_adapter_readonly.py
   
   from aivideo.planner import plan_lesson
   from aivideo.adaptive.profiles import get_profile
   from aivideo.adaptive.scene_adapter import SceneAdapter
   import json
   
   def test_read_only_adapter():
       # Use EXISTING planner (unchanged)
       with open("samples/lesson.txt") as f:
           source = f.read()
       
       # Generate plan using EXISTING code
       plan = plan_lesson(source, topic="Test", format="deep_dive")
       
       # NEW adapter only analyzes
       profile = get_profile("visual_beginner")
       adapter = SceneAdapter(profile)
       
       # This doesn't change the plan
       analysis = adapter.analyze_plan(plan)
       
       # Save analysis
       with open("output/adapter_analysis.json", "w") as f:
           json.dump(analysis, f, indent=2)
       
       print(f"✅ Analyzed {analysis['original_scene_count']} scenes")
       print(f"✅ Would apply {len(analysis['adaptations'])} adaptations")
       print(f"✅ Original plan unchanged")
   
   if __name__ == "__main__":
       test_read_only_adapter()
   ```

3. **Run test**
   ```bash
   python test_adapter_readonly.py
   cat output/adapter_analysis.json
   ```

**Validation Checkpoint**: ✋ STOP if adapter crashes or modifies scenes

**Success Criteria**:
- [ ] Adapter runs without errors
- [ ] Analysis JSON is generated
- [ ] Original plan is NOT modified
- [ ] Existing system still works

**Safety Check**:
```bash
# Verify existing system unaffected
python -m aivideo samples/lesson.txt -o output/safety_check_phase2
# Should still work identically
```

---

### Phase 3: Opt-In Scene Transformation (Week 2 - Days 4-5)

**Goal**: Add actual transformation, but ONLY when explicitly enabled

**Actions**:

1. **Add transform method to SceneAdapter**
   ```python
   # aivideo/adaptive/scene_adapter.py (addition, not replacement)
   
   class SceneAdapter:
       # ... existing analyze methods ...
       
       def adapt_plan(self, plan: ScenePlan) -> ScenePlan:
           """Transform plan based on profile.
           
           SAFETY: Creates NEW plan, never modifies original
           """
           
           # DEEP COPY - never modify original
           adapted = ScenePlan(
               topic=plan.topic,
               format=plan.format,
               length=plan.length,
               language=plan.language,
               focus=plan.focus,
               scenes=[self._adapt_scene(s) for s in plan.scenes]
           )
           
           return adapted
       
       def _adapt_scene(self, scene: Scene) -> Scene:
           """Create adapted copy of scene"""
           
           # DEEP COPY - never modify original
           adapted = Scene(**scene.to_dict())
           
           # Apply adaptations based on profile
           if self.profile.learning_style.value == "visual":
               adapted.narration = self._condense_narration(adapted.narration)
           
           elif self.profile.learning_style.value == "auditory":
               adapted.narration = self._expand_narration(adapted.narration)
           
           elif self.profile.learning_style.value == "kinesthetic":
               adapted.narration = self._add_action_prompts(adapted.narration)
           
           return adapted
       
       def _condense_narration(self, text: str) -> str:
           """Shorten for visual learners"""
           sentences = text.split(". ")
           if len(sentences) > 3:
               return ". ".join(sentences[:3]) + "."
           return text
       
       def _expand_narration(self, text: str) -> str:
           """Lengthen for auditory learners"""
           # Add conversational elements
           if not text.startswith("Let me explain"):
               text = f"Let me explain this in detail. {text}"
           # Add pauses
           text = text.replace(". ", ". [PAUSE] ")
           return text
       
       def _add_action_prompts(self, text: str) -> str:
           """Add hands-on prompts for kinesthetic"""
           return f"Now you try this. {text}"
   ```

2. **Create opt-in test pipeline**
   ```python
   # test_adaptive_generation.py
   
   from aivideo.planner import plan_lesson
   from aivideo.adaptive.profiles import get_profile
   from aivideo.adaptive.scene_adapter import SceneAdapter
   import json
   import os
   
   def generate_with_adaptation(source_file, output_dir, profile_name):
       """Generate video WITH adaptation (opt-in)"""
       
       # 1. Read source
       with open(source_file) as f:
           source = f.read()
       
       # 2. Generate base plan (EXISTING CODE)
       base_plan = plan_lesson(source, topic="Adaptive Test", format="deep_dive")
       
       # 3. Save base plan for comparison
       base_path = os.path.join(output_dir, "base_plan.json")
       with open(base_path, "w") as f:
           json.dump(base_plan.to_dict(), f, indent=2)
       
       # 4. NEW: Apply adaptation
       profile = get_profile(profile_name)
       adapter = SceneAdapter(profile)
       adapted_plan = adapter.adapt_plan(base_plan)
       
       # 5. Save adapted plan
       adapted_path = os.path.join(output_dir, "adapted_plan.json")
       with open(adapted_path, "w") as f:
           json.dump(adapted_plan.to_dict(), f, indent=2)
       
       # 6. Compare
       print(f"\n📊 COMPARISON:")
       print(f"Base scenes: {len(base_plan.scenes)}")
       print(f"Adapted scenes: {len(adapted_plan.scenes)}")
       
       for i, (base, adapted) in enumerate(zip(base_plan.scenes, adapted_plan.scenes)):
           base_len = len(base.narration)
           adapted_len = len(adapted.narration)
           change = adapted_len - base_len
           print(f"Scene {i+1}: {base_len} → {adapted_len} chars ({change:+d})")
       
       # 7. For now, just document - don't generate video yet
       print(f"\n✅ Adaptation complete. Plans saved to {output_dir}")
       print(f"⚠️  Video generation not yet integrated (Phase 4)")
       
       return base_plan, adapted_plan
   
   if __name__ == "__main__":
       os.makedirs("output/adaptive_test_phase3", exist_ok=True)
       
       base, adapted = generate_with_adaptation(
           source_file="samples/lesson.txt",
           output_dir="output/adaptive_test_phase3",
           profile_name="auditory_beginner"
       )
   ```

3. **Run test**
   ```bash
   python test_adaptive_generation.py
   
   # Compare plans
   diff output/adaptive_test_phase3/base_plan.json output/adaptive_test_phase3/adapted_plan.json
   ```

**Validation Checkpoint**: ✋ STOP if adaptation produces invalid scenes

**Success Criteria**:
- [ ] Base and adapted plans both generated
- [ ] Adaptations are visible in diff
- [ ] Scene structure remains valid
- [ ] No crashes or errors
- [ ] Existing system STILL works unchanged

**Safety Check**:
```bash
# CRITICAL: Verify existing pipeline unchanged
python -m aivideo samples/lesson.txt -o output/safety_check_phase3
# Must still work identically to baseline
```

---

### Phase 4: Optional Pipeline Integration (Week 3 - Days 1-3)

**Goal**: Create WRAPPER that uses adaptation only when asked

**Actions**:

1. **Create adaptive pipeline wrapper (NEW FILE)**
   ```python
   # aivideo/adaptive/pipeline.py (NEW - doesn't touch existing pipeline.py)
   
   from aivideo.pipeline import build_video as build_video_original
   from aivideo.adaptive.profiles import LearnerProfile
   from aivideo.adaptive.scene_adapter import SceneAdapter
   from aivideo import planner
   import os
   import json
   
   def build_adaptive_video(
       source: str,
       outdir: str,
       learner_profile: LearnerProfile,
       **kwargs  # Pass through all other args
   ):
       """Wrapper that adds adaptation layer.
       
       SAFETY: Falls back to original if anything fails.
       """
       
       try:
           # Save profile
           profile_path = os.path.join(outdir, "learner_profile.json")
           os.makedirs(outdir, exist_ok=True)
           with open(profile_path, "w") as f:
               json.dump(learner_profile.to_dict(), f, indent=2)
           
           # Generate base plan using EXISTING planner
           print("📋 Generating base plan with existing planner...")
           base_plan = planner.plan_lesson(
               source, 
               topic=kwargs.get("topic", "Lesson"),
               format=kwargs.get("format", "deep_dive")
           )
           
           # Save base plan
           base_plan_path = os.path.join(outdir, "00_base_plan.json")
           with open(base_plan_path, "w") as f:
               json.dump(base_plan.to_dict(), f, indent=2)
           
           # Apply adaptation
           print(f"🎓 Applying {learner_profile.learning_style.value} learner adaptations...")
           adapter = SceneAdapter(learner_profile)
           adapted_plan = adapter.adapt_plan(base_plan)
           
           # Save adapted plan
           adapted_plan_path = os.path.join(outdir, "01_adapted_plan.json")
           with open(adapted_plan_path, "w") as f:
               json.dump(adapted_plan.to_dict(), f, indent=2)
           
           print(f"✅ Adaptation complete")
           print(f"   Base scenes: {len(base_plan.scenes)}")
           print(f"   Adapted scenes: {len(adapted_plan.scenes)}")
           
           # TODO Phase 5: Actually render the adapted plan
           print("⚠️  Rendering adapted plan not yet implemented")
           print("⚠️  For now, plans are saved but video uses base plan")
           
           # For now, still use original build_video
           # This ensures we don't break anything
           return build_video_original(source, outdir, **kwargs)
       
       except Exception as e:
           print(f"❌ Adaptive pipeline error: {e}")
           print(f"⚠️  Falling back to original pipeline")
           # SAFETY: If adaptation fails, use original
           return build_video_original(source, outdir, **kwargs)
   ```

2. **Create opt-in CLI tool (doesn't replace existing)**
   ```python
   # generate_adaptive_video.py (NEW TOOL)
   
   import argparse
   from aivideo.adaptive.pipeline import build_adaptive_video
   from aivideo.adaptive.profiles import get_profile, list_profiles
   
   def main():
       parser = argparse.ArgumentParser(
           description="Generate video with adaptive system (EXPERIMENTAL)"
       )
       parser.add_argument("source", help="Lesson text file")
       parser.add_argument("-o", "--output", required=True)
       parser.add_argument("-p", "--profile", required=True,
                           choices=list_profiles())
       parser.add_argument("--topic", default="Lesson")
       
       args = parser.parse_args()
       
       profile = get_profile(args.profile)
       
       print(f"\n{'='*60}")
       print(f"🧪 EXPERIMENTAL: Adaptive Video Generation")
       print(f"{'='*60}")
       print(f"Profile: {args.profile}")
       print(f"Learning style: {profile.learning_style.value}")
       print(f"Skill level: {profile.skill_level.value}")
       print(f"{'='*60}\n")
       
       build_adaptive_video(
           source=args.source,
           outdir=args.output,
           learner_profile=profile,
           topic=args.topic,
       )
   
   if __name__ == "__main__":
       main()
   ```

3. **Test with new tool (existing CLI unchanged)**
   ```bash
   # NEW experimental tool
   python generate_adaptive_video.py samples/lesson.txt \
       -o output/phase4_test \
       -p visual_beginner \
       --topic "Phase 4 Test"
   
   # OLD tool still works unchanged
   python -m aivideo samples/lesson.txt -o output/original_still_works
   ```

**Validation Checkpoint**: ✋ STOP if either tool fails

**Success Criteria**:
- [ ] New adaptive tool generates plans
- [ ] Old CLI still works identically
- [ ] Fallback mechanism tested (inject error, verify graceful fallback)
- [ ] Both base and adapted plans saved

**Safety Check**:
```bash
# CRITICAL: Original workflow must be unaffected
python -m aivideo samples/lesson.txt -o output/safety_check_phase4
# Should work exactly as before
```

---

### Phase 5: Render Integration (Week 3 - Days 4-5)

**Goal**: Actually use adapted plan in rendering

**Actions**:

1. **Update adaptive pipeline to use adapted plan**
   ```python
   # aivideo/adaptive/pipeline.py (UPDATE)
   
   def build_adaptive_video(
       source: str,
       outdir: str,
       learner_profile: LearnerProfile,
       **kwargs
   ):
       try:
           # ... existing adaptation code ...
           
           # NEW: Pass adapted plan to renderer
           print("🎬 Rendering with adapted plan...")
           
           # Import existing rendering functions
           from aivideo.pipeline import _render_scenes, _join_clips
           from aivideo import tts
           
           # Render adapted scenes
           clips = []
           for scene in adapted_plan.scenes:
               # Use existing rendering logic
               clip_path = _render_scene(scene, outdir, kwargs.get("engine", "kokoro"))
               clips.append(clip_path)
           
           # Use existing joining logic
           final_video = os.path.join(outdir, "lesson.mp4")
           _join_clips(clips, final_video)
           
           print(f"✅ Adaptive video complete: {final_video}")
           return final_video
       
       except Exception as e:
           print(f"❌ Adaptive rendering error: {e}")
           print(f"⚠️  Falling back to original pipeline")
           return build_video_original(source, outdir, **kwargs)
   ```

2. **Test adaptive rendering**
   ```bash
   python generate_adaptive_video.py samples/lesson.txt \
       -o output/phase5_visual \
       -p visual_beginner
   
   python generate_adaptive_video.py samples/lesson.txt \
       -o output/phase5_auditory \
       -p auditory_beginner
   
   # Compare outputs
   ffprobe output/phase5_visual/lesson.mp4
   ffprobe output/phase5_auditory/lesson.mp4
   # Auditory should be longer (expanded narration)
   ```

**Validation Checkpoint**: ✋ STOP if videos fail to generate

**Success Criteria**:
- [ ] Visual learner video generates
- [ ] Auditory learner video generates (longer narration)
- [ ] Videos are different from each other
- [ ] Both are valid MP4s
- [ ] Original pipeline STILL works

---

### Phase 6: Studio Integration (Week 4 - Optional)

**Goal**: Add to web UI without breaking existing UI

**Actions**:

1. **Add adaptive endpoint (NEW, doesn't replace existing)**
   ```python
   # app.py (ADD, don't modify existing endpoints)
   
   from aivideo.adaptive.profiles import LearnerProfile, list_profiles
   from aivideo.adaptive.pipeline import build_adaptive_video
   
   @app.post("/api/jobs/adaptive")  # NEW endpoint
   async def create_adaptive_job(
       text: str = Form(...),
       profile: str = Form(...),  # profile preset name
       # ... other existing params ...
   ):
       """NEW adaptive generation endpoint.
       
       Existing /api/jobs endpoint unchanged.
       """
       
       if profile not in list_profiles():
           raise HTTPException(400, f"Unknown profile: {profile}")
       
       job_id = str(uuid.uuid4())
       # ... rest similar to existing endpoint but uses build_adaptive_video
   ```

2. **Add UI toggle (doesn't change existing UI)**
   ```html
   <!-- static/index.html (ADD to existing form) -->
   
   <div class="form-group">
       <label>
           <input type="checkbox" id="useAdaptive" />
           Use Adaptive System (Experimental)
       </label>
   </div>
   
   <div id="adaptiveOptions" style="display:none;">
       <select id="learnerProfile">
           <option value="visual_beginner">Visual Learner (Beginner)</option>
           <option value="auditory_beginner">Auditory Learner (Beginner)</option>
           <option value="kinesthetic_beginner">Kinesthetic Learner (Beginner)</option>
       </select>
   </div>
   
   <script>
   document.getElementById('useAdaptive').addEventListener('change', (e) => {
       document.getElementById('adaptiveOptions').style.display = 
           e.target.checked ? 'block' : 'none';
   });
   
   // When submitting, use /api/jobs/adaptive if checked
   // Otherwise use existing /api/jobs
   </script>
   ```

**Validation**: Original UI works without checking adaptive box

---

## Safety Mechanisms Built In

### 1. **Git Safety Net**
```bash
# Every phase has checkpoint
git add -A
git commit -m "Phase N complete - checkpoint"
git tag phase-N-checkpoint

# Rollback if needed
git checkout phase-N-checkpoint
```

### 2. **Fallback on Failure**
Every adaptive function has try/catch that falls back to original:
```python
try:
    # Adaptive logic
except:
    # Use original behavior
```

### 3. **Separate Output Directories**
- Original: `output/`
- Adaptive tests: `output/adaptive_tests/`
- Never overwrite existing outputs

### 4. **Feature Flag**
```python
# aivideo/config.py
ENABLE_ADAPTIVE = os.environ.get("AIVIDEO_ADAPTIVE", "0") == "1"

# Only active if explicitly enabled
if ENABLE_ADAPTIVE:
    # Use adaptive system
else:
    # Use original system
```

### 5. **Validation at Each Step**
Each phase has explicit validation:
- Does existing system still work? ✓
- Does new feature work? ✓
- Can we roll back? ✓

---

## What Can Go Wrong & How We Handle It

### Problem: Adaptive breaks scene structure
**Prevention**: SceneAdapter validates output
```python
def _validate_scene(self, scene: Scene) -> bool:
    assert scene.kind in ["title", "bullets", "quiz", ...]
    assert len(scene.narration) > 0
    assert scene.title != ""
    return True
```

**Fallback**: If validation fails, use original scene
```python
try:
    adapted = self._adapt_scene(scene)
    if not self._validate_scene(adapted):
        return scene  # Use original
except:
    return scene  # Use original
```

### Problem: Rendering fails with adapted plan
**Prevention**: Test adapted plans against existing renderer first

**Fallback**: Catch rendering errors, use original plan
```python
try:
    render(adapted_plan)
except:
    render(base_plan)  # Fall back to original
```

### Problem: Infinite loops in adaptation
**Prevention**: 
- No recursion in adaptation logic
- Fixed iteration counts
- Timeout on expensive operations

```python
def _expand_narration(self, text: str, max_iterations=3) -> str:
    for i in range(max_iterations):
        if len(text) > self.target_length:
            break
        text = self._add_detail(text)
    return text
```

### Problem: Memory leaks from copying scenes
**Prevention**:
- Use shallow copies where possible
- Clear references after use
- Monitor memory in tests

```python
import copy
import gc

adapted = copy.copy(scene)  # Shallow where possible
# ... use adapted ...
del adapted
gc.collect()  # Force cleanup in tests
```

### Problem: Existing code accidentally imports adaptive
**Prevention**:
- Keep adaptive in separate directory
- No imports in existing files
- Lint check to detect accidental imports

```bash
# Verify no existing files import adaptive
grep -r "from aivideo.adaptive" aivideo/*.py
# Should return empty
```

---

## Testing Protocol

### Before Each Phase
```bash
# 1. Verify baseline
python -m aivideo samples/lesson.txt -o output/pre_phase_N_test

# 2. Document current state
ls -lh output/pre_phase_N_test/
ffprobe output/pre_phase_N_test/lesson.mp4

# 3. Run existing tests (if any)
python -m pytest tests/ -v
```

### During Each Phase
```bash
# 1. Write new test first
# test_phase_N.py

# 2. Run test (should fail initially)
python test_phase_N.py

# 3. Implement feature

# 4. Run test (should pass)
python test_phase_N.py

# 5. Verify existing system still works
python -m aivideo samples/lesson.txt -o output/post_phase_N_test
diff output/pre_phase_N_test/lesson.mp4 output/post_phase_N_test/lesson.mp4
```

### After Each Phase
```bash
# 1. Full safety check
python -m aivideo samples/lesson.txt -o output/safety_phase_N
python -m aivideo samples/L001.docx -o output/safety_L001_phase_N

# 2. Git checkpoint
git add -A
git commit -m "Phase N complete: [description]"
git tag phase-N-complete

# 3. Document what changed
echo "Phase N: Added X, Y, Z" >> CHANGELOG_ADAPTIVE.md
```

---

## Rollback Procedures

### Rollback Single Phase
```bash
git checkout phase-N-checkpoint
rm -rf aivideo/adaptive/[new files from phase N+1]
```

### Rollback Entire Adaptive System
```bash
git checkout backup-before-adaptive
rm -rf aivideo/adaptive/
rm generate_adaptive_video.py
rm test_*.py
```

### Partial Rollback (Keep Profiles, Remove Rendering)
```bash
# Keep profiles but disable rendering
export AIVIDEO_ADAPTIVE=0
# Or edit aivideo/adaptive/__init__.py
```

---

## Success Criteria for Each Phase

| Phase | Must Work | Must NOT Break | Can Proceed When |
|-------|-----------|----------------|------------------|
| 0 | Baseline documented | - | Baseline video generates |
| 1 | Profiles load | Existing pipeline | All profiles load |
| 2 | Adapter analyzes | Existing pipeline | Analysis generates |
| 3 | Scenes transform | Existing pipeline | Plans differ, structure valid |
| 4 | Wrapper runs | Existing CLI | Both CLIs work |
| 5 | Adaptive renders | Original pipeline | Different videos generate |
| 6 | UI toggle works | Original UI | Both endpoints work |

---

## Red Flags That Mean STOP

🛑 **STOP IMMEDIATELY if:**
- Existing `python -m aivideo` stops working
- Baseline video generation fails after a change
- Any existing test starts failing
- Cannot rollback with git checkout
- Adaptive code modifies files in place (must copy)
- Memory usage spikes unexpectedly
- Rendering enters infinite loop
- Original scene plans get corrupted

---

## Communication Protocol

### After Each Phase
Document what was done:
```markdown
## Phase N Complete

### Added:
- File X
- File Y

### Modified:
- Nothing (or specific files)

### Tested:
- Test A passed
- Test B passed
- Safety check passed

### Next Steps:
- Phase N+1
- Or pause for review
```

### If Something Breaks
1. STOP immediately
2. Document exact error
3. Roll back to last checkpoint
4. Analyze what went wrong
5. Plan fix
6. Get approval before retrying

---

## Final Safety Checklist

Before considering adaptive system "done":

- [ ] All 6 phases completed
- [ ] Original `python -m aivideo` works identically
- [ ] `generate_adaptive_video.py` generates different videos per profile
- [ ] Can disable adaptive with environment variable
- [ ] Can rollback completely with git
- [ ] No existing files modified (except app.py for UI, with feature flag)
- [ ] Memory usage acceptable
- [ ] No infinite loops observed
- [ ] All test videos validated
- [ ] Documentation complete

---

## Bottom Line

**You will never lose your existing system** because:

1. ✅ All new code in separate `aivideo/adaptive/` directory
2. ✅ Existing files unchanged (or only additive changes with flags)
3. ✅ Every step has rollback procedure
4. ✅ Every feature has fallback to original behavior
5. ✅ Every phase validated before proceeding
6. ✅ Original CLI tool never modified
7. ✅ Git checkpoints at every phase
8. ✅ Can disable adaptive completely with one flag

**The adaptive system is a parallel track, not a replacement.**

If anything goes wrong at any point, you can:
- Use the rollback script
- Disable the feature flag
- Delete the adaptive directory
- And be back to exactly where you started

**Zero risk. Maximum safety.**
