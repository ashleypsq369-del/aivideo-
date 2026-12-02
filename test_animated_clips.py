"""Test animated clip generation for every scene role."""
import os, time
os.environ["AIVIDEO_ENV"] = "test"
os.environ["AIVIDEO_TTS_ENGINE"] = "mock"

from aivideo.models import Scene
from aivideo import tts, video
import tempfile

OUTDIR = tempfile.mkdtemp(prefix="animtest_")
os.makedirs(os.path.join(OUTDIR, "audio"), exist_ok=True)
os.makedirs(os.path.join(OUTDIR, "clips"), exist_ok=True)

test_cases = [
    ("hook",           "How the Web Works",
     "By the end you can create a project folder. Tell me what pwd prints.", "layered_explainer"),
    ("explain",        "browser/server mental model",
     "When you type a URL the browser sends a request. The server responds with a file. "
     "Understanding this explains why paths matter.", "sketch_collage"),
    ("worked_example", "Instructor demonstration",
     "mkdir codelaunch-site\ncd codelaunch-site\ntouch index.html style.css script.js\npwd\nls",
     "demo"),
    ("misconception",  "Debugging lab",
     "The page appears to work but the feature fails. Inspect the evidence.", "demo"),
    ("guided_practice","Guided practice",
     "Open the starter project. Make the change. Test it. Compare. Explain.", "sequence"),
    ("recap",          "Independent task",
     "Create a local project folder with index.html, style.css and script.js.", "demo"),
    ("knowledge_check","Check understanding",
     "What does pwd print? Predict before you answer.", "recall"),
]

total_time = 0.0
print(f"Testing {len(test_cases)} animated clips...\n")

for role, title, narration, vtype in test_cases:
    scene = Scene(
        "teaching", title,
        narration=narration,
        teaching_role=role,
        visual={
            "type": vtype,
            "panels": [narration[:80], "Expected output"],
            "labels": [narration[:50], narration[50:100] or "detail"],
            "beat_phrases": [narration[:25]],
        }
    )

    # Synthesise audio
    wav = os.path.join(OUTDIR, "audio", f"{role}.wav")
    tts.synthesize(narration, wav, engine="mock")
    dur_audio = video.audio_seconds(wav)

    # Animated clip
    clip = os.path.join(OUTDIR, "clips", f"{role}.mp4")
    t0 = time.time()
    dur = video.make_clip_animated(scene, wav, clip, style="auto")
    elapsed = time.time() - t0

    size_kb = os.path.getsize(clip) // 1024
    total_time += elapsed
    print(f"  [{role:22s}] {elapsed:5.1f}s  {dur:.1f}s video  {size_kb} KB  {title[:35]}")

print()
print(f"Total time: {total_time:.1f}s  avg {total_time/len(test_cases):.1f}s/scene")
print()

# Spot-check: concatenate all clips
all_clips = sorted(
    [os.path.join(OUTDIR, "clips", f) for f in os.listdir(os.path.join(OUTDIR, "clips"))],
)
final = os.path.join(OUTDIR, "final.mp4")
video.concat(all_clips, final)
final_size = os.path.getsize(final) // 1024
print(f"Concatenated video: {final_size} KB")
print()
print("All animated clips: PASS")
