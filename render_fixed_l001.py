import json
import os
from pathlib import Path

from aivideo.manuscript_pipeline import build_from_manuscript

os.environ["AIVIDEO_ENV"] = "test"
os.environ["AIVIDEO_TTS_ENGINE"] = "mock"

pack = json.loads(Path("output/jobs/152c7a57bd/lesson_pack.json").read_text(encoding="utf-8-sig"))
outdir = Path("output/jobs/152c7a57bd_fixed")
outdir.mkdir(parents=True, exist_ok=True)
result = build_from_manuscript(
    pack,
    str(outdir),
    engine="mock",
    quality="draft",
    progress=lambda message: print(message, flush=True),
)
print(json.dumps({
    "outdir": str(outdir),
    "duration": result.get("total_seconds"),
    "scenes": len(result.get("timeline", [])),
    "degraded": result.get("degraded"),
}, ensure_ascii=False))
