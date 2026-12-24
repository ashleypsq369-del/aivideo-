"""Import safe per-scene edits exported by the v124 visual canvas.

The canvas export is a design patch, not a prompt or lesson plan.  Applying it
preserves the selected source scene and layers authored geometry/style edits
over it.  Text content can still be rebound by the normal lesson edit plan.
"""
from __future__ import annotations

from copy import deepcopy
import json
import os
from pathlib import Path
import re
from typing import Any
from functools import lru_cache

from bs4 import BeautifulSoup

_STYLE_PROPS = {
    "color", "background", "background-color", "border", "border-color",
    "border-style", "border-width", "border-radius", "font", "font-family",
    "font-size", "font-weight", "font-style", "line-height", "letter-spacing",
    "text-align", "text-decoration", "box-shadow", "padding", "margin",
    "width", "height", "min-width", "min-height", "max-width", "max-height",
    "position", "left", "right", "top", "bottom", "z-index", "opacity",
    "translate", "transform", "display", "align-items", "justify-content",
    "gap", "overflow", "white-space", "fill", "stroke", "stroke-width",
    "visibility",
}
_SAFE_ID = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,80}$")


@lru_cache(maxsize=4)
def _read_export(path: str, modified_ns: int) -> dict[str, Any]:
    del modified_ns
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("cmds", {}), dict):
        raise ValueError("Canvas export must contain a per-scene 'cmds' object")
    return data


def load_canvas_export(path: str | Path | None = None) -> dict[str, Any] | None:
    """Read the v124 `Save template` JSON. Returns None when not configured."""
    raw_path = str(path or os.environ.get("AIVIDEO_CANVAS_EDITS_FILE", "")).strip()
    if not raw_path:
        return None
    target = Path(raw_path).expanduser().resolve()
    stat = target.stat()
    return _read_export(str(target), stat.st_mtime_ns)


def _style(node, updates: dict[str, Any]) -> None:
    current = {}
    for part in str(node.get("style", "")).split(";"):
        if ":" in part:
            key, value = part.split(":", 1)
            current[key.strip().lower()] = value.strip()
    for key, value in updates.items():
        key = str(key).lower().strip()
        value = str(value).strip()
        if key not in _STYLE_PROPS or not value or re.search(r"url\s*\(|expression\s*\(|javascript:|@import", value, re.I):
            raise ValueError(f"Unsafe or unsupported canvas style: {key}")
        current[key] = value
    node["style"] = ";".join(f"{key}:{value}" for key, value in current.items())


def _new_element(soup: BeautifulSoup, command: dict[str, Any]):
    kind = str(command.get("type", "text")).lower()
    key = str(command.get("id", ""))
    if not _SAFE_ID.fullmatch(key):
        raise ValueError("Canvas added element has an invalid ID")
    if soup.find(id=key):
        raise ValueError(f"Canvas element ID already exists: {key}")
    if kind == "window":
        node = soup.new_tag("section", id=key)
        node["class"] = ["win", "on"]
        title = soup.new_tag("div", **{"class": "tb"})
        title.string = str(command.get("title", "Window"))[:120]
        body = soup.new_tag("div", **{"class": "mid"})
        body.string = str(command.get("text", command.get("html", "")))[:2000]
        node.extend([title, body])
    else:
        node = soup.new_tag("div", id=key)
        text = str(command.get("text", ""))[:2000]
        if kind == "circle":
            node.string = text
            _style(node, {"border-radius": "50%", "border": "3px solid #ffb020"})
        elif kind == "arrow":
            node.string = text or "➜"
            _style(node, {"font-size": "56px", "color": "#ffb020"})
        elif kind == "box":
            node.string = text
            _style(node, {"border": "3px solid #ffb020", "border-radius": "8px"})
        elif kind in {"text", "button"}:
            node.string = text
            if kind == "button":
                _style(node, {"padding": "10px 22px", "border-radius": "6px", "background": "#0e639c"})
        elif kind == "icon":
            node.string = str(command.get("icon", text))[:100]
        else:
            raise ValueError(f"Unsupported canvas element type: {kind}")
    node["data-canvas-authored"] = "true"
    initial = dict(command.get("style") or {})
    for key, prop in (("x", "left"), ("y", "top"), ("w", "width"), ("h", "height")):
        if key in command:
            initial[prop] = f"{command[key]}px"
    _style(node, initial)
    if "x" in command or "y" in command:
        node["style"] += ";position:absolute"
    return node


def apply_canvas_export(template: dict[str, Any], export: dict[str, Any],
                        *, scene_id: str | None = None) -> dict[str, Any]:
    """Apply the canvas edits for a source scene to a fresh template copy."""
    sid = scene_id or str(template.get("scene_id") or "")
    commands = export.get("cmds", {}).get(sid, [])
    if not commands:
        return template
    if not isinstance(commands, list) or len(commands) > 500:
        raise ValueError(f"Invalid or oversized canvas command list for {sid}")
    result = deepcopy(template)
    soup = BeautifulSoup(str(result.get("html_template", "")), "html.parser")
    for command in commands:
        if not isinstance(command, dict):
            raise ValueError("Canvas commands must be objects")
        op = command.get("op")
        if op == "scene":
            continue
        if op == "add":
            soup.append(_new_element(soup, command))
            continue
        target = str(command.get("target", ""))
        if not target or len(target) > 240 or re.search(r"[{};]", target):
            raise ValueError("Canvas command has an invalid selector")
        try:
            nodes = soup.select(target)
        except Exception as exc:
            raise ValueError("Canvas command selector could not be parsed") from exc
        if len(nodes) != 1:
            raise ValueError(f"Canvas selector must match exactly one element: {target}")
        node = nodes[0]
        if op == "remove":
            node.decompose()
        elif op == "hide":
            _style(node, {"visibility": "hidden"})
        elif op == "show":
            _style(node, {"visibility": "visible", "opacity": "1"})
        elif op == "set":
            if "text" in command:
                node.clear()
                node.string = str(command["text"])[:10000]
            if "html" in command:
                frag = BeautifulSoup(str(command["html"])[:20000], "html.parser")
                for unsafe in frag.find_all(["script", "iframe", "object", "embed", "link", "base", "form"]):
                    unsafe.decompose()
                for tag in frag.find_all(True):
                    for attr in list(tag.attrs):
                        val = str(tag[attr])
                        if attr.lower().startswith("on") or attr in {"srcdoc", "action", "formaction"}:
                            del tag[attr]
                        elif attr in {"src", "href", "xlink:href"} and not val.startswith(("data:image/", "#")):
                            del tag[attr]
                        elif attr == "style":
                            _style(tag, {})
                            if re.search(r"url\s*\(|expression\s*\(|@import", val, re.I):
                                del tag["style"]
                node.clear()
                for child in list(frag.contents):
                    node.append(child)
            if "color" in command:
                _style(node, {"color": command["color"]})
            if "background" in command:
                _style(node, {"background": command["background"]})
            updates = dict(command.get("style") or {})
            for key, field in (("x", "left"), ("y", "top"), ("w", "width"), ("h", "height")):
                if key in command:
                    updates[field] = f"{command[key]}px"
            _style(node, updates)
            if "x" in command or "y" in command:
                _style(node, {"position": "absolute"})
        else:
            raise ValueError(f"Unsupported canvas command operation: {op}")
    result["html_template"] = str(soup)
    result["canvas_edit_source"] = "v124_canvas"
    result["canvas_edit_count"] = len(commands)
    return result
