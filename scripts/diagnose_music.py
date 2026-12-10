"""Diagnose the music synthesis and check for hiss/aliasing artifacts."""
import sys, math, os, tempfile
sys.path.insert(0, ".")
from aivideo.music import build_music_track, MusicSpec, _write_wav, RATE, TEACHER_PROFILES, _synth_pad_section

# Test a single section
profile = TEACHER_PROFILES["guide"]
print(f"Profile: root={profile.root:.1f}Hz bpm={profile.bpm} decay={profile.decay} harmonics={profile.harmonics}")

section = _synth_pad_section(2.0, profile, energy=0.9, density=1.0, rhythmic=False)
samples = section

peak = max(abs(s) for s in samples)
rms = math.sqrt(sum(s**2 for s in samples)/len(samples))
print(f"Peak: {peak:.4f}  RMS: {rms:.6f}")

# Check for high-frequency content (rapid sign changes = aliasing/hiss)
sign_changes = sum(1 for i in range(1, len(samples)) if samples[i]*samples[i-1] < 0)
hiss_ratio = sign_changes / len(samples)
print(f"Sign changes per sample: {hiss_ratio:.4f} (> 0.3 = hiss)")

# Check spectral content by sampling windows
window = RATE // 10  # 100ms windows
window_hiss = []
for start in range(0, len(samples) - window, window):
    chunk = samples[start:start+window]
    sc = sum(1 for i in range(1, len(chunk)) if chunk[i]*chunk[i-1] < 0)
    window_hiss.append(sc / window)

avg_hiss = sum(window_hiss)/len(window_hiss) if window_hiss else 0
max_hiss = max(window_hiss) if window_hiss else 0
print(f"Avg sign-change ratio per window: {avg_hiss:.4f}")
print(f"Max sign-change ratio in any window: {max_hiss:.4f}")

# A pure 440Hz sine at 24kHz has ~0.037 sign changes/sample
# Multiple high harmonics will push this much higher
# Calculate expected fundamental frequency contribution
for h in range(1, profile.harmonics + 1):
    freq = profile.root * h
    expected_sc = 2 * freq / RATE  # zero crossings per sample
    print(f"  harmonic {h}: {freq:.0f}Hz expected sc/sample={expected_sc:.4f}")

# Write the WAV for external listening
out_path = os.path.join(tempfile.gettempdir(), "music_diag.wav")
_write_wav(section, out_path)
print(f"\nWAV written to: {out_path}")
print("Open this file in Audacity or VLC to hear it without video encoding")
