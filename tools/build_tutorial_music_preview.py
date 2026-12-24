"""Build a non-destructive preview of a gentle tutorial music bed.

This does not touch the production music library or lesson outputs.  It makes
an original, low-density piano-like underscore for listening and review.
"""

from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path

import numpy as np


RATE = 44_100
DURATION = 32.0
OUT_DIR = Path("output/music_candidates/tutorial_underscore_v1")


def hz(midi: int) -> float:
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def add_piano_note(track: np.ndarray, start: float, length: float, midi: int,
                   level: float, *, bright: float = 0.0) -> None:
    """Add a soft piano-like note with a rounded attack and release."""
    first = max(0, int(start * RATE))
    count = min(len(track) - first, max(1, int(length * RATE)))
    if count <= 0:
        return
    t = np.arange(count, dtype=np.float64) / RATE
    attack = np.minimum(t / 0.035, 1.0)
    release = np.minimum(np.maximum(length - t, 0.0) / 0.18, 1.0)
    body = np.exp(-2.2 * t / max(length, 0.2))
    envelope = attack * release * (0.42 + 0.58 * body)
    f = hz(midi)
    tone = (
        np.sin(2 * np.pi * f * t)
        + (0.23 + bright * 0.08) * np.sin(2 * np.pi * 2 * f * t)
        + (0.08 + bright * 0.04) * np.sin(2 * np.pi * 3 * f * t)
    )
    track[first:first + count] += level * envelope * tone


def add_pad(track: np.ndarray, start: float, length: float, midi: int,
            level: float) -> None:
    """Add a warm sustained tone that stays behind speech."""
    first = max(0, int(start * RATE))
    count = min(len(track) - first, max(1, int(length * RATE)))
    if count <= 0:
        return
    t = np.arange(count, dtype=np.float64) / RATE
    attack = np.minimum(t / 0.55, 1.0)
    release = np.minimum(np.maximum(length - t, 0.0) / 0.75, 1.0)
    f = hz(midi)
    tone = np.sin(2 * np.pi * f * t) + 0.18 * np.sin(2 * np.pi * 2 * f * t)
    track[first:first + count] += level * attack * release * tone


def build() -> np.ndarray:
    samples = np.zeros(int(RATE * DURATION), dtype=np.float64)

    # Four familiar, reassuring chords.  Each eight-second phrase resolves
    # gently, giving narration a musical bed without becoming a soundtrack.
    chords = (
        (60, 64, 67, 71),  # Cmaj7
        (57, 60, 64, 67),  # Am7
        (53, 57, 60, 64),  # Fmaj7
        (55, 59, 62, 67),  # Gsus/G
    )
    for phrase in range(2):
        phrase_start = phrase * 16.0
        for bar, chord in enumerate(chords):
            start = phrase_start + bar * 4.0
            for note in chord:
                add_pad(samples, start, 4.45, note, 0.020)
            # A restrained piano pattern supplies the sense of a tune.
            pattern = (chord[0] + 12, chord[2] + 12, chord[1] + 12,
                       chord[3] + 12)
            for beat, note in enumerate(pattern):
                add_piano_note(samples, start + beat * 0.88, 0.92, note,
                               0.028, bright=0.15)

    # A simple, singable top line.  The second phrase changes the ending so
    # the loop feels intentional rather than mechanical.
    melody = (
        (64, 0.0), (67, 0.8), (69, 1.6), (67, 2.4),
        (64, 4.0), (62, 4.8), (60, 5.6),
        (64, 8.0), (67, 8.8), (69, 9.6), (71, 10.4),
        (69, 12.0), (67, 12.8), (64, 13.6), (62, 14.4),
    )
    for phrase_start in (0.0, 16.0):
        for index, (note, offset) in enumerate(melody):
            ending = index >= len(melody) - 3 and phrase_start == 16.0
            chosen = note + (1 if ending and index == len(melody) - 2 else 0)
            add_piano_note(samples, phrase_start + offset, 0.78, chosen,
                           0.040, bright=0.2)

    # Very quiet bass roots keep the bed grounded without adding drums.
    roots = (48, 45, 41, 43)
    for phrase in range(2):
        for bar, note in enumerate(roots):
            add_piano_note(samples, phrase * 16.0 + bar * 4.0, 3.7, note,
                           0.018)

    # A tiny room-like echo makes the notes feel less synthetic.
    echo = np.zeros_like(samples)
    delay = int(0.19 * RATE)
    echo[delay:] = samples[:-delay] * 0.10
    samples += echo
    peak = float(np.max(np.abs(samples))) or 1.0
    return np.clip(samples / peak * 0.72, -1.0, 1.0)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wav_path = OUT_DIR / "tutorial_underscore_v1.wav"
    mp3_path = OUT_DIR / "tutorial_underscore_v1.mp3"
    samples = build()
    with wave.open(str(wav_path), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", ""))
        stream.writeframes((samples * 32767).astype("<i2").tobytes())
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path),
        "-c:a", "libmp3lame", "-b:a", "128k", str(mp3_path),
    ], check=True)
    print(mp3_path)


if __name__ == "__main__":
    main()
