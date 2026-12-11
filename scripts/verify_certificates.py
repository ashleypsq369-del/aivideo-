"""Verify certificate generation."""
import sys
sys.path.insert(0, ".")
import os, tempfile

from aivideo.certificates import generate_certificate
from PIL import Image

with tempfile.TemporaryDirectory() as d:
    path = generate_certificate(
        outdir       = d,
        learner      = "Alex Rodriguez",
        lesson_id    = "L001",
        lesson_title = "How the Web Works, VS Code, Files & Terminal",
        band         = "Foundation",
        profile      = "visual learner",
        teacher      = "guide",
    )
    print("Path:", path)
    print("Exists:", os.path.exists(path))
    print("Size:", os.path.getsize(path), "bytes")
    with Image.open(path) as img:
        print("Dimensions:", img.size)
