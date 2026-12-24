"""Learn transferable visual grammar from registered HTML design players.

This is a small, deterministic design adapter, not an ML model. It reads the
source player's CSS and scene catalog, extracts style tokens, UI components,
and animation primitives, then passes those into newly composed scenes.
Source wording and DOM are never copied into a generated scene.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import re
from typing import Any


_HEX = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")
_MOTIFS = (
    "window", "browser", "editor", "terminal", "explorer", "diagram",
    "timeline", "callout", "caption", "workspace", "panel", "toolbar",
    "flow", "highlight", "screen", "card", "node", "arrow",
)


def _rgb(value: str) -> tuple[int, int, int]:
    raw = value.lstrip("#")
    if len(raw) == 3:
        raw = "".join(char * 2 for char in raw)
    return tuple(int(raw[index:index + 2], 16) for index in (0, 2, 4))


def _luminance(value: str) -> float:
    channels = [channel / 255 for channel in _rgb(value)]
    linear = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in channels]
    return .2126 * linear[0] + .7152 * linear[1] + .0722 * linear[2]


def _saturation(value: str) -> float:
    channels = [channel / 255 for channel in _rgb(value)]
    high, low = max(channels), min(channels)
    return 0.0 if high == 0 else (high - low) / high


def _expand(value: str) -> str:
    raw = value.lower()
    if len(raw) == 4:
        return "#" + "".join(char * 2 for char in raw[1:])
    return raw


@lru_cache(maxsize=12)
def _learn(path_string: str, mtime_ns: int, player: str) -> dict[str, Any]:
    path = Path(path_string)
    try:
        source = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return {"version": 1, "player": player, "available": False,
                "motifs": [], "tokens": {}, "reason": "design_source_unreadable"}

    # Only learn colors from CSS rules. Scanning the whole HTML also sees
    # example code, controls, and embedded data, which can make a gray UI
    # control win over the actual scene palette.
    style_blocks = re.findall(r"<style\b[^>]*>(.*?)</style\s*>", source, re.I | re.S)
    stylesheet = "\n".join(style_blocks)
    declarations = re.findall(r"([\w-]+)\s*:\s*([^;{}]+)", stylesheet)
    backgrounds: list[str] = []
    foregrounds: list[str] = []
    accents: list[str] = []
    for property_name, value in declarations:
        extracted = [_expand(color) for color in _HEX.findall(value)]
        if property_name.casefold() in {"background", "background-color"}:
            backgrounds.extend(extracted)
        elif property_name.casefold() == "color":
            foregrounds.extend(extracted)
        accents.extend(color for color in extracted if _saturation(color) >= .45)
    colors = Counter(backgrounds + foregrounds)
    accent_counts = Counter(accents)
    non_neutral = [color for color, _ in accent_counts.most_common()
                   if .08 <= _luminance(color) <= .88]
    dark_surfaces = [color for color, _ in Counter(backgrounds).most_common()
                     if .008 <= _luminance(color) <= .10]
    accent = non_neutral[0] if non_neutral else "#ffad19"
    accent2 = next((color for color in non_neutral[1:] if color != accent), "#35d18a")
    dark_bg = dark_surfaces[0] if dark_surfaces else "#0b1420"
    dark_panel = next((color for color in dark_surfaces if color != dark_bg), "#11243a")
    scene_backgrounds: list[str] = []
    scene_background_rules: list[tuple[int, str]] = []
    semantic_accents: list[str] = []
    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", stylesheet, re.S):
        declarations = re.findall(r"([\w-]+)\s*:\s*([^;]+)", body)
        if re.search(r"stage|canvas|desktop|screen|workspace|scene|#fit", selector, re.I):
            score = 1
            if re.search(r"#screen|\.screen|\.desktop|\.stage|#fit", selector, re.I):
                score += 3
            for prop, value in declarations:
                if prop.casefold() in {"background", "background-color"}:
                    colors_in_rule = [_expand(color) for color in _HEX.findall(value)]
                    scene_backgrounds.extend(colors_in_rule)
                    if value.strip() and len(value.strip()) <= 360:
                        scene_background_rules.append((score, value.strip()))
        if re.search(r"\.hl|\.highlight|\.focus|\.active|\.tag|\.callout", selector, re.I):
            for prop, value in declarations:
                if prop.casefold() in {"background", "background-color", "outline", "border", "border-color", "color"}:
                    semantic_accents.extend(
                        _expand(color) for color in _HEX.findall(value)
                        if _saturation(_expand(color)) >= .45
                    )
    scene_bg = Counter(scene_backgrounds).most_common(1)[0][0] if scene_backgrounds else dark_bg
    scene_background = max(scene_background_rules, key=lambda item: item[0])[1] if scene_background_rules else ""
    # In scene players the real emphasis color is often defined in .hl/.tag
    # rules, while background gradients contain several saturated blues.
    # Prefer semantic emphasis rules so the generated scene inherits the
    # actual teaching highlight instead of mistaking the desktop wallpaper
    # for an accent.
    if semantic_accents:
        accent = Counter(semantic_accents).most_common(1)[0][0]
    motifs = [name for name in _MOTIFS
              if re.search(rf"(?:[.#_-]|\b){re.escape(name)}(?:[\w-]*\b|\s*\{{)", source, re.I)]
    keyframes = list(dict.fromkeys(re.findall(r"@keyframes\s+([\w-]+)", source, re.I)))[:12]
    radii = Counter(re.findall(r"border-radius\s*:\s*([^;{{}}]+)", source, re.I))
    radius = radii.most_common(1)[0][0].strip() if radii else "16px"
    # v68 primarily uses transition shorthand, while newer reusable layouts
    # may use explicit duration properties. Read both so authoring inherits
    # the source reveal tempo instead of falling back to a guessed duration.
    duration_text = "\n".join(re.findall(
        r"(?:transition|animation)\s*:\s*([^;{}]+)", stylesheet, re.I
    ))
    duration_text += "\n" + "\n".join(re.findall(
        r"(?:animation-duration|transition-duration)\s*:\s*([^;{}]+)",
        stylesheet, re.I,
    ))
    durations = [float(value) for value in re.findall(
        r"([\d.]+)s\b", duration_text, re.I
    )]
    reveal_ms = max(280, min(900, int((sorted(durations)[len(durations) // 2]
                                       if durations else .56) * 1000)))
    fonts = list(dict.fromkeys(re.findall(
        r"font-family\s*:\s*([^;{{}}]+)", source, re.I
    )))[:8]
    component_patterns = {
        "app_window": r"\.win\b|class=['\"][^'\"]*\bwin\b",
        "window_titlebar": r"\.tb\b|class=['\"][^'\"]*\btb\b",
        "editor_surface": r"\.ed\b|\.editor\b|id=['\"][^'\"]*(?:editor|code)\w*['\"]",
        "terminal_surface": r"\.term\b|\.terminal\b|id=['\"][^'\"]*term\w*['\"]",
        "browser_surface": r"\.browser\b|\.nav\b|\.addr\b",
        "file_explorer": r"\.side\b|\.tree\b|\.file-row\b|\.it\b",
        "diagram_svg": r"<svg\b|<path\b",
        "highlight_reveal": r"\.on\b|\.rv\b|\.highlight\b|\.hot\b",
        "caption_anchor": r"#say\b|\.cap\b|#scene-caption\b",
    }
    component_counts = {
        name: len(re.findall(pattern, source, re.I))
        for name, pattern in component_patterns.items()
    }
    animation_primitives = {
        "timeline_actions": len(re.findall(r"\bA\s*\(", source)),
        "phrase_anchors": len(re.findall(r"\bq\s*\(", source)),
        "typewriter_actions": len(re.findall(r"\bTy\s*\(", source)),
        "scene_ids": len(set(re.findall(r"\bL\d{3}-S\d{2}\b", source))),
        "keyframe_animations": len(keyframes),
    }
    return {
        "version": 1,
        "player": player,
        "available": True,
        "source_path": str(path),
        "motifs": motifs,
        "motion_names": keyframes,
        "components": component_counts,
        "animation_primitives": animation_primitives,
        "motion_model": "normalized scene timeline with optional narration phrase anchors",
        "tokens": {
            "dark_bg": dark_bg,
            "dark_panel": dark_panel,
            "scene_bg": scene_bg,
            "scene_background": scene_background,
            "accent": accent,
            "accent2": accent2,
            "radius": radius,
            "reveal_ms": reveal_ms,
            "font_families": fonts,
        },
        "transfer_policy": "style_and_layout_rules_only_no_source_text_or_dom_copy",
    }


def learn_design_grammar(path: str | Path | None, player: str) -> dict[str, Any]:
    """Extract reusable style and motion rules from a registered design file."""
    if not path:
        return {"version": 1, "player": player, "available": False,
                "motifs": [], "tokens": {}, "reason": "no_reference_design_file"}
    source = Path(path)
    try:
        stamp = source.stat().st_mtime_ns
    except OSError:
        stamp = 0
    edit_filename = {
        "v68": "v68_scene_edits.json",
        "general_subject_v26": "general_subject_v26_edits.json",
        "general_basic_v26": "general_basic_v26_edits.json",
        "general_v26.1": "general_subject_v26_edits.json",
    }.get(player)
    if edit_filename:
        edit_path = Path(__file__).resolve().parents[1] / "visual_library" / "custom_designs" / "edits" / edit_filename
        try:
            stamp += edit_path.stat().st_mtime_ns
        except OSError:
            pass
    return _learn(str(source.resolve()), stamp, str(player))


def _library_edits(player: str) -> dict[str, Any]:
    filename = {
        "v68": "v68_scene_edits.json",
        "general_subject_v26": "general_subject_v26_edits.json",
        "general_basic_v26": "general_basic_v26_edits.json",
        "general_v26.1": "general_subject_v26_edits.json",
    }.get(player)
    if not filename:
        return {}
    path = Path(__file__).resolve().parents[1] / "visual_library" / "custom_designs" / "edits" / filename
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


@lru_cache(maxsize=64)
def _learn_scene_profile(path_string: str, mtime_ns: int, player: str,
                         scene_id: str) -> dict[str, Any]:
    """Inspect one scene's actual renderer record and template structure.

    Static inspection is intentionally used during planning so selecting an
    archetype does not launch a browser for every lesson scene. v68 scene app
    lists and the general player's renderer/type registry provide the original
    component and motion grammar without copying its lesson text.
    """
    path = Path(path_string)
    profile: dict[str, Any] = {
        "available": False, "player": player, "scene_id": scene_id,
        "surfaces": [], "components": {}, "element_count": 0,
        "motion_steps": 0, "reason": "scene_record_not_found",
    }
    is_general = player in {"general_subject_v26", "general_basic_v26", "general_v26.1"}
    if player not in {"v68", "v41"} and not is_general:
        profile["reason"] = "player_does_not_expose_scene_dom_api"
        return profile
    try:
        source = path.read_text(encoding="utf-8", errors="replace")
        if is_general:
            import json
            marker = "const DATA="
            start = source.find(marker)
            if start < 0:
                profile["reason"] = "general_scene_data_not_found"
                return profile
            start += len(marker)
            records, _ = json.JSONDecoder().raw_decode(source[start:])
            entry = next((item for item in records
                          if str(item.get("id") or "").upper() == scene_id.upper()), None)
            if entry is None:
                entry = next((item for item in _library_edits(player).get("added", [])
                              if isinstance(item, dict)
                              and str(item.get("id") or "").upper() == scene_id.upper()), None)
            if entry is None:
                profile["reason"] = "scene_id_not_in_general_data"
                return profile
            edits = _library_edits(player).get("edits", {})
            edit = edits.get(scene_id, {}) if isinstance(edits, dict) else {}
            scene_type = str(entry.get("type") or edit.get("type") or "")
            renderer = {
                "title": "title", "objectives": "objectives", "build": "build",
                "demo": "demo", "independent": "independent", "recap": "recap",
                "next": "next", "dbg_repro": "dbg_repro",
                "dbg_inspect": "dbg_inspect", "dbg_fix": "dbg_fix",
            }.get(scene_type, "gp" if scene_type.startswith("gp_") else scene_type)
            match = re.search(rf"(?:R\.{re.escape(renderer)}|const\s+{re.escape(renderer)})\s*=.*?(?=\nR\.|\nconst\s+[A-Z][A-Za-z0-9_]*\s*=|\Z)", source, re.S)
            renderer_source = match.group(0) if match else ""
            combined = " ".join((scene_type, str(entry.get("title") or ""),
                                 str(entry.get("subj") or ""),
                                 str(entry.get("ill") or ""), renderer_source)).casefold()
            app_patterns = {
                "browser": r"browser|address|url|request|response|brw\(|browsermain",
                "editor": r"vscode|editor|mainw\(|code|\.ed\b",
                "terminal": r"terminal|console|shell|prompt|tool\(|\.term\b",
                "file_explorer": r"explorer|folder|directory|files|fxw\(",
                "diagram": r"diagram|svg|arrow|connector|node|flow|network|model",
                "document": r"notes\(|recap|objectives|\bnotes\b",
                "data_visual": r"chart|plot|graph|axis|series|data-point",
                "question": r"question|quiz|answer|choice|countdown|timer|challenge|practise|task",
            }
            surfaces = [name for name, pattern in app_patterns.items()
                        if re.search(pattern, combined)]
            component_counts = Counter(re.findall(
                r"\b(MAINW|TOOL|NOTES|FXW|DBGMAIN|BRW|win|timeline|focusSteps|codeSteps|rv|A)\s*\(?",
                renderer_source,
            ))
            tags = Counter(tag.casefold() for tag in re.findall(r"<([a-z][a-z0-9]*)\b", renderer_source, re.I))
            profile.update({
                "available": bool(renderer_source), "surfaces": surfaces,
                "components": dict(component_counts),
                "element_count": len(tags), "tag_counts": dict(tags),
                "motion_steps": len(re.findall(r"\b(?:A|rv|Ty|q)\s*\(", renderer_source)),
                "scene_type": scene_type, "renderer": renderer,
                "application_surfaces": sorted(set(re.findall(r"data-app=['\"]([^'\"]+)", renderer_source))),
                "illustration_brief_present": bool(str(entry.get("ill") or edit.get("content") or "").strip()),
                "subject_editing_rule_present": bool(str(entry.get("subj") or "").strip()),
                "content_policy": "structure_and_editing_rules_only_no_source_words",
                "reason": None if renderer_source else "renderer_template_not_recognized",
            })
            return profile
        scene_match = re.search(
            rf"SC\.push\(\{{id\s*:\s*['\"]{re.escape(scene_id)}['\"]",
            source,
        )
        if not scene_match:
            scene_match = re.search(rf"['\"]{re.escape(scene_id)}['\"]", source)
        if not scene_match:
            added = next((item for item in _library_edits(player).get("added", [])
                          if isinstance(item, dict)
                          and str(item.get("id") or "").upper() == scene_id.upper()), None)
            if added is None:
                profile["reason"] = "scene_id_not_in_source_html_or_added_design_library"
                return profile
            edit = _library_edits(player).get("edits", {}).get(scene_id, {})
            scene_type = str(edit.get("type") or "board")
            content = str(edit.get("content") or "")
            apps = {"terminal": ["term"], "editor": ["code"],
                    "browser": ["browser"], "files": ["files"]}.get(scene_type, [])
            profile.update({
                "available": True, "surfaces": [
                    {"code": "editor", "term": "terminal", "files": "file_explorer"}.get(item, item)
                    for item in apps
                ],
                "components": {"custom_screen": 1, "motion_step": len(content.splitlines())},
                "element_count": len(content.splitlines()), "motion_steps": len(content.splitlines()),
                "scene_type": scene_type, "application_surfaces": apps,
                "illustration_brief_present": bool(content),
                "content_policy": "user_added_screen_structure_only_no_custom_text_copied",
                "reason": None,
            })
            return profile
        scene_pos = scene_match.start()
        next_scene = re.search(r"\bSC\.push\(\{id:", source[scene_pos + len(scene_id):])
        block_end = (scene_pos + len(scene_id) + next_scene.start()) if next_scene else min(len(source), scene_pos + 8000)
        scene_block = source[scene_pos:block_end]
        apps_match = re.search(r"\bapps\s*:\s*\[([^\]]*)\]", scene_block)
        apps = re.findall(r"['\"]([a-z_-]+)['\"]", apps_match.group(1)) if apps_match else []
        normalized_apps = {"code": "editor", "term": "terminal", "files": "file_explorer",
                           "browser": "browser", "network": "diagram", "diagram": "diagram"}
        surfaces = sorted({normalized_apps[item] for item in apps if item in normalized_apps})
        if not surfaces:
            title_match = re.search(r"name\s*:\s*(['\"])(.*?)\1", scene_block, re.S)
            name = title_match.group(2).casefold() if title_match else ""
            text = scene_block.casefold()
            patterns = {
                "browser": r"browser|request|response|url|http",
                "editor": r"editor|code|vscode|html|css|javascript",
                "terminal": r"terminal|command|shell|console",
                "file_explorer": r"folder|file|directory|explorer|path",
                "diagram": r"diagram|flow|network|model|relationship",
                "question": r"question|quiz|answer|countdown|timer|challenge",
            }
            surfaces = [key for key, pattern in patterns.items()
                        if re.search(pattern, name + " " + text)]
        motion_steps = len(re.findall(r"\b(?:A|Ty|q)\s*\(", scene_block))
        component_counts = Counter({"app_surface": len(apps),
                                    "motion_step": motion_steps,
                                    "phrase_anchor": len(re.findall(r"\bq\s*\(", scene_block)),
                                    "typewriter": len(re.findall(r"\bTy\s*\(", scene_block))})
        profile.update({
            "available": True, "surfaces": surfaces,
            "components": dict(component_counts), "element_count": len(apps),
            "application_surfaces": apps, "motion_steps": motion_steps,
            "reason": None,
            "content_policy": "scene_component_and_motion_structure_only_no_source_words",
        })
    except Exception as error:
        profile["reason"] = f"scene_profile_read_failed:{type(error).__name__}:{str(error)[:180]}"
    return profile


def learn_scene_profile(path: str | Path | None, player: str,
                        scene_id: str) -> dict[str, Any]:
    """Read the real DOM component profile for one selected design scene."""
    if not path:
        return {"available": False, "player": player, "scene_id": scene_id,
                "surfaces": [], "components": {}, "reason": "no_reference_design_file"}
    source = Path(path)
    try:
        stamp = source.stat().st_mtime_ns
    except OSError:
        stamp = 0
    edit_filename = {
        "v68": "v68_scene_edits.json",
        "general_subject_v26": "general_subject_v26_edits.json",
        "general_basic_v26": "general_basic_v26_edits.json",
        "general_v26.1": "general_subject_v26_edits.json",
    }.get(player)
    if edit_filename:
        edit_path = Path(__file__).resolve().parents[1] / "visual_library" / "custom_designs" / "edits" / edit_filename
        try:
            stamp += edit_path.stat().st_mtime_ns
        except OSError:
            pass
    return _learn_scene_profile(str(source.resolve()), stamp, str(player), str(scene_id))


def authoring_theme_tokens(grammar: dict[str, Any]) -> dict[str, str]:
    """Create accessible dark/light authoring tokens from learned accents."""
    tokens = grammar.get("tokens") or {}
    accent = str(tokens.get("accent") or "#ffad19")
    accent2 = str(tokens.get("accent2") or "#35d18a")
    dark_bg = str(tokens.get("dark_bg") or "#0b1420")
    dark_panel = str(tokens.get("dark_panel") or "#11243a")
    def accessible_light(value: str) -> str:
        rgb = list(_rgb(value))
        background = "#f4f7fa"
        while _contrast(value, background) < 4.5 and max(rgb) > 0:
            rgb = [round(channel * .82) for channel in rgb]
            value = "#" + "".join(f"{channel:02x}" for channel in rgb)
        return value

    light_accent, light_accent2 = accessible_light(accent), accessible_light(accent2)
    # Keep text contrast predictable while transferring the source palette.
    return {
        "dark_bg": dark_bg,
        "dark_panel": dark_panel,
        "scene_bg": str(tokens.get("scene_bg") or dark_bg),
        "scene_background": str(tokens.get("scene_background") or ""),
        "dark_scene_bg": str(tokens.get("scene_bg") or dark_bg),
        "dark_ink": "#f5f8fc",
        "dark_muted": "#ced9e5",
        "dark_accent": accent,
        "dark_accent2": accent2,
        "light_bg": "#f4f7fa",
        "light_panel": "#ffffff",
        "light_scene_bg": "#dcecf6",
        "light_ink": "#142237",
        "light_muted": "#40556b",
        "light_accent": light_accent,
        "light_accent2": light_accent2,
        "radius": str(tokens.get("radius") or "16px"),
        "reveal_ms": f"{int(tokens.get('reveal_ms') or 560)}ms",
    }


def _contrast(first: str, second: str) -> float:
    high, low = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (high + .05) / (low + .05)


__all__ = ["learn_design_grammar", "learn_scene_profile", "authoring_theme_tokens"]
