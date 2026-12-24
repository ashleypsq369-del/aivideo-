"""Source-grounded HTML/SVG scene authoring compiler.

The normal v28/v68 renderers remain authoritative when a scene already has a
registered or supplied design. This compiler fills the missing-design case:
it turns a validated presentation contract into a self-contained HTML/SVG
scene with stable element IDs, a small safe manipulation API, and an explicit
animation timeline.

It is deterministic. It may choose a layout from source evidence, but it
never invents a number, label, code line, icon, or result.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import base64
from functools import lru_cache
import hashlib
import html
import json
import math
from pathlib import Path
import re
import shutil
from typing import Any
from zipfile import ZipFile

from .adaptive_presentation import (
    _scene_text,
    _sentences,
    compile_visual_contract,
)


_SAFE_ID = re.compile(r"[^a-z0-9_-]+", re.I)
_PALETTES = {
    "v41_blue": {
        "dark": {"bg":"#0b1420","panel":"#11243a","panel2":"#174978","ink":"#f5f8fc","muted":"#ced9e5","accent":"#ffad19","accent2":"#35d18a","line":"#3977a5","focus":"#ffad19"},
        "light": {"bg":"#f2f7fb","panel":"#ffffff","panel2":"#e4f0f9","ink":"#142237","muted":"#40556b","accent":"#985000","accent2":"#13724f","line":"#7397b5","focus":"#8a4800"},
    },
    "warm": {
        "dark": {"bg":"#1b120e","panel":"#2b1c14","panel2":"#49301e","ink":"#fff6e9","muted":"#e3cdb1","accent":"#ffb54d","accent2":"#ff8066","line":"#8b6341","focus":"#ffd078"},
        "light": {"bg":"#fff8ef","panel":"#ffffff","panel2":"#f7e9d6","ink":"#332216","muted":"#66513e","accent":"#8b4a00","accent2":"#a33e29","line":"#bc9a75","focus":"#7b3e00"},
    },
    "forest": {
        "dark": {"bg":"#0d1b17","panel":"#142a23","panel2":"#1d4033","ink":"#f2fbf5","muted":"#c1d9cc","accent":"#48dbad","accent2":"#f5c565","line":"#39745c","focus":"#65e5b9"},
        "light": {"bg":"#f1f8f3","panel":"#ffffff","panel2":"#e2f0e6","ink":"#172a20","muted":"#466151","accent":"#087450","accent2":"#885400","line":"#84aa91","focus":"#075f42"},
    },
    "violet": {
        "dark": {"bg":"#151125","panel":"#211b38","panel2":"#352956","ink":"#f8f4ff","muted":"#d0c8e6","accent":"#c7a4ff","accent2":"#73d8de","line":"#66518d","focus":"#e0c5ff"},
        "light": {"bg":"#f7f3fc","panel":"#ffffff","panel2":"#ece4f7","ink":"#271d3c","muted":"#574a70","accent":"#68439b","accent2":"#087280","line":"#a898c2","focus":"#55347f"},
    },
    "paper": {
        "dark": {"bg":"#17191b","panel":"#222629","panel2":"#343b3f","ink":"#f5f4ef","muted":"#cecfca","accent":"#f3d36b","accent2":"#a7d8c2","line":"#727a7c","focus":"#ffe38b"},
        "light": {"bg":"#f7f6f0","panel":"#ffffff","panel2":"#edeee8","ink":"#202526","muted":"#50595a","accent":"#775500","accent2":"#216b50","line":"#a4aaa5","focus":"#644700"},
    },
}

_AUTHORING_VENDOR_FILES = (
    "rough.js", "anime.umd.min.js", "caveat-latin-400-normal.woff2",
    "kalam-latin-400-normal.woff2", "ROUGHJS-LICENSE.txt",
    "ANIMEJS-LICENSE.md", "CAVEAT-OFL-1.1.txt", "KALAM-OFL-1.1.txt",
    "TWEMOJI-ATTRIBUTION.txt", "TWEMOJI-LICENSE-CC-BY-4.0.txt",
)


def _copy_authoring_vendor(target_dir: Path) -> None:
    """Copy the small local render runtime once per job, never from a CDN."""
    asset_root = Path(__file__).resolve().parents[1] / "visual_library" / "authoring_vendor"
    vendor_dir = target_dir / "vendor"
    vendor_dir.mkdir(parents=True, exist_ok=True)
    for filename in _AUTHORING_VENDOR_FILES:
        source = asset_root / filename
        if not source.is_file():
            raise FileNotFoundError(f"Required local authoring asset is missing: {source}")
        destination = vendor_dir / filename
        if not destination.is_file() or destination.stat().st_size != source.stat().st_size:
            shutil.copyfile(source, destination)


def _palette_css(name: str, grammar: dict[str, Any] | None = None) -> str:
    if name == "adaptive":
        understanding = ((grammar or {}).get("understanding") or {})
        subject = str(understanding.get("subject") or "").casefold()
        if any(term in subject for term in ("biology", "health", "medicine", "environment", "ecology")):
            name = "forest"
        elif any(term in subject for term in ("mathematics", "math", "physics", "chemistry", "engineering")):
            name = "violet"
        elif any(term in subject for term in ("history", "literature", "geography", "civics", "media")):
            name = "warm"
        else:
            name = "library"
    if name == "library" and grammar and grammar.get("available"):
        from .design_grammar import authoring_theme_tokens
        tokens = authoring_theme_tokens(grammar)
        selected = {
            "dark": {
                "bg": tokens["dark_bg"], "panel": tokens["dark_panel"],
                "panel2": tokens["scene_bg"], "ink": tokens["dark_ink"],
                "muted": tokens["dark_muted"], "accent": tokens["dark_accent"],
                "accent2": tokens["dark_accent2"], "line": "#49627b",
                "focus": tokens["dark_accent"],
            },
            "light": {
                "bg": tokens["light_bg"], "panel": tokens["light_panel"],
                "panel2": tokens["light_scene_bg"], "ink": tokens["light_ink"],
                "muted": tokens["light_muted"], "accent": tokens["light_accent"],
                "accent2": tokens["light_accent2"], "line": "#aab7c5",
                "focus": tokens["light_accent"],
            },
        }
    else:
        selected = _PALETTES.get(name, _PALETTES["v41_blue"])
    def declarations(values: dict[str, str]) -> str:
        return ";".join(f"--{key}:{value}" for key, value in values.items())
    dark = declarations(selected["dark"])
    light = declarations(selected["light"])
    return (
        f":root{{{dark}}}"
        f":root[data-theme=\"light\"]{{{light}}}"
        f"@media(prefers-color-scheme:light){{:root[data-theme=\"auto\"]{{{light}}}}}"
    )


@dataclass(frozen=True)
class AuthoringResult:
    scene_id: str
    mode: str
    route: str
    html_path: str | None
    stable_ids: tuple[str, ...]
    timeline: tuple[dict[str, Any], ...]
    source_terms: tuple[str, ...]
    warnings: tuple[str, ...]
    errors: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        for key in ("stable_ids", "timeline", "source_terms", "warnings", "errors"):
            data[key] = list(data[key])
        return data


def _slug(value: Any, fallback: str = "scene") -> str:
    value = _SAFE_ID.sub("-", str(value or "").strip().casefold()).strip("-_")
    return (value or fallback)[:48]


def stable_scene_id(lesson_id: str, scene_number: int, title: str) -> str:
    digest = hashlib.sha1(
        f"{lesson_id}|{scene_number}|{title}".encode("utf-8")
    ).hexdigest()[:10]
    return f"scene-{_slug(lesson_id, 'lesson')}-{int(scene_number):03d}-{digest}"


def stable_element_id(scene_id: str, role: str, value: Any = "") -> str:
    digest = hashlib.sha1(
        f"{scene_id}|{role}|{value}".encode("utf-8")
    ).hexdigest()[:8]
    return f"{scene_id}-{_slug(role, 'element')}-{digest}"


def _esc(value: Any) -> str:
    return html.escape(str(value or ""), quote=True)


@lru_cache(maxsize=256)
def _inline_subject_icon(name: str, tint: str = "#75dce8") -> str:
    """Return a recolored, self-contained PNG icon from the local icon packs."""
    if not name:
        return ""
    try:
        if name.startswith("emoji/"):
            from .visual_assets import illustration_data_uri
            return illustration_data_uri(name)
        from io import BytesIO
        from PIL import Image
        from .composition import ICON_PACKS, icon_names

        if name not in icon_names():
            return ""
        prefix, _, entry = name.rpartition("/")
        archive = ICON_PACKS[prefix + "/" if prefix else ""]
        with ZipFile(archive) as pack:
            image = Image.open(BytesIO(pack.read(entry + ".png"))).convert("RGBA")
        gray = image.convert("L")
        width, height = gray.size
        corner_values = [
            gray.getpixel(point) for point in
            ((0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1))
        ]
        dark_background = sum(corner_values) / len(corner_values) < 127
        alpha = image.getchannel("A")
        if alpha.getextrema() == (255, 255):
            alpha = gray.point(lambda value: value if dark_background else 255 - value)
        if not alpha.getbbox():
            return ""
        tint_value = str(tint or "#75dce8").lstrip("#")
        if len(tint_value) == 3:
            tint_value = "".join(char * 2 for char in tint_value)
        rgb = tuple(int(tint_value[index:index + 2], 16) for index in (0, 2, 4))
        color_layer = Image.new("RGBA", image.size, (*rgb, 0))
        color_layer.putalpha(alpha)
        output = BytesIO()
        color_layer.save(output, format="PNG", optimize=True)
        encoded = base64.b64encode(output.getvalue()).decode("ascii")
        return f"data:image/png;base64,{encoded}"
    except Exception:
        return ""


def _source_labels(scene: Any, route: str) -> list[str]:
    visual = getattr(scene, "visual", {}) or {}
    candidates: list[Any] = []
    def extend(raw: Any) -> None:
        if isinstance(raw, (list, tuple)):
            candidates.extend(raw)
        elif raw is not None and raw != "":
            candidates.append(raw)
    if route == "fact_grid":
        extend(visual.get("facts") or visual.get("labels"))
    elif route == "process_flow":
        extend(visual.get("steps") or visual.get("labels"))
    elif route == "comparison":
        extend(visual.get("panels") or visual.get("labels"))
    elif route == "tool_surface":
        raw = (visual.get("code") or visual.get("source_code")
               or visual.get("lines") or visual.get("panels"))
        extend(raw)
    elif route == "worked_sequence":
        extend(visual.get("panels") or visual.get("steps") or visual.get("items"))
    elif route == "timeline":
        extend(visual.get("events") or visual.get("labels"))
    elif route in {"diagram", "rich_illustration"}:
        extend(visual.get("labels") or visual.get("items") or visual.get("parts"))
    elif route == "practice":
        extend(visual.get("steps") or visual.get("items"))
    else:
        extend(visual.get("labels") or visual.get("items"))
    if route in {"process_flow", "worked_sequence", "timeline"} and len(candidates) < 2:
        candidates.extend(_sentences(getattr(scene, "narration", "") or ""))
    candidates.extend(getattr(scene, "bullets", []) or [])
    if not candidates and route in {"diagram", "rich_illustration", "diagnostic_board"}:
        contract = visual.get("visual_design_contract") or {}
        extend(contract.get("evidence"))
    if not candidates:
        candidates.extend(_sentences(getattr(scene, "narration", "") or ""))
    result: list[str] = []
    seen: set[str] = set()
    for item in candidates:
        if isinstance(item, dict):
            value = item.get("label") or item.get("title") or item.get("name") or item.get("text")
        else:
            value = item
        value = " ".join(str(value or "").split()).strip()
        if not value or value.casefold() in seen:
            continue
        seen.add(value.casefold())
        result.append(value)
        if len(result) >= 8:
            break
    # Planner metadata can contain a scene title instead of evidence labels.
    # When those labels are unsupported by the source narration, show the
    # source sentences themselves so the authored scene remains factual and
    # the animation has real phrases to align against.
    narration = str(getattr(scene, "narration", "") or "")
    narration_words = _source_tokens(narration)
    supported = [
        value for value in result
        if len(_source_tokens(value) & narration_words)
        / max(1, len(_source_tokens(value))) >= 0.18
    ]
    if result and not supported and narration:
        result = list(dict.fromkeys(
            " ".join(sentence.split()).strip()
            for sentence in _sentences(narration) if sentence.strip()
        ))[:8]
    return result


def _expression(scene: Any) -> str:
    visual = getattr(scene, "visual", {}) or {}
    for key in ("equation", "formula", "expression"):
        value = str(visual.get(key) or "").strip()
        if value:
            return value
    match = re.search(
        r"(?<!\w)(?:[A-Za-z0-9][A-Za-z0-9_().^%]*\s*[+\-*/=]\s*)+"
        r"[A-Za-z0-9][A-Za-z0-9_().^%]*(?!\w)",
        _scene_text(scene),
    )
    return match.group(0).strip() if match else ""


def _equation_steps(scene: Any) -> list[str]:
    """Collect only equations explicitly present in source or scene metadata."""
    visual = getattr(scene, "visual", {}) or {}
    raw = visual.get("equation_steps") or visual.get("equations") or visual.get("steps")
    values: list[str] = []
    if isinstance(raw, (list, tuple)):
        for item in raw:
            value = item
            if isinstance(item, dict):
                value = item.get("equation") or item.get("expression") or item.get("text")
            if value and "=" in str(value):
                values.append(" ".join(str(value).split()))
    if not values:
        equation_pattern = re.compile(
            r"(?<![\w.])[+-]?[A-Za-z0-9_().]+"
            r"(?:\s*[+*/^×÷-]\s*[+-]?[A-Za-z0-9_().]+)*"
            r"\s*=\s*[+-]?[A-Za-z0-9_().]+"
            r"(?:\s*[+*/^×÷-]\s*[+-]?[A-Za-z0-9_().]+)*(?![\w.])"
        )
        values.extend(" ".join(match.group(0).split())
                       for match in equation_pattern.finditer(
                           str(getattr(scene, "narration", "") or "")
                       ))
    if not values:
        expression = _expression(scene)
        if expression:
            values.append(expression)
    return list(dict.fromkeys(values))[:6]


def _graph_values(scene: Any) -> list[float]:
    visual = getattr(scene, "visual", {}) or {}
    raw = visual.get("values") or visual.get("points") or visual.get("plot_data")
    if isinstance(raw, dict):
        raw = raw.get("values") or raw.get("points")
    values: list[float] = []
    if isinstance(raw, (list, tuple)):
        for item in raw:
            value = item
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                value = item[1]
            elif isinstance(item, dict):
                value = item.get("value", item.get("y"))
            try:
                values.append(float(value))
            except (TypeError, ValueError):
                pass
    if len(values) < 2:
        values = [
            float(item) for item in re.findall(
                r"(?<![A-Za-z])[-+]?\d+(?:\.\d+)?", _scene_text(scene)
            )
        ][:8]
    return values[:8] if len(values) >= 2 else []


def _card(scene_id: str, role: str, value: Any, index: int,
          class_name: str = "fact-card", icon_name: str = "",
          emoji: str = "") -> tuple[str, str]:
    element_id = stable_element_id(scene_id, role, f"{index}:{value}")
    icon_data = _inline_subject_icon(icon_name) if not emoji else ""
    icon_markup = (f'<span class="fact-icon"><img alt="" src="{icon_data}"></span>'
                   if icon_data else "")
    emoji_markup = f'<span class="source-emoji" aria-hidden="true">{_esc(emoji)}</span>' if emoji else ""
    return (
        f'<div id="{element_id}" class="{_esc(class_name)}" data-source-fact="true"'
        f' data-index="{index}">{icon_markup}{emoji_markup}<span>{_esc(value)}</span></div>',
        element_id,
    )


def _source_emoji(text: str) -> str:
    """Choose a restrained, source-keyword-matched emoji for the emoji preset."""
    value = str(text or "").casefold()
    choices = (
        (r"\b(?:cell|dna|gene|biology|organism)\b", "🧬"),
        (r"\b(?:atom|molecule|chemistry|chemical|reaction)\b", "⚗️"),
        (r"\b(?:equation|algebra|math|number|formula|proof)\b", "🔢"),
        (r"\b(?:planet|orbit|space|star|astronomy)\b", "🪐"),
        (r"\b(?:plant|tree|root|forest|photosynthesis)\b", "🌱"),
        (r"\b(?:water|rain|river|ocean|cycle)\b", "💧"),
        (r"\b(?:code|program|software|browser|server|html|javascript)\b", "💻"),
        (r"\b(?:history|century|ancient|historical|timeline)\b", "📜"),
        (r"\b(?:map|country|region|geography|location)\b", "🗺️"),
        (r"\b(?:music|rhythm|melody|note)\b", "🎵"),
        (r"\b(?:health|medicine|patient|disease|clinic)\b", "🩺"),
        (r"\b(?:energy|force|motion|physics|light)\b", "⚡"),
        (r"\b(?:cause|effect|result|therefore|because)\b", "➡️"),
    )
    return next((glyph for pattern, glyph in choices if re.search(pattern, value)), "💡")


def _source_icon(value: str, subject_id: str | None = None, *, allow_color_illustration: bool = False) -> str:
    try:
        if allow_color_illustration:
            from .visual_assets import best_illustration
            illustration = best_illustration(value, subject_id=subject_id)
            if illustration:
                return illustration
        from .composition import select_icon
        return str(select_icon(value, subject_id=subject_id) or "")
    except Exception:
        return ""


def _scene_icon_tint(scene: Any) -> str:
    visual = getattr(scene, "visual", {}) or {}
    palette = str(visual.get("palette") or "adaptive")
    contract = visual.get("design_skill_contract") or {}
    subject = str((contract.get("understanding") or {}).get("subject") or "").casefold()
    if palette == "adaptive":
        if any(term in subject for term in ("biology", "health", "medicine", "environment", "ecology")):
            palette = "forest"
        elif any(term in subject for term in ("mathematics", "math", "physics", "chemistry", "engineering")):
            palette = "violet"
        elif any(term in subject for term in ("history", "literature", "geography", "civics", "media")):
            palette = "warm"
        else:
            palette = "v41_blue"
    if palette == "library":
        grammar = ((contract.get("design") or {}).get("grammar") or {}).get("tokens") or {}
        return str(grammar.get("accent") or "#ffad19")
    theme = str(visual.get("theme") or "dark")
    return str((_PALETTES.get(palette) or _PALETTES["v41_blue"])[
        "light" if theme == "light" else "dark"
    ]["accent"])


def _base_document(scene_id: str, title: str, body: str,
                   script_data: dict[str, Any]) -> str:
    payload = json.dumps(script_data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    theme = str(script_data.get("theme") or "auto")
    illustration_style = str(script_data.get("illustration_style") or "auto")
    grammar = script_data.get("design_grammar") or {}
    palette = str(script_data.get("palette") or "adaptive")
    palette_context = dict(grammar)
    palette_context["understanding"] = (
        script_data.get("design_skill_contract") or {}
    ).get("understanding") or {}
    palette_rules = _palette_css(palette, palette_context)
    attribution = ""
    if script_data.get("asset_attributions"):
        attribution = '<meta name="asset-attribution" content="Twemoji graphics by Twemoji contributors, CC BY 4.0, https://github.com/twitter/twemoji">'
    learned_css = ""
    if grammar.get("available"):
        from .design_grammar import authoring_theme_tokens
        tokens = authoring_theme_tokens(grammar)
        def declarations(prefix: str) -> str:
            learned_values = {
                "learned-radius": tokens["radius"],
                "reveal-ms": tokens["reveal_ms"],
            }
            # The chosen palette owns all color tokens. Learned reference
            # grammar may tune spacing, radius, and reveal timing only.
            return ";".join(f"--{key}:{value}" for key, value in learned_values.items())
        dark_tokens, light_tokens = declarations("dark"), declarations("light")
        learned_css = (
            f":root{{{dark_tokens}}}"
            f":root[data-theme=\"light\"]{{{light_tokens}}}"
            f"@media(prefers-color-scheme:light){{:root[data-theme=\"auto\"]{{{light_tokens}}}}}"
        )
    return f"""<!doctype html>
<html lang="en" data-theme="{_esc(theme)}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{attribution}
<title>{_esc(title)}</title>
<style>
{palette_rules}
{learned_css}
@font-face{{font-family:SceneCaveat;src:url('vendor/caveat-latin-400-normal.woff2') format('woff2');font-style:normal;font-weight:400;font-display:swap}}
@font-face{{font-family:SceneKalam;src:url('vendor/kalam-latin-400-normal.woff2') format('woff2');font-style:normal;font-weight:400;font-display:swap}}
*{{box-sizing:border-box}}html,body{{margin:0;width:100%;height:100%;overflow:hidden}}
body [data-source-fact="true"]{{opacity:0;transform:translateY(12px);}}
body [data-source-fact="true"].visible{{opacity:1;transform:none;}}
body{{background:radial-gradient(circle at 80% 15%,color-mix(in srgb,var(--panel2) 70%,var(--bg)),var(--bg) 58%);
color:var(--ink);font:500 clamp(12px,1.5625vw,20px) "Segoe UI",Arial,sans-serif}}
body[data-illustration-style="whiteboard"]{{background:var(--bg)}}
body[data-illustration-style="whiteboard"] .board{{border:2px solid var(--line);box-shadow:0 5px 0 color-mix(in srgb,var(--line) 38%,transparent);background:var(--panel)}}
body[data-illustration-style="whiteboard"] .fact-card,body[data-illustration-style="whiteboard"] .node,body[data-illustration-style="whiteboard"] .evidence-card{{border:2px solid var(--line);border-radius:8px 13px 7px 12px;box-shadow:2px 3px 0 color-mix(in srgb,var(--line) 32%,transparent)}}
body[data-illustration-style="whiteboard"] .fact-card,body[data-illustration-style="whiteboard"] .node,body[data-illustration-style="whiteboard"] .browser-fact,body[data-illustration-style="whiteboard"] .evidence-card h2{{font-family:SceneKalam,"Segoe Print",cursive;font-weight:600}}
body[data-illustration-style="whiteboard"] .browser-pane h2,body[data-illustration-style="whiteboard"] .desktop-sidebar h2{{font-family:SceneCaveat,"Segoe Print",cursive;font-size:clamp(22px,2.2vw,30px)}}
body[data-illustration-style="whiteboard"] .evidence-card h2{{font-size:clamp(22px,2.2vw,30px)}}
body[data-illustration-style="whiteboard"] .fact-card{{border-bottom:4px solid var(--accent)}}
body[data-illustration-style="anime"] #scene-canvas{{position:relative}}
body[data-illustration-style="anime"] #scene-canvas::before{{content:"";position:absolute;inset:5%;pointer-events:none;opacity:.07;z-index:0;background:repeating-conic-gradient(from 12deg at 82% 20%,transparent 0 8deg,var(--accent) 8.3deg 8.8deg,transparent 9deg 16deg);mask-image:radial-gradient(ellipse at 82% 20%,#000,transparent 63%)}}
body[data-illustration-style="anime"] #scene-canvas>*{{position:relative;z-index:1}}
body[data-illustration-style="anime"] .evidence-card,body[data-illustration-style="anime"] .fact-card,body[data-illustration-style="anime"] .node,body[data-illustration-style="anime"] .compare-card,body[data-illustration-style="anime"] .browser-fact{{border:2px solid var(--line);box-shadow:3px 3px 0 color-mix(in srgb,var(--accent) 34%,transparent)}}
body[data-illustration-style="anime"] .browser-frame,body[data-illustration-style="anime"] .desktop-window,body[data-illustration-style="anime"] .tool-window{{border:2px solid var(--line);box-shadow:8px 8px 0 color-mix(in srgb,var(--accent) 30%,transparent)}}
body[data-illustration-style="anime"] .evidence-card h2{{text-shadow:1px 1px 0 color-mix(in srgb,var(--accent) 35%,transparent)}}
body[data-illustration-style="editorial"] .evidence-card,body[data-illustration-style="editorial"] .fact-card,body[data-illustration-style="editorial"] .node{{border-radius:4px;box-shadow:none;border-width:0 0 2px 0}}
.source-emoji{{display:inline-grid;place-items:center;min-width:1.35em;margin-right:.35em;font:1.35em/1 "Segoe UI Emoji","Apple Color Emoji",sans-serif}}
.evidence-card .source-emoji{{position:absolute;left:auto;right:46px;top:14px;font-size:1.3em}}
#scene-root{{height:100%;padding:clamp(14px,2.5vw,34px) clamp(20px,4.1vw,56px);display:grid;grid-template-rows:minmax(0,1fr) auto;gap:clamp(10px,1.5vw,18px)}}
#scene-canvas{{min-height:0;display:flex;align-items:center;justify-content:center;padding:clamp(10px,2vw,28px);border-radius:12px;background:var(--scene-background,transparent);overflow:hidden}}
#scene-caption{{width:100%;max-width:1280px;min-height:clamp(76px,13vh,118px);margin:0 auto;display:flex;align-items:center;justify-content:center;
padding:clamp(12px,1.8vw,22px) clamp(18px,3vw,40px);border:1px solid var(--line);border-top:4px solid var(--accent);border-radius:var(--learned-radius,16px);
background:linear-gradient(110deg,color-mix(in srgb,var(--panel2) 72%,var(--bg)),var(--panel));color:var(--ink);text-align:center;
font-size:clamp(20px,2.35vw,30px);font-weight:600;line-height:1.3;letter-spacing:.005em}}
.board{{width:min(1280px,100%);min-height:min(340px,48vh);background:color-mix(in srgb,var(--panel) 92%,transparent);border:1px solid var(--line);
border-radius:var(--learned-radius,20px);padding:clamp(12px,2.19vw,28px);box-shadow:0 14px 40px #0005}}
.fact-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:16px;width:100%}}
.evidence-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 clamp(24px,4vw,60px);width:100%;max-width:1180px}}
.evidence-card{{position:relative;min-height:150px;padding:clamp(16px,2vw,28px) 0 20px 22px;background:transparent;border:0;border-bottom:1px solid var(--line);border-radius:0;
box-shadow:none;overflow:hidden}}
.evidence-card::before{{content:"";position:absolute;inset:0 auto 0 0;width:3px;background:var(--accent);transform:scaleY(.45);opacity:.85}}
.evidence-card h2{{margin:0 0 12px;font-size:24px;line-height:1.15;color:var(--ink)}}
.evidence-card p{{margin:0;color:var(--muted);font-size:19px;line-height:1.4}}
.evidence-card header{{display:flex;align-items:center;gap:14px;margin-bottom:12px}}
.fact-icon{{display:grid;place-items:center;width:54px;height:54px;flex:none;border:1px solid var(--line);border-radius:15px;background:color-mix(in srgb,var(--accent) 12%,var(--panel))}}
.fact-icon img{{display:block;width:32px;height:32px;object-fit:contain}}
.flow .fact-icon,.compare-grid .fact-icon{{width:48px;height:48px;margin:0 auto 14px}}
.flow .fact-card,.compare-grid .compare-card{{display:flex;flex-direction:column;justify-content:center;gap:8px;text-align:center;background:linear-gradient(155deg,var(--panel2),var(--panel));border-top:3px solid var(--accent)}}
.fact-index{{position:absolute;right:17px;top:15px;color:var(--muted);font:700 13px/1.2 "Segoe UI",Arial,sans-serif;letter-spacing:.08em}}
.evidence-card h2{{margin:0;font-size:21px}}
.layout-illustration_led .evidence-card{{background:linear-gradient(145deg,var(--panel2),var(--panel));border-color:var(--accent)}}
.layout-v68_illustration_led .board{{background:linear-gradient(145deg,color-mix(in srgb,var(--panel2) 58%,var(--panel)),var(--panel));border-radius:24px;box-shadow:0 18px 50px #0006}}
body.layout-v68_illustration_led[data-theme="dark"]{{background:linear-gradient(145deg,color-mix(in srgb,var(--bg) 76%,var(--accent)),var(--bg) 58%,color-mix(in srgb,var(--panel2) 70%,var(--bg)) 100%)}}
body.layout-v68_illustration_led[data-theme="light"]{{background:linear-gradient(145deg,color-mix(in srgb,var(--bg) 78%,var(--accent)),var(--bg) 58%,color-mix(in srgb,var(--panel2) 72%,var(--bg)) 100%)}}
.layout-v68_illustration_led .evidence-card,.layout-v68_illustration_led .fact-card,.layout-v68_illustration_led .compare-card,.layout-v68_illustration_led .timeline-card{{border-radius:var(--learned-radius,18px);box-shadow:0 14px 30px #0003}}
.layout-v68_illustration_led .node{{border-radius:22px;min-height:124px;box-shadow:0 10px 24px #0003}}
.layout-v68_illustration_led .equation-step{{color:var(--accent)}}
.layout-subject_editorial .evidence-card:nth-child(odd){{border-radius:26px 12px 12px 12px}}
.layout-clean_basic .evidence-card{{box-shadow:none;border-radius:8px}}
.layout-annotated_notes .evidence-card{{border-left:4px solid var(--accent);box-shadow:none}}
.layout-action_result .evidence-card{{min-height:128px;border-bottom:5px solid var(--accent)}}
.fact-card,.compare-card,.timeline-card{{background:var(--panel2);border:1px solid var(--line);border-radius:14px;padding:20px;min-height:84px;
display:flex;align-items:center;line-height:1.25;transition:transform .35s,border-color .35s,box-shadow .35s,opacity .35s}}
.compare-grid{{position:relative;display:grid;grid-template-columns:1fr 1fr;gap:clamp(28px,6vw,90px);width:100%;padding:clamp(24px,4vw,54px) clamp(18px,3vw,40px)}}
.compare-grid::before{{content:"";position:absolute;top:12%;bottom:12%;left:50%;width:1px;background:linear-gradient(transparent,var(--line) 15%,var(--accent) 50%,var(--line) 85%,transparent)}}
.compare-card{{display:flex;align-items:center;justify-content:center;min-height:190px;padding:16px 26px;border:0;border-radius:0;background:transparent;box-shadow:none;text-align:center;font-size:clamp(22px,2.8vw,38px);line-height:1.2;font-weight:650}}
.compare-grid .compare-card{{border:0!important;border-radius:0!important;background:transparent!important;box-shadow:none!important}}
.compare-card p{{margin:0}}
.compare-card.highlight{{border:0!important;border-radius:0!important;background:transparent!important;box-shadow:none!important;transform:none!important;text-decoration:underline;text-decoration-color:var(--focus);text-decoration-thickness:3px;text-underline-offset:.18em}}
.layout-v68_illustration_led .compare-grid .compare-card{{border:0;border-radius:0;background:transparent;box-shadow:none}}
.flow{{display:flex;align-items:center;gap:12px;width:100%;overflow:hidden}}
.flow .fact-card{{flex:1;min-width:0}}
.planning-workspace{{position:relative;width:min(1280px,100%);height:min(540px,66vh);min-height:330px;display:grid;grid-template-rows:42px 38px minmax(0,1fr);overflow:hidden;border:1px solid color-mix(in srgb,var(--line) 72%,var(--ink));border-radius:12px;background:var(--panel);box-shadow:0 18px 46px #0004}}
.pw-titlebar{{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:0 18px;background:color-mix(in srgb,var(--panel2) 54%,var(--panel));border-bottom:1px solid var(--line);font-size:15px;color:var(--muted)}}
.pw-titlebar strong{{color:var(--ink);font-weight:650}}.pw-window-actions{{display:flex;gap:8px;align-items:center}}
.pw-window-actions i{{display:block;width:9px;height:9px;border-radius:50%;background:var(--muted);opacity:.55}}
.pw-tabs{{display:flex;align-items:stretch;gap:0;background:var(--panel);border-bottom:1px solid var(--line);overflow:hidden}}
.pw-tab{{display:flex;align-items:center;padding:0 clamp(14px,2vw,24px);border-right:1px solid var(--line);color:var(--muted);font-size:14px;white-space:nowrap}}
.pw-tab.active{{color:var(--ink);background:color-mix(in srgb,var(--accent) 12%,var(--panel));border-bottom:2px solid var(--accent)}}
.pw-canvas{{position:relative;display:flex;align-items:center;overflow:hidden;padding:clamp(20px,3.3vw,48px);background:radial-gradient(ellipse at 50% 45%,color-mix(in srgb,var(--panel2) 56%,var(--panel)),var(--panel) 72%)}}
.pw-canvas::before{{content:"";position:absolute;inset:0;opacity:.18;background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px);background-size:36px 36px;mask-image:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent)}}
.pw-track{{position:absolute;left:9%;right:9%;top:8%;width:82%;height:28%;overflow:visible;z-index:0}}
.pw-track path{{fill:none;stroke:var(--line);stroke-width:2.5;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:0}}
.pw-flow{{position:relative;z-index:1;width:100%;display:grid;grid-template-columns:repeat(var(--step-count,4),minmax(0,1fr));align-items:stretch}}
.pw-step{{position:relative;min-width:0;min-height:255px;padding:clamp(10px,1.5vw,22px);display:flex;flex-direction:column;align-items:flex-start;gap:16px;border-left:1px solid color-mix(in srgb,var(--line) 58%,transparent);transition:background .35s ease}}
.pw-step:first-child{{border-left:0}}.pw-mark{{width:clamp(46px,5vw,64px);height:clamp(46px,5vw,64px);display:grid;place-items:center;border:1px solid var(--line);border-radius:50%;background:var(--panel);box-shadow:0 0 0 7px color-mix(in srgb,var(--panel) 78%,transparent);color:var(--accent);font-size:19px;font-weight:750;transition:transform .35s,border-color .35s,box-shadow .35s}}
.pw-mark svg{{width:54%;height:54%;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}}
.pw-step.visible .pw-mark{{border-color:var(--accent);box-shadow:0 0 0 7px color-mix(in srgb,var(--accent) 12%,var(--panel)),0 0 24px color-mix(in srgb,var(--accent) 28%,transparent)}}
.pw-step.highlight{{background:transparent;border-color:transparent!important;box-shadow:none!important;transform:none!important;animation:none!important}}
.pw-step.highlight .pw-mark{{transform:scale(1.15);border-color:var(--focus);background:color-mix(in srgb,var(--focus) 22%,var(--panel));box-shadow:0 0 0 9px color-mix(in srgb,var(--focus) 20%,var(--panel)),0 0 34px color-mix(in srgb,var(--focus) 42%,transparent)}}
.pw-step h2{{margin:0;max-width:15ch;color:var(--ink);font-size:clamp(19px,2vw,28px);font-weight:650;line-height:1.14;letter-spacing:-.025em}}
.pw-step p{{margin:0;max-width:31ch;color:var(--muted);font-size:clamp(14px,1.25vw,17px);line-height:1.5}}
.planning-workspace[aria-label="Source-grounded process diagram"] .pw-step h2{{max-width:30ch;font-size:clamp(15px,1.4vw,19px);font-weight:550;line-height:1.48;letter-spacing:0}}
.pw-tabs .pw-tab{{max-width:22ch;overflow:hidden;text-overflow:ellipsis}}
.source-reading{{width:min(100%,960px);padding:clamp(18px,3vw,42px) clamp(20px,3.2vw,46px);border-left:4px solid var(--accent);color:var(--ink);font-size:clamp(22px,2.6vw,36px);font-weight:560;line-height:1.38;letter-spacing:-.015em}}
.science-diagram{{width:min(1240px,100%);height:min(500px,62vh);min-height:310px;display:grid;place-items:center;overflow:hidden;border:1px solid color-mix(in srgb,var(--accent) 32%,var(--line));border-radius:20px;background:radial-gradient(ellipse at 52% 48%,color-mix(in srgb,var(--panel2) 76%,var(--bg)),var(--panel) 76%);box-shadow:0 18px 46px #0003}}
.science-diagram svg{{display:block;width:100%;height:100%;overflow:visible}}
.science-diagram text{{font-family:"Segoe UI",Arial,sans-serif;fill:var(--ink);font-size:21px;font-weight:650}}
.science-diagram .small-label{{font-size:16px;font-weight:550;fill:var(--muted)}}
.science-diagram .flow-line{{fill:none;stroke:var(--accent);stroke-width:4;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:0}}
.science-diagram .flow-line.output{{stroke:var(--accent2)}}
.science-diagram .leaf{{fill:color-mix(in srgb,#45a77e 76%,var(--panel));stroke:color-mix(in srgb,#237c5b 70%,var(--ink));stroke-width:3}}
.science-diagram .vein{{fill:none;stroke:color-mix(in srgb,#145e47 65%,var(--ink));stroke-width:3;stroke-linecap:round}}
.science-diagram [data-source-fact="true"].highlight{{filter:drop-shadow(0 0 12px color-mix(in srgb,var(--focus) 62%,transparent));transform-box:fill-box;transform-origin:center;transform:scale(1.035)}}
.reference-visual{{width:min(1120px,100%);margin:0 auto;padding:clamp(16px,3vw,30px);border:1px solid var(--line);border-radius:18px;background:var(--panel);box-shadow:0 14px 38px #0002}}
.reference-visual img{{display:block;width:100%;max-height:min(58vh,520px);object-fit:contain;border-radius:10px;background:var(--panel2)}}
.reference-visual figcaption{{margin-top:12px;color:var(--muted);font-size:14px;text-align:center}}
.planning-workspace[data-step-count="2"] .pw-flow{{max-width:1040px;margin:auto}}
.planning-workspace[data-step-count="3"] .pw-flow{{max-width:1160px;margin:auto}}
.planning-workspace[data-step-count="1"] .pw-flow{{max-width:850px;margin:auto;grid-template-columns:minmax(0,1fr)}}
.planning-workspace[data-step-count="1"] .pw-step{{min-height:280px;align-items:center;justify-content:center;text-align:center;border:0}}
.planning-workspace[data-step-count="1"] .pw-step h2,.planning-workspace[data-step-count="1"] .pw-step p{{max-width:54ch}}
.planning-workspace[data-step-count="1"] .pw-track{{display:none}}
.pw-status{{position:absolute;right:20px;bottom:14px;display:flex;align-items:center;gap:9px;color:var(--muted);font-size:13px}}
.pw-status::before{{content:"";width:8px;height:8px;border-radius:50%;background:var(--accent2)}}
.arrow{{color:var(--accent2);font-size:30px}}
.equation{{font:700 clamp(22px,3.44vw,44px) "Consolas","Courier New",monospace;color:var(--accent2);padding:clamp(12px,2.19vw,28px);text-align:center}}
.equation-sequence{{display:flex;align-items:center;justify-content:center;gap:clamp(8px,2vw,24px);flex-wrap:wrap;width:100%}}
.board:has(.equation-sequence){{display:flex;align-items:center;justify-content:center}}
.equation-step{{max-width:100%;padding:clamp(10px,1.5vw,18px);border:0;border-bottom:2px solid var(--accent);border-radius:0;background:transparent;color:var(--accent2);font:700 clamp(22px,3.44vw,44px) "Consolas","Courier New",monospace;text-align:center;box-shadow:none}}
.tool{{display:grid;grid-template-columns:1fr 1fr;gap:18px;width:100%}}
.tool-single{{display:block}}
.tool-single pre{{width:100%;min-height:0;font-size:clamp(16px,2vw,26px);line-height:1.65}}
.tool-window{{width:100%;padding:clamp(8px,1.2vw,14px);border:1px solid var(--line);border-radius:var(--learned-radius,18px);background:linear-gradient(150deg,var(--panel2),var(--panel));box-shadow:0 18px 44px #0005}}
body.layout-v68_illustration_led .tool-window{{padding:clamp(12px,1.8vw,22px);border:2px solid var(--accent);background:linear-gradient(140deg,color-mix(in srgb,var(--scene-bg,var(--panel2)) 88%,var(--bg)),var(--panel));box-shadow:0 22px 52px #0006}}
.desktop-scene{{width:min(1280px,100%);aspect-ratio:16/9;max-height:100%;position:relative;padding:0;background:var(--scene-background,radial-gradient(ellipse at 70% 30%,#3AA0D6 0,transparent 55%),linear-gradient(135deg,#0B3A6F,#1B6CA8 55%,#2B8FBF));overflow:hidden}}
.desktop-window{{position:absolute;left:7%;top:5%;width:86%;height:88%;display:flex;flex-direction:column;background:#1F1F1F;color:#e8edf4;border:1px solid #111;border-radius:8px;overflow:hidden;box-shadow:0 14px 44px rgba(0,0,0,.55)}}
.desktop-titlebar{{height:30px;flex:none;padding:0 12px;display:flex;align-items:center;justify-content:space-between;background:#181818;color:#9d9d9d;font-size:13px}}
.desktop-menubar{{height:26px;flex:none;padding:0 12px;display:flex;align-items:center;gap:clamp(10px,1.3vw,18px);color:#ccc;background:#181818;border-bottom:1px solid #2b2b2b;font-size:clamp(11px,1vw,13px)}}
.desktop-content{{flex:1;min-height:0;display:grid;grid-template-columns:22% minmax(0,1fr);grid-template-rows:minmax(0,1fr) auto;background:#1e1e1e}}
.desktop-sidebar{{grid-row:1/3;padding:clamp(10px,1.5vw,20px);background:#181818;border-right:1px solid #2b2b2b;color:#ccc;overflow:hidden;font:clamp(11px,1.1vw,14px)/1.65 'Segoe UI',Arial,sans-serif}}
.desktop-sidebar h2{{margin:0 0 10px;color:#bbb;font-size:clamp(9px,.86vw,11px);font-weight:500;letter-spacing:.1em}}
.desktop-file-row{{padding:3px 8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.desktop-file-row.selected{{background:#04395e;color:#fff}}
.desktop-tab{{height:36px;display:flex;align-items:center;gap:9px;padding:0 14px;background:#1f1f1f;border-top:2px solid #0078d4;border-bottom:1px solid #2b2b2b;color:#fff;font-size:13px}}
.desktop-editor{{min-height:0;padding:clamp(12px,1.8vw,24px);background:#1e1e1e;color:#ccc;overflow:hidden;font:clamp(13px,1.3vw,18px)/1.55 Consolas,'Courier New',monospace;white-space:pre-wrap;overflow-wrap:anywhere}}
.desktop-terminal{{grid-column:2;min-height:0;max-height:35%;display:flex;flex-direction:column;background:#1f1f1f;border-top:1px solid #2b2b2b}}
.desktop-terminal-heading{{height:30px;flex:none;padding:0 16px;display:flex;align-items:center;gap:20px;color:#aaa;font-size:clamp(9px,.86vw,11px);letter-spacing:.05em}}
.desktop-terminal-text{{padding:8px 18px;color:#5bd6a1;font:clamp(12px,1.1vw,16px)/1.5 Consolas,monospace;white-space:pre-wrap;overflow:hidden}}
.desktop-status{{height:24px;flex:none;display:flex;align-items:center;justify-content:space-between;padding:0 14px;background:#0b5ca8;color:#fff;font-size:12px}}
.desktop-file-list{{padding:16px 20px;font:15px/1.8 'Segoe UI',Arial,sans-serif}}
.v68-exchange{{position:relative;width:min(1280px,100%);aspect-ratio:16/9;max-height:100%;overflow:hidden;border-radius:10px;
background:radial-gradient(ellipse at 72% 22%,#3aa0d6 0,transparent 46%),linear-gradient(135deg,#0b3a6f,#1b6ca8 56%,#2b8fbf);box-shadow:0 14px 38px #0007}}
.exchange-window{{position:absolute;top:9%;height:76%;display:flex;flex-direction:column;overflow:hidden;border:1px solid #101820;border-radius:9px;
background:#f8fafc;color:#182534;box-shadow:0 16px 38px #0007}}
.exchange-browser{{left:3.3%;width:41.2%}}.exchange-server{{right:3.3%;width:36.8%;background:#151c26;color:#edf3f9}}
.exchange-titlebar{{height:34px;flex:none;display:flex;align-items:center;gap:10px;padding:0 13px;background:#e5e8ec;border-bottom:1px solid #c7cdd3;color:#354253;font-size:13px}}
.exchange-server .exchange-titlebar{{background:#202a36;border-color:#344454;color:#e8f0f8}}
.exchange-dots{{display:flex;gap:5px}}.exchange-dots i{{width:9px;height:9px;border-radius:50%;background:#e06b65}}.exchange-dots i:nth-child(2){{background:#e8b34e}}.exchange-dots i:nth-child(3){{background:#55bd80}}
.exchange-toolbar{{height:42px;flex:none;display:flex;align-items:center;gap:10px;padding:0 12px;background:#f0f2f5;border-bottom:1px solid #d5dbe1;color:#657181;font-size:14px}}
.exchange-address{{min-width:0;flex:1;height:27px;display:flex;align-items:center;padding:0 12px;border:1px solid #cbd2da;border-radius:16px;background:#fff;color:#425367;white-space:nowrap;overflow:hidden}}
.exchange-browser-body{{flex:1;min-height:0;display:grid;place-items:center;padding:24px;background:linear-gradient(150deg,#fff,#eaf2f8)}}
.exchange-page{{position:relative;width:min(90%,440px);min-height:150px;padding:22px 24px;border:1px solid #cbd8e3;border-radius:8px;background:#fff;box-shadow:0 8px 24px #0d243522}}
.exchange-page-top{{height:10px;width:42%;margin-bottom:20px;border-radius:8px;background:#dfe8ef}}.exchange-page-lines{{display:grid;gap:9px}}
.exchange-page-lines i{{height:8px;border-radius:8px;background:#e7edf2}}.exchange-page-lines i:nth-child(2){{width:82%}}.exchange-page-lines i:nth-child(3){{width:66%}}
.exchange-page-label{{position:absolute;left:24px;bottom:20px;color:#31536f;font-size:15px;font-weight:700}}
.exchange-server-body{{flex:1;min-height:0;padding:19px 21px;display:flex;flex-direction:column;gap:17px}}
.exchange-server-head{{display:flex;align-items:center;gap:14px;padding:2px 0 15px;border-bottom:1px solid #354454}}
.server-rack{{width:48px;height:52px;flex:none;display:grid;gap:4px;padding:5px;border:1px solid #536273;border-radius:6px;background:#202b37}}
.server-rack i{{position:relative;border-radius:3px;background:#34475a}}.server-rack i:after{{content:"";position:absolute;left:5px;top:5px;width:5px;height:5px;border-radius:50%;background:#42d392;box-shadow:10px 0 #70849a}}
.exchange-server-name{{font-size:20px;font-weight:750}}.exchange-server-note{{margin-top:4px;color:#aebdca;font-size:14px;line-height:1.35}}
.exchange-section-label{{color:#aebdca;font-size:11px;font-weight:700;letter-spacing:.11em;text-transform:uppercase}}
.exchange-resource{{display:flex;align-items:center;gap:12px;padding:13px 14px;border:1px solid #405468;border-radius:7px;background:#1d2935;color:#eff5fa;font:600 15px 'Segoe UI',Arial,sans-serif}}
.exchange-file-icon{{width:22px;height:27px;display:grid;place-items:center;border:1px solid #70b9ed;border-radius:3px;color:#70b9ed;font-size:12px;font-weight:800}}
.exchange-log{{margin-top:auto;padding:10px 12px;border-left:3px solid var(--accent);border-radius:3px;background:#0d1520;color:#dce8f3;font:13px/1.45 Consolas,monospace}}
.exchange-wires{{position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none}}
.exchange-flow{{opacity:0;transition:opacity .35s;transform-box:fill-box;transform-origin:center}}
.exchange-flow.visible{{opacity:1}}.exchange-request{{stroke:#ffb020}}.exchange-response{{stroke:#35d18a}}
.exchange-chip{{position:absolute;z-index:3;padding:6px 10px;border:1px solid #ffffff55;border-radius:6px;background:#102235;color:#fff;
box-shadow:0 4px 12px #0005;font:700 12px/1.2 Consolas,monospace;opacity:0;transform:translateY(5px);transition:opacity .3s,transform .3s}}
.exchange-chip.visible{{opacity:1;transform:none}}.exchange-request-chip{{left:45.5%;top:32%;color:#ffd073;border-color:#ffb02088}}
.exchange-response-chip{{right:40%;top:61%;color:#7ce8b2;border-color:#35d18a88}}
.exchange-browser[data-waiting="true"] .exchange-page{{opacity:.26;transform:scale(.98);transition:opacity .6s,transform .6s}}
.exchange-browser[data-waiting="false"] .exchange-page{{opacity:1;transform:scale(1)}}
.exchange-route-label{{position:absolute;left:50%;bottom:4.5%;transform:translateX(-50%);display:flex;align-items:center;gap:11px;color:#eaf6ff;
font-size:12px;font-weight:700;letter-spacing:.04em;text-shadow:0 2px 4px #06223d}}
.exchange-route-label span{{padding:6px 9px;border-radius:5px;background:#0b2c4dcc;border:1px solid #ffffff38}}
.exchange-route-label b{{color:#ffcf69;font-size:16px}}.exchange-route-label .return{{color:#79e4ad}}
.v68-exchange[data-style="whiteboard"] .exchange-window{{border:2px solid #f2c15a}}
.v68-exchange[data-style="whiteboard"] .exchange-resource,.v68-exchange[data-style="whiteboard"] .exchange-address{{border-style:dashed}}
.v68-exchange[data-style="anime"] .exchange-window{{border:2px solid #d6e6ff;box-shadow:8px 8px 0 #091d3b99}}
.v68-exchange[data-style="editorial"] .exchange-window{{border-radius:2px;box-shadow:0 10px 25px #0005}}
.browser-frame{{width:min(1120px,100%);height:min(540px,62vh);min-height:280px;background:#f7f8fa;color:#1c2530;border:1px solid #7e8992;border-radius:12px;overflow:hidden;box-shadow:0 20px 46px #0006}}
.browser-window-bar{{height:30px;display:flex;align-items:center;gap:8px;padding:0 12px;background:#d9dde2;border-bottom:1px solid #c6cbd1;color:#394554;font:13px 'Segoe UI',Arial,sans-serif}}
.browser-toolbar{{height:54px;display:flex;align-items:center;gap:14px;padding:0 18px;background:#e8ebef;border-bottom:1px solid #c6cbd1}}
.browser-address{{flex:1;padding:9px 16px;border:1px solid #c9ced4;border-radius:18px;background:#fff;color:#344252;font:15px 'Segoe UI',Arial,sans-serif;overflow:hidden}}
.browser-content{{height:calc(100% - 54px);display:grid;grid-template-columns:1fr 1fr;gap:0}}
.browser-pane{{padding:clamp(18px,3vw,38px);overflow:hidden;border-right:1px solid #d8dde2;background:#fff}}
.browser-pane:last-child{{background:#f3f6f8;border:0}}
.browser-pane h2{{font:600 17px 'Segoe UI',Arial,sans-serif;color:#596675;margin:0 0 20px}}
.browser-fact{{font:clamp(17px,1.65vw,22px)/1.5 'Segoe UI',Arial,sans-serif;color:#263341;padding:14px 0;border-bottom:1px solid #dfe4e8}}
.window-chrome{{height:22px;display:flex;align-items:center;gap:7px;padding:0 8px 10px}}
.window-dot{{width:9px;height:9px;border-radius:50%;background:var(--accent);opacity:.9}}
.window-dot:nth-child(2){{background:var(--accent2)}}.window-dot:nth-child(3){{background:var(--muted)}}
pre{{margin:0;white-space:pre-wrap;background:#07101d;border:1px solid #33516e;border-radius:12px;padding:20px;color:#d7f8ff;
font:18px/1.5 Consolas,"Courier New",monospace;min-height:190px}}
.tool-result{{background:color-mix(in srgb,var(--accent2) 12%,var(--panel));border-color:var(--accent2)}}
.timeline{{position:relative;display:flex;gap:clamp(18px,3vw,42px);align-items:flex-start;width:100%;overflow:hidden;padding-top:22px}}
.timeline::before{{content:"";position:absolute;left:4%;right:4%;top:28px;height:2px;background:linear-gradient(90deg,var(--accent),var(--accent2));opacity:.72}}
.timeline-card{{position:relative;z-index:1;flex:1;display:block;text-align:left;background:transparent;border:0;border-radius:0;box-shadow:none;padding:24px 8px 12px;min-height:120px}}
.timeline-card::before{{content:"";position:absolute;left:8px;top:0;width:14px;height:14px;border:3px solid var(--accent);border-radius:50%;background:var(--panel)}}
.practice{{display:grid;gap:18px;width:100%;text-align:center}}
.practice-prompt{{font-size:30px;color:var(--accent2)}}
.pause{{border:1px dashed var(--accent2);padding:18px;border-radius:12px;color:var(--muted)}}
.node-row{{display:flex;flex-wrap:wrap;gap:18px;justify-content:center;width:100%}}
.node{{background:var(--panel2);border:2px solid var(--accent);border-radius:50%;width:180px;height:120px;
display:flex;align-items:center;justify-content:center;text-align:center;padding:16px}}
.diagram-board{{position:relative;display:grid;align-items:center;min-height:320px;overflow:hidden}}
.relationship-lines{{position:absolute;inset:12% 5%;width:90%;height:76%;overflow:visible;opacity:.82}}
.diagram-board .node-row{{position:relative;display:grid;grid-template-columns:repeat(var(--node-count,2),minmax(0,1fr));gap:clamp(8px,2vw,24px);align-items:center}}
.diagram-board .node{{width:auto;min-width:0;min-height:120px;border-radius:20px;background:linear-gradient(150deg,var(--panel2),var(--panel));font-size:clamp(14px,1.65vw,21px)}}
.hierarchy-board{{position:relative;width:min(100%,1120px);min-height:360px;display:grid;grid-template-rows:1fr 1.3fr;align-items:center;gap:clamp(18px,4vh,42px);padding:clamp(22px,4vw,54px)}}
.hierarchy-parent-row,.hierarchy-child-row{{position:relative;display:flex;justify-content:center;align-items:center;gap:clamp(14px,3vw,36px);z-index:1}}
.hierarchy-board .node{{width:min(34vw,300px);min-height:86px;height:auto;border-radius:12px;background:linear-gradient(145deg,var(--panel2),var(--panel));font-size:clamp(18px,2vw,26px);box-shadow:0 14px 32px #0005}}
.hierarchy-connectors{{position:absolute;inset:24% 14% 23%;width:72%;height:53%;overflow:visible;z-index:0}}
.relation-canvas{{min-height:0!important;height:min(500px,60vh);padding:clamp(4px,1vw,16px);border:0;background:transparent;box-shadow:none}}
.relation-canvas svg{{display:block;width:100%;height:100%;overflow:visible}}
.relation-edge path{{fill:none;stroke:var(--accent2);stroke-width:4;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:0;marker-end:url(#relationArrow)}}
.relation-edge text{{fill:var(--ink);font:650 14px/1.2 "Segoe UI",Arial,sans-serif;text-anchor:middle;paint-order:stroke;stroke:var(--bg);stroke-width:8px;stroke-linejoin:round}}
.relation-edge.highlight path{{stroke:var(--focus);stroke-width:5}}
.relation-object circle{{fill:color-mix(in srgb,var(--panel2) 60%,var(--bg));stroke:var(--accent2);stroke-width:2.5;transition:fill .3s,stroke .3s,filter .3s}}
.relation-object.relation-hub circle{{fill:color-mix(in srgb,var(--accent) 16%,var(--panel));stroke:var(--accent);stroke-width:3.5}}
.relation-object text{{fill:var(--ink);font:650 17px/1.2 "Segoe UI",Arial,sans-serif;text-anchor:middle}}
.relation-object.highlight circle{{fill:color-mix(in srgb,var(--focus) 25%,var(--panel));filter:drop-shadow(0 0 12px color-mix(in srgb,var(--focus) 48%,transparent))}}
.diagram-terms{{width:100%;display:flex;align-items:center;justify-content:center;gap:clamp(18px,4vw,58px);flex-wrap:wrap;padding:clamp(22px,4vw,56px);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}}
.diagram-term{{max-width:22ch;color:var(--ink);font-size:clamp(20px,2.7vw,36px);font-weight:620;line-height:1.2;text-align:center;padding:8px 0;border-bottom:2px solid transparent}}
.diagram-term.highlight{{border-color:var(--focus)!important;box-shadow:none!important;transform:none!important}}
.chronology-canvas{{position:relative;min-height:0!important;height:min(500px,58vh);padding:clamp(24px,4vw,48px) clamp(18px,3.5vw,46px);background:transparent;border:0;box-shadow:none}}
.chronology-axis{{position:absolute;left:4%;top:22%;width:92%;height:54px;overflow:visible}}
.chronology-axis path{{fill:none;stroke:var(--line);stroke-width:3;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:0}}
.chronology-events{{position:relative;z-index:1;display:grid;grid-template-columns:repeat(var(--event-count,4),minmax(0,1fr));gap:clamp(12px,2vw,28px);width:100%;height:100%;align-items:start;padding-top:clamp(40px,8vh,74px)}}
.timeline-event{{position:relative;min-width:0;padding:22px 8px 0 0;border:0;background:transparent}}
.timeline-event.highlight{{border:0!important;background:transparent!important;box-shadow:none!important;transform:none!important}}
.timeline-point{{position:absolute;left:0;top:-8px;width:17px;height:17px;border:3px solid var(--accent);border-radius:50%;background:var(--bg);box-shadow:0 0 0 5px color-mix(in srgb,var(--accent) 13%,transparent);transition:transform .3s,background .3s}}
.timeline-event.highlight .timeline-point{{transform:scale(1.28);background:var(--focus)}}
.timeline-date{{display:block;margin:0 0 11px;color:var(--accent);font-weight:720;font-size:clamp(15px,1.35vw,19px)}}
.timeline-event p{{margin:0;color:var(--ink);font-size:clamp(15px,1.5vw,21px);line-height:1.4;overflow-wrap:anywhere}}
.highlight{{border-color:var(--focus)!important;box-shadow:0 0 0 4px color-mix(in srgb,var(--focus) 20%,transparent),0 0 28px color-mix(in srgb,var(--focus) 32%,transparent)!important;transform:translateY(-4px);animation:beat-reveal var(--reveal-ms,.56s) cubic-bezier(.2,.75,.2,1) both,beat-pulse .9s ease-in-out 2}}
.hidden{{opacity:0;transform:translateY(18px) scale(.975)}}.visible{{opacity:1;transform:none;animation:beat-reveal var(--reveal-ms,.56s) cubic-bezier(.2,.75,.2,1) both}}
@keyframes beat-reveal{{from{{opacity:0;transform:translateY(18px) scale(.975);filter:blur(2px)}}to{{opacity:1;transform:translateY(0) scale(1);filter:blur(0)}}}}
@keyframes beat-pulse{{0%,100%{{box-shadow:0 0 0 0 color-mix(in srgb,var(--focus) 0%,transparent)}}50%{{box-shadow:0 0 0 5px color-mix(in srgb,var(--focus) 28%,transparent)}}}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{scroll-behavior:auto!important;animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}.hidden{{opacity:1;transform:none}}}}
@media (max-width:800px){{#scene-root{{padding:clamp(12px,3vw,24px)}}#scene-caption{{font-size:clamp(18px,3.8vw,25px);min-height:clamp(84px,16vh,130px)}}.flow,.timeline{{flex-direction:column}}.arrow{{display:none}}.chronology-events{{gap:12px}}.timeline-event p{{font-size:clamp(12px,1.8vw,16px)}}}}
</style></head><body class="layout-{_esc(script_data.get('layout_variant') or 'adaptive_detailed')}" data-theme="{_esc(theme)}" data-illustration-style="{_esc(illustration_style)}" data-app-surface="{_esc((script_data.get('design_skill_contract') or {}).get('composition', {}).get('app_surface') or 'subject_canvas')}">
<main id="scene-root" class="layout-{_esc(script_data.get('layout_variant') or 'adaptive_detailed')}" data-scene-id="{_esc(scene_id)}" data-authoring="source_grounded">
<section id="scene-canvas">{body}</section>
<div id="scene-caption" role="status" aria-live="polite"></div></main>
<script src="vendor/rough.js"></script><script src="vendor/anime.umd.min.js"></script>
<script>
const AUTHORING={payload};
const state={{playing:false}};
const reducedMotion=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function animateElement(el,params){{if(reducedMotion||!el)return;if(window.anime&&typeof window.anime.animate==='function')window.anime.animate(el,params);else if(el.animate)el.animate([{{opacity:0,transform:'translateY(14px)'}},{{opacity:1,transform:'none'}}],{{duration:520,easing:'cubic-bezier(.2,.75,.2,1)',fill:'both'}})}}
function prepareSketchInk(){{if(document.body.dataset.illustrationStyle!=='whiteboard'||!window.rough)return;const targets=document.querySelectorAll('.evidence-card,.fact-card,.node,.compare-card,.timeline-card,.practice-prompt,.browser-fact,.browser-frame,.desktop-window,.tool-window,.board');targets.forEach((el,index)=>{{if(el.querySelector(':scope > svg[data-sketch-outline]'))return;const box=el.getBoundingClientRect();if(box.width<2||box.height<2)return;const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('data-sketch-outline','true');svg.setAttribute('viewBox',`0 0 ${{box.width}} ${{box.height}}`);svg.setAttribute('aria-hidden','true');svg.style.cssText='position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none;z-index:3';if(getComputedStyle(el).position==='static')el.style.position='relative';const roughSvg=window.rough.svg(svg,{{seed:41+index}});const outline=roughSvg.rectangle(2,2,Math.max(1,box.width-4),Math.max(1,box.height-4),{{roughness:.72,bowing:.5,stroke:'var(--accent)',strokeWidth:2,fill:'none'}});outline.setAttribute('data-ink-path','true');svg.appendChild(outline);el.appendChild(svg);outline.querySelectorAll('path').forEach(path=>{{const length=path.getTotalLength?path.getTotalLength():0;if(length>0){{path.style.strokeDasharray=String(length);path.style.strokeDashoffset=String(length)}}}})}})}}
function revealSketchInk(el){{el?.querySelectorAll('[data-ink-path] path').forEach(path=>{{const length=path.getTotalLength?path.getTotalLength():0;if(!length)return;path.style.strokeDashoffset=String(length);if(window.anime?.animate)window.anime.animate(path,{{strokeDashoffset:[length,0],duration:620,ease:'out(2)'}});else path.style.strokeDashoffset='0'}})}}
const byTarget=target=>{{if(!target)return null;
  if(String(target).startsWith('#'))return document.querySelector(String(target));
  return document.getElementById(target)||document.querySelector('[data-target="' + CSS.escape(String(target)) + '"]');
}};
function animateDrawPaths(el){{el?.querySelectorAll('path[data-draw-path]').forEach(path=>{{const length=path.getTotalLength?path.getTotalLength():0;if(!length)return;path.style.strokeDasharray=String(length);path.style.strokeDashoffset=String(length);if(window.anime?.animate&&!reducedMotion)window.anime.animate(path,{{strokeDashoffset:[length,0],duration:820,ease:'out(2)'}});else path.style.strokeDashoffset='0'}})}}
function apply(op){{
  if(!op)return false;const el=byTarget(op.target);if(!el)return false;
  if(op.op==='show'){{el.classList.remove('hidden');el.classList.add('visible');animateElement(el,{{opacity:[0,1],translateY:[18,0],duration:560,ease:'out(3)'}});revealSketchInk(el);animateDrawPaths(el)}}
  else if(op.op==='hide'){{el.classList.remove('visible');el.classList.add('hidden');}}
  else if(op.op==='highlight'){{el.classList.toggle('highlight',op.value!==false);if(op.value!==false)animateElement(el,{{scale:[1,1.035,1],duration:680,ease:'out(3)'}})}}
  else if(op.op==='set_text'){{el.textContent=String(op.value??'');}}
  else if(op.op==='set_style'){{
    const allowed=['color','backgroundColor','borderColor','transform','opacity'];
    for(const key of allowed)if(op.style&&key in op.style)el.style[key]=String(op.style[key]);
  }} else return false;return true;
}}
function run(ops){{const list=Array.isArray(ops)?ops:[ops];if(list.some(op=>op&&op.op==='highlight'&&op.value!==false))document.querySelectorAll('#scene-canvas .highlight').forEach(el=>el.classList.remove('highlight'));return list.map(apply).every(Boolean)}}
function reset(){{document.querySelectorAll('[data-source-fact="true"]').forEach(el=>{{el.classList.remove('visible','highlight');el.classList.add('hidden');el.querySelectorAll('path[data-draw-path]').forEach(path=>{{const length=path.getTotalLength?path.getTotalLength():0;if(length){{path.style.strokeDasharray=String(length);path.style.strokeDashoffset=String(length)}}}})}});document.querySelector('#scene-caption').textContent='';prepareSketchInk()}}
function play(actualDuration){{state.playing=true;reset();
  if(document.querySelector('.planning-workspace,.science-diagram[data-stable-context="true"],.compare-grid,.relation-canvas,.chronology-canvas,.equation-sequence,.v68-exchange,.browser-frame,.desktop-scene'))document.querySelectorAll('#scene-canvas [data-source-fact="true"]').forEach(el=>{{el.classList.remove('hidden');el.classList.add('visible')}});
  if(reducedMotion){{document.querySelectorAll('[data-source-fact="true"]').forEach(el=>{{el.classList.remove('hidden');el.classList.add('visible')}});document.querySelector('#scene-caption').textContent=(AUTHORING.captions||[]).map(item=>item.text).join(' ');state.playing=false;return;}}
  const planned=Math.max(.1,Number(AUTHORING.duration)||4),target=Math.max(.1,Number(actualDuration)||planned),scale=target/planned;
  (AUTHORING.captions||[]).forEach(item=>setTimeout(()=>{{if(state.playing)document.querySelector('#scene-caption').textContent=item.text}},Math.max(0,item.at*scale*1000)));
  AUTHORING.timeline.forEach(op=>setTimeout(()=>{{if(state.playing)run(op.operations||[op])}},Math.max(0,op.at*scale*1000)));
  setTimeout(()=>state.playing=false,Math.max(500,target*1000));
}}
function pause(){{state.playing=false}}
window.engine={{load:(id)=>{{if(id&&id!==AUTHORING.scene_id)return false;reset();return true}},play,pause,run,scenes:()=>[{{id:AUTHORING.scene_id,name:AUTHORING.title}}]}};
window.addEventListener('load',()=>{{prepareSketchInk();animateDrawPaths(document.querySelector('.pw-track'));if(!window.__AIVIDEO_CAPTURE__)play()}});
</script></body></html>"""


def _native_semantic_steps(scene: Any) -> tuple[str, list[tuple[str, str]]] | None:
    """Build small concept maps from explicit source phrases, never invented UI facts."""
    narration = str(getattr(scene, "narration", "") or "")
    sentences = _sentences(narration)
    text = f"{getattr(scene, 'title', '')} {narration}".casefold()

    if (re.search(r"\bfocus disappears\b", text)
            and re.search(r"\bpreserve the focused control\b", text)
            and re.search(r"\brepeat the original test\b", text)):
        candidates = [
            ("Focus loss", next((s for s in sentences if re.search(r"focus disappears", s, re.I)), "")),
            ("Preserve focus", next((s for s in sentences if re.search(r"preserve the focused control", s, re.I)), "")),
            ("Verify the repair", next((s for s in sentences if re.search(r"repeat the original test", s, re.I)), "")),
        ]
        return "repair_path", [(label, detail) for label, detail in candidates if detail]

    if (re.search(r"\buser-visible outcome\b", text)
            and re.search(r"\bfeature slicing\b", text)
            and re.search(r"\bintegration\b", text)
            and re.search(r"\bfirst boundary\b", text)):
        def pick(pattern: str, fallback: str) -> tuple[str, str]:
            sentence = next((s for s in sentences if re.search(pattern, s, re.I)), "")
            match = re.search(pattern, sentence, re.I) if sentence else None
            return ((match.group(0).strip(" .,:;"), sentence) if match
                    else (fallback, sentence))
        candidates = [
            ("Visible outcome", next((s for s in sentences if re.search(r"user-visible outcome", s, re.I)), "")),
            ("Input → request → display", next((s for s in sentences if re.search(r"feature slicing", s, re.I)), "")),
            ("Data shape", next((s for s in sentences if re.search(r"integration exposes disagreements", s, re.I)), "")),
            ("Expected vs observed", next((s for s in sentences if re.search(r"first boundary where", s, re.I)), "")),
        ]
        return "planning_map", [(label, detail) for label, detail in candidates if detail]
    return None


def _body_for_route(scene: Any, scene_id: str, route: str) -> tuple[str, list[str], list[str]]:
    visual = getattr(scene, "visual", {}) or {}
    use_emoji = visual.get("illustration_style") == "emoji"
    ids: list[str] = []
    labels = _source_labels(scene, route)
    warnings: list[str] = []
    composition = ((visual.get("design_skill_contract") or {}).get("composition") or {})
    surface = composition.get("app_surface")
    role = str(getattr(scene, "teaching_role", "") or "").casefold()
    opening_board = visual.get("objectives_slide") or {}
    opening_objectives = [
        str(item).strip() for item in opening_board.get("objectives", [])
        if str(item).strip()
    ][:4] if isinstance(opening_board, dict) else []
    if (visual.get("source_design_native_fallback")
            and role in {"hook", "title", "orientation"}
            and opening_objectives):
        # A long opening may outgrow the supplied player's fixed cue sequence.
        # Keep the lesson's reusable opening composition, but do not turn the
        # spoken script into pretend source code inside an editor window.
        visual["_authoring_element_labels"] = {}
        objective_rows = []
        for index, objective in enumerate(opening_objectives, 1):
            element_id = stable_element_id(
                scene_id, "opening-objective", f"{index}:{objective}"
            )
            ids.append(element_id)
            visual["_authoring_element_labels"][element_id] = objective
            objective_rows.append(
                f'<li id="{element_id}" data-source-fact="true" style="display:grid;'
                f'grid-template-columns:42px minmax(0,1fr);gap:14px;align-items:start;'
                f'padding:0 0 14px;border-bottom:1px solid color-mix(in srgb,var(--text,#f4f7fb) 20%,transparent)">'
                f'<span style="color:var(--accent,#f2b84b);font-weight:800;font-size:clamp(16px,1.8vw,24px)">{index:02d}</span>'
                f'<p style="margin:0;font-size:clamp(15px,1.5vw,22px);line-height:1.35">{_esc(objective)}</p></li>'
            )
        title = _esc(str(getattr(scene, "title", "Lesson overview") or "Lesson overview"))
        title_id = stable_element_id(scene_id, "opening-title", title)
        ids.append(title_id)
        visual["_authoring_element_labels"][title_id] = title
        deliverable = str(opening_board.get("deliverable") or "").strip()
        finish_id = stable_element_id(scene_id, "opening-deliverable", deliverable) if deliverable else ""
        if finish_id:
            ids.append(finish_id)
            visual["_authoring_element_labels"][finish_id] = deliverable
        finish = (
            f'<p id="{finish_id}" class="opening-finish" data-source-fact="true" style="grid-column:1/-1;'
            f'margin:8px 0 0;padding:16px 0 0;border-top:2px solid var(--accent,#f2b84b);'
            f'font-size:clamp(14px,1.35vw,20px);line-height:1.35"><b>By the end</b> '
            f'{_esc(deliverable)}</p>' if deliverable else ""
        )
        body = (
            '<section class="lesson-opening" aria-label="Lesson opening and objectives" '
            'style="box-sizing:border-box;width:100%;height:100%;padding:5.5% 7%;'
            'display:grid;grid-template-columns:minmax(0,1.05fr) minmax(320px,.95fr);'
            'grid-template-rows:auto 1fr auto;column-gap:5%;align-items:center;'
            'background:linear-gradient(135deg,var(--scene-bg,#0c1726),'
            'color-mix(in srgb,var(--scene-bg,#0c1726) 82%,var(--accent,#f2b84b)));'
            'color:var(--text,#f4f7fb);overflow:hidden">'
            '<div style="grid-column:1/-1;align-self:start;font-size:clamp(13px,1.2vw,19px);'
            'font-weight:750;letter-spacing:.14em;text-transform:uppercase;color:var(--accent,#f2b84b)">'
            'Lesson focus</div>'
            f'<h1 id="{title_id}" data-source-fact="true" style="margin:0;max-width:14ch;font-size:clamp(34px,5vw,76px);'
            f'line-height:1.03;letter-spacing:-.035em">{title}</h1>'
            '<ol style="list-style:none;margin:0;padding:0;display:grid;gap:clamp(12px,2vh,24px);'
            'border-left:2px solid var(--accent,#f2b84b);padding-left:22px">'
            + "".join(objective_rows) + '</ol>' + finish + '</section>'
        )
        return body, ids, warnings
    if (route == "process_flow" and surface in {
            "terminal_workspace", "editor_workspace", "terminal", "file_explorer", "debug_workspace"
        } and getattr(scene, "bullets", [])
            and not any(visual.get(k) for k in ("code", "source_code", "lines", "files"))):
        surface = "process_canvas"
        composition["app_surface"] = surface
        if not visual.get("steps") and len(scene.bullets) >= 2:
            labels = [str(b).strip() for b in scene.bullets if str(b).strip()]
    if surface == "browser_exchange" and len(labels) >= 2:
        narration = str(getattr(scene, "narration", "") or "")
        lower = narration.casefold()
        address = str(visual.get("url") or visual.get("address") or "").strip()
        request_text = next((item for item in labels if re.search(r"\brequest\b", item, re.I)), "")
        resource_text = next((item for item in labels if re.search(r"\b(resource|file|path)\b", item, re.I)), "")
        response_text = next((item for item in labels if re.search(r"\b(response|returns?|sends? back)\b", item, re.I)), "")
        display_text = next((item for item in labels if re.search(r"\b(browser|displays?|shows?)\b", item, re.I)
                             and item != request_text), "")
        names = {
            "address": ("web address URL", address or "Web address / URL"),
            "request": (request_text or "HTTP request", "HTTP request"),
            "resource": (resource_text or "page file resource", "Requested page file"),
            "response": (response_text or "response", "HTTP response"),
            "display": (display_text or "browser displays page", "Page displayed in browser"),
        }
        target_ids = {key: stable_element_id(scene_id, f"exchange-{key}", value[0])
                      for key, value in names.items()}
        visual["_authoring_element_labels"] = {
            target_ids[key]: item[0] for key, item in names.items()
            if key != "address" or address
        }
        ids.extend(target for key, target in target_ids.items()
                   if key != "address" or address)
        server_desc = "stores or serves the site's files" if "file" in lower else "receives and handles the request"
        resource_label = "Page file" if "page file" in lower else "Requested resource"
        response_caption = "Response" if "response" in lower else "Page sent back"
        response_wire_id = target_ids["response"] + "-wire"
        request_chip_id = target_ids["request"] + "-label"
        response_chip_id = target_ids["response"] + "-label"
        ids.extend((response_wire_id, request_chip_id, response_chip_id))
        visual["_authoring_element_labels"].update({
            response_wire_id: names["response"][0],
            request_chip_id: names["request"][0],
            response_chip_id: names["response"][0],
        })
        address_markup = (
            f'<div class="exchange-address" id="{target_ids["address"]}" data-source-fact="true">{_esc(address)}</div>'
            if address else '<div class="exchange-address" aria-label="Address bar"></div>'
        )
        body = (
            f'<div class="v68-exchange" data-style="{_esc(visual.get("illustration_style") or "auto")}" aria-label="Browser and server request and response scene">'
            f'<section class="exchange-window exchange-browser" id="exchange-browser">'
            '<div class="exchange-titlebar"><span class="exchange-dots"><i></i><i></i><i></i></span><span>Browser</span></div>'
            f'<div class="exchange-toolbar"><span aria-hidden="true">&#8592;</span><span aria-hidden="true">&#8594;</span><span aria-hidden="true">&#8635;</span>'
            f'{address_markup}</div>'
            '<div class="exchange-browser-body"><div class="exchange-page">'
            '<div class="exchange-page-top"></div><div class="exchange-page-lines"><i></i><i></i><i></i></div>'
            f'<div class="exchange-page-label" id="{target_ids["display"]}" data-source-fact="true">Page content</div>'
            '</div></div></section>'
            f'<section class="exchange-window exchange-server" id="exchange-server">'
            '<div class="exchange-titlebar"><span class="exchange-dots"><i></i><i></i><i></i></span><span>Server</span></div>'
            '<div class="exchange-server-body"><div class="exchange-server-head"><span class="server-rack"><i></i><i></i><i></i></span>'
            f'<div><div class="exchange-server-name">Web server</div><div class="exchange-server-note">{_esc(server_desc)}</div></div></div>'
            '<div class="exchange-section-label">Files held by the server</div>'
            f'<div class="exchange-resource" id="{target_ids["resource"]}" data-source-fact="true"><span class="exchange-file-icon">&lt;/&gt;</span><span>{_esc(resource_label)}</span></div>'
            f'<div class="exchange-log" id="{target_ids["response"]}" data-source-fact="true"><span style="color:#ffcb66">{_esc(response_caption)}</span><br>Page</div>'
            '</div></section>'
            '<svg class="exchange-wires" viewBox="0 0 1000 562" preserveAspectRatio="none" aria-hidden="true">'
            '<defs><marker id="requestHead" markerWidth="12" markerHeight="12" refX="9" refY="6" orient="auto"><path d="M1 1L10 6L1 11Z" fill="#ffb020"/></marker>'
            '<marker id="responseHead" markerWidth="12" markerHeight="12" refX="9" refY="6" orient="auto"><path d="M1 1L10 6L1 11Z" fill="#35d18a"/></marker></defs>'
            f'<g class="exchange-flow exchange-request" id="{target_ids["request"]}" data-source-fact="true"><path d="M450 216 C500 189 545 189 600 216" pathLength="1" data-draw-path="true" fill="none" stroke="#ffb020" stroke-width="7" stroke-linecap="round" marker-end="url(#requestHead)"/></g>'
            f'<g class="exchange-flow exchange-response" id="{response_wire_id}" data-source-fact="true"><path d="M600 394 C545 421 500 421 450 394" pathLength="1" data-draw-path="true" fill="none" stroke="#35d18a" stroke-width="7" stroke-linecap="round" marker-end="url(#responseHead)"/></g>'
            '</svg>'
            f'<div class="exchange-chip exchange-request-chip" id="{request_chip_id}" data-source-fact="true">HTTP request</div>'
            f'<div class="exchange-chip exchange-response-chip" id="{response_chip_id}" data-source-fact="true">HTTP response</div>'
            '<div class="exchange-route-label"><span>Browser</span><b>request &#8594;</b><span>Server</span><b class="return">response &#8592;</b><span>Browser</span></div>'
            '</div>'
        )
        return body, ids, warnings
    if surface == "browser" and len(labels) >= 2:
        fact_ids = [stable_element_id(scene_id, "browser-fact", f"{index}:{label}")
                    for index, label in enumerate(labels[:4])]
        ids.extend(fact_ids)
        visual["_authoring_element_labels"] = dict(zip(fact_ids, labels[:4]))
        address = str(visual.get("url") or visual.get("address") or "")
        address_markup = (f'<div class="browser-address" aria-label="Address bar">{_esc(address)}</div>'
                          if address else '<div class="browser-address" aria-label="Address bar"></div>')
        split = max(1, (len(fact_ids) + 1) // 2)
        panes = []
        for pane_index, (heading, start, end) in enumerate((
            ("Client side", 0, split), ("Server side", split, len(fact_ids))
        )):
            facts = "".join(
                f'<div id="{fact_ids[index]}" class="browser-fact" data-source-fact="true">{_esc(labels[index])}</div>'
                for index in range(start, end)
            )
            if not facts:
                continue
            panes.append(f'<section class="browser-pane"><h2>{heading}</h2>{facts}</section>')
        return (
            '<div class="browser-frame"><div class="browser-window-bar"><span class="window-dot"></span><span>Browser</span></div><div class="browser-toolbar"><span>←</span><span>→</span><span>↻</span>'
            f'{address_markup}</div><div class="browser-content">{"".join(panes)}</div></div>',
            ids, warnings,
        )
    if surface in {"terminal_workspace", "terminal", "editor_workspace", "file_explorer", "debug_workspace"}:
        code = visual.get("code") or visual.get("source_code") or visual.get("lines")
        if isinstance(code, (list, tuple)):
            code = "\n".join(str(item) for item in code)
        code = str(code or "").strip()
        output = str(visual.get("output") or "")
        if not code:
            # Keep the subject's source wording intact. Do not fabricate code
            # to make an editor mockup appear authentic.
            code = str(getattr(scene, "source_excerpt", "") or getattr(scene, "narration", "") or "").strip()
        file_names = visual.get("files") or visual.get("file_tree") or []
        if isinstance(file_names, str):
            file_names = [line.strip() for line in file_names.splitlines() if line.strip()]
        file_names = [str(item.get("name") or item.get("label") or item.get("path") or item)
                      if isinstance(item, dict) else str(item) for item in file_names][:6]
        if surface == "file_explorer":
            rows = []
            for index, name in enumerate(file_names):
                element_id = stable_element_id(scene_id, "file-entry", f"{index}:{name}")
                ids.append(element_id)
                visual.setdefault("_authoring_element_labels", {})[element_id] = name
                rows.append(f'<div class="browser-fact" id="{element_id}" data-source-fact="true">{_esc(name)}</div>')
            return (
                '<div class="browser-frame"><div class="browser-window-bar"><span class="window-dot"></span><span>File Explorer</span></div><div class="browser-toolbar"><span>←</span><span>→</span><span>↑</span>'
                '<div class="browser-address" aria-label="File location"></div></div>'
                f'<div class="browser-pane" style="height:calc(100% - 54px)"><h2>File Explorer</h2>{"".join(rows)}</div></div>',
                ids, warnings,
            )
        if surface == "terminal":
            terminal_id = stable_element_id(scene_id, "terminal-content", code)
            ids.append(terminal_id)
            visual["_authoring_element_labels"] = {terminal_id: code}
            return (
                f'<div class="desktop-scene"><section class="desktop-window editor" style="inset:8% 5% 12% 5%">'
                f'<div class="desktop-titlebar">Terminal</div><div class="desktop-terminal-text" id="{terminal_id}" data-source-fact="true">{_esc(code)}</div>'
                '</section></div>', ids, warnings,
            )
        editor_id = stable_element_id(scene_id, "editor-content", code)
        sidebar_id = stable_element_id(scene_id, "workspace-files", file_names)
        ids.extend([editor_id, sidebar_id])
        visual["_authoring_element_labels"] = {
            editor_id: code, sidebar_id: " ".join(file_names),
        }
        terminal_markup = ""
        if output:
            terminal_id = stable_element_id(scene_id, "terminal-output", output)
            ids.append(terminal_id)
            visual["_authoring_element_labels"][terminal_id] = output
            terminal_markup = (f'<section class="desktop-terminal"><div class="desktop-terminal-heading"><span>PROBLEMS</span><span>OUTPUT</span><u>TERMINAL</u></div>'
                               f'<div id="{terminal_id}" class="desktop-terminal-text" data-source-fact="true">{_esc(output)}</div></section>')
        file_markup = "".join(
            f'<div class="desktop-file-row{" selected" if index == 0 else ""}">{_esc(item)}</div>'
            for index, item in enumerate(file_names)
        )
        if not file_markup:
            file_markup = '<div class="desktop-file-row" style="color:#888">No files supplied in the source</div>'
        editor_title = "Terminal" if surface == "terminal" else "VS Code"
        return (
            f'<div class="desktop-scene"><section class="desktop-window">'
            f'<div class="desktop-titlebar"><span>{editor_title} - Lesson workspace</span><span>−　□　×</span></div>'
            '<div class="desktop-menubar"><span>File</span><span>Edit</span><span>Selection</span><span>View</span><span>Go</span><span>Run</span><span>Terminal</span><span>Help</span></div>'
            '<div class="desktop-content">'
            f'<aside id="{sidebar_id}" class="desktop-sidebar" data-source-fact="true"><h2>EXPLORER</h2>{file_markup}</aside>'
            f'<div><div class="desktop-tab">▣　Source</div><div id="{editor_id}" class="desktop-editor" data-source-fact="true">{_esc(code)}</div></div>'
            f'{terminal_markup}</div><div class="desktop-status"><span>Workspace</span><span>Ln 1, Col 1</span></div></section></div>',
            ids, warnings,
        )
    native_steps = _native_semantic_steps(scene)
    if surface in {"subject_canvas", "process_canvas", "editorial_board", "lesson_canvas"} and native_steps:
        family, steps = native_steps
        if family == "planning_map":
            visual["_authoring_element_labels"] = {}
            step_ids = []
            nodes = []
            glyphs = (
                '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="5" y="6" width="22" height="16" rx="2"/><path d="M11 27h10M16 22v5M10 12h12M10 16h7"/></svg>',
                '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="7" cy="16" r="3"/><circle cx="25" cy="8" r="3"/><circle cx="25" cy="24" r="3"/><path d="M10 15l12-6M10 17l12 6"/></svg>',
                '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M6 10h20M6 16h20M6 22h20"/><circle cx="11" cy="10" r="2"/><circle cx="21" cy="16" r="2"/><circle cx="14" cy="22" r="2"/></svg>',
                '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M6 25V7h20v18zM10 12h12M10 17h5"/><path d="M19 19l3 3 5-6"/></svg>',
            )
            for index, (label, detail) in enumerate(steps):
                element_id = stable_element_id(scene_id, "planning-workspace", f"{index}:{label}:{detail}")
                ids.append(element_id)
                step_ids.append(element_id)
                visual["_authoring_element_labels"][element_id] = detail
                nodes.append(
                    f'<article class="pw-step" id="{element_id}" data-source-fact="true">'
                    f'<span class="pw-mark" aria-hidden="true">{glyphs[min(index, len(glyphs)-1)]}</span>'
                    f'<h2>{_esc(label)}</h2><p>{_esc(detail)}</p></article>'
                )
            title = _esc(str(getattr(scene, "title", "Planning") or "Planning"))
            step_count = len(steps)
            tabs = "".join(
                f'<span class="pw-tab{" active" if index == 0 else ""}">{_esc(label)}</span>'
                for index, (label, _) in enumerate(steps)
            )
            stage_label = "stage" if step_count == 1 else "stages"
            return (
                f'<section class="planning-workspace" data-step-count="{step_count}" style="--step-count:{step_count}" aria-label="Source-grounded planning workspace">'
                f'<header class="pw-titlebar"><strong>{title}</strong>'
                '<span class="pw-window-actions" aria-hidden="true"><i></i><i></i><i></i></span></header>'
                '<nav class="pw-tabs" aria-label="Scene sections">'
                + tabs + '</nav>'
                '<div class="pw-canvas"><svg class="pw-track" viewBox="0 0 1000 64" preserveAspectRatio="none" aria-hidden="true">'
                '<path d="M72 32 H928" pathLength="1" data-draw-path="true"/>'
                '</svg><div class="pw-flow">' + "".join(nodes) + '</div>'
                f'<div class="pw-status">{step_count} grounded {stage_label}</div></div></section>', ids, warnings,
            )
        visual["_authoring_element_labels"] = {}
        nodes = []
        tabs = []
        for index, (label, detail) in enumerate(steps):
            element_id = stable_element_id(scene_id, f"native-{family}", f"{index}:{label}:{detail}")
            ids.append(element_id)
            visual["_authoring_element_labels"][element_id] = detail
            nodes.append(
                f'<article id="{element_id}" class="pw-step" data-source-fact="true">'
                f'<span class="pw-mark" aria-hidden="true">{glyphs[min(index, len(glyphs)-1)]}</span>'
                f'<h2>{_esc(label)}</h2><p>{_esc(detail)}</p></article>'
            )
            tabs.append(f'<span class="pw-tab{" active" if index == 0 else ""}">{_esc(label)}</span>')
        count = len(steps)
        title = _esc(str(getattr(scene, "title", "Lesson") or "Lesson"))
        return (
            f'<section class="planning-workspace" data-step-count="{count}" style="--step-count:{count}" aria-label="Source-grounded {family.replace("_", " ")}">'
            f'<header class="pw-titlebar"><strong>{title}</strong><span class="pw-window-actions" aria-hidden="true"><i></i><i></i><i></i></span></header>'
            '<nav class="pw-tabs" aria-label="Source steps">' + "".join(tabs) + '</nav>'
            '<div class="pw-canvas"><svg class="pw-track" viewBox="0 0 1000 64" preserveAspectRatio="none" aria-hidden="true">'
            '<path d="M72 32 H928" pathLength="1" data-draw-path="true"/></svg>'
            '<div class="pw-flow">' + "".join(nodes) + '</div>'
            f'<div class="pw-status">{count} source steps</div></div></section>', ids, warnings,
        )
    if route == "equation_board":
        expressions = _equation_steps(scene)
        if not expressions:
            warnings.append("equation_route_without_expression_downgraded")
            route = "text_board"
        else:
            steps = []
            for index, expression in enumerate(expressions):
                element_id = stable_element_id(scene_id, "equation", f"{index}:{expression}")
                ids.append(element_id)
                visual.setdefault("_authoring_element_labels", {})[element_id] = expression
                steps.append(
                    f'<div id="{element_id}" class="equation-step" data-source-fact="true">'
                    f'{_esc(expression)}</div>'
                )
                if index < len(expressions) - 1:
                    steps.append('<span class="arrow" aria-hidden="true">&#8594;</span>')
            return (
                f'<div class="board"><div class="equation-sequence">{"".join(steps)}</div></div>',
                ids, warnings,
            )
    if route == "graph":
        values = _graph_values(scene)
        if not values:
            warnings.append("graph_route_without_values_downgraded")
            route = "text_board"
        else:
            points = []
            max_value = max(abs(value) for value in values) or 1
            for index, value in enumerate(values):
                x = 90 + index * (900 / max(1, len(values) - 1))
                y = 230 - (value / max_value) * 150
                points.append(f"{x:.1f},{y:.1f}")
            element_id = stable_element_id(scene_id, "graph", values)
            ids.append(element_id)
            return (
                f'<div class="board"><svg id="{element_id}" data-source-fact="true" viewBox="0 0 1080 280" role="img"'
                f' aria-label="{_esc(getattr(scene, "title", "Source graph"))}">'
                f'<polyline points="90,230 990,230" fill="none" stroke="#7895b2" stroke-width="3"/>'
                f'<polyline points="{" ".join(points)}" fill="none" stroke="#66d9ef" stroke-width="7"'
                f' stroke-linecap="round" stroke-linejoin="round"/></svg></div>',
                ids, warnings,
            )
    if route == "tool_surface":
        code = visual.get("code") or visual.get("source_code") or visual.get("lines")
        if isinstance(code, (list, tuple)):
            code = "\n".join(str(item) for item in code)
        code = str(code or "").strip()
        panels = visual.get("panels") or []
        if not code and panels:
            code = str(panels[0])
        result = str(panels[1]) if len(panels) > 1 else str(visual.get("output") or "")
        if not code:
            warnings.append("tool_route_without_source_code_using_source_text")
            code = getattr(scene, "narration", "") or getattr(scene, "title", "")
        code_id = stable_element_id(scene_id, "tool-code", code)
        result_id = stable_element_id(scene_id, "tool-result", result or "result")
        if result:
            ids.extend((code_id, result_id))
            visual["_authoring_element_labels"] = {code_id: code, result_id: result}
            tool_body = (
                f'<div class="board tool"><pre id="{code_id}" data-source-fact="true">{_esc(code)}</pre>'
                f'<pre id="{result_id}" class="tool-result" data-source-fact="true">{_esc(result)}</pre></div>'
            )
        else:
            ids.append(code_id)
            visual["_authoring_element_labels"] = {code_id: code}
            tool_body = (
                f'<div class="board tool-single"><pre id="{code_id}" '
                f'data-source-fact="true">{_esc(code)}</pre></div>'
            )
        contract = visual.get("design_skill_contract") or {}
        design = contract.get("design") or {}
        grammar = design.get("grammar") or {}
        motifs = set(grammar.get("motifs") or [])
        components = grammar.get("components") or {}
        composition = contract.get("composition") or {}
        learned_window_surface = bool(
            components.get("app_window")
            or components.get("window_titlebar")
            or motifs.intersection({"window", "browser", "editor", "terminal", "screen"})
        )
        use_window_frame = (
            composition.get("layout_variant") == "v68_illustration_led"
            and learned_window_surface
        )
        if use_window_frame:
            tool_body = (
                f'<div class="tool-window"><div class="window-chrome" aria-hidden="true">'
                f'<span class="window-dot"></span><span class="window-dot"></span>'
                f'<span class="window-dot"></span></div>{tool_body}</div>'
            )
        return tool_body, ids, warnings
    if route == "comparison":
        values = labels[:2]
        if len(values) < 2:
            warnings.append("comparison_without_two_source_panels_downgraded")
            route = "text_board"
        else:
            panels = []
            for index, value in enumerate(values):
                element_id = stable_element_id(scene_id, "comparison", f"{index}:{value}")
                ids.append(element_id)
                visual.setdefault("_authoring_element_labels", {})[element_id] = value
                panels.append(f'<section class="compare-card" id="{element_id}" data-source-fact="true"><p>{_esc(value)}</p></section>')
            return f'<div class="board compare-grid">{"".join(panels)}</div>', ids, warnings
    narration = str(getattr(scene, "narration", "") or "")
    biology_text = f"{getattr(scene, 'title', '')} {narration}".casefold()
    if (route in {"process_flow", "diagram", "rich_illustration"}
            and re.search(r"\bchlorophyll\b", biology_text)
            and re.search(r"\bglucose\b", biology_text)
            and re.search(r"\b(?:carbon dioxide|co2)\b", biology_text)
            and re.search(r"\boxygen\b", biology_text)
            and re.search(r"\bwater\b", biology_text)
            and re.search(r"\b(?:light|sunlight)\b", biology_text)):
        sentences = _sentences(narration)
        source_phrases = [
            next((item for item in sentences if re.search(r"light|chlorophyll", item, re.I)), ""),
            next((item for item in sentences if re.search(r"convert|carbon dioxide|water", item, re.I)), ""),
            next((item for item in sentences if re.search(r"oxygen", item, re.I)), ""),
            next((item for item in sentences if re.search(r"glucose", item, re.I)), ""),
        ]
        labels_for_parts = ["Light and chlorophyll", "Carbon dioxide and water become glucose", "Oxygen released", "Glucose used by the plant"]
        visual["_authoring_element_labels"] = {}
        part_ids = []
        for index, phrase in enumerate(source_phrases):
            element_id = stable_element_id(scene_id, "photosynthesis", f"{index}:{phrase or labels_for_parts[index]}")
            part_ids.append(element_id)
            ids.append(element_id)
            visual["_authoring_element_labels"][element_id] = phrase or labels_for_parts[index]
        light_id, conversion_id, oxygen_id, glucose_id = part_ids
        svg = (
            '<section class="science-diagram" data-stable-context="true" aria-label="Photosynthesis inputs, plant, and outputs">'
            '<svg viewBox="0 0 1100 430" role="img" aria-label="Light, carbon dioxide, and water enter a plant. Glucose and oxygen are produced.">'
            '<defs><marker id="photoArrowIn" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M1 1L9 5L1 9Z" fill="var(--accent)"/></marker>'
            '<marker id="photoArrowOut" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M1 1L9 5L1 9Z" fill="var(--accent2)"/></marker></defs>'
            f'<g id="{light_id}" data-source-fact="true"><circle cx="130" cy="105" r="37" fill="color-mix(in srgb,#f5b942 64%,var(--panel))" stroke="#d48b28" stroke-width="3"/>'
            '<path d="M130 48v-20M130 182v-20M73 105H53M207 105h-20M90 65L76 51M190 159l-14-14M170 65l14-14M90 145l-14 14" stroke="#d48b28" stroke-width="4" stroke-linecap="round"/>'
            '<text x="96" y="171">Light</text><path class="flow-line" d="M186 108 C270 92 330 116 414 174" marker-end="url(#photoArrowIn)"/></g>'
            f'<g id="{conversion_id}" data-source-fact="true"><text x="68" y="272">Carbon dioxide</text><path class="flow-line" d="M228 265 C302 258 340 235 412 220" marker-end="url(#photoArrowIn)"/>'
            '<text x="111" y="355">Water</text><path class="flow-line" d="M180 346 C282 337 343 285 424 245" marker-end="url(#photoArrowIn)"/>'
            '<path class="leaf" d="M493 322 C392 267 383 163 490 96 C602 161 602 269 493 322Z"/><path class="vein" d="M493 315 C491 248 490 178 490 105M490 242L435 189M491 212L545 163M491 276L447 243M491 178L529 139"/>'
            '<text x="454" y="355">Plant</text><text class="small-label" x="449" y="201">Chlorophyll</text></g>'
            f'<g id="{oxygen_id}" data-source-fact="true"><path class="flow-line output" d="M586 169 C662 124 714 110 790 110" marker-end="url(#photoArrowOut)"/><circle cx="850" cy="110" r="43" fill="color-mix(in srgb,var(--accent2) 18%,var(--panel))" stroke="var(--accent2)" stroke-width="3"/><text x="818" y="116">Oxygen</text><text class="small-label" x="814" y="174">released</text></g>'
            f'<g id="{glucose_id}" data-source-fact="true"><path class="flow-line output" d="M584 240 C666 284 719 310 790 310" marker-end="url(#photoArrowOut)"/><path d="M812 282h100l22 28-22 28H812l-22-28Z" fill="color-mix(in srgb,var(--accent) 16%,var(--panel))" stroke="var(--accent)" stroke-width="3"/><text x="822" y="316">Glucose</text><text class="small-label" x="798" y="369">used for growth and energy</text></g>'
            '</svg></section>'
        )
        return svg, ids, warnings
    if route in {"process_flow", "worked_sequence"}:
        values = labels[:5]
        if len(values) < 2:
            warnings.append("process_without_two_source_steps_downgraded")
            route = "text_board"
        else:
            visual["_authoring_element_labels"] = {}
            nodes = []
            symbols = (
                '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M5 7h22v18H5zM10 13h12M10 18h8"/></svg>',
                '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="7" cy="16" r="3"/><circle cx="25" cy="8" r="3"/><circle cx="25" cy="24" r="3"/><path d="M10 15l12-6M10 17l12 6"/></svg>',
                '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M6 10h20M6 16h20M6 22h20"/><circle cx="11" cy="10" r="2"/><circle cx="21" cy="16" r="2"/></svg>',
                '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M6 25V7h20v18zM10 12h12"/><path d="M18 19l3 3 6-7"/></svg>',
            )
            for index, value in enumerate(values):
                element_id = stable_element_id(scene_id, "step", f"{index}:{value}")
                ids.append(element_id)
                visual["_authoring_element_labels"][element_id] = value
                nodes.append(
                    f'<article class="pw-step" id="{element_id}" data-source-fact="true">'
                    f'<span class="pw-mark" aria-hidden="true">{symbols[min(index, len(symbols)-1)]}</span>'
                    f'<h2>{_esc(value)}</h2></article>'
                )
            count = len(values)
            title = _esc(str(getattr(scene, "title", "Process") or "Process"))
            return (
                f'<section class="planning-workspace" data-step-count="{count}" style="--step-count:{count}" aria-label="Source-grounded process diagram">'
                f'<header class="pw-titlebar"><strong>{title}</strong><span class="pw-window-actions" aria-hidden="true"><i></i><i></i><i></i></span></header>'
                '<nav class="pw-tabs" aria-label="Process view"><span class="pw-tab active">Source sequence</span></nav>'
                '<div class="pw-canvas"><svg class="pw-track" viewBox="0 0 1000 64" preserveAspectRatio="none" aria-hidden="true">'
                '<path d="M72 32 H928" pathLength="1" data-draw-path="true"/></svg>'
                '<div class="pw-flow">' + "".join(nodes) + '</div>'
                f'<div class="pw-status">{count} source steps</div></div></section>', ids, warnings,
            )
    if route == "timeline":
        values = labels[:6]
        if len(values) < 2:
            warnings.append("timeline_without_two_source_events_downgraded")
            route = "text_board"
        else:
            events = []
            axis_points = []
            count = len(values)
            for index, value in enumerate(values):
                element_id = stable_element_id(scene_id, "timeline-event", f"{index}:{value}")
                ids.append(element_id)
                visual.setdefault("_authoring_element_labels", {})[element_id] = value
                date = re.search(
                    r"\b(?:\d{4}|\d{1,2}(?:st|nd|rd|th)?\s+century|(?:19|20)\d{2}s)\b",
                    value, re.I,
                )
                x = round(70 + index * 860 / max(1, count - 1))
                axis_points.append((x, element_id))
                date_markup = (f'<span class="timeline-date">{_esc(date.group(0))}</span>'
                               if date else "")
                events.append(
                    f'<article class="timeline-event" id="{element_id}" data-source-fact="true" style="--event-index:{index};--event-count:{count}">'
                    f'<span class="timeline-point" aria-hidden="true"></span>{date_markup}'
                    f'<p>{_esc(value)}</p></article>'
                )
            return (
                '<section class="board chronology-canvas" aria-label="Source-grounded timeline">'
                '<svg class="chronology-axis" viewBox="0 0 1000 80" preserveAspectRatio="none" aria-hidden="true">'
                '<path d="M60 40 H940" pathLength="1" data-draw-path="true"/></svg>'
                f'<div class="chronology-events">{"".join(events)}</div></section>', ids, warnings,
            )
    if route == "practice":
        prompt = (
            str(getattr(scene, "question", "") or getattr(scene, "title", ""))
            or (labels[0] if labels else "Try the source task.")
        )
        prompt_id = stable_element_id(scene_id, "practice-prompt", prompt)
        pause_id = stable_element_id(scene_id, "practice-pause", prompt)
        ids.extend((prompt_id, pause_id))
        visual["_authoring_element_labels"] = {prompt_id: prompt}
        return (
            f'<div class="board practice"><div id="{prompt_id}" class="practice-prompt" data-source-fact="true">{_esc(prompt)}</div>'
            f'<div id="{pause_id}" class="pause" data-action-cue="true">Pause and use the evidence in the lesson before continuing.</div></div>',
            ids, warnings,
        )
    if route == "fact_grid":
        facts = visual.get("facts") or []
        if not isinstance(facts, (list, tuple)):
            facts = [facts]
        cards: list[str] = []
        for index, item in enumerate(facts[:6]):
            if isinstance(item, dict):
                heading = str(item.get("heading") or item.get("label") or item.get("title") or "").strip()
                detail = str(item.get("evidence") or item.get("detail") or item.get("text") or "").strip()
                icon_name = str(item.get("icon") or "")
            else:
                heading, detail = str(item).strip(), ""
                icon_name = ""
            if not heading and not detail:
                continue
            if not heading:
                heading, detail = detail, ""
            element_id = stable_element_id(scene_id, "evidence", f"{heading}:{index}")
            ids.append(element_id)
            visual.setdefault("_authoring_element_labels", {})[element_id] = f"{heading} {detail}".strip()
            icon_data = _inline_subject_icon(icon_name) if not use_emoji else ""
            icon_markup = (
                f'<span class="fact-icon"><img alt="" src="{icon_data}"></span>'
                if icon_data else ""
            )
            emoji_markup = f'<span class="source-emoji" aria-hidden="true">{_esc(_source_emoji(heading + " " + detail))}</span>' if use_emoji else ""
            cards.append(
                f'<article id="{element_id}" class="evidence-card" data-source-fact="true">'
                f'{emoji_markup}<span class="fact-index">{index + 1:02d}</span>'
                f'<header>{icon_markup}<h2>{_esc(heading)}</h2></header>'
                f'{f"<p>{_esc(detail)}</p>" if detail else ""}</article>'
            )
        if cards:
            return f'<div class="evidence-grid">{"".join(cards)}</div>', ids, warnings
        warnings.append("fact_grid_without_source_facts_downgraded")
    if route in {"diagram", "rich_illustration", "diagnostic_board"}:
        explicit_edges = visual.get("diagram_edges") or []
        if explicit_edges and all(isinstance(edge, dict) for edge in explicit_edges):
            edges = [
                {"parent": str(edge.get("parent") or "").strip(),
                 "child": str(edge.get("child") or "").strip(),
                 "relation": str(edge.get("relation") or "related to").strip()}
                for edge in explicit_edges[:12]
                if str(edge.get("parent") or "").strip()
                and str(edge.get("child") or "").strip()
            ]
            nodes = []
            node_canonical: dict[str, str] = {}
            raw_labels = list(dict.fromkeys(
                label for edge in edges for label in (edge["parent"], edge["child"])
            ))
            for edge in edges:
                for label in (edge["parent"], edge["child"]):
                    key = label.casefold()
                    if key not in node_canonical:
                        shorter = next((candidate for candidate in sorted(raw_labels, key=len)
                                        if len(candidate) < len(label)
                                        and label.casefold().startswith(candidate.casefold() + " ")), None)
                        canonical_label = shorter or label
                        node_canonical[key] = canonical_label
                        if canonical_label.casefold() not in {item.casefold() for item in nodes}:
                            nodes.append(canonical_label)
            nodes = nodes[:8]
            for edge in edges:
                edge["parent"] = node_canonical.get(edge["parent"].casefold(), edge["parent"])
                edge["child"] = node_canonical.get(edge["child"].casefold(), edge["child"])
            if len(nodes) > 1:
                # Compose an open relationship canvas. It uses source-named
                # objects and source-stated verbs, without filling a row of
                # generic cards. Both chains and branching relationships fit.
                positions = {}
                indegree = {label: 0 for label in nodes}
                outdegree = {label: 0 for label in nodes}
                for edge in edges:
                    if edge["parent"] in outdegree and edge["child"] in indegree:
                        outdegree[edge["parent"]] += 1
                        indegree[edge["child"]] += 1
                is_linear_chain = (
                    len(edges) == len(nodes) - 1
                    and all(value <= 1 for value in indegree.values())
                    and all(value <= 1 for value in outdegree.values())
                )
                if is_linear_chain and 2 <= len(nodes) <= 5:
                    start_x, end_x = (260, 740) if len(nodes) == 2 else (150, 850)
                    for index, label in enumerate(nodes):
                        x = round(start_x + (end_x - start_x) * index / (len(nodes) - 1))
                        positions[label] = (x, 215)
                else:
                    for index, label in enumerate(nodes):
                        angle = (-90 + 360 * index / len(nodes)) * math.pi / 180
                        positions[label] = (round(500 + 320 * math.cos(angle)),
                                            round(215 + 145 * math.sin(angle)))
                node_ids: list[str] = []
                node_markup: list[str] = []
                for index, label in enumerate(nodes):
                    x, y = positions[label]
                    element_id = stable_element_id(scene_id, "relationship-node", f"{index}:{label}")
                    node_ids.append(element_id)
                    ids.append(element_id)
                    visual.setdefault("_authoring_element_labels", {})[element_id] = label
                    radius = 82 if len(nodes) == 2 and is_linear_chain else 69 if is_linear_chain else 58
                    words = label.split()
                    lines: list[str] = []
                    current = ""
                    for word in words:
                        if len(current) + len(word) + 1 > 10 and current:
                            lines.append(current)
                            current = word
                        else:
                            current = f"{current} {word}".strip()
                    if current:
                        lines.append(current)
                    lines = lines[:3]
                    contract = visual.get("design_skill_contract") or {}
                    subject_id = (contract.get("understanding") or {}).get("subject_id") or (contract.get("understanding") or {}).get("subject")
                    comp = contract.get("composition") or {}
                    detail = str(visual.get("visual_detail") or comp.get("visual_detail") or "").casefold()
                    icon_name = _source_icon(
                        label, str(subject_id) if subject_id else None,
                        allow_color_illustration=detail == "detailed",
                    )
                    if icon_name.startswith("emoji/"):
                        visual.setdefault("_authoring_asset_ids", []).append(icon_name)
                    icon_data = (
                        _inline_subject_icon(icon_name, _scene_icon_tint(scene))
                        if icon_name not in {"layers", "shapes", "circle-dot"} else ""
                    )
                    icon_markup = (
                        f'<image href="{icon_data}" x="{x - 27}" y="{y - 62}" width="54" height="54" aria-hidden="true"/>'
                        if icon_data else ""
                    )
                    text_markup = "".join(
                        f'<tspan x="{x}" dy="{0 if line_index == 0 else 23}">{_esc(line)}</tspan>'
                        for line_index, line in enumerate(lines)
                    )
                    node_markup.append(
                        f'<g class="relation-object" id="{element_id}" data-source-fact="true">'
                        f'<circle cx="{x}" cy="{y}" r="{radius}"/>{icon_markup}'
                        f'<text x="{x}" y="{y + (16 if icon_data else -8)}">{text_markup}</text></g>'
                    )
                relation_paths = []
                for edge in edges:
                    parent, child, relation = edge["parent"], edge["child"], edge["relation"]
                    if parent not in positions or child not in positions:
                        continue
                    x1, y1 = positions[parent]
                    x2, y2 = positions[child]
                    dx, dy = x2 - x1, y2 - y1
                    distance = max(1.0, math.hypot(dx, dy))
                    source_radius = 82 if len(nodes) == 2 and is_linear_chain else 69 if is_linear_chain else 58
                    start_x = round(x1 + dx * source_radius / distance)
                    start_y = round(y1 + dy * source_radius / distance)
                    end_x = round(x2 - dx * (source_radius + 3) / distance)
                    end_y = round(y2 - dy * (source_radius + 3) / distance)
                    edge_id = stable_element_id(scene_id, "relationship-edge", f"{parent}:{relation}:{child}")
                    ids.append(edge_id)
                    visual.setdefault("_authoring_element_labels", {})[edge_id] = f"{parent} {relation} {child}"
                    label_x, label_y = round((x1 + x2) / 2), round((y1 + y2) / 2 - 12)
                    curve_x = round((start_x + end_x) / 2 + (end_y - start_y) * .15)
                    curve_y = round((start_y + end_y) / 2 - (end_x - start_x) * .15)
                    relation_paths.append(
                        f'<g id="{edge_id}" data-source-fact="true" class="relation-edge">'
                        f'<path d="M{start_x} {start_y} Q{curve_x} {curve_y} {end_x} {end_y}" pathLength="1" data-draw-path="true" marker-end="url(#relationArrow)"/>'
                        f'<text x="{label_x}" y="{label_y}" class="relation-verb">{_esc(relation)}</text></g>'
                    )
                return (
                    '<section class="board relation-canvas" aria-label="Source-grounded relationship diagram">'
                    '<svg viewBox="0 0 1000 430" role="img" aria-label="Concepts and relationships stated by the source">'
                    '<defs><marker id="relationArrow" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M1 1L9 5L1 9Z" fill="var(--accent2)"/></marker></defs>'
                    + "".join(relation_paths) + "".join(node_markup)
                    + '</svg></section>', ids, warnings,
                )
        if route in {"diagram", "rich_illustration"} and not explicit_edges:
            from .visual_assets import best_source_image, image_data_uri

            source_image = best_source_image(" ".join((
                str(getattr(scene, "title", "") or ""),
                str(getattr(scene, "narration", "") or ""),
                " ".join(labels),
            )))
            if source_image:
                image_src = image_data_uri(str(source_image.get("id") or ""))
                if image_src:
                    image_id = stable_element_id(scene_id, "source-image", str(source_image["id"]))
                    ids.append(image_id)
                    visual.setdefault("_authoring_element_labels", {})[image_id] = str(source_image.get("id"))
                    visual.setdefault("_authoring_asset_ids", []).append(str(source_image["id"]))
                    credit = " · ".join(str(value) for value in (
                        source_image.get("credit"), source_image.get("license"),
                    ) if value)
                    aliases = source_image.get("subjects") or [source_image.get("id")]
                    return (
                        '<figure class="board reference-visual" aria-label="Source-matched reference image">'
                        f'<img id="{image_id}" data-source-fact="true" src="{image_src}" alt="{_esc(aliases[0])}">'
                        f'<figcaption>{_esc(credit)}</figcaption></figure>', ids, warnings,
                    )
        values = labels[:6] or [getattr(scene, "title", "") or "Source concept"]
        nodes = []
        for index, value in enumerate(values):
            element_id = stable_element_id(scene_id, "node", value)
            ids.append(element_id)
            visual.setdefault("_authoring_element_labels", {})[element_id] = value
            nodes.append(f'<span id="{element_id}" class="diagram-term" data-source-fact="true">{_esc(value)}</span>')
        return (
            '<section class="board diagram-board" aria-label="Source concepts">'
            f'<div class="diagram-terms">{"".join(nodes)}</div></section>',
            ids, warnings,
        )
    value = getattr(scene, "narration", "") or getattr(scene, "takeaway", "") or getattr(scene, "title", "")
    text_id = stable_element_id(scene_id, "source-text", value)
    ids.append(text_id)
    visual["_authoring_element_labels"] = {text_id: str(value)}
    return (
        f'<div class="board"><div id="{text_id}" class="source-reading" data-source-fact="true">{_esc(value)}</div></div>',
        ids, warnings,
    )


def _timeline(ids: list[str], narration: str, route: str,
              duration: float, labels: list[str] | dict[str, str] | None = None) -> list[dict[str, Any]]:
    sentences = _sentences(narration) or [narration]
    speech_words = [max(1, len(sentence.split())) for sentence in sentences]
    total_words = max(1, sum(speech_words))
    sentence_starts: list[float] = []
    elapsed = 0
    for count in speech_words:
        sentence_starts.append(round(duration * elapsed / total_words, 3))
        elapsed += count
    operations: list[dict[str, Any]] = []
    for index, element_id in enumerate(ids):
        label = (str(labels.get(element_id, "")) if isinstance(labels, dict)
                 else str(labels[index]) if labels and index < len(labels) else "")
        label_words = _source_tokens(label)
        cue_index = 0
        alignment_score = 0.0
        if label_words:
            ranked = []
            for sentence_index, sentence in enumerate(sentences):
                words = _source_tokens(sentence)
                overlap = len(label_words & words) / max(1, len(label_words))
                ranked.append((overlap, sentence_index))
            alignment_score, cue_index = max(ranked, default=(0.0, 0))
        matched = alignment_score >= 0.18
        # Unmatched items appear as context at the start and are never given a
        # false narration highlight. Only evidence with lexical support gets a
        # phrase-aligned reveal.
        at = sentence_starts[cue_index] if matched else 0.0
        if matched and label:
            # When several scene elements are named in one spoken sentence,
            # stagger their emphasis at the element's actual phrase position.
            # This keeps parent/child and list reveals from flashing together.
            sentence = sentences[cue_index]
            position = sentence.casefold().find(label.casefold())
            if position >= 0:
                prior_words = len(_source_tokens(sentence[:position]))
                sentence_duration = duration * speech_words[cue_index] / total_words
                at += sentence_duration * prior_words / max(1, speech_words[cue_index])
        at = min(round(duration * 0.78, 3), at)
        phrase = sentences[cue_index]
        op_list = [
            {"op": "show", "target": element_id},
        ]
        if matched and route in {"process_flow", "worked_sequence", "practice", "tool_surface", "diagram", "comparison", "fact_grid", "timeline", "rich_illustration", "diagnostic_board"}:
            op_list.append({"op": "highlight", "target": element_id, "value": True})
        operations.append({
            "at": at,
            "cue": phrase if matched else "",
            "evidence": label or phrase,
            "alignment": "matched" if matched else "unmatched_context",
            "alignment_score": round(alignment_score, 3),
            "operations": op_list,
        })
    return operations


def _source_tokens(value: str) -> set[str]:
    stop = {"the", "and", "for", "with", "from", "this", "that", "then", "your", "you"}
    return {
        word for word in re.findall(r"[a-z0-9]+", str(value or "").casefold())
        if (len(word) > 2 or word.isdigit()
            or re.fullmatch(r"[a-z]\d*|\d+[a-z]+", word))
        and word not in stop
    }


def _duration(scene: Any) -> float:
    words = len(str(getattr(scene, "narration", "") or "").split())
    return max(3.0, min(45.0, words / 2.4 + 1.5))


def compile_scene_authoring(
    scene: Any,
    *,
    lesson_id: str = "lesson",
    scene_number: int = 1,
    outdir: str | Path | None = None,
    subject_profile: Any = None,
    teacher: Any = None,
    learner: Any = None,
    explanation_depth: str | None = None,
    presentation_contract: Any = None,
    allow_generated: bool = True,
    reference_mode: str = "library_guided",
) -> AuthoringResult:
    """Compile one eligible scene to a self-contained HTML/SVG artifact."""
    visual = getattr(scene, "visual", None)
    if not isinstance(visual, dict):
        visual = {}
        scene.visual = visual
    compiled = compile_visual_contract(
        scene, subject_profile=subject_profile, teacher=teacher,
        learner=learner, presentation_contract=presentation_contract,
    )
    from .design_skills import compile_design_skills

    treatment_contract = presentation_contract or visual.get("presentation_contract") or {}
    if not isinstance(treatment_contract, dict):
        treatment_contract = getattr(treatment_contract, "__dict__", {}) or {}
    skill_contract = compile_design_skills(
        scene, lesson_id=lesson_id, subject_profile=subject_profile,
        teacher=teacher, learner=learner,
        explanation_depth=explanation_depth,
        visual_detail=visual.get("visual_detail") or treatment_contract.get("visual_detail"),
        allow_v41=treatment_contract.get("allow_v41"),
        theme=visual.get("theme") or treatment_contract.get("theme"),
    )
    if reference_mode == "engine_only":
        # "Engine only" means a newly authored composition, not a blank design
        # process. Preserve the semantically selected surface (browser, editor,
        # diagram, and so on) while excluding donor DOM and donor facts.
        composition = skill_contract.setdefault("composition", {})
        composition["reference_scene_profile"] = {
            "available": False, "reason": "engine_only_generation_requested",
        }
        design = skill_contract.setdefault("design", {})
        grammar = design.setdefault("grammar", {})
        grammar["mode"] = "library_wide_style_and_motion"
        grammar["transfer_policy"] = "reuse_style_tokens_and_motion_only_no_source_scene_or_dom_copy"
        visual["design_skill_contract"] = skill_contract
    scene_id = stable_scene_id(lesson_id, scene_number, getattr(scene, "title", ""))
    source_terms = tuple(str(item) for item in compiled.evidence)
    edit_plan = visual.get("template_edit_plan")
    if edit_plan:
        # Both production and Playground use this same explicit edit contract.
        # Invalid edits stop compilation instead of silently rendering donor facts.
        from .template_editing import apply_edit_plan
        from .design_template_library import get_template, render_template_document
        template_id = str(edit_plan.get("template_id", ""))
        if ":" not in template_id:
            raise ValueError("Template edit plan requires a player:scene template ID")
        player, template_key = template_id.split(":", 1)
        template = get_template(player, template_key)
        if not template or not template.get("html_template"):
            raise ValueError(f"Editable HTML template unavailable: {template_id}")
        narration = str(getattr(scene, "narration", "") or "")
        source = str(getattr(scene, "source_excerpt", "") or narration)
        duration = _duration(scene)
        adapted, values, focus, report = apply_edit_plan(
            template, edit_plan, source=source, narration=narration, duration=duration)
        sentences = _sentences(narration)
        total = max(1, sum(len(s.split()) for s in sentences))
        elapsed = 0
        captions = []
        for sentence in sentences:
            captions.append({"at": duration * elapsed / total, "text": sentence})
            elapsed += len(sentence.split())
        html = render_template_document(adapted, values, captions=captions,
            focus_schedule=focus, duration=duration, scene_id=scene_id,
            document_title=str(getattr(scene, "title", "")))
        from bs4 import BeautifulSoup
        ids = [node["id"] for node in BeautifulSoup(html, "html.parser").find_all(id=True)]
        if len(ids) != len(set(ids)):
            raise ValueError("Adapted template contains duplicate element IDs")
        timeline = [{"at": row["at"] / duration, "at_seconds": row["at"],
                     "cue": row.get("phrase", ""), "alignment": "matched",
                     "operations": [{"action": row.get("action", "highlight"), "target": target}
                                    for target in row["ids"]]} for row in focus]
        path = None
        if outdir is not None:
            target = Path(outdir) / "authoring" / f"{scene_id}.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(html, encoding="utf-8")
            path = str(target.resolve())
            visual["generated_html_scene"] = path
        visual["generated_html_scene_id"] = scene_id
        visual["generated_html_timeline"] = timeline
        if visual.get("source_design"):
            visual["adapted_source_design"] = visual.pop("source_design")
        result = AuthoringResult(scene_id, "generated_html", "editable_template", path,
                                 tuple(ids), tuple(timeline), source_terms, (), ())
        visual["authoring_contract"] = {**result.to_dict(), "template_adaptation": report}
        return result
    if compiled.route == "source_native" or visual.get("source_design"):
        result = AuthoringResult(
            scene_id, "source_native", compiled.route, None, (), (), source_terms,
            ("supplied_source_design_is_authoritative",), (),
        )
        visual["authoring_contract"] = result.to_dict()
        return result
    if not allow_generated:
        # Text and Basic/summary treatments deliberately stay on the vetted
        # v28/general renderer. Keep the audit row, but do not create a
        # generic HTML scene that could accidentally replace it.
        result = AuthoringResult(
            scene_id, "existing_design", compiled.route, None, (), (), source_terms,
            ("generated_authoring_disabled_for_teaching_treatment",), (),
        )
        visual["authoring_contract"] = result.to_dict()
        return result
    design_decision = skill_contract.get("design") or {}
    detailed_v118_adaptation = (
        str(visual.get("teaching_format") or treatment_contract.get("teaching_format") or "")
        == "animated_explainer"
        and str(visual.get("visual_detail") or treatment_contract.get("visual_detail") or "")
        == "detailed"
        and design_decision.get("mode") == "archetype_reference"
        and design_decision.get("player") == "v68"
        and not visual.get("source_design")
    )
    if (not visual.get("adaptive_authoring_eligible", True)
            and not visual.get("force_generated_authoring")
            and not detailed_v118_adaptation):
        result = AuthoringResult(
            scene_id, "existing_design", compiled.route, None, (), (), source_terms,
            ("registered_or_authored_design_is_authoritative",), (),
        )
        visual["authoring_contract"] = result.to_dict()
        return result
    route = skill_contract["composition"]["route"]
    native_steps = _native_semantic_steps(scene)
    if skill_contract["composition"].get("app_surface") in {
        "subject_canvas", "process_canvas", "editorial_board", "lesson_canvas",
    } and native_steps:
        family, _ = native_steps
        route = "diagnostic_board" if family == "repair_path" else "process_flow"
        skill_contract["composition"]["route"] = route
        skill_contract["composition"]["layout_family"] = family
        skill_contract["composition"]["semantic_family"] = family
    from .offline_motion import plan_scene
    narration = str(getattr(scene, "narration", "") or "")
    planned = None
    if (visual.get("requested_layout", "auto") in {"auto", "diagram", "process"}
            and (visual.get("teaching_format") or treatment_contract.get("teaching_format"))
            not in {"quick_text", "detailed_text"}):
        planned = plan_scene(str(getattr(scene, "source_excerpt", "") or narration),
                             narration, visual.get("theme"), visual.get("visual_detail"), _duration(scene))
    if planned:
        fragment, focus, decisions = planned
        body, ids, warnings = "", [c["ids"][0] for c in focus], []
        route = "offline_" + decisions["kind"]
        skill_contract["composition"].update(route=route, app_surface="subject_canvas",
                                             offline_plan=decisions)
        visual["design_skill_contract"] = skill_contract
    else:
        if (route == "diagram" and re.search(r"\bgraph\b", narration, re.I)
                and re.search(r"\bvariables?\b", narration, re.I) and not _graph_values(scene)):
            route = "graph"
        body, ids, warnings = _body_for_route(scene, scene_id, route)
        if "graph_route_without_values_downgraded" in warnings:
            route = skill_contract["composition"]["route"] = "text_board"
    warnings = list(dict.fromkeys(
        [*list(visual.get("adaptive_visual_warnings", [])), *warnings]
    ))
    duration = _duration(scene)
    caption_sentences = _sentences(getattr(scene, "narration", "") or "")
    caption_words = [max(1, len(sentence.split())) for sentence in caption_sentences]
    caption_total = max(1, sum(caption_words))
    caption_elapsed = 0
    captions = []
    for sentence, word_count in zip(caption_sentences, caption_words):
        captions.append({"at": round(duration * caption_elapsed / caption_total, 3),
                         "text": sentence})
        caption_elapsed += word_count
    if planned:
        timeline = [{"at": c["at"], "cue": c["phrase"], "alignment": "matched",
                     "operations": [{"op": c["action"], "target": c["ids"][0]}]} for c in focus]
    else:
        timeline = _timeline(
            ids, getattr(scene, "narration", "") or getattr(scene, "title", ""),
            route, duration,
            visual.get("_authoring_element_labels") or _source_labels(scene, route),
        )
    id_set = set(ids)
    errors = [
        f"timeline_target_missing:{operation.get('target')}"
        for item in timeline for operation in item["operations"]
        if operation.get("target") not in id_set
    ]
    unmatched = sum(item.get("alignment") == "unmatched_context" for item in timeline)
    if unmatched:
        warnings.append(f"{unmatched}_visual_targets_have_no_phrase_match_shown_as_context")
    template_document = None
    template_report: dict[str, Any] | None = None
    if planned:
        from .design_template_library import render_template_document
        template_document = render_template_document(fragment, {}, captions=captions,
            focus_schedule=focus, duration=duration, scene_id=scene_id,
            document_title=str(getattr(scene, "title", "")))
    elif reference_mode != "engine_only" and str(visual.get("visual_detail") or "detailed") == "detailed":
        template_ref = (skill_contract.get("composition") or {}).get("editable_template_reference") or {}
        if template_ref.get("editable") and template_ref.get("id"):
            try:
                from .design_template_library import (
                    get_template, ground_template_slots, render_template_document,
                    slot_fill_report,
                )
                player, template_scene_id = str(template_ref["id"]).split(":", 1)
                template = get_template(player, template_scene_id)
                if template and template.get("html_template"):
                    expected_surface = str((skill_contract.get("composition") or {}).get("app_surface") or "")
                    profile_surfaces = set(
                        (skill_contract.get("composition") or {}).get("reference_scene_profile", {}).get("surfaces", [])
                        or []
                    )
                    surface_requirements = {
                        "diagram_canvas": {"diagram", "network"},
                        "process_canvas": {"diagram", "network", "editor", "terminal"},
                        "tool_surface": {"browser", "editor", "terminal", "file_explorer"},
                        "editorial_board": {"document", "diagram"},
                    }
                    required = surface_requirements.get(expected_surface, set())
                    if route in {"process_flow", "worked_sequence"}:
                        required = {"diagram", "network"}
                    template_surfaces = set(template.get("surfaces", []) or [])
                    observed_surfaces = template_surfaces or profile_surfaces
                    if required and not (required & observed_surfaces):
                        template_report = {
                            "template_id": template["id"], "fallback": True,
                            "reason": "template_surface_does_not_match_scene_role",
                            "expected_surface": expected_surface,
                            "template_surfaces": sorted(observed_surfaces),
                        }
                        template = None
                if template and template.get("html_template"):
                    narration = str(getattr(scene, "narration", "") or "")
                    title = str(getattr(scene, "title", "") or "")
                    evidence = [str(item) for item in (getattr(scene, "bullets", []) or [])]
                    if getattr(scene, "takeaway", ""):
                        evidence.append(str(scene.takeaway))
                    source_excerpt = str(getattr(scene, "source_excerpt", "") or "")
                    if source_excerpt and source_excerpt != narration:
                        evidence.extend(_sentences(source_excerpt))
                    values = ground_template_slots(
                        template, title=title, narration=narration, evidence=evidence,
                    )
                    fill_report = slot_fill_report(template, values)
                    grounded_phrases = sum(bool(value.strip()) for value in values.values())
                    if fill_report["complete"]:
                        duration = _duration(scene)
                        sentence_rows = _sentences(narration)
                        total_words = max(1, sum(max(1, len(row.split())) for row in sentence_rows))
                        caption_plan = []
                        elapsed = 0
                        for sentence in sentence_rows:
                            caption_plan.append({"at": round(duration * elapsed / total_words, 3),
                                                 "text": sentence})
                            elapsed += max(1, len(sentence.split()))
                        template_markup = str(template.get("html_template") or "")
                        existing_ids = set(re.findall(r"\bid=['\"]([^'\"]+)['\"]", template_markup))
                        focus_schedule = []
                        for step in template.get("motion_steps", []):
                            target_ids = []
                            for hint in step.get("targetHints", []):
                                target = str(hint).lstrip("#")
                                if target in existing_ids and target not in target_ids:
                                    target_ids.append(target)
                            if target_ids:
                                focus_schedule.append({
                                    "at": round(max(0.0, min(1.0, float(step.get("at", 0)))) * duration, 3),
                                    "ids": target_ids,
                                })
                        if not focus_schedule:
                            grounded_targets = []
                            for slot in template.get("slots", []):
                                if not str(values.get(str(slot.get("id")), "")).strip():
                                    continue
                                for context in slot.get("context", []):
                                    match = re.search(r"#([A-Za-z][\w-]*)", str(context))
                                    if match and match.group(1) in existing_ids and match.group(1) not in grounded_targets:
                                        grounded_targets.append(match.group(1))
                                        break
                            for index, target in enumerate(grounded_targets):
                                at = duration * index / max(1, len(grounded_targets))
                                focus_schedule.append({"at": round(at, 3), "ids": [target]})
                        if not focus_schedule:
                            app_ids = re.findall(
                                r"<[^>]+id=['\"]([^'\"]+)['\"][^>]*data-app=", template_markup
                            )
                            if app_ids:
                                focus_schedule = [{"at": 0.0, "ids": app_ids}]
                        template_document = render_template_document(
                            template, values, captions=caption_plan,
                            focus_schedule=focus_schedule, duration=duration,
                            document_title=title,
                        )
                        ids = sorted(existing_ids)
                        timeline = [
                            {"at_seconds": item["at"], "cue": caption_plan[min(i, len(caption_plan)-1)]["text"],
                             "evidence": caption_plan[min(i, len(caption_plan)-1)]["text"],
                             "alignment": "matched", "actions": ["highlight"],
                             "targets": item["ids"]}
                            for i, item in enumerate(focus_schedule)
                        ]
                        template_report = {
                            "template_id": template["id"],
                            "player": player,
                            "grounded_slot_count": grounded_phrases,
                            "available_slot_count": len(template.get("slots", [])),
                            "slot_coverage": fill_report,
                            "motion_targets": sum(len(item["ids"]) for item in focus_schedule),
                            "motion_steps": len(focus_schedule),
                            "fallback": False,
                        }
                        warnings.append("adapted_from_blank_editable_library_template")
                    else:
                        overflow = fill_report.get("overflow_slots") or []
                        template_report = {"template_id": template["id"],
                                           "fallback": True,
                                           "reason": ("source_text_exceeds_editable_slot_capacity"
                                                      if overflow else "insufficient_grounded_slot_assignments"),
                                           "grounded_slot_count": grounded_phrases,
                                           "slot_coverage": fill_report}
            except Exception as error:
                template_report = {"fallback": True,
                                   "reason": f"template_adaptation_failed:{type(error).__name__}"}
    data = {
        "scene_id": scene_id,
        "title": getattr(scene, "title", ""),
        "narration": getattr(scene, "narration", "") or getattr(scene, "title", ""),
        "route": route,
        "theme": str(visual.get("theme") or "auto"),
        "palette": str(visual.get("palette") or "adaptive"),
        "illustration_style": str(visual.get("illustration_style") or "auto"),
        "layout_variant": skill_contract["composition"].get("layout_variant", "adaptive_detailed"),
        "duration": duration,
        "captions": captions,
        "timeline": timeline,
        "design_skill_contract": skill_contract,
        "design_grammar": (skill_contract.get("design") or {}).get("grammar") or {},
        "template_adaptation": template_report,
        "asset_attributions": sorted(set(visual.get("_authoring_asset_ids", []))),
    }
    html_text = template_document or _base_document(scene_id, getattr(scene, "title", ""), body, data)
    markup_ids = re.findall(r"\bid=['\"]([^'\"]+)['\"]", html_text, re.I)
    duplicate_ids = sorted({item for item in markup_ids if markup_ids.count(item) > 1})
    if duplicate_ids:
        errors.append("duplicate_html_ids:" + ",".join(duplicate_ids[:8]))
    absent_ids = [item for item in ids if item not in set(markup_ids)]
    if absent_ids:
        errors.append("stable_ids_missing_from_html:" + ",".join(absent_ids[:8]))
    errors = list(dict.fromkeys(errors))
    html_path: str | None = None
    if outdir is not None:
        target_dir = Path(outdir) / "authoring"
        target_dir.mkdir(parents=True, exist_ok=True)
        _copy_authoring_vendor(target_dir)
        target = target_dir / f"{scene_id}.html"
        target.write_text(html_text, encoding="utf-8")
        html_path = str(target.resolve())
        visual["generated_html_scene"] = html_path
    visual["authoring_contract"] = {
        "scene_id": scene_id, "mode": "generated_html",
        "route": route, "duration": duration, "stable_ids": ids,
        "timeline": timeline, "source_terms": list(source_terms),
        "design_skill_contract": skill_contract,
        "template_adaptation": template_report,
        "warnings": warnings, "errors": errors,
    }
    visual["generated_html_scene_id"] = scene_id
    visual["generated_html_timeline"] = timeline
    return AuthoringResult(
        scene_id, "generated_html", route, html_path, tuple(ids),
        tuple(timeline), source_terms, tuple(warnings), tuple(errors),
    )


def compile_plan_authoring(plan: Any, *, lesson_id: str = "lesson",
                           outdir: str | Path | None = None,
                           subject_profile: Any = None, teacher: Any = None,
                           learner: Any = None,
                           explanation_depth: str | None = None,
                           allow_generated: bool = True) -> dict[str, Any]:
    """Compile all scenes and return a serialisable authoring audit."""
    rows: list[dict[str, Any]] = []
    for index, scene in enumerate(getattr(plan, "scenes", []) or [], 1):
        if getattr(scene, "kind", "") in {"quiz", "flashcard"}:
            continue
        row = compile_scene_authoring(
            scene, lesson_id=lesson_id or "lesson", scene_number=index,
            outdir=outdir, subject_profile=subject_profile,
            teacher=teacher, learner=learner,
            explanation_depth=explanation_depth,
            presentation_contract=(getattr(scene, "visual", {}) or {}).get("presentation_contract"),
            allow_generated=allow_generated,
        )
        row_data = row.to_dict()
        row_data["design_skill_contract"] = (
            getattr(scene, "visual", {}) or {}
        ).get("design_skill_contract")
        rows.append(row_data)
    errors = [f"scene {row['scene_id']}: {item}" for row in rows for item in row["errors"]]
    warnings = [f"scene {row['scene_id']}: {item}" for row in rows for item in row["warnings"]]
    for row in rows:
        skill_contract = row.get("design_skill_contract") or {}
        quality = skill_contract.get("quality") or {}
        errors.extend(
            f"scene {row['scene_id']}: {item}"
            for item in quality.get("errors", [])
        )
        warnings.extend(
            f"scene {row['scene_id']}: {item}"
            for item in quality.get("warnings", [])
        )
    index_path = None
    if outdir is not None:
        target_dir = Path(outdir) / "authoring"
        target_dir.mkdir(parents=True, exist_ok=True)
        links = []
        for row in rows:
            if row.get("html_path"):
                filename = Path(row["html_path"]).name
                links.append(
                    f'<li><a href="{html.escape(filename, quote=True)}" target="scene">'
                    f'{html.escape(row["scene_id"])} · {html.escape(row["route"])}</a></li>'
                )
        index_path = str((target_dir / "index.html").resolve())
        Path(index_path).write_text(
            "<!doctype html><meta charset='utf-8'><title>Generated lesson scenes</title>"
            "<h1>Generated lesson scenes</h1><ul>" + "".join(links) + "</ul>",
            encoding="utf-8",
        )
    return {
        "version": "1.0",
        "schema_version": 1,
        "design_contract_version": 1,
        "lesson_id": lesson_id,
        "scene_count": len(rows),
        "generated_count": sum(row["mode"] == "generated_html" for row in rows),
        "source_native_count": sum(row["mode"] == "source_native" for row in rows),
        "existing_design_count": sum(row["mode"] == "existing_design" for row in rows),
        "pattern_reference_count": sum(
            (row.get("design_skill_contract") or {}).get("design", {}).get("mode")
            == "archetype_reference" for row in rows
        ),
        "v28_fallback_count": sum(
            (row.get("design_skill_contract") or {}).get("design", {}).get("mode")
            == "renderer_fallback" for row in rows
        ),
        "design_skills": [
            "source-understanding", "design-retrieval", "scene-composition",
            "narration-motion-sync", "design-quality-gate",
        ],
        "index_path": index_path,
        "errors": errors,
        "warnings": warnings,
        "scenes": rows,
    }


def registered_lesson_authoring_violations(report: dict[str, Any]) -> list[str]:
    """Return generated scenes that bypass a registered lesson's design layers.

    Explicit template edit plans are user-selected and remain valid. Generic
    generated compositions must never replace a registered lesson's supplied
    v118/general/v28 rendering route.
    """
    violations = []
    for row in report.get("scenes", []):
        if (row.get("mode") == "generated_html"
                and row.get("route") != "editable_template"):
            violations.append(
                f"{row.get('scene_id', 'unknown scene')}: generic generated HTML "
                "is not allowed for a registered lesson"
            )
    return violations


__all__ = [
    "AuthoringResult", "compile_plan_authoring", "compile_scene_authoring",
    "stable_element_id", "stable_scene_id",
]
