"""Narration engines.

Priority / fallback chain (auto mode):
  1. edge_tts  — Microsoft neural voices, human-sounding, free, no model download
                 pip install edge-tts   (already installed)
  2. kokoro    — offline Kokoro-82M, Apache 2.0
                 pip install kokoro soundfile misaki[en]
  3. espeak    — robotic fallback, always available on Linux
  4. mock      — silent click-track, TEST ONLY — never use in production

Edge TTS voices (best quality, recommended):
  en-US-AriaNeural       — warm American female  (default)
  en-US-GuyNeural        — natural American male
  en-US-JennyNeural      — friendly American female
  en-GB-SoniaNeural      — British female
  en-GB-RyanNeural       — British male
  en-AU-NatashaNeural    — Australian female
  en-IN-NeerjaNeural     — Indian female

Set AIVIDEO_TTS_ENGINE=edge_tts or kokoro or espeak in .env
Set AIVIDEO_TTS_VOICE=en-US-GuyNeural (etc.) to change voice
"""
import asyncio
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import threading
import wave

RATE = 24_000
WORDS_PER_SEC = 2.6


def duration_for(text: str) -> float:
    return max(1.5, len(text.split()) / WORDS_PER_SEC)


# ── mock (test only) ──────────────────────────────────────────────────────────

def synth_mock(text: str, path: str, **_) -> str:
    """Silent click-track. For pipeline smoke-testing ONLY."""
    if os.environ.get("AIVIDEO_ENV") != "test":
        raise RuntimeError("Mock narration requires AIVIDEO_ENV=test.")
    n     = int(duration_for(text) * RATE)
    words = max(1, len(text.split()))
    beat  = n // words
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        frames = bytearray()
        for i in range(n):
            pos = i % beat
            amp = 3000 * math.exp(-pos / (RATE * 0.03)) if pos < RATE * 0.15 else 0
            frames += struct.pack("<h", int(amp * math.sin(2 * math.pi * 220 * i / RATE)))
        w.writeframes(bytes(frames))
    return path


# ── edge_tts (Microsoft Neural — primary production engine) ──────────────────

def synth_edge_tts(text: str, path: str,
                   voice: str = "en-US-AriaNeural", **_) -> str:
    """Human-quality speech via Microsoft Edge TTS (free, no model download).

    Requires: pip install edge-tts
    Voices:   en-US-AriaNeural, en-US-GuyNeural, en-GB-SoniaNeural, etc.
    Output:   24 kHz mono WAV (resampled from edge-tts MP3 via FFmpeg)
    """
    try:
        import edge_tts as _edge
    except ImportError:
        raise RuntimeError("edge-tts not installed. Run: pip install edge-tts")

    from .video import _find
    ffmpeg = _find("ffmpeg")

    # edge-tts writes an MP3; we convert to 24 kHz mono WAV
    tmp_mp3 = path + ".tmp.mp3"

    async def _speak():
        comm = _edge.Communicate(text, voice)
        await comm.save(tmp_mp3)

    # Run async in a fresh event loop (safe even inside a thread)
    try:
        loop = asyncio.new_event_loop()
        loop.run_until_complete(_speak())
    finally:
        loop.close()

    # Convert MP3 → 24 kHz mono WAV
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error",
         "-i", tmp_mp3,
         "-ar", str(RATE), "-ac", "1",
         "-acodec", "pcm_s16le", path],
        check=True
    )
    os.remove(tmp_mp3)
    return path


# ── kokoro (offline Kokoro-82M) ───────────────────────────────────────────────

KOKORO_ARTISTS = ("af_heart", "am_michael", "bf_emma", "bm_george")
_KOKORO_PIPES = {}
_KOKORO_LOCK = threading.Lock()


def synth_kokoro(text: str, path: str, voice: str = "af_heart", speed: float = 0.94,
                 word_timings=None, **_) -> str:
    """Natural offline speech via Kokoro-82M (Apache 2.0).
    Requires: pip install kokoro soundfile misaki[en]
    """
    if not re.fullmatch(r"[a-z]{2}_[a-z0-9_]+", voice):
        raise ValueError("Choose a Kokoro voice ID such as af_heart.")
    try:
        import numpy as np
        import soundfile as sf
        import torch
        from kokoro import KModel, KPipeline
    except ImportError as exc:
        raise RuntimeError(
            f"Kokoro deps missing: {exc}. Run: pip install kokoro soundfile misaki[en]"
        ) from exc

    lang = "b" if voice.startswith("b") else "a"
    directory = Path(os.environ.get("AIVIDEO_KOKORO_DIR") or Path(__file__).resolve().parents[1] / "output" / "kokoro")
    model_path = directory / "kokoro-v1_0.pth"
    voice_path = directory / f"{voice}.pt"
    spoken = re.sub(r"\b(?:HTML|CSS|HTTP|URL|API|DOM|VS|JS|PWD|LS)\b",
                    lambda token: " ".join(token[0]), text)
    spoken = re.sub(r"\b([\w-]+)\.(html|css|js)\b",
                    lambda token: token[1] + " dot " + " ".join(token[2].upper()), spoken)
    with _KOKORO_LOCK:
        key = (lang, directory)
        if key not in _KOKORO_PIPES:
            torch.set_num_threads(min(4, torch.get_num_threads()))
            model = (KModel(config=str(directory / "config.json"), model=str(model_path)).eval()
                     if model_path.is_file() and (directory / "config.json").is_file() else True)
            _KOKORO_PIPES[key] = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M", model=model)
        chunks = []
        offset = 0.0
        for result in _KOKORO_PIPES[key](
            spoken, voice=str(voice_path) if voice_path.is_file() else voice, speed=speed,
        ):
            if result.audio is None:
                continue
            chunks.append(result.audio)
            seconds = len(result.audio) / RATE
            if word_timings is not None:
                for token in result.tokens or ():
                    if token.start_ts is not None and token.end_ts is not None and re.search(r"\w", token.text):
                        word_timings.append({"word": token.text, "start": offset + min(seconds, token.start_ts),
                                             "end": offset + min(seconds, token.end_ts)})
            offset += seconds
    if not chunks:
        raise RuntimeError("Kokoro returned no audio chunks.")

    sf.write(path, np.concatenate(chunks), RATE)
    return path


# ── espeak (robotic fallback) ─────────────────────────────────────────────────

def synth_espeak(text: str, path: str, voice: str = "en-us", **_) -> str:
    from .video import _find
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        raise RuntimeError(
            "espeak-ng not found. "
            "Windows: winget install espeak-ng  |  Linux: apt install espeak-ng"
        )
    ffmpeg = _find("ffmpeg")
    tmp = path + ".raw.wav"
    subprocess.run([exe, "-v", voice, "-w", tmp, text], check=True)
    subprocess.run([ffmpeg, "-y", "-loglevel", "error",
                    "-i", tmp, "-ar", str(RATE), "-ac", "1", path], check=True)
    os.remove(tmp)
    return path


# ── auto-detect ───────────────────────────────────────────────────────────────

def _detect_engine() -> str:
    """Return best available engine — never imports the package itself."""
    env = os.environ.get("AIVIDEO_TTS_ENGINE", "").lower()
    if env in ("edge_tts", "kokoro", "espeak", "mock"):
        return env

    import importlib.metadata

    # 1. edge-tts (best quality, no model download)
    try:
        importlib.metadata.version("edge-tts")
        return "edge_tts"
    except Exception:
        pass

    # 2. kokoro (offline, needs model weights on first run)
    try:
        importlib.metadata.version("kokoro")
        return "kokoro"
    except Exception:
        pass

    # 3. espeak (robotic but always works)
    if shutil.which("espeak-ng") or shutil.which("espeak"):
        return "espeak"

    return "mock"


# ── dispatch ──────────────────────────────────────────────────────────────────

def synth_windows(text, path, **_):
    """Use the installed Windows speech voice and retain the common WAV format."""
    import tempfile
    from .video import _find

    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(path))) as temp:
        raw = os.path.join(temp, "narration.wav")
        env = dict(os.environ, AIVIDEO_SPEECH_TEXT=text, AIVIDEO_SPEECH_PATH=raw)
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                        "$ErrorActionPreference = 'Stop'; Add-Type -AssemblyName System.Speech; "
                        "$voice = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                        "try { $voice.SetOutputToWaveFile($env:AIVIDEO_SPEECH_PATH); "
                        "$voice.Speak($env:AIVIDEO_SPEECH_TEXT) } finally { $voice.Dispose() }"],
                       env=env, check=True, capture_output=True, timeout=120)
        subprocess.run([_find("ffmpeg"), "-y", "-loglevel", "error", "-i", raw,
                        "-ar", str(RATE), "-ac", "1", path], check=True)
    return path


ENGINES = {
    "windows": synth_windows,
    "mock":     synth_mock,
    "espeak":   synth_espeak,
    "kokoro":   synth_kokoro,
    "edge_tts": synth_edge_tts,
}

DEFAULT_VOICES = {
    "windows": None,
    "edge_tts": os.environ.get("AIVIDEO_TTS_VOICE", "en-US-AriaNeural"),
    "kokoro":   os.environ.get("AIVIDEO_KOKORO_VOICE", "af_heart"),
    "espeak":   "en-us",
    "mock":     None,
}


def synthesize(text: str, path: str,
               engine: str = "auto",
               voice: str | None = None, *, role: str = "", word_timings=None, speed=None) -> str:
    """Synthesise text → 24 kHz mono WAV.

    engine: "edge_tts" | "kokoro" | "espeak" | "mock" | "auto"
    voice:  engine-specific voice name; None = use default
    """
    automatic = engine in ("", None, "auto")
    selected = _detect_engine() if automatic else engine
    if selected not in ENGINES:
        raise ValueError(f"Unknown engine '{selected}'. Choose from {list(ENGINES)}")
    if selected == "mock":
        if not automatic or os.environ.get("AIVIDEO_TTS_ENGINE", "").lower() == "mock":
            return synth_mock(text, path)
        raise RuntimeError("No speech engine found. Install Kokoro, Edge TTS, or eSpeak NG.")

    candidates = {
        "edge_tts": ("edge_tts", "kokoro", "espeak"),
        "kokoro": ("kokoro",) if not automatic else ("kokoro", "espeak"),
        "espeak": ("espeak",),
        "windows": ("windows",),
    }[selected]
    errors = []
    for candidate in candidates:
        candidate_voice = (voice if candidate == selected else None) or DEFAULT_VOICES[candidate]
        try:
            options = {"speed": {"hook": 1.0, "practice": .91, "recap": .97}.get(role, .94)} if candidate == "kokoro" else {}
            if candidate == "kokoro" and speed is not None:
                options["speed"] = speed
            if candidate == "kokoro" and word_timings is not None:
                options["word_timings"] = word_timings
            return ENGINES[candidate](text, path, voice=candidate_voice, **options)
        except Exception as exc:
            errors.append(f"{candidate}: {exc}")
    raise RuntimeError("Speech synthesis failed. Check the configured voice and install "
                       "Kokoro or eSpeak NG. " + " | ".join(errors))



RECALL_PAUSE_SECONDS = 1.0


def add_visual_hold(path, seconds):
    """Keep a teaching frame visible after its narration."""
    with wave.open(path, "rb") as audio:
        params = audio.getparams()
        samples = audio.readframes(audio.getnframes())
    frames = round(params.framerate * seconds)
    silence_sample = b"\x80" if params.sampwidth == 1 else bytes(params.sampwidth)
    with wave.open(path, "wb") as audio:
        audio.setparams(params)
        audio.writeframes(samples + silence_sample * frames * params.nchannels)


def synthesize_recall(text, path, engine, voice, pause_seconds=RECALL_PAUSE_SECONDS, speed=None):
    """Give the learner time to answer and return the timed reveal fraction."""
    import tempfile

    options = {} if speed is None else {"speed": speed}
    question, separator, answer = text.partition("?")
    if not separator or not answer.strip():
        synthesize(text, path, engine, voice, **options)
        return None

    clips = []
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(path))) as directory:
        for index, speech in enumerate((question + separator, answer.strip())):
            clip_path = os.path.join(directory, f"{index}.wav")
            synthesize(speech, clip_path, engine, voice, **options)
            with wave.open(clip_path, "rb") as clip:
                channels, width, rate = clip.getnchannels(), clip.getsampwidth(), clip.getframerate()
                if (channels, width, rate) != (1, 2, RATE):
                    raise ValueError("Recall narration requires mono 24 kHz PCM audio.")
                clips.append(clip.readframes(clip.getnframes()))
    pause = bytes(round(RATE * pause_seconds) * 2)
    before = len(clips[0]) + len(pause)
    with wave.open(path, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(RATE)
        output.writeframes(clips[0] + pause + clips[1])
    return before / (before + len(clips[1]))
