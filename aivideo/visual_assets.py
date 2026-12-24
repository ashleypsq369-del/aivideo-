"""Search the verified local visual catalog by source concept and subject."""

from __future__ import annotations

from functools import lru_cache
import base64
from io import BytesIO
import json
import mimetypes
from pathlib import Path
import re
from typing import Any

_CATALOG_PATH = Path(__file__).resolve().parents[1] / "visual_library" / "assets" / "catalog.json"
_WORD = re.compile(r"[a-z0-9]+", re.I)
_STOPWORDS = {"a", "an", "the", "and", "or", "of", "to", "for", "from", "with", "its", "this", "that", "then", "than", "in", "on", "at", "by", "as", "is", "are", "be", "how", "what", "when", "where", "why", "it", "their", "into"}


def _tokens(value: str) -> set[str]:
    return {token for token in _WORD.findall(str(value or "").casefold()) if len(token) > 1 and token not in _STOPWORDS}


@lru_cache(maxsize=1)
def catalog() -> dict[str, Any]:
    if not _CATALOG_PATH.is_file():
        return {"packs": [], "icons": [], "visuals": [], "subject_terms": {}}
    return json.loads(_CATALOG_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _icon_index() -> dict[str, dict[str, Any]]:
    return {str(item.get("id")): item for item in catalog().get("icons", []) if item.get("id")}


@lru_cache(maxsize=1)
def _search_index() -> tuple[dict[str, dict[str, Any]], dict[str, set[str]], dict[str, set[str]]]:
    icons = _icon_index()
    by_word: dict[str, set[str]] = {}
    by_subject: dict[str, set[str]] = {}
    for icon_id, item in icons.items():
        for term in _tokens(item.get("name", "")):
            by_word.setdefault(term, set()).add(icon_id)
        for subject in item.get("subjects", []):
            by_subject.setdefault(str(subject), set()).add(icon_id)
    return icons, by_word, by_subject


def search_icons(
    query: str,
    *,
    subject_id: str | None = None,
    used: tuple[str, ...] | list[str] = (),
    limit: int = 12,
) -> list[dict[str, Any]]:
    """Return locally bundled icon candidates with pack and license metadata."""
    wanted = _tokens(query)
    subject = str(subject_id or "").casefold()
    excluded = set(used)
    icons, by_word, by_subject = _search_index()
    possible: set[str] = set()
    for token in wanted:
        possible.update(by_word.get(token, ()))
    if subject:
        possible.update(by_subject.get(subject, ()))
    ranked: list[tuple[float, dict[str, Any]]] = []
    for icon_id in possible:
        if icon_id in excluded:
            continue
        item = icons[icon_id]
        terms = _tokens(item.get("name", ""))
        overlap = wanted & terms
        if not overlap and not (subject and subject in item.get("subjects", [])):
            continue
        score = 3.0 * len(overlap)
        if terms and terms <= wanted:
            score += 2.5
        if subject and subject in item.get("subjects", []):
            score += 1.25
        if item.get("pack") == "devicon" and subject in {
            "computer_science", "technology", "web_frontend", "javascript", "python",
            "backend_api", "databases_sql", "devops_cloud", "software_testing",
        }:
            score += 0.2
        ranked.append((score, item))
    ranked.sort(key=lambda pair: (-pair[0], pair[1].get("id", "")))
    return [dict(item, score=round(score, 3)) for score, item in ranked[:max(1, int(limit))]]


def best_icon(query: str, *, subject_id: str | None = None, used: tuple[str, ...] | list[str] = ()) -> str | None:
    candidates = search_icons(query, subject_id=subject_id, used=used, limit=1)
    return str(candidates[0]["id"]) if candidates else None


def search_visuals(query: str, *, subject_id: str | None = None, limit: int = 12) -> list[dict[str, Any]]:
    wanted = _tokens(query)
    subject = str(subject_id or "").casefold()
    ranked = []
    for item in catalog().get("visuals", []):
        terms = _tokens(item.get("id", "")) | _tokens(" ".join(item.get("subjects", [])))
        overlap = wanted & terms
        subject_hit = subject and subject in item.get("subjects", [])
        if overlap or subject_hit:
            ranked.append((3 * len(overlap) + (2 if subject_hit else 0), item))
    ranked.sort(key=lambda pair: (-pair[0], pair[1].get("id", "")))
    return [dict(item, score=score) for score, item in ranked[:max(1, int(limit))]]


def best_illustration(query: str, *, subject_id: str | None = None) -> str | None:
    """Find a named image asset, preferring source-token matches to subject-only matches."""
    candidates = search_visuals(query, subject_id=subject_id, limit=16)
    if not candidates:
        return None
    query_terms = _tokens(query)
    scored = []
    for item in candidates:
        if item.get("kind") != "color_illustration":
            continue
        name = _tokens(str(item.get("id", "")).partition("/")[2])
        direct = len(query_terms & name)
        if direct:
            scored.append((direct, int(item.get("score", 0)), str(item["id"])))
    if scored:
        scored.sort(key=lambda row: (-row[0], -row[1], row[2]))
        return scored[0][2]
    return None


def best_source_image(query: str) -> dict[str, Any] | None:
    """Return a bundled photo/diagram only when its named subject is explicit."""
    normalized = " ".join(_WORD.findall(str(query or "").casefold()))
    if not normalized:
        return None
    ranked: list[tuple[int, int, dict[str, Any]]] = []
    for item in catalog().get("visuals", []):
        if item.get("kind") != "image" or not item.get("file"):
            continue
        required_terms = set().union(*(_tokens(term) for term in item.get("requires_source_terms", [])))
        if required_terms and not required_terms <= _tokens(normalized):
            continue
        aliases = [str(item.get("id", "")).replace("-", " ")]
        aliases.extend(str(value) for value in item.get("subjects", []))
        exact = [alias for alias in aliases if alias and alias.casefold() in normalized]
        if exact:
            ranked.append((max(len(_tokens(alias)) for alias in exact), len(exact), item))
            continue
        asset_terms = _tokens(str(item.get("id", "")))
        overlap = len(asset_terms & _tokens(normalized))
        if overlap >= 2 and overlap >= len(asset_terms) * 0.6:
            ranked.append((overlap, 0, item))
    ranked.sort(key=lambda row: (-row[0], -row[1], str(row[2].get("id", ""))))
    return dict(ranked[0][2]) if ranked else None


@lru_cache(maxsize=32)
def image_data_uri(asset_id: str) -> str:
    """Read one catalogued local image as an inline URI for portable scene HTML."""
    item = next((entry for entry in catalog().get("visuals", [])
                 if entry.get("id") == asset_id and entry.get("kind") == "image"), None)
    if not item or not item.get("file"):
        return ""
    asset_path = Path(__file__).resolve().parents[1] / "visual_library" / str(item["file"])
    try:
        data = asset_path.read_bytes()
    except OSError:
        return ""
    mime_type = mimetypes.guess_type(asset_path.name)[0] or "application/octet-stream"
    try:
        from PIL import Image, ImageOps

        with Image.open(BytesIO(data)) as source:
            image = ImageOps.exif_transpose(source)
            image.thumbnail((1440, 1000), Image.Resampling.LANCZOS)
            if image.mode not in {"RGB", "RGBA"}:
                image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
            optimized = BytesIO()
            image.save(optimized, format="WEBP", quality=84, method=4)
        data = optimized.getvalue()
        mime_type = "image/webp"
    except Exception:
        # A source still renders if an optional image codec is unavailable.
        pass
    return f"data:{mime_type};base64," + base64.b64encode(data).decode("ascii")


@lru_cache(maxsize=256)
def illustration_data_uri(asset_id: str) -> str:
    item = next((entry for entry in catalog().get("visuals", []) if entry.get("id") == asset_id), None)
    if not item or item.get("kind") != "color_illustration" or not item.get("member"):
        return ""
    pack_path = Path(__file__).resolve().parents[1] / "visual_library" / "twemoji-illustrations-14.0.2.zip"
    if not pack_path.is_file():
        return ""
    from zipfile import ZipFile

    with ZipFile(pack_path) as archive:
        data = archive.read(str(item["member"]))
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")

