"""
Show exactly how the engine routes a scene to animation,
pacing, and narration — for every learner style and teacher.
"""
import sys
sys.path.insert(0, ".")

from aivideo.models import Scene
from aivideo.adaptive.profiles import get_profile
from aivideo.adaptive.scene_adapter import SceneAdapter
from aivideo.dz_designs import design_for_scene, steps_for_design, DZ_REGISTRY
from aivideo.desktop_lesson import desktop_steps
from aivideo.teacher.profiles import profile_for, apply_teacher

LESSON_TEXT = "The browser sends an HTTP request to the server. The server responds with HTML."
SCENE = Scene(
    kind="bullets",
    title="How the web works",
    bullets=["Browser sends GET request", "Server responds with 200 OK + HTML", "Browser renders the page"],
    narration=LESSON_TEXT,
    teaching_role="explain",
    visual={"curriculum_id": "L001"},
)

LEARNER_PROFILES = ["visual_beginner", "auditory_beginner", "kinesthetic_beginner", "reading_beginner"]
TEACHER_IDS     = ["guide", "mapper", "challenger", "coach", "storyteller"]

print("=" * 72)
print("ENGINE ANIMATION + NARRATION ROUTING AUDIT")
print("How one scene is handled for every learner style and teacher")
print("=" * 72)

# --- 1. What design fires? ---
print("\n── 1. DESIGN SELECTION ─────────────────────────────────────────────")
did = design_for_scene(SCENE, lesson_id="L001")
print(f"Scene: '{SCENE.title}'")
print(f"→ Design selected: {did} ({DZ_REGISTRY[did]['name']})")
print(f"→ Subjects matched: {DZ_REGISTRY[did]['subjects'][:4]}")
print(f"→ Total beats: {len(DZ_REGISTRY[did]['beats'])}")

# --- 2. Base steps (no adaptation) ---
print("\n── 2. BASE STEPS (standard / no learner profile) ───────────────────")
base_steps = steps_for_design(did, SCENE)
for i, step in enumerate(base_steps):
    dz = step["dz"]
    beat_desc = f"frag={dz.get('frag','—')} fills={list(dz.get('fills',{}).keys())}" if "frag" in dz else f"beat={dz['beat']}"
    print(f"  Step {i}: {beat_desc} | w={step['w']}ms | say='{step['say'][:60]}...'")

# --- 3. How each learner profile changes narration + pacing ---
print("\n── 3. LEARNER PROFILE ADAPTATIONS ───────────────────────────────────")
import copy
for pname in LEARNER_PROFILES:
    profile = get_profile(pname)
    adapted_scene = copy.deepcopy(SCENE)
    adapter = SceneAdapter(profile)
    # Adapt just this one scene (not a full plan)
    adapted = adapter._adapt_scene(adapted_scene)
    adapted_steps = steps_for_design(did, adapted)

    total_w = sum(s["w"] for s in adapted_steps)
    tts_speed = adapted.visual.get("adaptive_tts_speed", 1.0)
    anim_level = adapted.visual.get("adaptive_animation_level", "moderate")
    pause_hold = adapted.visual.get("adaptive_pause_hold_seconds", 0)

    print(f"\n  [{pname}]")
    print(f"    TTS speed:        {tts_speed}x  (1.0 = normal)")
    print(f"    Animation level:  {anim_level}")
    print(f"    Pause hold:       {pause_hold}s after narration WAV")
    print(f"    Total hold time:  {total_w/1000:.1f}s")
    print(f"    Narration[0]:     '{adapted.narration[:80]}...'")
    print(f"    Key visual hints: { {k:v for k,v in adapted.visual.items() if k.startswith('adaptive_')} }")

# --- 4. How each teacher persona changes narration + beat pacing ---
print("\n── 4. TEACHER PERSONA NARRATION STYLES ──────────────────────────────")
# The teacher persona changes the opening narration and scene structure.
# The DZ design beats are fixed — the teacher changes WHAT is said per beat,
# not which design fires. We show the teacher's voice + speed.
from aivideo.teacher.profiles import profile_for as teacher_profile

TEACHER_SUMMARIES = {
    "guide": {
        "voice": "af_heart (warm female) · speed 0.9x",
        "person": "'we' — collaborative",
        "sentence_max": 14,
        "beat_style": "One sentence per beat. 'We type the address… we see the request… the server works…'",
        "opening": "Hi, I am your Guide. We will go one small step at a time.",
    },
    "mapper": {
        "voice": "bf_emma (British female) · speed 1.0x",
        "person": "'you' — direct",
        "sentence_max": 18,
        "beat_style": "Shows the whole design first, then zooms in. 'This is the full HTTP cycle. Now let's look at each step.'",
        "opening": "I am your Mapper. First we see the whole, then zoom in.",
    },
    "challenger": {
        "voice": "am_michael (American male) · speed 1.08x",
        "person": "'you' — direct",
        "sentence_max": 20,
        "beat_style": "Pauses after beat 1. 'The request left — STOP. What comes back? Say it before I show you.'",
        "opening": "I am your Challenger. I will ask before I explain.",
    },
    "coach": {
        "voice": "bm_george (British male) · speed 1.12x",
        "person": "'you' — direct",
        "sentence_max": 14,
        "beat_style": "Narrates beat, then immediate quiz. 'Beat 2 done. What is the status code on a successful response?'",
        "opening": "I am your Coach. We focus on what matters most.",
    },
    "storyteller": {
        "voice": "bf_emma (British female) · speed 0.97x",
        "person": "neutral — story",
        "sentence_max": 20,
        "beat_style": "Opens with analogy. 'A restaurant. You call ahead. Beat 1 is your order. Beat 3 is the kitchen.'",
        "opening": "I am your Storyteller. We start with a story.",
    },
}

for tid, info in TEACHER_SUMMARIES.items():
    print(f"\n  [{tid.upper()}]")
    print(f"    Voice/speed:   {info['voice']}")
    print(f"    Person:        {info['person']}")
    print(f"    Max words/sent: {info['sentence_max']}")
    print(f"    Beat narration: {info['beat_style']}")
    print(f"    Opening:       \"{info['opening']}\"")

# --- 5. Combined: teacher + learner for the same scene ---
print("\n── 5. COMBINED EXAMPLES (teacher + learner, same d-01 design) ───────")
combos = [
    ("guide",       "visual_beginner",      "0.9x × 1.0x = 0.9x TTS"),
    ("guide",       "auditory_beginner",    "0.9x × 0.85x = 0.765x TTS"),
    ("coach",       "kinesthetic_advanced", "1.12x × 1.15x = 1.20x TTS (capped)"),
    ("challenger",  "visual_beginner",      "1.08x × 1.0x = 1.08x TTS"),
    ("storyteller", "auditory_beginner",    "0.97x × 0.85x = 0.825x TTS"),
]
for tid, pname, combined_speed in combos:
    profile = get_profile(pname)
    adapted_scene = copy.deepcopy(SCENE)
    adapted = SceneAdapter(profile)._adapt_scene(adapted_scene)
    tts_speed = adapted.visual.get("adaptive_tts_speed")
    pause     = adapted.visual.get("adaptive_pause_hold_seconds", 0)
    anim      = adapted.visual.get("adaptive_animation_level", "moderate")

    print(f"\n  {tid} + {pname}")
    print(f"    Combined TTS:    {combined_speed}")
    print(f"    Animation:       {anim}")
    print(f"    Pause hold:      {pause}s")
    print(f"    Design:          d-01 (same HTML template, different narration pace)")

# --- 6. Animation timing per beat ---
print("\n── 6. ANIMATION TIMING: HOW EACH BEAT FIRES ─────────────────────────")
print("  Design: d-01 (HTTP request-response)")
print("  Each beat = one DZ.beat(N) call → reveals elements with --i <= N")
print()
for b in DZ_REGISTRY["d-01"]["beats"]:
    words = len(b["say"].split())
    ms = max(500, int(words / 2.6 * 1000))
    print(f"  Beat {b['i']}: {ms}ms | {words} words")
    print(f"           Narration: '{b['say']}'")
    print(f"           Animation: elements with --i={b['i']} become visible")
    print(f"           (class .on added, opacity 0→1, translateY 14px→0, .55s cubic)")
    print()

print("  Timing contract:")
print("  → Beat 0: DZ.mount('d-01', fills) + DZ.beat(0) + TTS starts")
print("  → Beat 1: TTS finishes + 100ms pad → DZ.beat(1) → next TTS starts")
print("  → ...each beat is exactly one spoken sentence, one visual reveal")
print("  → For SLOW learners (0.85x TTS): same animation, longer audio → more time per frame")
print("  → For FAST learners (1.15x TTS): same animation, shorter audio → tighter pace")
print("  → For KINESTHETIC with pause_hold=3s: 3s silence appended to WAV → learner tries")

print("\n── 7. WHICH LESSON GETS WHICH DESIGN ────────────────────────────────")
# Show first 20 lessons and their primary design
from aivideo.dz_designs import designs_for_lesson
print("  Lesson → Design → Design name")
for n in range(1, 21):
    lid = f"L{n:03d}"
    dids = designs_for_lesson(lid)
    if dids:
        primary = dids[0]
        name = DZ_REGISTRY.get(primary, {}).get("name", "?")
        print(f"  {lid} → {primary}: {name}")
    else:
        print(f"  {lid} → (uses existing lesson_studio.html dispatch)")
