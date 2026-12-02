"""Assemble slide images + audio into an MP4 with FFmpeg.
Each slide is shown for exactly the length of its narration (plus a small pad)."""
import json
import os
import shutil
import subprocess
import tempfile

PAD = 0.35


def _find(name):
    """Locate ffmpeg/ffprobe. On Windows also searches the Machine and User PATH
    from the registry, so the server doesn't need to have been launched after
    FFmpeg was installed."""
    # 1. Normal PATH inherited by this process
    found = shutil.which(name)
    if found:
        return found

    if os.name == "nt":
        import winreg

        # 2. Machine PATH (HKLM) — correct key for system-wide entries
        reg_paths = []
        try:
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
            )
            reg_paths.append(winreg.QueryValueEx(key, "PATH")[0])
        except OSError:
            pass

        # 3. User PATH (HKCU) — correct key for per-user entries (winget installs here)
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Environment",
            )
            reg_paths.append(winreg.QueryValueEx(key, "PATH")[0])
        except OSError:
            pass

        extended = os.pathsep.join(reg_paths)
        found = shutil.which(name, path=extended)
        if found:
            return found

    raise RuntimeError(
        f"'{name}' not found on PATH. Install FFmpeg and ensure it is on your system PATH."
    )


FFMPEG = None
FFPROBE = None


def _ffmpeg():
    global FFMPEG
    if FFMPEG is None:
        FFMPEG = _find("ffmpeg")
    return FFMPEG


def _ffprobe():
    global FFPROBE
    if FFPROBE is None:
        FFPROBE = _find("ffprobe")
    return FFPROBE


def audio_seconds(path):
    out = subprocess.run([_ffprobe(), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def _run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg failed:\n" + r.stderr[-1500:])


def make_clip(image, audio, out, *, reveal=None, threads=4):
    dur = audio_seconds(audio) + PAD
    source = ["-framerate", "24", "-threads", str(threads), "-i", image, "-i", audio]
    still = f"scale=1920:1080,tpad=stop_mode=clone:stop_duration={dur:.2f}"
    if reveal:
        image_after, fraction = reveal
        at = (dur - PAD) * fraction
        source.extend(["-framerate", "24", "-threads", str(threads), "-i", image_after,
                       "-filter_complex_threads", str(threads), "-filter_complex",
                       f"[0:v]{still}[before];[2:v]scale=1920:1080[after];"
                       f"[before][after]overlay=enable='gte(t,{at:.3f})'[v]",
                       "-map", "[v]", "-map", "1:a"])
    else:
        source.extend(["-vf", still])
    _run([_ffmpeg(), "-y", "-loglevel", "error", "-filter_threads", str(threads), *source,
          "-t", f"{dur:.2f}", "-af", f"apad=pad_dur={PAD}", "-c:v", "libx264",
          "-threads", str(threads),
          "-preset", "ultrafast", "-tune", "zerolatency",
          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "24000", "-ac", "1",
          "-shortest", out])
    return dur


def make_clip_animated(scene, audio, out, style="auto", *, threads=4,
                       fps=12, progress_frames=8):
    """Encode a clip that steps through the scene's _frames list.

    If scene.visual contains '_frames', each frame spec is rendered at its
    declared progress value, holding between frame transitions.
    Otherwise falls back to stepping progress 0→1 uniformly.

    fps=12 is enough for step-reveals; use fps=24 for smooth motion.
    """
    from .teaching_visuals import render_teaching_frame

    dur = audio_seconds(audio) + PAD
    total_frames = round(dur * fps)

    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as tmp:
        frame_specs = scene.visual.get("_frames", [])

        # Build keyframe (progress, path) pairs
        if frame_specs:
            # Use declared progress values from the frame specs
            kf_progress = [f.get("_frame_progress", f.get("progress", 0.5))
                           for f in frame_specs]
            # Always start at 0 and end at 1
            if kf_progress[0] > 0.05:
                kf_progress = [0.0] + kf_progress
            if kf_progress[-1] < 0.95:
                kf_progress = kf_progress + [1.0]
        else:
            kf_progress = [i / max(1, progress_frames - 1)
                           for i in range(progress_frames)]

        keyframe_paths = []
        for k, p in enumerate(kf_progress):
            # Temporarily override visual for this frame if a spec exists
            if frame_specs and k > 0 and k <= len(frame_specs):
                spec_idx = min(k - 1, len(frame_specs) - 1)
                # Apply frame-specific visual overrides temporarily
                orig_visual = scene.visual.copy()
                frame_spec = dict(frame_specs[spec_idx])
                frame_spec.pop("_frame_label", None)
                frame_spec.pop("_frame_progress", None)
                frame_spec.pop("progress", None)
                # Keep _frames so sub-renderers know the full context
                frame_spec["_frames"] = frame_specs
                scene.visual = frame_spec
                frame = render_teaching_frame(scene, p, style)
                scene.visual = orig_visual
            else:
                frame = render_teaching_frame(scene, p, style)

            kpath = os.path.join(tmp, f"kf_{k:03d}.png")
            frame.save(kpath, optimize=True)
            keyframe_paths.append((p, kpath))

        # Distribute total_frames across keyframe intervals
        listfile = os.path.join(tmp, "frames.txt")
        with open(listfile, "w") as f:
            n = len(keyframe_paths)
            for idx, (p, kpath) in enumerate(keyframe_paths):
                # How long to hold this frame: until next keyframe's progress
                next_p = keyframe_paths[idx + 1][0] if idx + 1 < n else 1.0
                hold_frames = max(1, round((next_p - p) * total_frames))
                for _ in range(hold_frames):
                    f.write(f"file '{kpath}'\n")
                    f.write(f"duration {1/fps:.6f}\n")
            # Always write the last frame once more (concat demuxer requirement)
            f.write(f"file '{keyframe_paths[-1][1]}'\n")

        cmd = [
            _ffmpeg(), "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", listfile,
            "-i", audio,
            "-t", f"{dur:.4f}",
            "-af", f"apad=pad_dur={PAD}",
            "-c:v", "libx264", "-threads", str(threads),
            "-preset", "ultrafast", "-tune", "zerolatency",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "24000", "-ac", "1",
            "-shortest", out,
        ]
        _run(cmd)

    return dur


def concat(clips, out):
    listfile = out + ".txt"
    with open(listfile, "w") as f:
        for c in clips:
            f.write(f"file '{os.path.abspath(c)}'\n")
    try:
        _run([_ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listfile, "-c", "copy", out])
    finally:
        os.remove(listfile)
    return out


def low_bandwidth_copy(source, target):
    _run([_ffmpeg(), "-y", "-loglevel", "error", "-i", source, "-vf", "scale=-2:480",
          "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-crf", "26",
          "-maxrate", "650k", "-bufsize", "1300k", "-c:a", "aac", "-ac", "1", "-b:a", "48k",
          "-movflags", "+faststart", target])
    return target


def normalize_mix(path, *, title=None):
    """Measure the joined narration, then normalize without re-encoding video."""
    target = "loudnorm=I=-16.5:TP=-1.5:LRA=11"
    measurement = subprocess.run(
        [_ffmpeg(), "-hide_banner", "-nostdin", "-i", path, "-vn",
         "-af", target + ":print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    ).stderr
    stats = json.loads(measurement[measurement.rindex("{"):measurement.rindex("}") + 1])
    if stats["input_i"] == "-inf":
        raise RuntimeError("Final mix has no measurable narration.")
    measured = ":".join(f"measured_{key}={stats['input_' + key]}"
                        for key in ("i", "tp", "lra", "thresh"))
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(path))) as directory:
        output = os.path.join(directory, "normalized.mp4")
        metadata = ["-metadata", f"title={title}"] if title else []
        _run([_ffmpeg(), "-y", "-loglevel", "error", "-i", path, "-map", "0:v:0",
              "-map", "0:a:0", "-af",
              f"{target}:{measured}:offset={stats['target_offset']}:linear=true",
              "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-b:a", "128k",
              *metadata, "-movflags", "+faststart", output])
        os.replace(output, path)
