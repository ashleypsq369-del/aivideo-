"""Audit script: show what each learner profile actually produces."""
import sys
sys.path.insert(0, ".")

from aivideo.adaptive.profiles import get_profile, list_profiles
from aivideo.adaptive.scene_adapter import SceneAdapter
from aivideo.planner import plan
from aivideo.desktop_lesson import desktop_steps as ds

TEXT = (
    "HTML is the language of the web. "
    "The browser sends an HTTP request to a server. "
    "The server responds with HTML CSS and JavaScript. "
    "Tags define structure. The head contains metadata. "
    "The body contains visible content. "
    "Every tag must be opened and closed. "
    "The title tag sets the browser tab text. "
    "Open VS Code and create index.html. "
    "Type the DOCTYPE declaration. "
    "Add the html head and body tags. "
    "Run mkdir my-project in the terminal to create the folder."
)

base = plan(TEXT, topic="How the Web Works", fmt="deep_dive")

print("=" * 70)
print("BASE PLAN (what the planner produces before adaptation)")
print("=" * 70)
for s in base.scenes:
    print(f"  [{s.kind}] [{s.teaching_role or '-'}] {s.title}")
    print(f"    narration ({len(s.narration)} chars): {s.narration[:80]!r}")
    print(f"    visual keys: {list(s.visual.keys())}")
print()

PROFILES = [
    "visual_beginner",
    "visual_advanced",
    "auditory_beginner",
    "kinesthetic_beginner",
    "kinesthetic_advanced",
    "reading_beginner",
]

for pname in PROFILES:
    p = get_profile(pname)
    adapted = SceneAdapter(p).adapt(base)
    total_base = sum(len(s.narration) for s in base.scenes)
    total_adapted = sum(len(s.narration) for s in adapted.scenes)

    print("=" * 70)
    print(f"PROFILE: {pname.upper()}")
    print(f"  Style={p.learning_style}  Level={p.skill_level}  "
          f"Pace={p.pace_preference}  TTS={p.tts_speed_factor}x")
    print(f"  Scenes: {len(base.scenes)} -> {len(adapted.scenes)}")
    print(f"  Narration total: {total_base} -> {total_adapted} chars "
          f"({total_adapted - total_base:+d})")
    print()

    for s in adapted.scenes:
        adaptive_keys = {k: v for k, v in s.visual.items()
                         if k.startswith("adaptive_")}
        print(f"  Scene [{s.kind}] '{s.title}'")
        print(f"    Narration ({len(s.narration)}ch): {s.narration[:100]!r}")
        if adaptive_keys:
            print(f"    Adaptive hints: {adaptive_keys}")

        # What lesson_studio.html steps does this produce?
        if s.kind not in ("quiz", "flashcard"):
            try:
                steps = ds(s)
                wins = [st.get("win", st.get("hero", "?")) for st in steps[:3]]
                says = [st.get("say", "")[:40] for st in steps[:3]]
                print(f"    HTML steps ({len(steps)} total), windows: {wins}")
                for i, (w, say) in enumerate(zip(wins, says)):
                    print(f"      beat {i+1}: win={w!r} say={say!r}")
            except Exception as e:
                print(f"    HTML steps error: {e}")
        print()
    print()
