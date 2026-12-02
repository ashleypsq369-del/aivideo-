"""Report whether the current Studio renderer has its local dependencies."""
from importlib.util import find_spec
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    missing = []
    for module in ("PIL", "fastapi", "uvicorn", "pydantic", "numpy", "moviepy", "httpx", "websocket", "kokoro"):
        available = find_spec(module) is not None
        print(f"{'OK' if available else 'MISSING'}  {module}")
        if not available:
            missing.append(module)

    if find_spec("PIL") and find_spec("httpx") and find_spec("websocket"):
        from aivideo.responsive_lesson import _browser
        from aivideo.video import _find

        for name, detect in (("ffmpeg", lambda: _find("ffmpeg")),
                             ("ffprobe", lambda: _find("ffprobe")),
                             ("Chromium browser", _browser)):
            try:
                print(f"OK  {name}  {detect()}")
            except RuntimeError as error:
                print(f"MISSING  {name}  {error}")
                missing.append(name)

    whisper = os.getenv("AIVIDEO_WHISPER_MODEL_DIR")
    present = bool(whisper and Path(whisper).is_dir() and find_spec("faster_whisper"))
    print("OK  Local Whisper" if present else "OPTIONAL  Local Whisper is needed to confirm speech for QA")
    if missing:
        print("Missing:", ", ".join(missing))
    return int(bool(missing))


if __name__ == "__main__":
    raise SystemExit(main())
