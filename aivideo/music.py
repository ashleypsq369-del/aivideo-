"""Adaptive background music layer.

Production lessons use a locally stored, license-tracked stock library with
scene-aware selection and crossfades. A first-principles synthesizer remains
available as an offline fallback.

All music is synthesized from first principles – no external audio files,
no licensing concerns.  The engine selects a musical character from a
3-axis matrix:

  teacher_id      → melodic style   (guide=warm, mapper=structured,
                                     challenger=tense, coach=energetic,
                                     storyteller=lyrical)
  scene_role      → energy level    (hook=high, explain=low, recall=silent,
                                     worked_example=medium, recap=medium-low)
  learner_style   → texture density (visual=sparse, auditory=lush,
                                     kinesthetic=rhythmic, reading=minimal)

Music Principles
----------------
1. Never block narration.
   Background bed sits at −24 dBFS under narration (−16.5 LUFS target).
   The narration always dominates intelligibility.

2. Guide attention.
   Hooks get the fullest texture → learner primes for new information.
   Explain scenes get sparse pads → frees working memory for content.
   Knowledge-check and recall scenes go silent → no distraction during thinking.
   Transitions get a 0.4-second swell → signals scene change without words.

3. Teacher character.
   Guide      → warm, slow-moving C-major chord pad (sustained strings feel)
   Mapper     → structured arpeggios, D-minor, steady 72 bpm
   Challenger → open-fifth tension pad, slight dissonance, irregular pulse
   Coach      → bright pentatonic ostinato, A-major, 90 bpm bounce
   Storyteller → modal (dorian) wandering melody, unhurried, D-dorian

4. Learner style texture density:
   Visual     → sparse (sustained tones, wide space, reverb-like decay)
   Auditory   → lush (layered voices, more harmonic content)
   Kinesthetic→ rhythmic (periodic pulse in the texture)
   Reading    → minimal (single quiet pad, almost imperceptible)

Usage from pipeline.py
----------------------
    from .music import build_scene_music_track, MusicSpec
    spec = MusicSpec.from_context(teacher_id, learner_style, timeline)
    music.mix_music_into_video(final_video, spec, timeline)

Or via the convenience function that does both:
    from .music import add_adaptive_music
    add_adaptive_music(video_path, video_path, timeline,
                       teacher_id="guide", learner_style="auditory")
"""

from __future__ import annotations

import math
import os
import hashlib
import json
import struct
import subprocess
import tempfile
import wave
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

RATE = 24_000
PAD = 0.1          # very short crossfade between sections (seconds)


# ─────────────────────────────────────────────────────────────────────────────
# Music profiles – one per teacher
# ─────────────────────────────────────────────────────────────────────────────

class _NoteSet(NamedTuple):
    root: float          # root frequency in Hz
    scale: tuple         # semitone offsets from root
    bpm: float           # beats per minute for rhythmic textures
    decay: float         # envelope decay rate (higher = shorter)
    harmonics: int       # number of harmonic overtones


_MIDI_A4 = 440.0

def _midi(n: int) -> float:
    """MIDI note number → frequency."""
    return _MIDI_A4 * (2 ** ((n - 69) / 12))


TEACHER_PROFILES: dict[str, _NoteSet] = {
    # Guide – warm C-major, slow 60 bpm, 2 harmonics (fundamental + octave only = warm, no buzz)
    "guide":       _NoteSet(_midi(60), (0, 4, 7, 12, 16), 60.0,  2.5, 2),
    # Mapper – structured D-minor, steady 72 bpm, 2 harmonics
    "mapper":      _NoteSet(_midi(62), (0, 3, 7, 10, 14), 72.0,  3.5, 2),
    # Challenger – open-fifth C5, 66 bpm, 2 harmonics
    "challenger":  _NoteSet(_midi(60), (0, 7, 12, 19),    66.0,  4.0, 2),
    # Coach – bright A-major pentatonic, 90 bpm, 2 harmonics
    "coach":       _NoteSet(_midi(57), (0, 4, 7, 11, 16), 90.0,  5.0, 2),
    # Storyteller – D-dorian modal, 56 bpm, 2 harmonics
    "storyteller": _NoteSet(_midi(62), (0, 2, 3, 7, 9, 14), 56.0, 2.0, 2),
}

# Energy multipliers per scene teaching_role  (0 = silent)
ROLE_ENERGY: dict[str, float] = {
    "hook":             0.90,
    "orientation":      0.70,
    "explain":          0.40,
    "worked_example":   0.55,
    "guided_practice":  0.30,
    "knowledge_check":  0.00,   # silence – learner is thinking
    "recall":           0.00,   # silence – pause beat
    "misconception":    0.50,
    "recap":            0.45,
    "default":          0.45,
}

# Texture density per learner style  (affects chord width and voice count)
STYLE_DENSITY: dict[str, float] = {
    "visual":       0.60,   # wide but sparse
    "auditory":     1.00,   # full lush texture
    "kinesthetic":  0.85,   # rhythmic pulse enabled
    "reading":      0.35,   # near-inaudible backdrop
    "default":      0.75,
}

# Master background level.
# Target: bed at ~-22 dBFS RMS at hook/auditory (energy=0.9, density=1.0).
# Peak stays below -3 dBFS so the WAV has no clipping before mixing.
# normalize_mix runs AFTER music is added, so loudnorm measures the entire
# combined signal (narration + music) and normalises it to -16.5 LUFS.
# Because narration is far louder, the music ends up clearly audible (~-22 dBFS)
# while narration stays dominant at -16.5 LUFS.
_BED_LEVEL = 1.10


# ---------------------------------------------------------------------------
# Licensed stock-music library
# ---------------------------------------------------------------------------
# The procedural synthesizer remains available as a fallback for offline
# installs.  Production generation uses the downloaded Mixkit tracks when the
# library is present, because long-form lessons need musical variation rather
# than a short loop repeated under every scene.
STOCK_MANIFEST = Path(__file__).parent / "assets" / "music" / "lesson_stock_manifest.json"
FALLBACK_STOCK_MANIFEST = Path(__file__).parent / "assets" / "music" / "stock_manifest.json"
STOCK_CROSSFADE = 0.65
STOCK_ROLE_GAIN: dict[str, float] = {
    # The previous values produced a bed around -31 dBFS before ducking. That
    # was technically present but effectively inaudible on laptop speakers.
    # These keep narration dominant while leaving a clear, gentle music bed.
    "hook": 0.52,
    "orientation": 0.48,
    "explain": 0.46,
    "worked_example": 0.50,
    "guided_practice": 0.40,
    "misconception": 0.46,
    "recap": 0.46,
    "default": 0.42,
}


@lru_cache(maxsize=1)
def _stock_manifest() -> dict:
    for manifest_path in (STOCK_MANIFEST, FALLBACK_STOCK_MANIFEST):
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if manifest.get("tracks"):
            return manifest
    return {}


def stock_music_available() -> bool:
    """Return True only when every declared stock track is locally present."""
    manifest = _stock_manifest()
    tracks = manifest.get("tracks", {})
    if not tracks:
        return False
    root = STOCK_MANIFEST.parent
    return all((root / item.get("file", "")).is_file() for item in tracks.values())


def stock_music_plan(timeline: list[dict]) -> list[dict]:
    """Select varied stock tracks for a lesson timeline without random drift.

    The title and scene index are part of the selection key, so regenerating a
    lesson is repeatable while adjacent scenes do not keep receiving the same
    loop.  Silent roles remain explicitly represented in the plan.
    """
    manifest = _stock_manifest()
    roles = manifest.get("roles", {})
    silent = set(manifest.get("silent_roles", []))
    tracks = manifest.get("tracks", {})
    plan: list[dict] = []
    previous = None
    for index, scene in enumerate(timeline):
        role = scene.get("teaching_role") or "default"
        duration = float(scene.get("duration", 0.0) or 0.0)
        title = scene.get("title") or scene.get("narration", "")[:80]
        if role in silent or duration <= 0:
            plan.append({"scene": scene.get("scene", index), "index": index,
                         "role": role, "title": title, "track": None,
                         "start": float(scene.get("start", 0.0) or 0.0),
                         "duration": duration})
            previous = None
            continue
        pool = [key for key in roles.get(role, roles.get("default", [])) if key in tracks]
        if not pool:
            plan.append({"scene": scene.get("scene", index), "index": index,
                         "role": role, "title": title, "track": None,
                         "start": float(scene.get("start", 0.0) or 0.0),
                         "duration": duration})
            previous = None
            continue
        digest = hashlib.sha256(f"{index}:{role}:{title}".encode("utf-8")).digest()
        pick = int.from_bytes(digest[:4], "big") % len(pool)
        if len(pool) > 1 and pool[pick] == previous:
            pick = (pick + 1) % len(pool)
        key = pool[pick]
        plan.append({"scene": scene.get("scene", index), "index": index,
                     "role": role, "title": title, "track": key,
                     "track_file": tracks[key].get("file"),
                     "start": float(scene.get("start", 0.0) or 0.0),
                     "duration": duration})
        previous = key
    return plan


def _stock_bed_file(timeline: list[dict], output_wav: str) -> bool:
    """Render a crossfaded stock-track bed aligned to scene durations."""
    if not stock_music_available() or not timeline:
        return False
    plan = stock_music_plan(timeline)
    durations = [item["duration"] for item in plan if item["duration"] > 0]
    if not durations or sum(durations) < 2.0:
        return False
    transition = min(STOCK_CROSSFADE, max(0.05, min(durations) / 2.0))
    root = STOCK_MANIFEST.parent
    command = [_ffmpeg_exe(), "-y", "-loglevel", "error"]
    filters: list[str] = []
    labels: list[str] = []
    for index, item in enumerate(plan):
        duration = max(0.1, float(item["duration"]))
        # Add one transition length to every non-final section. acrossfade
        # consumes that overlap and preserves the exact lesson duration.
        section_length = duration + transition if index < len(plan) - 1 else duration
        track = item.get("track")
        if track:
            source = root / item["track_file"]
            command.extend(["-stream_loop", "-1", "-i", str(source)])
        else:
            command.extend(["-f", "lavfi", "-t", f"{section_length:.3f}",
                            "-i", "anullsrc=r=44100:cl=stereo"])
        gain = STOCK_ROLE_GAIN.get(item["role"], STOCK_ROLE_GAIN["default"])
        label = f"s{index}"
        filters.append(
            f"[{index}:a]atrim=0:{section_length:.3f},asetpts=PTS-STARTPTS,"
            f"aresample=44100,volume={gain:.4f},"
            f"afade=t=in:st=0:d={transition:.3f},"
            f"afade=t=out:st={max(0.0, section_length-transition):.3f}:d={transition:.3f}"
            f"[{label}]"
        )
        labels.append(f"[{label}]")
    current = labels[0]
    for index in range(1, len(labels)):
        out = f"x{index}"
        filters.append(f"{current}{labels[index]}acrossfade=d={transition:.3f}:c1=tri:c2=tri[{out}]")
        current = f"[{out}]"
    command.extend([
        "-filter_complex", ";".join(filters), "-map", current,
        "-ac", "2", "-ar", "44100", "-c:a", "pcm_s16le", output_wav,
    ])
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"[music] stock bed failed; procedural fallback will be used: {exc}")
        return False
    return True


# ─────────────────────────────────────────────────────────────────────────────
# MusicSpec dataclass
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class MusicSpec:
    teacher_id: str = "guide"
    learner_style: str = "auditory"
    scene_roles: list[str] = field(default_factory=list)   # per-scene roles
    scene_durations: list[float] = field(default_factory=list)  # seconds

    @classmethod
    def from_context(cls, teacher_id: str, learner_style: str,
                     timeline: list[dict]) -> "MusicSpec":
        roles = [t.get("teaching_role") or "default" for t in timeline]
        durations = [t.get("duration", 4.0) for t in timeline]
        return cls(
            teacher_id=teacher_id or "guide",
            learner_style=learner_style or "auditory",
            scene_roles=roles,
            scene_durations=durations,
        )

    @property
    def total_duration(self) -> float:
        return sum(self.scene_durations)


# ─────────────────────────────────────────────────────────────────────────────
# Core synthesizer
# ─────────────────────────────────────────────────────────────────────────────

def _synth_pad_section(
    duration: float,
    profile: _NoteSet,
    energy: float,
    density: float,
    rhythmic: bool,
    octave_shift: int = 0,
    *,
    seed: int = 0,
) -> list[float]:
    """Synthesize a single pad section as float samples (numpy-accelerated).

    Produces overlapping chord tones with slow attack and long decay,
    creating an ambient bed.  Rhythmic mode adds a periodic pulse.
    """
    import numpy as np

    n = int(RATE * duration)
    amp_base = _BED_LEVEL * energy * density

    if amp_base < 1e-6:
        return [0.0] * n

    out = np.zeros(n, dtype=np.float64)
    t = np.arange(n, dtype=np.float64) / RATE

    # --- chord voices ---
    n_voices = max(1, round(len(profile.scale) * density))
    voice_indices = profile.scale[:n_voices]
    voice_amp = amp_base / max(1, n_voices)

    attack_secs = 0.4 + (1.0 - energy) * 1.2
    decay_rate = profile.decay * (0.5 + energy * 0.5)
    sustain_end = max(0.0, duration - 0.8)

    # precompute envelope (same for all voices after offset)
    attack_env = np.minimum(t / attack_secs, 1.0)
    release_env = np.where(
        t > sustain_end,
        np.maximum(0.0, 1.0 - (t - sustain_end) / 0.8),
        1.0
    )
    decay_env = np.exp(-decay_rate * np.maximum(0.0, t - 0.6))
    base_env = attack_env * release_env * decay_env

    for vi, semitone in enumerate(voice_indices):
        freq = profile.root * (2 ** ((semitone + octave_shift * 12) / 12))
        if freq > RATE / 2:
            continue
        entry_offset = int(vi * 0.11 * RATE)   # 110 ms stagger per voice
        n_active = n - entry_offset
        if n_active <= 0:
            continue
        t_v = t[:n_active]
        env_v = base_env[:n_active]

        for h in range(1, profile.harmonics + 1):
            hfreq = freq * h
            if hfreq > RATE / 2:
                break
            gain = voice_amp / (h ** 1.8)
            wave_v = gain * env_v * np.sin(2 * math.pi * hfreq * t_v)
            out[entry_offset:entry_offset + n_active] += wave_v

    # --- rhythmic pulse (kinesthetic learners) ---
    if rhythmic and energy > 0.1:
        beat_secs = 60.0 / profile.bpm
        pulse_freq = profile.root * 2
        pulse_amp = amp_base * 0.25
        beat_step = int(beat_secs * RATE)
        pulse_len = min(int(RATE * 0.08), n)
        t_p = np.arange(pulse_len, dtype=np.float64) / RATE
        pulse_shape = pulse_amp * np.exp(-40 * t_p) * np.sin(2 * math.pi * pulse_freq * t_p)
        for beat_start in range(0, n - pulse_len, beat_step):
            out[beat_start:beat_start + pulse_len] += pulse_shape

    # --- low-pass filter to remove inter-voice beating hiss ---
    # Applies a smoothing box-filter (moving average) which acts as a low-pass.
    # Window of 3 samples at 24kHz cuts frequencies above ~8kHz – well above
    # the fundamental tones but removes the aliasing/beating artifacts.
    if n > 4 and amp_base > 1e-6:
        # 3-sample box filter: y[i] = (x[i-1] + x[i] + x[i+1]) / 3
        out[1:-1] = (out[:-2] + out[1:-1] + out[2:]) / 3.0

    return out.tolist()


def build_music_track(spec: MusicSpec) -> list[float]:
    """Build a complete background music WAV as float samples.

    Sections correspond to timeline scenes.  Energy is shaped per role.
    Short crossfades between sections smooth the transitions.
    """
    profile = TEACHER_PROFILES.get(spec.teacher_id, TEACHER_PROFILES["guide"])
    density = STYLE_DENSITY.get(spec.learner_style, STYLE_DENSITY["default"])
    rhythmic = spec.learner_style == "kinesthetic"

    # Alternate octave for melodic variety every 4 scenes
    all_samples: list[float] = []
    xfade_n = int(PAD * RATE)

    for idx, (role, dur) in enumerate(zip(spec.scene_roles, spec.scene_durations)):
        energy = ROLE_ENERGY.get(role, ROLE_ENERGY["default"])
        octave = -1 if idx % 8 >= 4 else 0   # drop an octave mid-lesson for variety
        section = _synth_pad_section(
            duration=dur,
            profile=profile,
            energy=energy,
            density=density,
            rhythmic=rhythmic,
            octave_shift=octave,
            seed=idx,
        )

        # crossfade with previous section
        if all_samples and xfade_n > 0 and len(section) >= xfade_n:
            overlap = min(xfade_n, len(all_samples))
            for j in range(overlap):
                fade_out = 1.0 - j / max(1, overlap)
                fade_in = j / max(1, overlap)
                prev_idx = len(all_samples) - overlap + j
                all_samples[prev_idx] = all_samples[prev_idx] * fade_out + section[j] * fade_in
            all_samples.extend(section[overlap:])
        else:
            all_samples.extend(section)

    return all_samples


def _write_wav(samples: list[float], path: str) -> str:
    """Write float samples (−1..1) to 24 kHz 16-bit mono WAV."""
    n = len(samples)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(struct.pack(
            f"<{n}h",
            *(int(max(-1.0, min(1.0, s)) * 32767) for s in samples)
        ))
    return path


# ─────────────────────────────────────────────────────────────────────────────
# FFmpeg mixing
# ─────────────────────────────────────────────────────────────────────────────

def _ffmpeg_exe() -> str:
    """Find ffmpeg on PATH."""
    import shutil
    found = shutil.which("ffmpeg")
    if found:
        return found
    if os.name == "nt":
        import winreg
        for hive, key in (
            (winreg.HKEY_LOCAL_MACHINE,
             r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
            (winreg.HKEY_CURRENT_USER, r"Environment"),
        ):
            try:
                reg_key = winreg.OpenKey(hive, key)
                paths = winreg.QueryValueEx(reg_key, "PATH")[0]
                found = shutil.which("ffmpeg", path=paths)
                if found:
                    return found
            except OSError:
                pass
    return "ffmpeg"


def mix_music_into_video(
    video_path: str,
    output_path: str,
    music_wav: str,
    *,
    music_gain: float = 1.35,  # audible bed gain before narration ducking
) -> str:
    """Mix a background music WAV into an MP4 under the existing audio track.

    Uses FFmpeg amix with normalize=0 so the narration level is unaffected.
    The music WAV should already be at the desired level (~−24 dBFS).
    Degrades silently – if FFmpeg fails, the original video is untouched.

    Returns output_path.
    """
    try:
        with tempfile.TemporaryDirectory(
            dir=os.path.dirname(os.path.abspath(output_path))
        ) as tmp:
            out = os.path.join(tmp, "with_music.mp4")
            # Keep both inputs in the same clean format before processing. The
            # voice sidechain lowers only the music while the teacher speaks.
            cmd = [
                _ffmpeg_exe(), "-y", "-loglevel", "error",
                "-i", video_path,
                "-i", music_wav,
                "-filter_complex",
                (
                    "[0:a]aresample=44100,"
                    "aformat=sample_fmts=fltp:sample_rates=44100:"
                    "channel_layouts=stereo,asplit=2[voice][sidechain];"
                    f"[1:a]aresample=44100,"
                    "aformat=sample_fmts=fltp:sample_rates=44100:"
                    f"channel_layouts=stereo,volume={music_gain:.4f}[music];"
                    "[music][sidechain]sidechaincompress="
                    "threshold=0.08:ratio=2.5:attack=20:release=420:makeup=1[ducked];"
                    "[voice][ducked]amix=inputs=2:duration=first:"
                    "dropout_transition=0:normalize=0,alimiter=limit=0.95[amixed]"
                ),
                "-map", "0:v:0",
                "-map", "[amixed]",
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                "-movflags", "+faststart",
                out,
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                # Log but don't crash – lesson still works without music
                print(f"[music] FFmpeg mix failed (non-fatal): {result.stderr[-500:]}")
                return video_path
            os.replace(out, output_path)
    except Exception as exc:
        print(f"[music] Background music mix failed (non-fatal): {exc}")
        return video_path
    return output_path


# ─────────────────────────────────────────────────────────────────────────────
# Public convenience entry point
# ─────────────────────────────────────────────────────────────────────────────

def add_adaptive_music(
    video_path: str,
    output_path: str,
    timeline: list[dict],
    *,
    teacher_id: str = "guide",
    learner_style: str = "auditory",
    enabled: bool = True,
) -> str:
    """Build a scene-adaptive music bed and mix it into the video.

    Parameters
    ----------
    video_path   : input MP4
    output_path  : output MP4 (can be the same path – atomic replace used)
    timeline     : list of timeline dicts from pipeline (scene role + duration)
    teacher_id   : one of guide / mapper / challenger / coach / storyteller
    learner_style: one of visual / auditory / kinesthetic / reading
    enabled      : set False to skip entirely (e.g. quality="draft")

    Returns output_path (or video_path unchanged if music was skipped).
    Degrades silently – music is a nicety, not a correctness requirement.
    """
    if not enabled or not timeline:
        return video_path

    try:
        spec = MusicSpec.from_context(teacher_id, learner_style, timeline)
        if spec.total_duration < 2.0:
            return video_path

        with tempfile.TemporaryDirectory(
            dir=os.path.dirname(os.path.abspath(output_path))
        ) as tmp:
            music_wav = os.path.join(tmp, "bed.wav")
            # Prefer the varied licensed library.  The procedural track is a
            # deterministic offline fallback for fresh installs or an asset
            # download failure.
            built = _stock_bed_file(timeline, music_wav)
            if not built:
                samples = build_music_track(spec)
                if not samples:
                    return video_path
                _write_wav(samples, music_wav)
            return mix_music_into_video(
                video_path, output_path, music_wav, music_gain=1.5
            )
    except Exception as exc:
        print(f"[music] add_adaptive_music failed (non-fatal): {exc}")
        return video_path
