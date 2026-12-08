"""Public local interface to the same video pipeline used by Studio."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os


class VideoGenerator:
    def generate_from_text(self, topic, content, output, **options):
        from .pipeline import build_video
        target = Path(output).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        # Compose beside the destination so a failed job never publishes a partial MP4.
        with TemporaryDirectory(dir=target.parent, prefix=".aivideo-") as work:
            build_video(content, work, topic=topic, **options)
            os.replace(Path(work) / "lesson.mp4", target)
        return target
