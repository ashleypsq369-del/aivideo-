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

    # ── DZ design catalog (v18 HTML templates) ───────────────────────────
    # Loaded from visual_library/catalog_dz.json (built by scripts/build_dz_catalog.py).
    # DZ entries have type="dz_design" and no path — the engine uses the dz_design
    # key to look them up in dz_designs.DZ_REGISTRY instead of loading a file.
    dz_manifest = ROOT / "catalog_dz.json"
    if dz_manifest.is_file():
        try:
            for entry in json.loads(dz_manifest.read_text(encoding="utf-8")):
                if entry.get("type") == "dz_design":
                    catalog[entry["id"]] = {**entry, "path": None}
        except Exception:
            pass

    return catalog


def _terms(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def find_picture(catalog, subject, used=()):
    candidates = []
    subject = f" {_terms(subject)} "
    for asset in catalog.values():
        if asset["id"] in used:
            continue
        if asset.get("type") == "dz_design":
            continue  # DZ design templates are not raster images
        matched = [term for term in map(_terms, asset["subjects"]) if term and f" {term} " in subject]
        if matched:
            candidates.append((max(map(len, matched)), asset["id"], asset))
    return max(candidates)[2] if candidates else None


def find_dz_design(subject: str, lesson_id: str = "", used: tuple = ()) -> str | None:
    """Return the best DZ design ID for a given subject / lesson context.

    Checks the DZ_REGISTRY directly (no catalog file needed).
    Returns the design ID string (e.g. "d-01") or None.

    Parameters
    ----------
    subject   : combined title + narration text to match against
    lesson_id : e.g. "L001" — direct lesson match takes priority
    used      : design IDs already used in this video (avoids repeats)
    """
    try:
        from aivideo.dz_designs import design_for_scene, DZ_REGISTRY

        # Build a minimal scene-like object for the existing lookup
        class _FakeScene:
            def __init__(self):
                self.title = subject
                self.narration = subject
                self.visual = {}
                self.bullets = []

        design_id = design_for_scene(_FakeScene(), lesson_id=lesson_id)
        if design_id and design_id not in used:
            return design_id
    except Exception:
        pass
    return None


def prepare_picture(asset, size=(1010, 640)):
    with Image.open(asset["path"]) as picture:
        return ImageOps.contain(picture.convert("RGB"), size, Image.Resampling.LANCZOS)
