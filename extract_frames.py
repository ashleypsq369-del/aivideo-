"""Extract mid and late frames from each scene for visual audit."""
import subprocess, json, os, glob

OUTDIR = "output/jobs/test_final_L001"
FRAMES = os.path.join(OUTDIR, "audit_frames")
os.makedirs(FRAMES, exist_ok=True)

timeline = json.load(open(os.path.join(OUTDIR, "timeline.json")))
video = os.path.join(OUTDIR, "lesson.mp4")

for i, entry in enumerate(timeline):
    role = entry.get("teaching_role", "unknown")
    t_mid  = entry["start"] + entry["duration"] * 0.4
    t_late = entry["start"] + entry["duration"] * 0.75

    for label, t in [("mid", t_mid), ("late", t_late)]:
        fname = f"scene_{i+1:02d}_{role}_{label}.jpg"
        out = os.path.join(FRAMES, fname)
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error",
             "-ss", str(round(t, 2)), "-i", video,
             "-vframes", "1", "-q:v", "3", "-vf", "scale=960:540", out],
            capture_output=True
        )

frames = sorted(glob.glob(os.path.join(FRAMES, "*.jpg")))
print(f"Extracted {len(frames)} frames")
for f in frames:
    print(f"  {os.path.basename(f)}  {os.path.getsize(f)//1024}KB")
