"""Comprehensive test: narration analysis for all 22 L001 scenes + render timing."""
import os, time
os.environ["AIVIDEO_ENV"] = "test"
os.environ["AIVIDEO_TTS_ENGINE"] = "mock"

from aivideo.manuscript_ingest import parse_manuscript
from aivideo.manuscript_scene_builder import build_full_scene_plan
from aivideo.beat_visuals import analyse_narration, render_beat_clip, describe_beats
from aivideo import tts, video
import tempfile

pack = parse_manuscript(
    r"C:\Users\User\Downloads\boame"
    r"\Mayoba_CodeLaunch_130_Full_Lesson_Manuscripts_v1.0"
    r"\CL01_Web_Development_Foundations"
    r"\L001_How_the_Web_Works_VS_Code_Files_Terminal.docx"
)
plan = build_full_scene_plan(pack)

OUTDIR = tempfile.mkdtemp(prefix="beat_test_")
os.makedirs(os.path.join(OUTDIR, "audio"), exist_ok=True)
os.makedirs(os.path.join(OUTDIR, "clips"), exist_ok=True)

print(f"Testing beat analysis and rendering for {len(plan.scenes)} scenes...\n")
print(f"{'#':>3} {'role':18s} {'beats':>5} {'gen%':>5} {'time':>5}  visual topics used")
print("-" * 100)

total_render = 0.0
errors = []
general_counts = []

for i, s in enumerate(plan.scenes):
    wav = os.path.join(OUTDIR, "audio", f"a_{i:02d}.wav")
    clip = os.path.join(OUTDIR, "clips", f"c_{i:02d}.mp4")
    tts.synthesize(s.narration, wav, engine="mock")

    t0 = time.time()
    try:
        dur = render_beat_clip(s, wav, clip, style="auto")
    except Exception as e:
        errors.append(f"Scene {i+1} [{s.teaching_role}]: {e}")
        total_render += time.time() - t0
        print(f"{i+1:>3} {'FAIL':18s}  {str(e)[:60]}")
        continue
    elapsed = time.time() - t0
    total_render += elapsed

    beats = analyse_narration(s.narration, s.teaching_role, s.title, s.visual)
    n_gen = sum(1 for b in beats if b.topic == "general")
    gen_pct = int(100 * n_gen / max(len(beats), 1))
    topics = list(dict.fromkeys(b.topic for b in beats if b.topic != "general"))
    general_counts.append(gen_pct)

    flag = " ***" if gen_pct > 60 else ""
    print(f"{i+1:>3} {s.teaching_role:18s} {len(beats):>5} {gen_pct:>4}% {elapsed:>4.1f}s  "
          f"{','.join(topics[:5]) or 'all-general'}{flag}")

print()
print(f"Total render time : {total_render:.0f}s  ({total_render/60:.1f} min)")
print(f"Errors            : {len(errors)}")
avg_gen = sum(general_counts) / max(len(general_counts), 1)
print(f"Avg 'general' %   : {avg_gen:.0f}% (lower = better topic matching)")
print()

if errors:
    print("ERRORS:")
    for e in errors:
        print(f"  {e}")
else:
    # Join clips and check final video
    clips = sorted(
        [os.path.join(OUTDIR, "clips", f)
         for f in os.listdir(os.path.join(OUTDIR, "clips"))
         if f.endswith(".mp4")]
    )
    final = os.path.join(OUTDIR, "lesson.mp4")
    video.concat(clips, final)
    size_mb = os.path.getsize(final) / (1024*1024)
    total_dur = video.audio_seconds(final)
    print(f"Final video: {total_dur:.0f}s ({total_dur/60:.1f} min)  {size_mb:.1f} MB")
    print()
    print("PASS — beat analysis integrated and all scenes rendered")
