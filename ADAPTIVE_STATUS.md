# Adaptive System — Honest Status

> Integration update (2026-12-10): the adaptive hints are now consumed by
> `desktop_lesson.py`, `renderer.py`, `slides.py`, and the pipeline TTS/hold
> hooks. The older "not yet built" notes below describe the pre-integration
> checkpoint and should not be read as the current runtime status. Manuscript
> scenes also discard cached default desktop steps when a learner profile is
> applied, so the profile-specific dispatcher can rebuild them.

## What IS fully built and working right now

### ✅ Learner profiles (Phase 1)
- 13 profiles defined and validated (visual/auditory/kinesthetic/reading × beginner/intermediate/advanced + blended)
- Serialise to/from JSON
- Computed properties: tts_speed_factor, scene_duration_factor, scaffolding_level
- `get_profile("visual_beginner")` works from anywhere

### ✅ Scene adaptation (Phase 2)
- `SceneAdapter.adapt(plan)` returns a new ScenePlan — original never mutated
- **Visual learner**: narration condensed, diagram/animation/color hints injected
- **Auditory learner**: narration expanded (+555 chars on a typical lesson), analogy bridge added, reflection question appended, animation minimised
- **Kinesthetic learner**: action prompt prepended, pause prompts added, live-code/checklist hints injected
- **Reading/Writing learner**: annotation/text-density hints, animation disabled, annotation cue in narration
- **Skill level**: scaffolding phrases for beginners, bullets shortened; none for advanced
- **Knowledge checks**: auto-inserted after explanation scenes for beginners
- Full AdaptationReport with scene-by-scene diff
- 58 tests all passing

### ✅ Pipeline wrapper (Phase 3)
- `build_adaptive_video()` plans, adapts, saves audit files, then calls your existing `build_video`
- Saves: `scene_plan_base.json`, `scene_plan_adapted.json`, `adaptation_report.json`, `learner_profile.json`
- Falls back to original pipeline on any error — caller always gets a video
- 24 tests all passing

### ✅ Studio endpoint + UI (Phase 4)
- `GET /api/adaptive/profiles` — returns all profiles
- `POST /api/jobs/adaptive` — submits an adaptive job (requires `AIVIDEO_ADAPTIVE=1`)
- Studio form has "Personalise for learner type" section with dropdown and description
- When unchecked, the existing form submits to `/api/jobs` exactly as before

---

## Historical pre-integration gaps

The following notes describe the state before the renderer integration landed.
They are retained as an audit trail; the current path is covered by the
integration update at the top of this file.

### ❌ The renderer does not read the adaptive hints yet
The `adaptive_*` keys are written into `scene.visual` but the existing
`renderer.py`, `desktop_lesson.py`, and `slides.py` don't read them.

**What this means in practice:**
When you generate a video with `profile=auditory_beginner`, you get:
- ✅ The narration is longer and has the analogy bridge and reflection question
- ✅ The TTS speaks that longer narration
- ✅ The adaptation report shows what changed
- ❌ The slide layout is IDENTICAL to a non-adaptive video (same diagrams, same animation level)

The narration difference is real. The visual difference is not visible yet.

### ❌ TTS speed is not adjusted
`profile.tts_speed_factor` exists (0.85 for slow, 1.15 for fast) but nothing
passes it to `tts.synthesize()`. Slow-pace learners still get the same speaking rate.

### ❌ Scene duration factor not applied
`profile.scene_duration_factor` exists but the video renderer doesn't use it
to extend/shorten holds.

---

## The gap in plain terms

Right now when you submit `profile=auditory_beginner`:
- The narration the TTS speaks is expanded (longer, with analogy bridge)
- The video is longer because the TTS audio is longer
- The slide visuals are unchanged from default

To make the visuals actually change per profile requires editing one or more
of these existing files:
- `aivideo/renderer.py` — reads `scene.visual` to decide animation type
- `aivideo/slides.py` — reads `scene.visual` to decide layout
- `aivideo/desktop_lesson.py` — reads `scene.visual` for the dispatcher

---

## To make it fully visual-adaptive: what needs doing

### Option A — Minimal (renderer reads hints, 1 file change)
In `aivideo/renderer.py`, after the existing visual spec is read, add:

```python
# Read adaptive hints
if spec.get("adaptive_animation_level") == "minimal":
    use_animations = False
if spec.get("adaptive_prefer_diagram"):
    force_diagram = True
```

This is a small, targeted change to one existing file.

### Option B — Full (desktop_lesson dispatcher reads hints)
In `aivideo/desktop_lesson.py`, the priority chain already checks `scene.visual`.
Adding early checks for `adaptive_prefer_live_code`, `adaptive_prefer_diagram` etc.
makes kinesthetic learners actually see live-code designs and visual learners
get diagrams.

---

## Recommended next step

Say **"build Option A"** or **"build Option B"** and I'll implement it,
test it, and commit it — the same way Phases 1–4 were done.

Option A is 1 file change, testable in isolation, low risk.
Option B is 2 file changes, more impactful, still safe with the same approach.

---

## Current verification

The adaptive test suites currently pass together (256 tests). The v18 design
runtime is also smoke-tested through single-scene and homogeneous batch
capture, with mixed-runtime batches deliberately routed per scene.
