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
    """Route older callers through the Studio scene renderer."""
    from .portfolio_demo import render_portfolio
    return render_portfolio(scene, audio, out, [])


def encode_motion(frame_fn, audio, out, *, fps=12, threads=4, **options):
    """Encode a motion clip by calling frame_fn(timestamp) for each frame.

    frame_fn(t) must return a PIL Image.  Frames are written to a temp
    directory and assembled with FFmpeg alongside the audio track.

    Returns the clip duration in seconds.
    """
    import tempfile
    from PIL import Image as _Image
    dur = audio_seconds(audio) + PAD
    n_frames = max(1, int(dur * fps))
    with tempfile.TemporaryDirectory() as tmpdir:
        frame_paths = []
        for i in range(n_frames):
            t = i / fps
            img = frame_fn(t)
            if img is None:
                img = _Image.new("RGB", (1280, 720), (0, 0, 0))
            path = os.path.join(tmpdir, f"frame_{i:06d}.png")
            img.save(path)
            frame_paths.append(path)
        # Write concat list
        list_path = os.path.join(tmpdir, "frames.txt")
        with open(list_path, "w") as f:
            for p in frame_paths:
                f.write(f"file '{p}'\nduration {1/fps:.6f}\n")
        _run([_ffmpeg(), "-y", "-loglevel", "error",
              "-f", "concat", "-safe", "0", "-i", list_path,
              "-i", audio,
              "-c:v", "libx264", "-pix_fmt", "yuv420p",
              "-c:a", "aac", "-ar", "24000", "-ac", "1",
              "-threads", str(threads), "-preset", "ultrafast",
              "-shortest", out])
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


def add_lesson_music(source, output, timeline):
    """Mix three short, original plucked motifs around the teaching sections."""
    import math
    import struct
    import wave

    duration = audio_seconds(source)
    cues = [(0.0, (62, 66, 69, 73))]
    practice = next((s["start"] for s in timeline
                     if s.get("teaching_role") == "guided_practice"), None)
    if practice is not None and 8 < practice < duration - 8:
        cues.append((practice, (69, 73, 74)))
    if duration >= 8:
        cues.append((duration - 1.8, (69, 66, 62)))

    rate = 24000
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(output))) as directory:
        command = [_ffmpeg(), "-y", "-loglevel", "error", "-i", str(source)]
        filters = []
        for index, (start, notes) in enumerate(cues, 1):
            samples = [0.0] * int(rate * 1.8)
            for n, pitch in enumerate(notes):
                offset = round(n * .24 * rate)
                frequency = 440 * 2 ** ((pitch - 69) / 12)
                for j in range(rate):
                    t = j / rate
                    angle = 2 * math.pi * frequency * t
                    envelope = min(t / .018, 1) * math.exp(-4.6 * t) * min((1-t)/.08, 1)
                    samples[offset+j] += .042 * envelope * (math.sin(angle) + .22 * math.sin(2*angle))
            wav = os.path.join(directory, f"cue-{index}.wav")
            with wave.open(wav, "wb") as stream:
                stream.setparams((1, 2, rate, 0, "NONE", ""))
                stream.writeframes(struct.pack(f"<{len(samples)}h", *(round(v*32767) for v in samples)))
            command.extend(["-i", wav])
            filters.append(f"[{index}:a]adelay={round(start*1000)}:all=1[m{index}]")
        tracks = "".join(f"[m{i}]" for i in range(1, len(cues)+1))
        filters.append(f"[0:a:0]{tracks}amix=inputs={1+len(cues)}:duration=first:normalize=0[a]")
        mixed = os.path.join(directory, "mixed.mp4")
        _run(command + ["-filter_complex", ";".join(filters), "-map", "0:v:0", "-map", "[a]",
                        "-map_metadata", "0", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                        "-movflags", "+faststart", mixed])
        os.replace(mixed, output)
