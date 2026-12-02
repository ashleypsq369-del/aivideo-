"""Select credited local reference images by the subjects they actually depict."""
import json
import os
from pathlib import Path
import re

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1] / "visual_library"


def teaching_example(concept):
    examples = json.loads((ROOT / "web-examples.json").read_text(encoding="utf-8"))
    return examples.get(concept)


def load_catalog():
    roots = [ROOT]
    if os.environ.get("AIVIDEO_VISUAL_LIBRARY"):
        roots.append(Path(os.environ["AIVIDEO_VISUAL_LIBRARY"]))
    catalog = {}
    for root in roots:
        manifest = root / "catalog.json"
        if not manifest.is_file():
            continue
        for entry in json.loads(manifest.read_text(encoding="utf-8")):
            filename = (root / entry["file"]).resolve()
            if filename.is_relative_to(root.resolve()) and filename.is_file():
                catalog[entry["id"]] = {**entry, "path": filename}
    return catalog


def _terms(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def find_picture(catalog, subject, used=()):
    candidates = []
    subject = f" {_terms(subject)} "
    for asset in catalog.values():
        if asset["id"] in used:
            continue
        matched = [term for term in map(_terms, asset["subjects"]) if term and f" {term} " in subject]
        if matched:
            candidates.append((max(map(len, matched)), asset["id"], asset))
    return max(candidates)[2] if candidates else None


def prepare_picture(asset, size=(1010, 640)):
    with Image.open(asset["path"]) as picture:
        return ImageOps.contain(picture.convert("RGB"), size, Image.Resampling.LANCZOS)
