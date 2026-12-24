"""Sound effects layer – original synthesized audio cues.

All sounds are generated locally with math + wave (no external files, no
licensing concerns).  Each returns a 24 kHz 16-bit mono WAV path.

Cues
----
  typing_click   – soft mechanical key press (for terminal/VS Code typing)
  success_chime  – rising two-note confirmation (quiz correct, task done)
  error_tone     – low soft buzz (quiz wrong, error shown)
  page_turn      – short filtered noise sweep (scene transition)
  intro_sting    – gentle three-note ascending motif (lesson opening)

Usage from the pipeline
-----------------------
    from aivideo import sfx
    sfx.add_typing_to_clip(scene_wav, clip_mp4, typing_seconds)
    sfx.mix_cue(clip_mp4, sfx.success_chime(), at_seconds=2.0)

Everything degrades silently: if FFmpeg or the cue fails, the original
clip is returned untouched.
"""

from __future__ import annotations

import math
import os
import struct
import subprocess
import tempfile
import wave

RATE = 24_000


# ── tone synthesis helpers ─────────────────────────────────────────────────────

def _tone(freq: float, seconds: float, *, attack: float = 0.004,
          decay: float = 6.0, amp: float = 0.5, harmonics: int = 2) -> list[float]:
    """Synthesize an exponentially-decaying sine tone as float samples."""
    n = int(RATE * seconds)
    out = [0.0] * n
    for h in range(1, harmonics + 1):
        f = freq * h
        if f > RATE / 2:
            break
        gain = amp / h
        for i in range(n):
            t = i / RATE
            env = min(t / attack, 1.0) * math.exp(-decay * t) * \
                  max(0.0, min((1 - t / seconds) / 0.03, 1.0))
            out[i] += gain * env * math.sin(2 * math.pi * f * t)
    return out


def _noise_burst(seconds: float, *, amp: float = 0.15,
                 lowpass: float = 0.3) -> list[float]:
    """Filtered white-noise burst (for page turns, clicks)."""
    import random
    rng = random.Random(1234)
    n = int(RATE * seconds)
    out, prev = [0.0] * n, 0.0
    for i in range(n):
        t = i / RATE
        raw = rng.uniform(-1, 1)
        prev = prev + lowpass * (raw - prev)     # one-pole low-pass
        env = min(t / 0.001, 1.0) * math.exp(-60 * t)
        out[i] = amp * env * prev
    return out


def _write_wav(samples: list[float], path: str, rate: int = RATE) -> str:
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(struct.pack(f"<{len(samples)}h",
                                  *(int(max(-1.0, min(1.0, s)) * 32767)
                                    for s in samples[:rate * 12])))
    return path


def _ffmpeg():
    for name in ("ffmpeg", "ffmpeg.exe"):
        p = subprocess.run(["where", name], capture_output=True, text=True) \
            if os.name == "nt" else None
        if p and p.returncode == 0:
            return name
    return "ffmpeg"


# ── public cue generators ─────────────────────────────────────────────────────

def typing_click(path: str | None = None) -> str:
    """Soft mechanical key click. ~70 ms."""
    path = path or os.path.join(tempfile.gettempdir(), "sfx_click.wav")
    # click = short noise burst + 2 kHz ping
    noise = _noise_burst(0.035, amp=0.22, lowpass=0.5)
    ping  = _tone(1900, 0.05, amp=0.10, decay=30)
    n = max(len(noise), len(ping))
    mix = [(noise[i] if i < len(noise) else 0) + (ping[i] if i < len(ping) else 0)
           for i in range(n)]
    return _write_wav(mix, path)


def success_chime(path: str | None = None) -> str:
    """Rising two-note confirmation. ~0.5 s."""
    path = path or os.path.join(tempfile.gettempdir(), "sfx_chime.wav")
    a = _tone(659.25, 0.5, amp=0.35, decay=5)     # E5
    b = _tone(987.77, 0.45, amp=0.30, decay=5)     # B5
    off = int(RATE * 0.12)
    n = len(a) + off
    mix = [0.0] * n
    for i, s in enumerate(a):
        mix[i] += s
    for i, s in enumerate(b):
        mix[off + i] += s
    return _write_wav(mix, path)


def error_tone(path: str | None = None) -> str:
    """Low soft double-buzz. ~0.4 s."""
    path = path or os.path.join(tempfile.gettempdir(), "sfx_error.wav")
    a = _tone(196, 0.16, amp=0.28, decay=12)       # G3
    gap = [0.0] * int(RATE * 0.07)
    b = _tone(155.56, 0.20, amp=0.28, decay=12)    # Eb3
    return _write_wav(a + gap + b, path)


def page_turn(path: str | None = None) -> str:
    """Short filtered sweep. ~0.25 s."""
    path = path or os.path.join(tempfile.gettempdir(), "sfx_page.wav")
    return _write_wav(_noise_burst(0.22, amp=0.12, lowpass=0.12), path)


def intro_sting(path: str | None = None) -> str:
    """Gentle ascending 3-note motif. ~1.2 s. Original melody."""
    path = path or os.path.join(tempfile.gettempdir(), "sfx_intro.wav")
    notes = [(523.25, 0.0), (659.25, 0.18), (783.99, 0.36)]  # C5 E5 G5
    total = 1.2
    n = int(RATE * total)
    mix = [0.0] * n
    for freq, start in notes:
        tone = _tone(freq, 0.55, amp=0.22, decay=4)
        off = int(RATE * start)
        for i, s in enumerate(tone):
            if off + i < n:
                mix[off + i] += s
    return _write_wav(mix, path)


# ── mix helpers (FFmpeg) ───────────────────────────────────────────────────────

def mix_cue(clip_path: str, cue_wav: str, at_seconds: float,
            cue_gain: float = 0.6) -> str:
    """Mix a cue WAV into an MP4 at *at_seconds*. Returns the clip path.

    Degrades silently – on any FFmpeg error the original clip is untouched.
    """
    try:
        with tempfile.TemporaryDirectory(
                dir=os.path.dirname(os.path.abspath(clip_path))) as tmp:
            out = os.path.join(tmp, "mixed.mp4")
            cmd = [
                _ffmpeg(), "-y", "-loglevel", "error",
                "-i", clip_path, "-i", cue_wav,
                "-filter_complex",
                f"[1:a]volume={cue_gain},adelay={int(at_seconds * 1000)}:all=1[c];"
                f"[0:a][c]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "0:v:0", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                "-movflags", "+faststart", out,
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            os.replace(out, clip_path)
    except Exception:
        pass
    return clip_path


def add_typing_to_audio(wav_path: str, typing_seconds: float,
                         clicks_per_second: float = 6.0) -> str:
    """Append/overlay typing clicks onto a narration WAV during the first
    *typing_seconds* – used for terminal/VS Code scenes so the learner
    hears the keys while the code types on screen.

    Degrades silently.
    """
    try:
        import random
        rng = random.Random(7)
        n_clicks = int(typing_seconds * clicks_per_second)
        if n_clicks == 0:
            return wav_path

        click = typing_click()
        with wave.open(click, "rb") as c:
            click_frames = c.readframes(c.getnframes())

        with wave.open(wav_path, "rb") as w:
            params = w.getparams()
            frames = bytearray(w.readframes(w.getnframes()))

        sampwidth, ch = params.sampwidth, params.nchannels
        bytes_per = sampwidth * ch
        limit = min(len(frames), int(typing_seconds * params.framerate) * bytes_per)

        for i in range(n_clicks):
            pos = int(rng.uniform(0, 0.92) * (limit - len(click_frames)))
            if pos < 0:
                continue
            for j in range(0, len(click_frames) - (len(click_frames) % bytes_per), bytes_per):
                idx = pos + j
                if idx >= len(frames):
                    break
                cur = int.from_bytes(frames[idx:idx + sampwidth], "little",
                                     signed=True) if sampwidth == 2 else 0
                add = int.from_bytes(click_frames[j:j + sampwidth], "little",
                                     signed=True) if sampwidth == 2 else 0
                val = max(-32768, min(32767, int(cur * 0.9 + add * 0.35)))
                frames[idx:idx + sampwidth] = val.to_bytes(sampwidth, "little", signed=True)

        with wave.open(wav_path, "wb") as w:
            w.setparams(params)
            w.writeframes(bytes(frames))
    except Exception:
        pass
    return wav_path
