"""Tests for the adaptive background music layer (aivideo/music.py).

All tests run without FFmpeg (music synthesis is pure Python).
The FFmpeg-dependent mix_music_into_video is exercised through
add_adaptive_music with a mock that replaces the FFmpeg call.
"""
import math
import os
import struct
import tempfile
import wave

import pytest

from aivideo.music import (
    ROLE_ENERGY,
    STYLE_DENSITY,
    TEACHER_PROFILES,
    MusicSpec,
    _write_wav,
    _synth_pad_section,
    build_music_track,
    add_adaptive_music,
)


# ── helpers ────────────────────────────────────────────────────────────────────

def _dummy_timeline(roles: list[str], duration: float = 4.0) -> list[dict]:
    return [{"teaching_role": r, "duration": duration} for r in roles]


# ── MusicSpec ─────────────────────────────────────────────────────────────────

def test_spec_from_context_captures_roles_and_durations():
    tl = _dummy_timeline(["hook", "explain", "recall"], 5.0)
    spec = MusicSpec.from_context("guide", "auditory", tl)
    assert spec.teacher_id == "guide"
    assert spec.learner_style == "auditory"
    assert spec.scene_roles == ["hook", "explain", "recall"]
    assert spec.scene_durations == [5.0, 5.0, 5.0]
    assert math.isclose(spec.total_duration, 15.0)


def test_spec_defaults_missing_teacher_and_style():
    tl = _dummy_timeline(["explain"])
    spec = MusicSpec.from_context(None, None, tl)
    assert spec.teacher_id == "guide"
    assert spec.learner_style == "auditory"


# ── ROLE_ENERGY and STYLE_DENSITY tables ─────────────────────────────────────

def test_recall_and_knowledge_check_are_silent():
    assert ROLE_ENERGY["recall"] == 0.0
    assert ROLE_ENERGY["knowledge_check"] == 0.0


def test_hook_has_highest_energy():
    assert ROLE_ENERGY["hook"] == max(ROLE_ENERGY.values())


def test_all_teacher_profiles_present():
    for tid in ("guide", "mapper", "challenger", "coach", "storyteller"):
        assert tid in TEACHER_PROFILES


def test_reading_style_has_lowest_density():
    assert STYLE_DENSITY["reading"] == min(STYLE_DENSITY.values())


# ── _synth_pad_section ────────────────────────────────────────────────────────

def test_silent_section_returns_all_zeros():
    profile = TEACHER_PROFILES["guide"]
    samples = _synth_pad_section(2.0, profile, energy=0.0, density=0.5, rhythmic=False)
    assert all(s == 0.0 for s in samples)


def test_section_has_correct_sample_count():
    from aivideo.music import RATE
    profile = TEACHER_PROFILES["guide"]
    dur = 3.5
    samples = _synth_pad_section(dur, profile, energy=0.5, density=0.8, rhythmic=False)
    assert len(samples) == int(RATE * dur)


def test_section_amplitude_stays_below_unity():
    profile = TEACHER_PROFILES["coach"]
    samples = _synth_pad_section(2.0, profile, energy=1.0, density=1.0, rhythmic=True)
    assert max(abs(s) for s in samples) < 1.0


def test_rhythmic_section_differs_from_non_rhythmic():
    profile = TEACHER_PROFILES["coach"]
    s1 = _synth_pad_section(2.0, profile, energy=0.9, density=0.9, rhythmic=False)
    s2 = _synth_pad_section(2.0, profile, energy=0.9, density=0.9, rhythmic=True)
    # They must differ somewhere
    assert any(abs(a - b) > 1e-9 for a, b in zip(s1, s2))


# ── build_music_track ─────────────────────────────────────────────────────────

def test_track_total_length_matches_timeline():
    from aivideo.music import RATE
    tl = _dummy_timeline(["hook", "explain", "recall", "recap"], 4.0)
    spec = MusicSpec.from_context("guide", "auditory", tl)
    samples = build_music_track(spec)
    # Length may differ very slightly due to crossfades but should be within 1 s
    expected = int(RATE * spec.total_duration)
    assert abs(len(samples) - expected) <= RATE


def test_all_teachers_produce_non_empty_track():
    tl = _dummy_timeline(["hook", "explain"], 3.0)
    for tid in TEACHER_PROFILES:
        spec = MusicSpec.from_context(tid, "auditory", tl)
        samples = build_music_track(spec)
        assert len(samples) > 0, f"Empty track for teacher {tid}"
        assert any(s != 0.0 for s in samples), f"Silent track for teacher {tid}"


def test_all_learner_styles_produce_valid_track():
    tl = _dummy_timeline(["explain"], 3.0)
    for style in ("visual", "auditory", "kinesthetic", "reading"):
        spec = MusicSpec.from_context("guide", style, tl)
        samples = build_music_track(spec)
        assert len(samples) > 0
        assert max(abs(s) for s in samples) < 1.0, f"Clipping for style {style}"


def test_recall_scene_produces_silence_in_track():
    """Energy=0 for recall means its section in the final track is silent."""
    from aivideo.music import RATE
    # Make recall scene long and explain scene short so the recall silence is obvious
    tl = [
        {"teaching_role": "explain", "duration": 2.0},
        {"teaching_role": "recall", "duration": 6.0},
    ]
    spec = MusicSpec.from_context("guide", "auditory", tl)
    samples = build_music_track(spec)
    # The last 5 seconds should be (near) silence — recall section
    tail = samples[-int(RATE * 5):]
    rms = math.sqrt(sum(s**2 for s in tail) / len(tail))
    assert rms < 0.005, f"Recall section not silent enough (RMS={rms:.4f})"


def test_hook_louder_than_explain():
    """hook section energy > explain section energy."""
    tl = [
        {"teaching_role": "hook", "duration": 4.0},
        {"teaching_role": "explain", "duration": 4.0},
    ]
    spec = MusicSpec.from_context("guide", "auditory", tl)
    samples = build_music_track(spec)
    from aivideo.music import RATE
    half = len(samples) // 2
    rms_hook = math.sqrt(sum(s**2 for s in samples[:half]) / half)
    rms_explain = math.sqrt(sum(s**2 for s in samples[half:]) / half)
    assert rms_hook > rms_explain, "Hook section should be louder than explain"


def test_reading_style_quieter_than_auditory():
    tl = _dummy_timeline(["hook"], 4.0)
    spec_a = MusicSpec.from_context("guide", "auditory", tl)
    spec_r = MusicSpec.from_context("guide", "reading", tl)
    samples_a = build_music_track(spec_a)
    samples_r = build_music_track(spec_r)
    rms_a = math.sqrt(sum(s**2 for s in samples_a) / len(samples_a))
    rms_r = math.sqrt(sum(s**2 for s in samples_r) / len(samples_r))
    assert rms_r < rms_a, "Reading style should produce quieter bed"


# ── _write_wav ────────────────────────────────────────────────────────────────

def test_write_wav_produces_valid_mono_24k_file():
    from aivideo.music import RATE
    samples = [math.sin(2 * math.pi * 440 * i / RATE) * 0.1 for i in range(RATE)]
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        path = f.name
    try:
        _write_wav(samples, path)
        with wave.open(path, "rb") as w:
            assert w.getnchannels() == 1
            assert w.getframerate() == RATE
            assert w.getsampwidth() == 2
            assert w.getnframes() == RATE
    finally:
        os.unlink(path)


def test_write_wav_clamps_above_unity():
    """Samples above 1.0 should not cause overflow in 16-bit PCM."""
    samples = [2.5, -3.0, 0.5, -0.5]
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        path = f.name
    try:
        _write_wav(samples, path)
        with wave.open(path, "rb") as w:
            raw = w.readframes(4)
        values = struct.unpack("<4h", raw)
        assert values[0] == 32767   # clamped to max
        assert values[1] == -32767  # clamped to min (struct gives -32768 → clamp)
    finally:
        os.unlink(path)


# ── add_adaptive_music (integration, no FFmpeg) ────────────────────────────────

def test_add_adaptive_music_disabled_returns_original_path():
    result = add_adaptive_music("input.mp4", "output.mp4", [], enabled=False)
    assert result == "input.mp4"


def test_add_adaptive_music_empty_timeline_returns_original_path():
    result = add_adaptive_music("input.mp4", "output.mp4", [])
    assert result == "input.mp4"


def test_add_adaptive_music_very_short_timeline_skips():
    tl = [{"teaching_role": "hook", "duration": 0.5}]
    result = add_adaptive_music("input.mp4", "output.mp4", tl)
    assert result == "input.mp4"


def test_add_adaptive_music_degrades_silently_on_bad_path(monkeypatch):
    """If FFmpeg mixing fails, the original path is returned without raising."""
    import aivideo.music as music_mod
    # Monkeypatch mix_music_into_video to simulate a failure
    def _fail(*a, **kw):
        raise RuntimeError("simulated FFmpeg failure")
    monkeypatch.setattr(music_mod, "mix_music_into_video", _fail)
    tl = _dummy_timeline(["hook", "explain"], 4.0)
    result = add_adaptive_music("input.mp4", "output.mp4", tl,
                                 teacher_id="guide", learner_style="auditory")
    # Should return video_path unchanged (graceful degradation)
    assert result == "input.mp4"


def test_challenger_track_different_from_guide():
    """Different teacher profiles must produce audibly distinct music."""
    tl = _dummy_timeline(["explain", "worked_example"], 4.0)
    spec_g = MusicSpec.from_context("guide", "auditory", tl)
    spec_c = MusicSpec.from_context("challenger", "auditory", tl)
    samples_g = build_music_track(spec_g)
    samples_c = build_music_track(spec_c)
    # Compare RMS energy and ensure they differ
    n = min(len(samples_g), len(samples_c))
    diff_rms = math.sqrt(sum((a - b)**2 for a, b in zip(samples_g[:n], samples_c[:n])) / n)
    assert diff_rms > 0.0005, "Guide and challenger tracks should differ significantly"


def test_kinesthetic_pulse_audible():
    """Kinesthetic style adds a rhythmic pulse — track should have non-trivial variation."""
    from aivideo.music import RATE
    tl = _dummy_timeline(["hook"], 8.0)
    spec = MusicSpec.from_context("coach", "kinesthetic", tl)
    samples = build_music_track(spec)
    # Measure short-time energy variation — rhythmic track will have higher variance
    window = RATE // 4  # 250 ms windows
    energies = []
    for i in range(0, len(samples) - window, window):
        chunk = samples[i:i + window]
        energies.append(sum(s**2 for s in chunk) / window)
    if len(energies) > 2:
        variance = sum((e - sum(energies)/len(energies))**2 for e in energies) / len(energies)
        # Kinesthetic track should show non-trivial energy variance (not flat)
        assert variance > 1e-10, "Kinesthetic track should have rhythmic energy variation"
