"""Bridge the supplied v118, general-player, and v28 design layers.

The files are complete browser runtimes, so this module treats them as source
design libraries rather than Python templates. Resolution is deterministic and
can be constrained by the public Basic/Detailed teaching treatment:

* Basic uses reusable basic-general scenes, then v28 templates.
* Detailed uses subject-general scenes for reusable roles and v118 for authored
  illustrative scenes.
* Text treatments never pull a v118 custom illustration into a text lesson.
* v28 remains the final editable fallback.

The optional browser inspection path is used by audits/previews to discover
scene records created by JavaScript helper functions. Production callers can
use the static fallback when a browser is not available.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = Path(os.environ.get("AIVIDEO_DOWNLOADS", r"C:\Users\User\Downloads"))
PREVIEW_SOURCES = ROOT / "output" / "previews" / "source_designs"
CUSTOM_DESIGN_ROOT = ROOT / "visual_library" / "custom_designs"
CUSTOM_DESIGN_MANIFEST = ROOT / "visual_library" / "design_sources.json"

# Keep this in one place so the compiler, reports, and review UI cannot drift
# into different meanings of "precedence".
SOURCE_PRECEDENCE = (
    "v68",
    # Only populated when an old caller explicitly sets AIVIDEO_V41_SOURCE.
    "v41",
    "general_subject_v26",
    "general_basic_v26",
    "general_v26.1",
)


def public_player_name(player: str | None, path: str | Path | None = None) -> str | None:
    """Name the actual installed design release in reports and the UI.

    v118 replaced the old v68 HTML, while the internal ``v68`` key remains a
    compatibility alias for saved jobs and edit packs.
    """
    if not player:
        return None
    if str(player) == "v68" and path and Path(str(path)).name.casefold() == "scene_visuals_v118.html":
        return "v118"
    return str(player)


@dataclass(frozen=True)
class SourceScene:
    lesson_id: str
    scene_id: str
    title: str
    narration: str
    player: str
    path: str


@dataclass(frozen=True)
class SourcePlayer:
    lesson_id: str
    player: str
    path: Path
    scenes: tuple[SourceScene, ...]


def _first_file(*paths: Path) -> Path | None:
    return next((path for path in paths if path.is_file()), None)


def _source_paths() -> dict[str, Path | None]:
    legacy_v41_override = os.environ.get("AIVIDEO_V41_SOURCE")
    explicit_v68_override = os.environ.get("AIVIDEO_V68_SOURCE")
    # ``AIVIDEO_GENERAL_SOURCE`` is the legacy single-player override used by
    # existing callers/tests.  When it is set, do not silently mix the two
    # bundled v26 files into that caller's isolated source catalog.
    single_general_override = bool(os.environ.get("AIVIDEO_GENERAL_SOURCE"))
    subject_candidates = [Path(os.environ.get("AIVIDEO_GENERAL_SUBJECT_SOURCE", ""))]
    basic_candidates = [Path(os.environ.get("AIVIDEO_GENERAL_BASIC_SOURCE", ""))]
    if not single_general_override:
        subject_candidates.extend((
            CUSTOM_DESIGN_ROOT / "general_scenes_subject_v26.html",
            DOWNLOADS / "general_scenes subect custom v26..html",
            PREVIEW_SOURCES / "general_scenes_subject_custom_v26.html",
        ))
        basic_candidates.extend((
            CUSTOM_DESIGN_ROOT / "general_scenes_basic_v26.html",
            DOWNLOADS / "general_scenes basic v26.html",
            PREVIEW_SOURCES / "general_scenes_basic_v26.html",
        ))
    return {
        "v68": None if legacy_v41_override and not explicit_v68_override else _first_file(
            Path(explicit_v68_override or ""),
            CUSTOM_DESIGN_ROOT / "scene_visuals_v118.html",
            CUSTOM_DESIGN_ROOT / "scene_visuals_v68.html",
            DOWNLOADS / "scene_visuals_v68.html",
            PREVIEW_SOURCES / "scene_visuals_v68.html",
        ),
        "v41": _first_file(Path(legacy_v41_override)) if legacy_v41_override else None,
        "general_subject_v26": _first_file(
            *subject_candidates,
        ),
        "general_basic_v26": _first_file(
            *basic_candidates,
        ),
        "general_v26.1": _first_file(
            Path(os.environ.get("AIVIDEO_GENERAL_SOURCE", "")),
            DOWNLOADS / "general_scenes_v26.1.html",
        ),
    }


def _custom_design_sources() -> list[tuple[str, Path]]:
    """Load user-added HTML libraries from the project-local manifest.

    Custom entries must stay inside visual_library/custom_designs. The
    manifest accepts the v68 or general-player scene contracts.
    """
    try:
        manifest = json.loads(CUSTOM_DESIGN_MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    entries = manifest.get("sources", []) if isinstance(manifest, dict) else []
    result: list[tuple[str, Path]] = []
    root = CUSTOM_DESIGN_ROOT.resolve()
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("active", True) is False:
            continue
        layer = str(entry.get("layer") or "").strip()
        # An explicit legacy v41 test/source override is an isolated catalog.
        # Do not let the bundled v68 manifest shadow that requested source.
        if (layer == "v68" and os.environ.get("AIVIDEO_V41_SOURCE")
                and not os.environ.get("AIVIDEO_V68_SOURCE")):
            continue
        relative = str(entry.get("path") or "").strip()
        if layer not in {"v68", "general_subject_v26", "general_basic_v26", "general_v26.1"}:
            continue
        if not relative:
            continue
        candidate = (ROOT / relative).resolve()
        try:
            candidate.relative_to(root)
        except ValueError:
            continue
        if candidate.is_file() and candidate.suffix.casefold() in {".html", ".htm"}:
            result.append((layer, candidate))
    return result


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


@lru_cache(maxsize=32)
def _source_element_catalog_cached(path: str, mtime_ns: int, size: int) -> dict[str, list[str]]:
    """List stable DOM hooks available to the safe source-control bridge.

    This is intentionally a report, not a guesser.  IDs/classes are extracted
    from the supplied player source; an arbitrary selector is never invented
    and no source element is rewritten unless the scene explicitly supplies a
    control operation for it.
    """
    source = Path(path)
    if not source.is_file():
        return {"ids": [], "classes": []}
    text = _read(source)
    ids = sorted(set(re.findall(r"\bid\s*=\s*['\"]([^'\"]+)['\"]", text)))
    classes: set[str] = set()
    for value in re.findall(r"\bclass\s*=\s*['\"]([^'\"]+)['\"]", text):
        classes.update(item for item in value.split() if item)
    return {"ids": ids, "classes": sorted(classes)}


def source_element_catalog(path: str | Path) -> dict[str, list[str]]:
    """Read each large player file once per version, not once per scene."""
    source = Path(path)
    try:
        stat = source.stat()
    except OSError:
        return {"ids": [], "classes": []}
    return _source_element_catalog_cached(str(source.resolve()), stat.st_mtime_ns, stat.st_size)


def _general_scenes(path: Path) -> list[tuple[str, str, str]]:
    text = _read(path)
    marker = "const DATA="
    if marker not in text:
        return []
    start = text.index(marker) + len(marker)
    try:
        data, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError:
        return []
    return [(str(row.get("id") or ""), str(row.get("title") or ""),
             str(row.get("say") or "")) for row in data
            if str(row.get("id") or "").startswith("L")]


def _library_added_scenes(player: str) -> list[tuple[str, str, str]]:
    filename = {
        "v68": "v68_scene_edits.json",
        "general_subject_v26": "general_subject_v26_edits.json",
        "general_basic_v26": "general_basic_v26_edits.json",
    }.get(player)
    if not filename:
        return []
    path = CUSTOM_DESIGN_ROOT / "edits" / filename
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    rows = payload.get("added", []) if isinstance(payload, dict) else []
    return [
        (str(item.get("id") or ""), str(item.get("name") or item.get("title") or ""),
         str(item.get("say") or ""))
        for item in rows if isinstance(item, dict)
        and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{2,80}", str(item.get("id") or ""))
    ]


def _library_scene_lesson(scene_id: str) -> str:
    match = re.fullmatch(r"(L\d{3})-S\d{2}", str(scene_id or "").upper())
    return match.group(1) if match else "CUSTOM"


def _decode_js_string(value: str) -> str:
    try:
        return json.loads('"' + value.replace('"', '\\"') + '"')
    except Exception:
        return value.replace("\\'", "'").replace('\\"', '"')


def _authored_scenes(path: Path) -> list[tuple[str, str, str]]:
    """Best-effort static extraction for source files without a browser."""
    text = _read(path)
    records: dict[str, tuple[str, str]] = {}
    order: list[str] = []
    direct = re.compile(
        r"SC\.push\(\{id:\s*(['\"])(L\d{3}-S\d{2})\1,name:\s*(['\"])(.*?)\3,apps:",
        re.S,
    )
    for match in direct.finditer(text):
        scene_id, title = match.group(2), _decode_js_string(match.group(4))
        after = text[match.end():match.end() + 3000]
        say_match = re.search(r"say:\s*(['\"])(.*?)\1\s*,", after, re.S)
        say = _decode_js_string(say_match.group(2)) if say_match else ""
        records[scene_id] = (title, say)
        order.append(scene_id)
    # v68 adds some scene batches through small helper functions. Their
    # concrete scene IDs are built from a lesson prefix and numeric argument,
    # so neither SC.push nor a literal L###-S## search can see them.
    for helper_name, lesson, offset in (("sc2", "L002", 0), ("sc3", "L002", 0)):
        pattern = re.compile(
            rf"\b{helper_name}\(\s*(\d+)\s*,\s*(['\"])(.*?)\2",
            re.S,
        )
        for match in pattern.finditer(text):
            number = int(match.group(1)) + offset
            scene_id = f"{lesson}-S{number:02d}"
            records.setdefault(scene_id, (_decode_js_string(match.group(3)), ""))
            order.append(scene_id)
    # This batch computes IDs as L003-S0 + (index + 2).
    for match in re.finditer(r"\bsc6\(\s*(\d+)\s*,\s*(['\"])(.*?)\2", text, re.S):
        scene_id = f"L003-S{int(match.group(1)) + 2:02d}"
        records.setdefault(scene_id, (_decode_js_string(match.group(3)), ""))
        order.append(scene_id)
    helper = re.compile(
        r"(?:RUN|sc\d+|sc\d+?)\(\s*(['\"])(L\d{3}-S\d{2})\1\s*,\s*(['\"])(.*?)\3",
        re.S,
    )
    for match in helper.finditer(text):
        scene_id, title = match.group(2), _decode_js_string(match.group(4))
        records.setdefault(scene_id, (title, ""))
        order.append(scene_id)
    for scene_id in re.findall(r"\bL\d{3}-S\d{2}\b", text):
        records.setdefault(scene_id, ("", ""))
        order.append(scene_id)
    ids = list(dict.fromkeys(order))
    return [(scene_id, *records.get(scene_id, ("", ""))) for scene_id in ids]


def _runtime_scenes(path: Path, player: str) -> list[tuple[str, str, str]] | None:
    """Read the player's public scene contract through Chromium when possible."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(path.resolve().as_uri(), wait_until="load")
            if player in {"v68", "v41"}:
                page.wait_for_function("window.engine && window.engine.scenes", timeout=15000)
                rows = page.evaluate("""() => window.engine.scenes().map(item => {
                    window.engine.load(item.id);
                    return {id: item.id, name: item.name,
                            say: document.querySelector('#say')?.textContent || ''};
                })""")
                result = [(str(row.get("id") or ""), str(row.get("name") or ""),
                           str(row.get("say") or "")) for row in rows]
            else:
                page.wait_for_function("typeof DATA !== 'undefined'", timeout=15000)
                rows = page.evaluate("DATA")
                result = [(str(row.get("id") or ""), str(row.get("title") or ""),
                           str(row.get("say") or "")) for row in rows]
            browser.close()
            return result
    except Exception:
        return None


def _player_rows(player: str, path: Path, *, prefer_runtime: bool) -> list[tuple[str, str, str]]:
    if prefer_runtime:
        runtime = _runtime_scenes(path, player)
        if runtime:
            return runtime
    return _authored_scenes(path) if player in {"v68", "v41"} else _general_scenes(path)


def _catalog_signature() -> tuple[tuple[str, str, int, int], ...]:
    """Invalidate source records when a configured player or edit pack changes."""
    paths = [(name, path) for name, path in _source_paths().items() if path is not None]
    paths.append(("manifest", CUSTOM_DESIGN_MANIFEST))
    paths.extend((path.name, path) for path in (CUSTOM_DESIGN_ROOT / "edits").glob("*.json"))
    signature = []
    for name, path in paths:
        try:
            stat = path.stat()
            signature.append((name, str(path.resolve()), stat.st_mtime_ns, stat.st_size))
        except OSError:
            signature.append((name, str(path), 0, 0))
    return tuple(signature)


@lru_cache(maxsize=8)
def _source_catalog_cached(prefer_runtime: bool,
                           signature: tuple[tuple[str, str, int, int], ...]
                           ) -> dict[str, tuple[SourceScene, ...]]:
    """Return every configured source layer, optionally using browser contracts."""
    result: dict[str, tuple[SourceScene, ...]] = {}
    for player, path in _source_paths().items():
        if path is None:
            result[player] = ()
            continue
        added = _library_added_scenes(player)
        added_ids = {row[0] for row in added}
        rows = [*_player_rows(player, path, prefer_runtime=prefer_runtime), *added]
        if player in {"v68", "v41"}:
            # The authored HTML registry can expose scene IDs and narration
            # while omitting titles. The editable template index has the
            # authored names, which are needed for exact scene matching.
            try:
                from .design_template_library import list_templates
                names = {
                    str(item.get("scene_id") or ""): str(item.get("name") or "")
                    for item in list_templates(player=player)
                }
                rows = [(scene_id, title or names.get(scene_id, ""), say)
                        for scene_id, title, say in rows]
            except Exception:
                pass
        result[player] = tuple(
            SourceScene(_library_scene_lesson(scene_id), scene_id, title, say,
                        player, str(path))
            for scene_id, title, say in rows
            if _library_scene_lesson(scene_id) != "CUSTOM" or scene_id in added_ids
        )
    # Custom designs join the matching source layer, so existing treatment
    # precedence and exact-ID matching apply without a separate code path.
    for player, path in _custom_design_sources():
        if any(item.path == str(path) for item in result.get(player, ())):
            continue
        added = _library_added_scenes(player)
        added_ids = {row[0] for row in added}
        rows = [*_player_rows(player, path, prefer_runtime=prefer_runtime), *added]
        existing_ids = {
            (item.lesson_id, item.scene_id) for item in result.get(player, ())
        }
        additions = tuple(
            SourceScene(_library_scene_lesson(scene_id), scene_id, title, say,
                        player, str(path))
            for scene_id, title, say in rows
            if (_library_scene_lesson(scene_id) != "CUSTOM" or scene_id in added_ids)
            and (_library_scene_lesson(scene_id), scene_id) not in existing_ids
        )
        result[player] = (*result.get(player, ()), *additions)
    return result


def source_catalog(prefer_runtime: bool = False) -> dict[str, tuple[SourceScene, ...]]:
    """Return cached source records keyed by the actual configured libraries."""
    return _source_catalog_cached(bool(prefer_runtime), _catalog_signature())


# Preserve the cache controls used by tests and the design-library refresh UI.
source_catalog.cache_clear = _source_catalog_cached.cache_clear  # type: ignore[attr-defined]


_SOURCE_INDEX_CACHE: dict[tuple[bool, int], tuple[dict[str, tuple[SourceScene, ...]], dict[str, dict[str, Any]]]] = {}


def _source_indexes(catalog: dict[str, tuple[SourceScene, ...]]) -> dict[str, dict[str, Any]]:
    """Build fast per-lesson and per-title lookup tables for one catalog.

    Source routing runs once for every scene in a job. Scanning all 1,970
    general designs for each lookup made a full-course audit take minutes.
    The signature changes when the cached catalog is rebuilt, including tests
    that swap source files through environment overrides.
    """
    indexed: dict[str, dict[str, Any]] = {}
    for player, rows in catalog.items():
        by_id: dict[tuple[str, str], SourceScene] = {}
        by_lesson: dict[str, list[SourceScene]] = {}
        by_title: dict[tuple[str, str], list[SourceScene]] = {}
        for item in rows:
            by_id[(item.lesson_id, item.scene_id)] = item
            by_lesson.setdefault(item.lesson_id, []).append(item)
            by_title.setdefault((item.lesson_id, _title_key(item.title)), []).append(item)
        indexed[player] = {
            "by_id": by_id,
            "by_lesson": {key: tuple(value) for key, value in by_lesson.items()},
            "by_title": {key: tuple(value) for key, value in by_title.items()},
        }
    return indexed


def _indexes(prefer_runtime: bool = False) -> dict[str, dict[str, Any]]:
    catalog = source_catalog(prefer_runtime)
    key = (bool(prefer_runtime), id(catalog))
    cached = _SOURCE_INDEX_CACHE.get(key)
    if cached and cached[0] is catalog:
        return cached[1]
    indexed = _source_indexes(catalog)
    if len(_SOURCE_INDEX_CACHE) >= 8:
        _SOURCE_INDEX_CACHE.clear()
    _SOURCE_INDEX_CACHE[key] = (catalog, indexed)
    return indexed


def _primary_player(lesson_id: str, *, prefer_runtime: bool = False) -> SourcePlayer | None:
    lesson_id = str(lesson_id or "").upper()
    catalog = source_catalog(prefer_runtime)
    for player in SOURCE_PRECEDENCE:
        rows = tuple(item for item in catalog.get(player, ()) if item.lesson_id == lesson_id)
        if rows:
            return SourcePlayer(lesson_id, player, Path(rows[0].path), rows)
    return None


@lru_cache(maxsize=32)
def player_for(lesson_id: str, prefer_runtime: bool = False) -> SourcePlayer | None:
    """Return the highest-precedence source player covering a lesson."""
    return _primary_player(lesson_id, prefer_runtime=prefer_runtime)


def source_scene_for(lesson_id: str, scene_id: str, *, prefer_runtime: bool = False) -> SourceScene | None:
    """Resolve an exact scene using v118-before-general precedence."""
    lesson_id = str(lesson_id or "").upper()
    scene_id = str(scene_id or "").upper()
    if not scene_id:
        return None
    catalog = source_catalog(prefer_runtime)
    for player in SOURCE_PRECEDENCE:
        for scene in catalog.get(player, ()):
            if scene.lesson_id == lesson_id and scene.scene_id == scene_id:
                return scene
    return None


def _reusable_scene(scene: Any) -> bool:
    """Identify scene furniture that should use a reusable general player."""
    visual = getattr(scene, "visual", {}) or {}
    if visual.get("reusable_scene") is not None:
        return bool(visual.get("reusable_scene"))
    # Opening slots carry an explicit marker from manuscript_opening. Do not
    # infer reuse from positional source numbers: those numbers are also used
    # to identify ordinary scenes in complete authored libraries.
    role = str(getattr(scene, "teaching_role", "") or visual.get("role", "")).casefold()
    kind = str(getattr(scene, "kind", "")).casefold()
    return (
        kind in {"title", "summary", "objectives", "objective", "build", "deliverable"}
        or role in {
            "hook", "intro", "title", "objectives",
            "learning_objectives", "build", "deliverable", "recap",
            "summary", "review", "closing", "next", "coming_up_next",
        }
        or bool(visual.get("closing_statement"))
    )


def _source_players(*, visual_detail: str | None = None,
                    allow_v41: bool = True, reusable: bool = False) -> tuple[str, ...]:
    """Return the allowed source layers for one teaching treatment."""
    if str(visual_detail or "").casefold() == "basic":
        # The Basic general library contains scene-level matches throughout
        # the lesson, not just opening and recap furniture. Resolve it for all
        # scene roles. Explicit v28 template selections are handled separately
        # by apply_source_designs and keep their authored template.
        return tuple(player for player in ("general_basic_v26", "general_v26.1")
                     if player in SOURCE_PRECEDENCE)
    if allow_v41 and not reusable:
        # Detailed authored illustrations win when v118 has an exact scene.
        # The subject-general player is the complementary detailed layer for
        # other exact lesson slots. Only scenes missing from both may use the
        # editable composer/v28 path.
        return tuple(player for player in (
            "v68", "v41", "general_subject_v26"
        )
                     if player in SOURCE_PRECEDENCE)
    if not allow_v41:
        # Detailed text/summary treatments may still use the subject-custom
        # reusable general player. They simply do not pull an authored v68
        # illustration into a text-first experience.
        return tuple(player for player in (
            "general_subject_v26", "general_basic_v26", "general_v26.1"
        ) if player in SOURCE_PRECEDENCE)
    if reusable:
        # Reusable lesson furniture has its own authored slots in the general
        # libraries (welcome, objectives, deliverable, recap). Keep those
        # slots isolated from lesson-specific v118 artwork even when a title
        # happens to match an illustrated scene title.
        return ("general_subject_v26", "general_basic_v26", "general_v26.1")
    return SOURCE_PRECEDENCE


def _source_scene_for_players(lesson_id: str, scene_id: str, players: tuple[str, ...],
                              *, prefer_runtime: bool = False) -> SourceScene | None:
    indexes = _indexes(prefer_runtime)
    for player in players:
        source = indexes.get(player, {}).get("by_id", {}).get((lesson_id, scene_id))
        if source:
            return source
    return None


def source_scene_for_scene(scene: Any, lesson_id: str, *, prefer_runtime: bool = False,
                           visual_detail: str | None = None,
                           allow_v41: bool = True,
                           allow_semantic_title: bool = False) -> SourceScene | None:
    """Resolve an exact authored scene reference, then a unique exact title.

    Title matching is deliberately exact after removing harmless presentation
    wording (for example, ``browser/server mental model`` and ``Browser and
    server`` describe the same authored slot). Similarity suggestions remain
    review-only so a visually attractive but factually different scene can
    never replace a lesson silently.
    """
    lesson_id = str(lesson_id or "").upper()
    players = _source_players(
        visual_detail=visual_detail, allow_v41=allow_v41,
        reusable=_reusable_scene(scene),
    )
    explicit = _explicit_id(scene)
    if explicit:
        return _source_scene_for_players(lesson_id, explicit, players,
                                         prefer_runtime=prefer_runtime)
    number = (getattr(scene, "visual", {}) or {}).get("source_scene_number")
    if number is not None:
        try:
            exact_number = _source_scene_for_players(
                lesson_id, f"{lesson_id}-S{int(number):02d}", players,
                prefer_runtime=prefer_runtime,
            )
            if exact_number:
                return exact_number
        except (TypeError, ValueError):
            pass
    wanted = _title_key(getattr(scene, "title", ""))
    if not wanted:
        return None
    indexes = _indexes(prefer_runtime)
    for player in players:
        matches = indexes.get(player, {}).get("by_title", {}).get((lesson_id, wanted), ())
        if len(matches) == 1:
            return matches[0]
        if matches:
            return None
    if allow_semantic_title:
        # Production lesson scripts sometimes add a clarifying phrase to an
        # authored scene title (for example, "Same words, different HTML
        # structure" vs "Same words, different structure"). Accept a supplied
        # scene only when its complete, specific title is contained in the
        # generated title and that containment identifies one scene in the
        # current precedence layer. Narration beat validation runs afterward;
        # a title match alone never certifies visual/audio alignment.
        wanted_tokens = set(wanted.split())
        for player in players:
            matches = []
            for item in indexes.get(player, {}).get("by_lesson", {}).get(lesson_id, ()):
                source_key = _title_key(item.title)
                source_tokens = set(source_key.split())
                if (item.lesson_id == lesson_id and len(source_tokens) >= 2
                        and source_tokens <= wanted_tokens):
                    matches.append(item)
            if len(matches) == 1:
                return matches[0]
    return None


def _tokens(value: Any) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", str(value or "").casefold())
            if len(token) > 2}


def _title_key(value: Any) -> str:
    """Return a conservative key for authored-title matching.

    Lesson planners often add teaching labels such as ``mental model`` or
    replace ``and`` with ``/`` without changing which supplied scene they
    mean. Those words are not the visual identity of a scene. We remove only
    that small set of connective/label words; content words and their order
    remain significant.
    """
    # ``mental model`` is a planner label in this lesson, not the authored
    # scene's identity. Remove the phrase as a unit so the ordinary subject
    # word ``model`` remains meaningful for mathematics, science, and other
    # disciplines.
    text = re.sub(r"\bmental\s+model\b", " ", str(value or "").casefold())
    filler = {"a", "an", "and", "for", "in", "of", "the", "to", "with"}
    return " ".join(
        token for token in re.findall(r"[a-z0-9]+", text)
        if token not in filler
    )


def _explicit_id(scene: Any) -> str:
    visual = getattr(scene, "visual", {}) or {}
    for key in ("source_scene_id", "source_design_scene_id", "source_id"):
        value = str(visual.get(key) or "").upper()
        if re.fullmatch(r"L\d{3}-S\d{2}", value):
            return value
    saved_source = visual.get("source_design") or {}
    value = str(saved_source.get("scene_id") or "").upper()
    if re.fullmatch(r"L\d{3}-S\d{2}", value):
        return value
    contract = visual.get("presentation_contract") or {}
    value = str(contract.get("source_scene_id") or "").upper()
    if re.fullmatch(r"L\d{3}-S\d{2}", value):
        return value
    for ref in getattr(scene, "source_refs", []) or []:
        match = re.search(r"\b(L\d{3}-S\d{2})\b", str(ref), re.I)
        if match:
            return match.group(1).upper()
    return ""


def suggest_source_scene(scene: Any, lesson_id: str, *, prefer_runtime: bool = False,
                         visual_detail: str | None = None,
                         allow_v41: bool = True) -> dict[str, Any] | None:
    """Return a review-only similarity suggestion; never mark it native."""
    players = _source_players(
        visual_detail=visual_detail, allow_v41=allow_v41,
        reusable=_reusable_scene(scene),
    )
    indexes = _indexes(prefer_runtime)
    lesson_key = str(lesson_id or "").upper()
    candidates = [item for player in players
                  for item in indexes.get(player, {}).get("by_lesson", {}).get(lesson_key, ())]
    if not candidates:
        return None
    wanted = _tokens(" ".join((getattr(scene, "title", ""), getattr(scene, "narration", ""))))
    if not wanted:
        return None
    ranked: list[tuple[float, SourceScene]] = []
    for source in candidates:
        candidate = _tokens(source.title + " " + source.narration)
        overlap = len(wanted & candidate) / max(1, len(wanted | candidate))
        title_ratio = SequenceMatcher(None, str(getattr(scene, "title", "")).casefold(),
                                      source.title.casefold()).ratio()
        ranked.append((overlap * 0.75 + title_ratio * 0.25, source))
    ranked.sort(key=lambda item: item[0], reverse=True)
    if not ranked or ranked[0][0] < 0.18:
        return None
    score, source = ranked[0]
    return {"scene_id": source.scene_id, "title": source.title,
            "score": round(score, 3), "player": source.player,
            "path": source.path, "native": False}


def apply_source_designs(plan: Any, lesson_id: str, *, native: bool = False,
                         prefer_runtime: bool = False,
                         visual_detail: str | None = None,
                         allow_v41: bool = True) -> dict[str, Any]:
    """Attach exact source provenance without silently remapping lesson facts."""
    lesson_id = str(lesson_id or "").upper()
    catalog = source_catalog(prefer_runtime)
    primary = player_for(lesson_id, prefer_runtime=prefer_runtime)
    allowed_players = _source_players(
        visual_detail=visual_detail, allow_v41=allow_v41, reusable=False,
    )
    reusable_players = _source_players(
        visual_detail=visual_detail, allow_v41=allow_v41, reusable=True,
    )
    treatment_players = tuple(dict.fromkeys((*allowed_players, *reusable_players)))
    treatment_primary = next(
        (player for player in treatment_players
         if any(item.lesson_id == lesson_id for item in catalog.get(player, ()))),
        None,
    )
    treatment_source_path = next(
        (str(item.path) for item in catalog.get(treatment_primary, ())
         if item.lesson_id == lesson_id),
        None,
    ) if treatment_primary else None
    def display_layer(player: str) -> str:
        rows = catalog.get(player, ())
        path = next((item.path for item in rows), None) or _source_paths().get(player)
        return public_player_name(player, path) or player

    report: dict[str, Any] = {
        "lesson_id": lesson_id,
        "player": (public_player_name(
            treatment_primary or (primary.player if primary else None),
            treatment_source_path or (str(primary.path) if primary else None),
        )),
        "legacy_player_id": treatment_primary or (primary.player if primary else None),
        "source_path": treatment_source_path or (str(primary.path) if primary else None),
        "available": bool(primary),
        "available_for_treatment": bool(treatment_primary),
        "available_layers": {
            display_layer(player):
                sum(1 for item in rows if item.lesson_id == lesson_id)
            for player, rows in catalog.items()
        },
        "precedence": [display_layer(player) for player in allowed_players] + ["v28"],
        "reusable_precedence": [display_layer(player) for player in reusable_players] + ["v28"],
        "native_requested": bool(native), "visual_detail": visual_detail or "detailed",
            "allow_v118": bool(allow_v41), "allow_v68": bool(allow_v41),
            "matched": [], "suggestions": [], "fallback": [], "v28_routes": [],
    }
    if primary is None:
        report["fallback"] = ["No supplied source player was found; v28 remains authoritative."]
        return report
    scenes = list(getattr(plan, "scenes", []) or [])
    # A generated lesson plan often preserves the course lesson's scene order
    # but rewrites titles. When the enabled source layers provide a complete,
    # contiguous scene set of exactly the same size, scene position is a safe
    # stable identity. This prevents a wording change from dropping an
    # available authored v68/general scene into the v28 fallback. For partial
    # libraries we keep requiring explicit IDs or exact title matches.
    indexes = _indexes(prefer_runtime)
    # Basic general and subject-general are complementary copies of the same
    # scene slots. Use their union with detailed authored players only to
    # establish safe positional identity; the actual Basic scene resolver
    # still chooses v28 for a v118-authored slot and Basic general elsewhere.
    ordering_players = allowed_players
    if str(visual_detail or "").casefold() == "basic":
        ordering_players = tuple(dict.fromkeys((
            *allowed_players, "v68", "v41", "general_subject_v26",
        )))
    available_numbers = {
        int(match.group(1))
        for player in ordering_players
        for item in indexes.get(player, {}).get("by_lesson", {}).get(lesson_id, ())
        if (match := re.fullmatch(rf"{re.escape(lesson_id)}-S(\d{{2}})", item.scene_id))
    }
    complete_ordered_source = (
        # A one-to-three-scene plan is too small to establish that its order
        # is the authored lesson order. Require a real lesson-sized sequence
        # before rewritten titles can inherit source IDs by position.
        native and len(scenes) >= 4
        and available_numbers == set(range(1, len(scenes) + 1))
    )
    for index, scene in enumerate(scenes, 1):
        visual = scene.visual if isinstance(scene.visual, dict) else {}
        scene.visual = visual
        explicit_v28_template = None
        basic_v118_slot = None
        if str(visual_detail or "").casefold() == "basic":
            from .v28_designs import resolve_scene_template

            explicit_v28_template, _ = resolve_scene_template(scene)
            if not explicit_v28_template and not _reusable_scene(scene):
                detailed_match = source_scene_for_scene(
                    scene, lesson_id, prefer_runtime=prefer_runtime,
                    visual_detail="detailed", allow_v41=True,
                    allow_semantic_title=bool(native),
                )
                if detailed_match is not None and detailed_match.player == "v68":
                    basic_v118_slot = detailed_match
        if complete_ordered_source and not _explicit_id(scene):
            visual.setdefault("source_scene_number", index)
        explicit = _explicit_id(scene)
        # Resolve the full precedence chain for every scene.  Looking only in
        # ``primary.scenes`` used to miss general-player scenes whenever v68
        # covered another slot in the same lesson.
        source = source_scene_for_scene(
            scene, lesson_id, prefer_runtime=prefer_runtime,
            visual_detail=visual_detail, allow_v41=allow_v41,
            allow_semantic_title=bool(native),
        ) if (explicit or native) and not explicit_v28_template and not basic_v118_slot else None
        if source is not None:
            visual["source_design"] = {
                "lesson_id": lesson_id, "scene_id": source.scene_id,
                "player": source.player, "source_path": source.path,
                "library_version": public_player_name(source.player, source.path),
                "source_title": source.title, "native": bool(native),
                # Retained only as a visual-beat reference for alignment QA.
                # This must never replace the source-derived narration.
                "source_narration": source.narration,
                "source_narration_word_count": len(source.narration.split()),
                "stable_element_hooks": source_element_catalog(source.path),
                "control_api": "safe_dom_operations",
            }
            if native:
                visual["source_design_native"] = True
            else:
                visual.pop("source_design_native", None)
            contract = visual.get("presentation_contract")
            if isinstance(contract, dict):
                contract.update(source_layer=public_player_name(source.player, source.path),
                                source_scene_id=source.scene_id,
                                source_path=source.path)
            visual["source_layer"] = public_player_name(source.player, source.path)
            report["matched"].append({"scene": index, "scene_id": source.scene_id,
                                      "title": source.title,
                                      "player": public_player_name(source.player, source.path),
                                      "legacy_player_id": source.player,
                                      "source_path": source.path,
                                      "native": bool(native)})
            continue
        if explicit_v28_template or basic_v118_slot:
            visual.pop("source_design", None)
            visual.pop("source_design_native", None)
            visual["source_layer"] = "v28"
            contract = visual.get("presentation_contract")
            if isinstance(contract, dict):
                contract["source_layer"] = "v28"
                if explicit_v28_template:
                    contract["v28_template_id"] = explicit_v28_template
                else:
                    contract["v28_reason"] = "basic_uses_v28_for_v118_authored_slot"
                contract.pop("source_scene_id", None)
                contract.pop("source_path", None)
            report["v28_routes"].append({
                "scene": index, "title": getattr(scene, "title", ""),
                **({"template_id": explicit_v28_template,
                    "reason": "explicit_basic_v28_template"}
                   if explicit_v28_template else
                   {"source_scene_id": basic_v118_slot.scene_id,
                    "reason": "basic_uses_v28_for_v118_authored_slot"}),
            })
            continue
        if native and _reusable_scene(scene):
            expected = "general_basic_v26" if str(visual_detail or "").casefold() == "basic" else "general_subject_v26"
            raise RuntimeError(
                f"Reusable scene {index} ({getattr(scene, 'title', '')}) for {lesson_id} "
                f"could not resolve its required {expected} source. "
                "Generation stopped instead of falling back to a generic design."
            )
        # A prior planning pass may have stamped a library preference before
        # exact source coverage was known. Do not let that preference masquerade
        # as an available native scene in the renderer or presentation QA.
        visual.pop("source_design", None)
        visual.pop("source_design_native", None)
        if str(visual.get("visual_route") or "").casefold() in {"source", "source_native"}:
            visual.pop("visual_route", None)
        contract = visual.get("presentation_contract")
        if isinstance(contract, dict):
            contract["source_layer"] = "v28"
            contract.pop("source_scene_id", None)
            contract.pop("source_path", None)
        visual["source_layer"] = "v28"
        suggestion = suggest_source_scene(
            scene, lesson_id, prefer_runtime=prefer_runtime,
            visual_detail=visual_detail, allow_v41=allow_v41,
        )
        if suggestion:
            suggestion["scene"] = index
            report["suggestions"].append(suggestion)
        report["fallback"].append({"scene": index, "title": getattr(scene, "title", ""),
                                   "reason": "No explicit compatible source scene ID; v28 renderer retained."})
    return report


def audit_visual_narration_alignment(plan: Any, *, teaching_format: str = "",
                                     visual_detail: str = "") -> dict[str, Any]:
    """Check each rendered script against its selected authored scene beats.

    The authored narration is used strictly as a beat and scope reference. It
    is not copied into ``scene.narration``. A large script-to-beat ratio is a
    warning because the source player's fixed cue sequence can finish while
    the generated voice is still explaining unrelated or later material.
    """
    rows: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    for index, scene in enumerate(getattr(plan, "scenes", []) or [], 1):
        visual = getattr(scene, "visual", {}) or {}
        source = visual.get("source_design") or visual.get("source_design_reference") or {}
        reference = " ".join(str(source.get("source_narration") or "").split())
        if not source or not reference:
            continue
        rendered = " ".join(str(getattr(scene, "narration", "") or "").split())
        ref_words = len(reference.split())
        out_words = len(rendered.split())
        ratio = round(out_words / max(1, ref_words), 2)
        ref_sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", reference) if s.strip()]
        out_sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", rendered) if s.strip()]
        matched = 0
        for ref_sentence in ref_sentences:
            ref_tokens = _tokens(ref_sentence)
            if any(
                (lambda out_tokens: len(ref_tokens & out_tokens) / max(1, len(ref_tokens | out_tokens)) >= 0.42)(
                    _tokens(out_sentence)
                )
                for out_sentence in out_sentences
            ):
                matched += 1
        coverage = round(matched / max(1, len(ref_sentences)), 2)
        flags: list[str] = []
        if ratio > 1.5:
            flags.append("narration_exceeds_visual_beat_scope")
        if coverage < 0.6:
            flags.append("narration_does_not_cover_authored_scene_beats")
        row = {
            "scene": index,
            "title": str(getattr(scene, "title", "") or ""),
            "source_scene_id": source.get("scene_id"),
            "source_layer": source.get("library_version") or source.get("player"),
            "native": bool(visual.get("source_design_native")),
            "render_route": "source_native" if visual.get("source_design_native") else "v28_or_generated_fallback",
            "rendered_word_count": out_words,
            "visual_beat_reference_word_count": ref_words,
            "rendered_to_reference_ratio": ratio,
            "authored_sentence_coverage": coverage,
            "flags": flags,
        }
        rows.append(row)
        if flags and visual.get("source_design_native"):
            warnings.append(row)
    return {
        "version": "1.0",
        "teaching_format": teaching_format,
        "visual_detail": visual_detail,
        "reference_policy": "Visual-beat scope and QA only. Source design narration is not emitted as lesson narration.",
        "scene_count": len(getattr(plan, "scenes", []) or []),
        "matched_scene_count": len(rows),
        "warning_count": len(warnings),
        "passed": not warnings,
        "scenes": rows,
        "warnings": warnings,
    }


def enforce_source_beat_scope(plan: Any, *, max_ratio: float = 1.5,
                              teacher: Any = None, learner: Any = None,
                              subject_profile: Any = None) -> dict[str, Any]:
    """Keep exact supplied designs and scale their authored timeline to speech.

    ``record_source_scene_video`` sets the player's duration to the actual
    narration audio length before recording. A narration length mismatch is
    therefore a pacing diagnostic, not a reason to replace a registered v118
    scene with generated HTML or a generic v28 composition.
    """
    before = audit_visual_narration_alignment(plan)
    retimed: list[dict[str, Any]] = []
    for row in before["scenes"]:
        source = (getattr(plan.scenes[row["scene"] - 1], "visual", {}) or {}).get(
            "source_design", {})
        player = str(source.get("player") or "")
        # General players calculate their visible text rows, cue positions,
        # and reveals from the scene's bound `say` value at load time. Their
        # source narration is a design-beat reference only; the recorder binds
        # the generated narration into the general scene before rendering.
        if player in {"general_subject_v26", "general_basic_v26", "general_v26.1"}:
            continue
        if not row["native"]:
            continue
        if (row["rendered_to_reference_ratio"] > max_ratio
                or row["authored_sentence_coverage"] < 0.6):
            retimed.append({
                "scene": row["scene"], "title": row["title"],
                "source_scene_id": row["source_scene_id"],
                "ratio": row["rendered_to_reference_ratio"],
                "authored_sentence_coverage": row["authored_sentence_coverage"],
                "action": "preserve_source_design_and_scale_animation_to_narration_duration",
            })
    return {"version": "1.1", "max_ratio": max_ratio,
            "fallback_count": 0, "fallbacks": [],
            "retimed_count": len(retimed), "retimed": retimed}


def source_scene_url(scene: Any) -> str | None:
    """Return the resolved source-player path for an explicitly native scene."""
    visual = getattr(scene, "visual", {}) or {}
    source = visual.get("source_design") or {}
    if not visual.get("source_design_native") or not source.get("source_path"):
        return None
    return str(Path(str(source["source_path"])).resolve())


__all__ = [
    "SOURCE_PRECEDENCE", "SourcePlayer", "SourceScene", "apply_source_designs",
    "audit_visual_narration_alignment", "enforce_source_beat_scope", "player_for",
    "source_catalog", "source_scene_for", "source_scene_for_scene", "source_scene_url",
    "source_element_catalog", "suggest_source_scene",
]
