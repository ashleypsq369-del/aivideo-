"""Assemble slide images and narration into exact-boundary MP4 scenes."""
import json
import os
import shutil
import subprocess
import tempfile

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

        # 2. Machine PATH (HKLM) – correct key for system-wide entries
        reg_paths = []
        try:
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
            )
            reg_paths.append(winreg.QueryValueEx(key, "PATH")[0])
        except OSError:
            pass

        # 3. User PATH (HKCU) – correct key for per-user entries (winget installs here)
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
    dur = audio_seconds(audio)
    source = ["-framerate", "24", "-threads", str(threads), "-i", image, "-i", audio]
    still = f"scale=1920:1080,tpad=stop_mode=clone:stop_duration={dur:.2f}"
    if reveal:
        image_after, fraction = reveal
        at = dur * fraction
        source.extend(["-framerate", "24", "-threads", str(threads), "-i", image_after,
                       "-filter_complex_threads", str(threads), "-filter_complex",
                       f"[0:v]{still}[before];[2:v]scale=1920:1080[after];"
                       f"[before][after]overlay=enable='gte(t,{at:.3f})'[v]",
                       "-map", "[v]", "-map", "1:a"])
    else:
        source.extend(["-vf", still])
    _run([_ffmpeg(), "-y", "-loglevel", "error", "-filter_threads", str(threads), *source,
          "-t", f"{dur:.6f}", "-c:v", "libx264",
          "-threads", str(threads),
          "-preset", "ultrafast", "-tune", "zerolatency",
          "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "24000", "-ac", "1",
          "-shortest", out])
    return dur


def make_clip_animated(scene, audio, out, style="auto", *, threads=4,
                       fps=12, progress_frames=8):
    """Route older callers through the Studio scene renderer."""
    from .portfolio_demo import render_portfolio
    return render_portfolio(scene, audio, out, [])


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


def align_video_to_audio(path, *, tolerance=0.30):
    """Keep the full narration audible by padding short video to audio length."""
    import tempfile
    audio = audio_seconds(path)
    video = subprocess.run(
        [_ffprobe(), "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    ).stdout.strip().splitlines()
    video_duration = max((float(row) for row in video if row.strip() and row.strip() != "N/A"), default=0.0)
    if not audio or not video_duration or audio <= video_duration + tolerance:
        return {"audio_seconds": audio, "video_seconds": video_duration, "padded": False}
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(path))) as directory:
        output = os.path.join(directory, "aligned.mp4")
        _run([_ffmpeg(), "-y", "-loglevel", "error", "-i", path,
              "-vf", f"tpad=stop_mode=clone:stop_duration={audio-video_duration:.3f}",
              "-map", "0:v:0", "-map", "0:a:0", "-c:v", "libx264",
              "-preset", "veryfast", "-crf", "18", "-c:a", "copy",
              "-shortest", output])
        os.replace(output, path)
    final_audio = audio_seconds(path)
    final_video = subprocess.run(
        [_ffprobe(), "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    ).stdout.strip().splitlines()
    final_video = max((float(row) for row in final_video if row.strip() and row.strip() != "N/A"), default=0.0)
    return {"audio_seconds": final_audio, "video_seconds": final_video, "padded": True}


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


def add_lesson_music(source, output, timeline, *, enabled=True):
    """Mix the selected scene-aware tutorial music library under narration.

    The music module prefers the user-selected lesson stock manifest and
    falls back to the original library if that manifest is unavailable.
    Knowledge-check and recall roles remain silent by design.
    """
    from .music import add_adaptive_music

    return add_adaptive_music(
        source,
        output,
        timeline,
        teacher_id="guide",
        learner_style="visual",
        enabled=enabled,
    )
