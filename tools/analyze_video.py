"""Measure video pacing, loudness, and narration."""
import argparse
from difflib import SequenceMatcher
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import numpy as np


def run(*args):
    return subprocess.run(args, capture_output=True, check=True)


def tone_fraction(samples, rate=16000):
    samples = samples[:rate * 4]
    if len(samples) < rate // 4:
        return None
    power = abs(np.fft.rfft((samples - samples.mean()) * np.hanning(len(samples)))) ** 2
    if not power.sum():
        return None
    peak = int(np.argmax(power))
    width = int(10 * len(samples) / rate)
    return float(power[max(0, peak - width):peak + width + 1].sum() / power.sum())


def transcript_match(script, recognized):
    def tokens(text):
        return re.findall(r"\w+", text.casefold())

    expected, heard = tokens(script), tokens(recognized)
    if not expected:
        raise ValueError("Narration script must contain words")
    matched = sum(block.size for block in SequenceMatcher(None, expected, heard, autojunk=False).get_matching_blocks())
    coverage = matched / len(expected)
    word_ratio = len(heard) / len(expected)
    return {"recognized_word_ratio": word_ratio, "matched_script_share": coverage,
            "speech": "confirmed" if coverage >= .65 and .8 <= word_ratio <= 1.4 else "transcript_mismatch"}


def windows_transcript(path, duration):
    with TemporaryDirectory() as work:
        sample = Path(work) / "narration.wav"
        run("ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ar", "16000", "-ac", "1",
            "-c:a", "pcm_s16le", str(sample))
        script = Path(__file__).with_name("recognize_narration.ps1")
        result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-File", str(script),
                                 "-WaveFile", str(sample)], capture_output=True, check=True,
                                timeout=max(60, duration * 2), creationflags=subprocess.CREATE_NO_WINDOW)
        return result.stdout.decode("utf-8-sig").strip()


def analyze(path, script=None, model="base"):
    media = json.loads(run("ffprobe", "-v", "error", "-show_format",
                           "-show_streams", "-of", "json", str(path)).stdout)
    video = next(stream for stream in media["streams"] if stream["codec_type"] == "video")
    audio = next((s for s in media["streams"] if s["codec_type"] == "audio"), None)
    duration = float(media["format"]["duration"])
    base = ("ffmpeg", "-hide_banner", "-nostdin", "-i", str(path))

    def events(filters):
        log = run(*base, "-an", "-vf", filters + ",showinfo", "-f", "null", "-")
        return [float(t) for t in re.findall(rb"pts_time:([\d.e+-]+)", log.stderr)]

    cuts = events("scale=320:-2,select=gt(scene\\,0.25)")
    changes = events("fps=2,scale=320:-2,select=gt(scene\\,0.02)")
    timestamps = sorted([0, *changes, duration])
    result = {
        "duration": duration, "resolution": [video["width"], video["height"]],
        "fps": float(Fraction(video["avg_frame_rate"])),
        "video_bitrate": int(video["bit_rate"]) if "bit_rate" in video else None,
        "audio_bitrate": int(audio["bit_rate"]) if audio and "bit_rate" in audio else None,
        "hard_cuts_per_minute": len(cuts) * 60 / duration,
        "visual_changes_per_minute": len(changes) * 60 / duration,
        "longest_still_seconds": max(b - a for a, b in zip(timestamps, timestamps[1:])),
    }
    if audio is None:
        return {**result, "speech": "no_audio"}
    log = run(*base, "-vn", "-af", "ebur128=peak=true,silencedetect=n=-45dB:d=0.7",
              "-f", "null", "-").stderr.decode(errors="replace")
    summary = log.rsplit("Summary:", 1)[-1]
    result.update({
        key: float(re.search(pattern, summary)[1])
        for key, pattern in {
            "integrated_lufs": r"I:\s+(-?[\d.]+)",
            "loudness_range_lu": r"LRA:\s+(-?[\d.]+)",
            "true_peak_dbtp": r"Peak:\s+(-?(?:[\d.]+|inf))",
        }.items() if re.search(pattern, summary) and "-inf" not in re.search(pattern, summary)[1]
    })
    result["silence_share"] = sum(map(float, re.findall(r"silence_duration: ([\d.]+)", log))) / duration
    pcm = run(*base, "-vn", "-t", "4", "-ar", "16000", "-ac", "1", "-f", "f32le", "-").stdout
    fraction = tone_fraction(np.frombuffer(pcm, dtype="<f4"))
    result["tone_energy_fraction"] = fraction
    result["speech"] = "tone" if fraction is not None and fraction > 0.30 else "unverified"
    if script and model == "windows":
        try:
            heard = windows_transcript(path, duration)
        except (OSError, subprocess.SubprocessError) as error:
            result["recognition_error"] = str(error)
        else:
            result.update(transcript_match(script, heard), recognizer="Windows desktop speech")
    elif script:
        from faster_whisper import WhisperModel
        segments, _ = WhisperModel(model, device="cpu", compute_type="int8",
                                   local_files_only=Path(model).is_dir()).transcribe(str(path))
        result.update(transcript_match(script, " ".join(segment.text for segment in segments)),
                      recognizer="Whisper")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--script", type=Path, help="Narration transcript for the Whisper word-count check")
    parser.add_argument("--model", default="base")
    args = parser.parse_args()
    report = analyze(args.video, args.script.read_text(encoding="utf-8") if args.script else None, args.model)
    output = json.dumps(report, indent=2, allow_nan=False) + "\n"
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
