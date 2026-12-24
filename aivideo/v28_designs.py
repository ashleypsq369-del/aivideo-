"""Engine bridge for the complete v28 Studio template library.

The browser bundle remains the renderer and the generated manifest is the
contract used by Python.  A scene may opt into a v28 template with
``visual["template_id"]`` (``tpl`` and ``design_template`` are accepted
aliases).  The bridge supplies the scene's title, narration, code, examples,
and long-form teaching text without imposing a character limit.
"""

from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path
from typing import Any


MANIFEST_PATH = Path(__file__).with_name("designs_v28") / "studio_library.json"


def _load_manifest() -> dict[str, Any]:
    try:
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"count": 0, "templates": [], "groups": {}}


# Kept as an extension point for future migrations. The split-screen scene is
# now a first-class v28 template, so it must remain in the editable library.
_RETIRED_TEMPLATE_IDS: set[str] = set()
LIBRARY = _load_manifest()
LIBRARY["templates"] = [
    item for item in LIBRARY.get("templates", [])
    if str(item.get("id") or "") not in _RETIRED_TEMPLATE_IDS
]
LIBRARY["count"] = len(LIBRARY["templates"])
LIBRARY["groups"] = {
    group: sum(1 for item in LIBRARY["templates"] if item.get("group") == group)
    for group in dict.fromkeys(item.get("group", "") for item in LIBRARY["templates"])
}
TEMPLATES: list[dict[str, Any]] = list(LIBRARY["templates"])
TEMPLATE_BY_ID = {
    str(item["id"]): item for item in TEMPLATES if item.get("id")
}
TEMPLATE_IDS = frozenset(TEMPLATE_BY_ID)


def template_metadata(template_id: str | None) -> dict[str, Any] | None:
    return TEMPLATE_BY_ID.get(str(template_id)) if template_id else None


def validate_template_id(template_id: str | None) -> tuple[bool, str]:
    if not template_id:
        return False, "missing template_id"
    if str(template_id) not in TEMPLATE_BY_ID:
        return False, f"unknown v28 template_id: {template_id}"
    return True, "ok"


def requested_template_id(scene: Any) -> str | None:
    visual = getattr(scene, "visual", {}) or {}
    for key in ("template_id", "v28_template", "design_template", "tpl"):
        value = visual.get(key)
        if value:
            value = str(value)
            return "lv-concept" if value in _RETIRED_TEMPLATE_IDS else value
    # Older authored scenes store an explicit design selection as
    # ``design_lock``. Honour it when it names a registered v28 template;
    # native design locks continue through their existing renderer.
    locked = visual.get("design_lock")
    if locked and str(locked) in TEMPLATE_BY_ID:
        return str(locked)
    if locked and str(locked) in _RETIRED_TEMPLATE_IDS:
        return "lv-concept"
    return None


def resolve_scene_template(scene: Any) -> tuple[str | None, str]:
    """Resolve only explicit scene metadata; never guess at render time."""
    requested = requested_template_id(scene)
    if not requested:
        return None, "no explicit v28 template_id"
    valid, reason = validate_template_id(requested)
    return (requested, reason) if valid else (None, reason)


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]


def _text_values(scene: Any) -> list[str]:
    visual = getattr(scene, "visual", {}) or {}
    values: list[str] = []
    for candidate in (
        visual.get("items"),
        visual.get("steps"),
        visual.get("labels"),
        getattr(scene, "bullets", None),
        _sentences(getattr(scene, "narration", "") or ""),
    ):
        if isinstance(candidate, (list, tuple)):
            values.extend(str(item) for item in candidate if str(item).strip())
        elif candidate:
            values.append(str(candidate))
        if values:
            break
    return values


def _long_text(scene: Any) -> str:
    visual = getattr(scene, "visual", {}) or {}
    existing = visual.get("html") or visual.get("lesson_text")
    if existing:
        return str(existing)
    parts = []
    if getattr(scene, "narration", ""):
        parts.append(str(scene.narration))
    if getattr(scene, "bullets", None):
        parts.extend(str(item) for item in scene.bullets)
    if getattr(scene, "takeaway", ""):
        parts.append(str(scene.takeaway))
    return "\n".join(f"<p>{html.escape(part)}</p>" for part in parts if part.strip())


def template_data_for_scene(scene: Any, template_id: str | None = None) -> dict[str, Any]:
    """Return editable v28 fields populated from one lesson scene.

    Explicit ``visual["template_data"]`` values win.  Automatic bindings only
    fill fields that are present in the selected template, leaving its other
    defaults intact in the browser editor.
    """
    template_id = template_id or requested_template_id(scene)
    metadata = template_metadata(template_id)
    if not metadata:
        return {}
    visual = getattr(scene, "visual", {}) or {}
    data = dict(visual.get("template_data") or visual.get("template_data_overrides") or {})
    field_keys = {str(field.get("key")) for field in metadata.get("fields", [])}
    title = str(getattr(scene, "title", "") or "")
    narration = str(getattr(scene, "narration", "") or "")
    code = str(visual.get("code") or visual.get("source_code") or "")
    values = _text_values(scene)

    def put(key: str, value: Any) -> None:
        if key in field_keys and key not in data and value not in (None, "", []):
            data[key] = value

    for key in ("title", "heading", "page_title"):
        put(key, title)
    put("say", narration)
    put("html", _long_text(scene))
    put("code", code)
    put("src", code)
    put("fix", str(visual.get("fix_code") or visual.get("corrected_code") or ""))
    # A scene takeaway is an explanation, not program output. Only render an
    # output panel when the lesson supplies an observed/expected output field.
    put("out", str(visual.get("output") or ""))
    # Generic lesson lists can populate list-like fields, but ``parts`` is a
    # structured field (label | location | explanation).  Feeding a plain
    # narration list into it makes every VS Code callout repeat the same
    # sentence, so only accept explicitly structured parts/callouts here.
    for key in ("items", "steps", "cards", "lines", "leftLines", "rightLines"):
        put(key, values)
    explicit_parts = visual.get("parts") or visual.get("callouts")
    if explicit_parts:
        put("parts", explicit_parts)
    put("question", getattr(scene, "question", ""))
    put("options", list(getattr(scene, "options", []) or []))
    return data


def suggest_template(scene: Any) -> str | None:
    """Choose a grounded v28 template when the source names its visual form.

    This is intentionally conservative: it recognizes concrete subject
    signals such as grid, VS Code, a relative path, or a timed try-it task.
    It never selects a template from a vague teaching role alone.
    """
    explicit = requested_template_id(scene)
    if explicit in TEMPLATE_BY_ID:
        return explicit
    text = " ".join((str(getattr(scene, "title", "") or ""),
                     str(getattr(scene, "narration", "") or ""))).casefold()
    candidates = (
        (r"\b(?:css\s+)?grid\b|grid\s+tracks?|grid-template", "grid"),
        (r"\bvs\s*code\b|visual studio code|explorer\s+sidebar", "design-vscode"),
        (r"relative\s+path|folder\s+tree|file\s+path", "design-paths"),
        (r"pause\s+and\s+try|countdown|seconds\s+left|your\s+turn", "design-countdown"),
        (r"what\s+you\s+see.*what\s+is\s+really|left\s+side.*right\s+side", "design-split"),
    )
    for pattern, template_id in candidates:
        if re.search(pattern, text) and template_id in TEMPLATE_BY_ID:
            return template_id
    return None


def _browser_server_beats(narration: str) -> list[str]:
    """Split authored browser/server narration into matching visual phases.

    This adapter preserves the lesson's actual details. It must not add a
    sample URL, route, status code, response body, or local folder.
    """
    sentences = [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+|;\s*", str(narration or ""))
        if part.strip()
    ]
    beats: list[list[str]] = [[], [], [], []]
    for sentence in sentences:
        text = sentence.casefold()
        if re.search(r"\bserver\b.*\b(?:find|look|search|file|path|store)\b", text):
            index = 2
        elif re.search(
            r"\b(?:response|returns?|sends?\s+back|draws?|renders?|terminal|local\s+path)\b",
            text,
        ):
            index = 3
        elif re.search(
            r"\b(?:request|url|http|get|post)\b|address bar|browser.{0,40}server",
            text,
        ):
            index = 1
        else:
            index = 0
        beats[index].append(sentence)
    # Keep otherwise-unclassified sentences with the opening beat so no
    # manuscript wording is silently dropped.
    for index in range(1, len(beats)):
        if beats[index] and not re.search(
            r"\b(request|response|server|path|file|url|http|status|browser)\b",
            " ".join(beats[index]), re.I,
        ):
            beats[0].extend(beats[index])
            beats[index] = []
    return [" ".join(group) for group in beats]


def template_step_for_scene(
    scene: Any,
    template_id: str | None = None,
    data_overrides: dict[str, Any] | None = None,
) -> list[dict[str, Any]] | None:
    """Build the native ``tpl`` step for a v28-routed scene.

    ``template_id`` and ``data_overrides`` are also used by automatic
    content-aware routes.  This keeps those routes on the same editable v28
    contract as scenes that explicitly select a template.
    """
    if template_id in _RETIRED_TEMPLATE_IDS:
        template_id = "lv-concept"
    if template_id:
        valid, reason = validate_template_id(template_id)
        template_id = str(template_id) if valid else None
    else:
        template_id, reason = resolve_scene_template(scene)
    if not template_id:
        if requested_template_id(scene):
            raise ValueError(reason)
        return None
    narration = str(getattr(scene, "narration", "") or "")
    data = template_data_for_scene(scene, template_id)
    visual = getattr(scene, "visual", {}) or {}
    explicit_data = (
        visual.get("template_data")
        or visual.get("template_data_overrides")
        or {}
    )
    has_explicit_say = (
        "say" in explicit_data
        or (data_overrides is not None and "say" in data_overrides)
    )
    # Video layouts contain sample values for the Studio editor. Those samples
    # are not lesson evidence. A generated scene must provide its own example;
    # otherwise suppress optional example/output/fix panels instead of showing
    # a plausible-looking but unrelated default.
    if template_id.startswith("lv-"):
        # The Studio library ships with attractive sample text and snippets.
        # Those defaults are for editing the template, never evidence for a
        # generated lesson.  Clear every optional example slot unless the
        # current scene supplied its own value.
        for key in ("exh", "src", "out", "fix"):
            data.setdefault(key, "")
    if template_id == "browser-server":
        # Safe generic values keep a manually selected page from inheriting a
        # fictional site, route, response code, or terminal folder.
        for key, value in {
            "url": "Web address",
            "req": "HTTP request",
            "work": "Processes the request",
            "res": "HTTP response",
            "terminal": "",
            # Only show page content when the lesson actually supplies it.
            "page": [],
        }.items():
            data.setdefault(key, value)
        if not has_explicit_say:
            data["say"] = narration
    if data_overrides:
        # An empty override is meaningful: callers use it to suppress an
        # optional intro heading or clear an optional side panel.
        data.update({key: value for key, value in data_overrides.items()
                     if value is not None})
    # Keep the card's teaching purpose explicit in the visible page heading.
    # These prefixes also distinguish the evidence/fix sequence from an
    # ordinary explanation when learners skim the exported lesson.
    if template_id in {"lv-gp", "lv-dbg"}:
        title = str(data.get("title") or getattr(scene, "title", "")).strip()
        prefix = "Guided practice: " if template_id == "lv-gp" else "Debugging: "
        if title and not title.casefold().startswith(prefix.casefold()):
            data["title"] = prefix + title
        if template_id == "lv-dbg" and data.get("fix"):
            data["exh"] = "CORRECTED SOURCE"
    spoken = str(data.get("say") or narration)
    if (visual.get("closing_kind") in {"summary", "next_lesson"}
            and template_id in {"lv-intro", "lv-recap"}):
        visible_beats = len(re.findall(r"<p\b", str(data.get("html") or ""), re.I))
        spoken_beats = len([line for line in spoken.splitlines() if line.strip()])
        if visible_beats != spoken_beats:
            # A learner adapter can shorten or expand a closing narration
            # without changing the authored template paragraphs.  Preserve
            # every spoken word, but rebalance it across the visible beats so
            # the capture runtime never receives an invalid timeline.
            words = spoken.split()
            target = max(1, visible_beats)
            groups = []
            for index in range(target):
                start = (index * len(words)) // target
                end = ((index + 1) * len(words)) // target
                groups.append(" ".join(words[start:end]))
            spoken = "\n".join(groups)
            data["say"] = spoken
    return [{
        "tpl": template_id,
        "data": data,
        "say": spoken,
        # The browser timeline treats w as milliseconds. The old 190 ms per
        # word estimate let long scene narrations outlive their visible card.
        "w": max(1500, math.ceil(len(spoken.split()) * 1000 / 2.6) + 600),
    }]


__all__ = [
    "LIBRARY",
    "TEMPLATES",
    "TEMPLATE_IDS",
    "resolve_scene_template",
    "requested_template_id",
    "suggest_template",
    "template_data_for_scene",
    "template_metadata",
    "template_step_for_scene",
    "validate_template_id",
]
