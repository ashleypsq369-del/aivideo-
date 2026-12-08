"""visual_renderers.py — Clean, purposeful visual design system v2

Every renderer: fn(t, style, **ctx) → PIL.Image (1920×1080)

Design principles
-----------------
- Each visual type has its own background color — no universal dark gradient
- Solid colors with real contrast — no stacking alpha layers
- Proper text wrapping — never truncates mid-word
- Code uses exact VSCode/GitHub Dark token colors
- Diagrams use white/light backgrounds like Figma/Miro
- Terminals use deep navy with Dracula-inspired colors
- NO glow halos on every element — only purposeful highlights
"""
from __future__ import annotations
import math
import re
import textwrap

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

try:
    from pygments import lex
    from pygments.lexers import get_lexer_by_name, guess_lexer
    from pygments.token import Token
    _HAS_PYGMENTS = True
except ImportError:
    _HAS_PYGMENTS = False

from .style_tokens import theme as _theme
from .teaching_visuals import font as _tf, code_font
from .animation_primitives import (
    spring, ease_out, ease_in_out, overshoot,
    lerp, spring_lerp, sequence_offset, phase, clamp,
    typewriter, stroke_line, stroke_path, animated_arrow, arrowhead,
    travel_dot, particle_burst,
    highlight_line as _highlight_line_prim,
    pulse_circle, zoom_region,
    variable_box, bezier_arrow, bezier_point, connection_line,
    node_pop, diff_highlight, ripple_underline, spotlight,
    animated_number,
)

W, H = 1920, 1080

# ══════════════════════════════════════════════════════════════════════════════
# DESIGN SYSTEM — per-visual-type backgrounds and palettes
# ══════════════════════════════════════════════════════════════════════════════

# GitHub Dark / Fireship-style code theme
THEME_CODE = {
    "bg":          (13, 17, 23),      # #0d1117
    "editor_bg":   (22, 27, 34),      # #161b22
    "gutter_bg":   (13, 17, 23),
    "gutter_text": (72, 79, 88),      # #484f58
    "text":        (230, 237, 243),   # #e6edf3
    "keyword":     (255, 123, 114),   # #ff7b72
    "string":      (165, 214, 255),   # #a5d6ff
    "number":      (242, 204, 96),    # #f2cc60
    "comment":     (139, 148, 158),   # #8b949e
    "tag":         (126, 231, 135),   # #7ee787
    "attr":        (255, 123, 114),   # #ff7b72
    "builtin":     (210, 168, 255),   # #d2a8ff
    "operator":    (255, 123, 114),
    "punctuation": (194, 200, 206),   # #c2c8ce
    "default":     (230, 237, 243),
    "tab_bg":      (33, 40, 50),
    "line_hi":     (56, 139, 253, 25),  # rgba accent very subtle
    "cursor":      (248, 248, 248),
    "title_text":  (139, 148, 158),
    "accent":      (88, 166, 255),    # #58a6ff
}

# Clean white diagram background (3Blue1Brown / Figma style)
THEME_DIAGRAM = {
    "bg":           (255, 255, 255),
    "bg_light":     (248, 250, 252),  # #f8fafc
    "border":       (226, 232, 240),  # #e2e8f0
    "text":         (15, 23, 42),     # #0f172a
    "muted":        (100, 116, 139),  # #64748b
    "accent":       (37, 99, 235),    # #2563eb
    "accent_light": (219, 234, 254),  # #dbeafe
    "node_html":    (227, 76, 38),    # HTML orange
    "node_css":     (38, 77, 228),    # CSS blue
    "node_js":      (247, 223, 30),   # JS yellow
    "node_folder":  (234, 179, 8),    # folder yellow
    "node_file":    (100, 116, 139),  # neutral
    "node_default": (99, 102, 241),   # indigo
    "connector":    (203, 213, 225),  # #cbd5e1
    "connector_dark":(148, 163, 184), # #94a3b8
    "grid_line":    (241, 245, 249),  # #f1f5f9
}

# Flow diagram light gray background
THEME_FLOW = {
    "bg":          (248, 250, 252),   # #f8fafc
    "box_bg":      (255, 255, 255),
    "border":      (226, 232, 240),
    "text":        (15, 23, 42),
    "muted":       (100, 116, 139),
    "arrow":       (100, 116, 139),
    "accent":      (37, 99, 235),
    "accent2":     (16, 185, 129),    # green
    "highlight_border": (37, 99, 235),
    "step_colors": [
        (219, 234, 254),  # blue-50
        (220, 252, 231),  # green-50
        (254, 243, 199),  # amber-50
        (243, 232, 255),  # purple-50
        (255, 237, 213),  # orange-50
        (204, 251, 241),  # teal-50
    ],
    "step_borders": [
        (37, 99, 235),
        (16, 185, 129),
        (217, 119, 6),
        (124, 58, 237),
        (234, 88, 12),
        (13, 148, 136),
    ],
}

# Terminal: Dracula-inspired
THEME_TERMINAL = {
    "bg":        (26, 26, 46),    # deep navy
    "chrome":    (40, 42, 54),    # dracula bg
    "text":      (248, 248, 242), # #f8f8f2
    "prompt":    (80, 250, 123),  # #50fa7b green
    "command":   (248, 248, 242),
    "output":    (107, 229, 253), # #6be5fd cyan
    "error":     (255, 85, 85),   # #ff5555
    "comment":   (98, 114, 164),  # dracula comment
    "accent":    (189, 147, 249), # #bd93f9 purple
    "yellow":    (241, 250, 140), # #f1fa8c
    "title_bar": (68, 71, 90),    # title bar
}

# Error/fix panels: Ant Design semantic colors
THEME_ERROR = {
    "error_bg":     (255, 241, 240),  # #fff1f0
    "error_border": (255, 77, 79),    # #ff4d4f
    "error_text":   (130, 10, 10),
    "error_header": (255, 77, 79),
    "fix_bg":       (246, 255, 237),  # #f6ffed
    "fix_border":   (82, 196, 26),    # #52c41a
    "fix_text":     (10, 70, 20),
    "fix_header":   (82, 196, 26),
    "divider":      (240, 240, 240),
    "code_bg":      (22, 27, 34),     # dark editor inside light panels
}

# Light background for definitions, checklists, etc.
THEME_LIGHT = {
    "bg":      (255, 255, 255),
    "bg_soft": (248, 250, 252),
    "text":    (15, 23, 42),
    "muted":   (100, 116, 139),
    "accent":  (37, 99, 235),
    "accent2": (234, 88, 12),
    "border":  (226, 232, 240),
    "card":    (248, 250, 252),
    "green":   (22, 163, 74),
    "red":     (220, 38, 38),
}


# ══════════════════════════════════════════════════════════════════════════════
# TEXT LAYOUT UTILITIES
# ══════════════════════════════════════════════════════════════════════════════

def wrap_text(draw: ImageDraw.ImageDraw, text: str,
             x: int, y: int, max_width: int,
             font: ImageFont.FreeTypeFont,
             color: tuple,
             line_height: int | None = None,
             max_lines: int = 20,
             anchor: str = "lt") -> int:
    """Draw word-wrapped text. Returns y position after last line.

    Never truncates mid-word. Respects max_width precisely.
    Returns the bottom y coordinate of the last drawn line.
    """
    if not text:
        return y
    lh = line_height or (font.size + font.size // 3)
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        try:
            w = draw.textlength(test, font=font)
        except Exception:
            w = len(test) * (font.size * 0.6)
        if w <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    for i, line in enumerate(lines[:max_lines]):
        draw.text((x, y + i * lh), line, font=font, fill=color, anchor=anchor)
    return y + min(len(lines), max_lines) * lh


def measure_text(draw: ImageDraw.ImageDraw, text: str,
                font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    """Return (width, height) of text."""
    try:
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0], bbox[3] - bbox[1]
    except Exception:
        return len(text) * int(font.size * 0.6), font.size


def solid_bg(color: tuple) -> Image.Image:
    """Create a solid color 1920x1080 background."""
    img = Image.new("RGB", (W, H), color[:3])
    return img


def _progress_strip(draw: ImageDraw.ImageDraw, t: float, color: tuple) -> None:
    """Thin progress indicator at bottom of frame."""
    bw = W - 120
    x0, y = 60, H - 10
    draw.rectangle([x0, y, x0 + bw, y + 4], fill=(220, 220, 220))
    fw = max(4, int(bw * clamp(t)))
    draw.rectangle([x0, y, x0 + fw, y + 4], fill=color[:3])


def _scene_title_bar(img: Image.Image, title: str, t: float,
                    bg: tuple, text_color: tuple, accent: tuple) -> None:
    """Draw a clean title bar at top of frame with slide-in animation."""
    draw = ImageDraw.Draw(img)
    bar_h = 72
    alpha = int(255 * ease_out(clamp(t * 4)))
    # Solid title bar
    draw.rectangle([0, 0, W, bar_h], fill=bg[:3])
    # Left accent stripe
    draw.rectangle([0, 0, 6, bar_h], fill=accent[:3])
    # Title text — truncate at 90 chars max, single line
    display = title[:90]
    f = _tf(42, True)
    draw.text((28, bar_h // 2), display, font=f, fill=text_color[:3], anchor="lm")


# ══════════════════════════════════════════════════════════════════════════════
# SYNTAX HIGHLIGHT (GitHub Dark token colors)
# ══════════════════════════════════════════════════════════════════════════════

def _tok_color(ttype) -> tuple:
    C = THEME_CODE
    if not _HAS_PYGMENTS:
        return C["default"]
    if ttype in Token.Keyword or ttype in Token.Keyword.Type:
        return C["keyword"]
    if ttype in Token.Name.Builtin:
        return C["builtin"]
    if ttype in Token.Literal.String or ttype in Token.String:
        return C["string"]
    if ttype in Token.Literal.Number or ttype in Token.Number:
        return C["number"]
    if ttype in Token.Comment:
        return C["comment"]
    if ttype in Token.Operator:
        return C["operator"]
    if ttype in Token.Name.Tag:
        return C["tag"]
    if ttype in Token.Name.Attribute:
        return C["attr"]
    if ttype in Token.Punctuation:
        return C["punctuation"]
    return C["default"]


def _tokenize(code: str, language: str) -> list[list[tuple[str, tuple]]]:
    """Return list-of-lines, each a list of (text, rgb_color) token pairs."""
    if not code.strip():
        return []
    if not _HAS_PYGMENTS:
        return [[(ln, THEME_CODE["default"])] for ln in code.splitlines()]
    try:
        lexer = get_lexer_by_name(language, stripall=False)
    except Exception:
        try:
            lexer = guess_lexer(code)
        except Exception:
            return [[(ln, THEME_CODE["default"])] for ln in code.splitlines()]
    tokens = list(lex(code, lexer))
    lines: list[list[tuple[str, tuple]]] = [[]]
    for ttype, value in tokens:
        col = _tok_color(ttype)
        parts = value.split("\n")
        for i, part in enumerate(parts):
            if part:
                lines[-1].append((part, col))
            if i < len(parts) - 1:
                lines.append([])
    # Remove trailing empty line from tokenizer
    while lines and not lines[-1]:
        lines.pop()
    return lines

def _draw_code_block(img: Image.Image,
                     lines_tokens: list[list[tuple[str, tuple]]],
                     x: int, y: int, w: int, h: int,
                     t: float,
                     font_size: int = 28,
                     highlight_line_idx: int = -1,
                     animate_mode: str = "typewriter") -> None:
    """Draw syntax-highlighted code into an editor chrome area.

    animate_mode: 'typewriter' | 'line_by_line' | 'full'
    """
    draw = ImageDraw.Draw(img, "RGBA")
    C = THEME_CODE
    cf = code_font(font_size)
    gf = code_font(max(14, font_size - 8))
    gutter_w = 56
    line_h = font_size + 8
    n = len(lines_tokens)
    if n == 0:
        return

    if animate_mode == "typewriter":
        visible = max(1, min(n, int(math.ceil(n * min(t * 1.4, 1.0)))))
    elif animate_mode == "line_by_line":
        visible = max(1, min(n, int(n * ease_out(clamp(t)))))
    else:
        visible = n

    for i, line_tokens in enumerate(lines_tokens[:visible]):
        ly = y + 8 + i * line_h
        if ly + line_h > y + h:
            break

        is_typing = (animate_mode == "typewriter" and i == visible - 1 and t < 0.97)
        is_hi = (i == highlight_line_idx)

        # Highlight background — subtle blue tint, not glowing
        if is_hi:
            draw.rectangle([x + gutter_w, ly - 1, x + w, ly + line_h - 1],
                           fill=C["line_hi"])
            draw.rectangle([x + gutter_w, ly - 1, x + gutter_w + 3, ly + line_h - 1],
                           fill=(*C["accent"][:3], 200))

        # Current typing line — barely perceptible tint
        if is_typing:
            draw.rectangle([x + gutter_w, ly - 1, x + w, ly + line_h - 1],
                           fill=(255, 255, 255, 8))

        # Gutter line number
        draw.text((x + gutter_w - 8, ly + font_size // 2), str(i + 1),
                  font=gf, fill=C["gutter_text"], anchor="rm")

        # Token rendering
        line_text = "".join(tok[0] for tok in line_tokens)
        tx = x + gutter_w + 12

        if is_typing:
            line_frac = clamp((n * min(t * 1.4, 1.0)) - i)
            char_count = max(0, int(len(line_text) * clamp(line_frac * 2)))
            drawn_chars = 0
            for tok_text, tok_col in line_tokens:
                if drawn_chars >= char_count:
                    break
                visible_part = tok_text[:max(0, char_count - drawn_chars)]
                draw.text((tx, ly), visible_part, font=cf, fill=tok_col)
                try:
                    bbox = draw.textbbox((tx, ly), visible_part, font=cf)
                    tx = bbox[2]
                except Exception:
                    tx += len(visible_part) * int(font_size * 0.6)
                drawn_chars += len(tok_text)
            # 2px cursor blinks at ~1 Hz
            if int(t * 60) % 60 < 30:
                draw.rectangle([tx + 1, ly + 2, tx + 3, ly + font_size + 2],
                               fill=C["cursor"])
        else:
            line_alpha = int(255 * ease_out(clamp((t - i / n * 0.6) * 5)))
            for tok_text, tok_col in line_tokens:
                col = (*tok_col[:3], line_alpha) if line_alpha < 255 else tok_col[:3]
                draw.text((tx, ly), tok_text, font=cf, fill=col)
                try:
                    bbox = draw.textbbox((tx, ly), tok_text, font=cf)
                    tx = bbox[2]
                except Exception:
                    tx += len(tok_text) * int(font_size * 0.6)


# ══════════════════════════════════════════════════════════════════════════════
# 1. CODE EDITOR — GitHub Dark / VSCode style
# ══════════════════════════════════════════════════════════════════════════════

def render_code_editor(t: float, style: str = "auto", *,
                       title: str = "",
                       code: str = "",
                       language: str = "javascript",
                       definition: str = "",
                       annotation: str = "",
                       highlight_line: int = -1,
                       zoom_to_line: int = -1,
                       **_) -> Image.Image:
    """Frame a short code example inside a content-sized editor."""
    C = THEME_CODE
    img = solid_bg(C["bg"])
    draw = ImageDraw.Draw(img, "RGBA")
    has_def = bool(definition.strip())
    pad = 96
    left_w = 528 if has_def else 0
    gap = 40 if has_def else 0
    editor_x = pad + left_w + gap
    editor_w = W - editor_x - pad
    code_lines = _tokenize(code, language) if code.strip() else []
    editor_h = min(670, max(270, 76 + 47 * len(code_lines)))
    editor_y = max(224, (H - editor_h) // 2)

    draw.text((pad, 96), title, font=_tf(62, True), fill=(230, 237, 243))
    if has_def:
        wrap_text(draw, definition, pad, editor_y + 38, left_w - 36,
                  _tf(34), (205, 216, 228), line_height=47, max_lines=10)

    chrome_t = phase(t, 0.0, 0.2)
    ey = editor_y + round(24 * (1 - chrome_t))

    if chrome_t < 0.01:
        return img

    draw2 = ImageDraw.Draw(img, "RGBA")

    # Main editor background — solid dark, no gradient
    draw2.rounded_rectangle([editor_x, ey, editor_x + editor_w, ey + editor_h],
                            12, fill=C["editor_bg"])

    # Title bar — slightly lighter than editor
    title_bar_h = 44
    draw2.rounded_rectangle([editor_x, ey,
                             editor_x + editor_w, ey + title_bar_h], 12,
                            fill=(30, 36, 46))
    draw2.rectangle([editor_x, ey + 24, editor_x + editor_w, ey + title_bar_h],
                   fill=(30, 36, 46))

    fname_map = {"html": "index.html", "css": "style.css",
                 "javascript": "script.js", "python": "main.py",
                 "bash": "terminal", "sql": "query.sql"}
    fname = fname_map.get(language.lower(), "code")
    tab_x = editor_x + 24
    tab_w = len(fname) * 11 + 24
    draw2.rounded_rectangle([tab_x, ey + 4, tab_x + tab_w, ey + title_bar_h - 2], 6,
                            fill=C["tab_bg"])
    # Active tab indicator — 2px line at top
    draw2.rectangle([tab_x, ey + 4, tab_x + tab_w, ey + 6], fill=C["accent"])
    draw2.text((tab_x + tab_w // 2, ey + 24), fname, font=_tf(22),
               fill=C["title_text"], anchor="mm")

    # Gutter — same bg as editor, dividing line
    gutter_w = 56
    content_y = ey + title_bar_h
    draw2.rectangle([editor_x, content_y, editor_x + gutter_w, ey + editor_h],
                   fill=C["gutter_bg"])
    draw2.line([(editor_x + gutter_w, content_y), (editor_x + gutter_w, ey + editor_h)],
               fill=(40, 50, 65), width=1)

    # ── Code content ─────────────────────────────────────────────────────────────
    if code_lines and chrome_t > 0.05:
        code_t = phase(t, 0.15, 0.95)
        n_lines = len(code_lines)
        # Pick font size to fit without scrolling
        available_h = editor_h - title_bar_h - 16
        font_size = max(22, min(32,
            available_h // max(1, n_lines) - 4))
        _draw_code_block(
            img, code_lines,
            x=editor_x, y=content_y, w=editor_w, h=available_h,
            t=code_t, font_size=font_size,
            highlight_line_idx=highlight_line,
            animate_mode="typewriter"
        )

    # ── Annotation callout — clean, no glow ──────────────────────────────
    if annotation and t > 0.65:
        ann_t = phase(t, 0.65, 0.9)
        ann_draw = ImageDraw.Draw(img, "RGBA")
        ann_text = annotation[:100]
        ann_w = min(editor_w - 40, len(ann_text) * 16 + 48)
        ann_x2 = editor_x + (editor_w - ann_w) // 2
        ann_y2 = ey + editor_h + 12
        ann_draw.rounded_rectangle([ann_x2, ann_y2, ann_x2 + ann_w, ann_y2 + 48],
                                   16, fill=(247, 223, 30, int(220 * ann_t)))
        ann_draw.text((ann_x2 + ann_w // 2, ann_y2 + 24), ann_text,
                      font=_tf(26, True), fill=(0, 0, 0), anchor="mm")

    _progress_strip(draw2, t, C["accent"])
    return img

# ══════════════════════════════════════════════════════════════════════════════
# 2. TREE DIAGRAM — white background, solid color nodes
# ══════════════════════════════════════════════════════════════════════════════

def _node_color_for(label: str, color_hint: str, D: dict) -> tuple[tuple, tuple]:
    """Return (fill_rgb, text_rgb) for a tree node based on its label."""
    l = label.lower()
    # HTML tags
    if any(tag in l for tag in ("html", "head", "body", "div", "span", "p", "h1",
                                 "h2", "h3", "header", "footer", "main", "nav",
                                 "section", "article", "ul", "li", "a", "img",
                                 "<!doctype", "doctype", "<")):
        return (D["node_html"], (255, 255, 255))
    # CSS
    if any(w in l for w in ("css", "style", ".css")):
        return (D["node_css"], (255, 255, 255))
    # JavaScript
    if any(w in l for w in ("js", ".js", "javascript", "script")):
        return (D["node_js"], (0, 0, 0))
    # Folders
    if l.endswith("/") or "folder" in l or "dir" in l:
        return (D["node_folder"], (0, 0, 0))
    # Color hints from spec
    color_map = {
        "accent":  (D.get("node_default", (99, 102, 241)), (255, 255, 255)),
        "accent2": ((234, 88, 12), (255, 255, 255)),
        "muted":   ((148, 163, 184), (255, 255, 255)),
        "green":   ((22, 163, 74), (255, 255, 255)),
        "red":     ((220, 38, 38), (255, 255, 255)),
        "purple":  ((124, 58, 237), (255, 255, 255)),
    }
    if color_hint in color_map:
        return color_map[color_hint]
    return (D["node_default"], (255, 255, 255))


def _default_tree_nodes(title: str, language: str, code: str) -> list[dict]:
    tl = title.lower()
    if any(w in tl for w in ("html", "head", "body", "doctype", "document")):
        return [
            {"label": "<!DOCTYPE html>", "parent": None,             "color": "muted"},
            {"label": "<html>",          "parent": "<!DOCTYPE html>", "color": "accent"},
            {"label": "<head>",          "parent": "<html>",          "color": "accent"},
            {"label": "<body>",          "parent": "<html>",          "color": "accent"},
            {"label": "<title>",         "parent": "<head>",          "color": "muted"},
            {"label": "<meta>",          "parent": "<head>",          "color": "muted"},
            {"label": "<header>",        "parent": "<body>",          "color": "accent2"},
            {"label": "<main>",          "parent": "<body>",          "color": "accent"},
            {"label": "<footer>",        "parent": "<body>",          "color": "muted"},
        ]
    if any(w in tl for w in ("nest", "parent", "child", "element", "tag")):
        return [
            {"label": "<div>",    "parent": None,      "color": "accent"},
            {"label": "<ul>",     "parent": "<div>",   "color": "accent2"},
            {"label": "<li> ×3",  "parent": "<ul>",    "color": "muted"},
            {"label": "<p>",      "parent": "<div>",   "color": "accent2"},
            {"label": "<span>",   "parent": "<p>",     "color": "muted"},
        ]
    if any(w in tl for w in ("folder", "directory", "project", "structure", "file")):
        return [
            {"label": "project/",   "parent": None,        "color": "accent"},
            {"label": "index.html", "parent": "project/",  "color": "accent2"},
            {"label": "style.css",  "parent": "project/",  "color": "accent"},
            {"label": "script.js",  "parent": "project/",  "color": "accent2"},
            {"label": "images/",    "parent": "project/",  "color": "muted"},
        ]
    if any(w in tl for w in ("class", "object", "inherit", "oop", "instance")):
        return [
            {"label": "Animal",   "parent": None,     "color": "accent"},
            {"label": "Dog",      "parent": "Animal", "color": "accent2"},
            {"label": "Cat",      "parent": "Animal", "color": "accent2"},
            {"label": "Labrador", "parent": "Dog",    "color": "muted"},
            {"label": "Siamese",  "parent": "Cat",    "color": "muted"},
        ]
    if any(w in tl for w in ("semantic", "header", "nav", "section", "article")):
        return [
            {"label": "<body>",    "parent": None,       "color": "accent"},
            {"label": "<header>",  "parent": "<body>",   "color": "accent2"},
            {"label": "<nav>",     "parent": "<header>", "color": "muted"},
            {"label": "<main>",    "parent": "<body>",   "color": "accent"},
            {"label": "<article>", "parent": "<main>",   "color": "accent2"},
            {"label": "<section>", "parent": "<main>",   "color": "accent2"},
            {"label": "<footer>",  "parent": "<body>",   "color": "muted"},
        ]
    return [
        {"label": "Root",    "parent": None,    "color": "accent"},
        {"label": "Node A",  "parent": "Root",  "color": "accent2"},
        {"label": "Node B",  "parent": "Root",  "color": "accent2"},
        {"label": "Leaf A1", "parent": "Node A", "color": "muted"},
        {"label": "Leaf B1", "parent": "Node B", "color": "muted"},
    ]


def _layout_nodes(nodes: list[dict]) -> list[dict]:
    """BFS layout: assign x/y positions, parent_pos."""
    label_to_idx = {n["label"]: i for i, n in enumerate(nodes)}
    children: dict[str, list[str]] = {n["label"]: [] for n in nodes}
    roots: list[str] = []
    for n in nodes:
        p = n.get("parent")
        if p and p in children:
            children[p].append(n["label"])
        elif not p:
            roots.append(n["label"])

    levels: list[list[str]] = []
    queue = [(r, 0) for r in roots]
    visited: set[str] = set()
    qi = 0
    while qi < len(queue):
        lbl, lv = queue[qi]; qi += 1
        if lbl in visited:
            continue
        visited.add(lbl)
        while len(levels) <= lv:
            levels.append([])
        levels[lv].append(lbl)
        for child in children.get(lbl, []):
            if child not in visited:
                queue.append((child, lv + 1))

    n_levels = len(levels)
    top_margin = 110
    bot_margin = 80
    usable_h = H - top_margin - bot_margin
    y_step = usable_h // max(1, n_levels - 1) if n_levels > 1 else usable_h // 2

    result: list[dict] = []
    label_to_pos: dict[str, tuple] = {}
    for li, level in enumerate(levels):
        y_pos = top_margin + li * y_step
        n_in_level = len(level)
        x_step = min(300, (W - 200) // max(1, n_in_level))
        x_start = W // 2 - (n_in_level - 1) * x_step // 2
        for ni, lbl in enumerate(level):
            x_pos = x_start + ni * x_step
            parent_lbl = next((n["parent"] for n in nodes if n["label"] == lbl), None)
            parent_pos = label_to_pos.get(parent_lbl)
            orig = next((n for n in nodes if n["label"] == lbl), {})
            entry = dict(orig)
            entry["x"] = x_pos
            entry["y"] = y_pos
            entry["parent_pos"] = parent_pos
            label_to_pos[lbl] = (x_pos, y_pos)
            result.append(entry)
    return result


def render_tree_diagram(t: float, style: str = "auto", *,
                        title: str = "",
                        tree_nodes: list[dict] | None = None,
                        definition: str = "",
                        language: str = "html",
                        code: str = "",
                        **_) -> Image.Image:
    """Clean white tree diagram.

    Nodes are solid colored rectangles matching the technology.
    Lines are thin (#ccc), not glowing.
    Nodes spring in one-by-one, lines draw from parent to child.
    """
    D = THEME_DIAGRAM
    img = solid_bg(D["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    # Title bar
    _scene_title_bar(img, title, t, (248, 250, 252), (15, 23, 42), (37, 99, 235))
    _progress_strip(draw, t, D["accent"])

    if not tree_nodes:
        tree_nodes = _default_tree_nodes(title, language, code)
    if not tree_nodes:
        return render_kinetic_definition(t, style, title=title, definition=definition)

    positioned = _layout_nodes(tree_nodes)
    n_total = len(positioned)
    cf = code_font(24)

    for ni, node in enumerate(positioned):
        node_t = sequence_offset(t, ni, n_total, overlap=0.35)
        nx, ny = node["x"], node["y"]
        label_text = node["label"]
        fill_col, text_col = _node_color_for(label_text, node.get("color", ""), D)
        parent_pos = node.get("parent_pos")

        # Draw connector line BEFORE node (so node sits on top)
        if parent_pos:
            line_t = sequence_offset(t, max(0, ni - 1), n_total, overlap=0.4)
            px, py = parent_pos
            # Elbow: vertical then horizontal
            mid_y = (py + ny) // 2
            path = [(px, py + 28), (px, mid_y), (nx, mid_y), (nx, ny - 28)]
            stroke_path(draw, path, (*D["connector"][:3], int(200 * line_t)), 2, line_t)

        # Node box springs in with scale
        node_w = max(140, len(label_text) * 14 + 24)
        node_h = 54
        box_t = spring(clamp(node_t * 1.3), 280, 22)
        alpha = int(255 * ease_out(clamp(node_t * 2)))

        bx = nx - int(node_w // 2 * max(0.01, box_t))
        by2 = ny - int(node_h // 2 * max(0.01, box_t))
        bw_s = int(node_w * max(0.01, box_t))
        bh_s = int(node_h * max(0.01, box_t))

        if bw_s > 12 and bh_s > 8:
            # Solid fill + 2px border
            draw.rounded_rectangle(
                [bx, by2, bx + bw_s, by2 + bh_s], 6,
                fill=(*fill_col[:3], int(230 * box_t)),
                outline=(*fill_col[:3], int(255 * box_t)),
                width=2)

            if box_t > 0.5 and alpha > 60:
                # Text inside node — monospace, centered
                draw.text((nx, ny), label_text, font=cf,
                          fill=(*text_col[:3], alpha), anchor="mm")

    # Definition annotation — dark text, no glow
    if definition and t > 0.75:
        ann_t = phase(t, 0.75, 1.0)
        draw_def = ImageDraw.Draw(img)
        wrap_text(draw_def, definition,
                  80, H - 90, W - 160, _tf(30),
                  (100, 116, 139, int(220 * ann_t)),
                  line_height=46, max_lines=2)

    return img

# ══════════════════════════════════════════════════════════════════════════════
# 3. FLOW DIAGRAM — light gray bg, clean boxes
# ══════════════════════════════════════════════════════════════════════════════

def _default_flow_steps(title: str, definition: str) -> list[str]:
    combined = (title + " " + definition).lower()
    flows = {
        r"browser.*server|http|request.*response":
            ["Browser", "DNS lookup", "HTTP Request", "Server", "Response", "Render"],
        r"git|stage|commit|push":
            ["Edit files", "git add", "Staging", "git commit", "Local repo", "git push", "Remote"],
        r"css.*cascade|cascade|specificity":
            ["Browser defaults", "External CSS", "<style> block", "Inline style", "Computed"],
        r"fetch|async|await|promise":
            ["JavaScript", "fetch(url)", "Network", "JSON", "await", "DOM update"],
        r"dns|domain|ip":
            ["Browser", "DNS lookup", "IP address", "TCP connect", "HTTP", "Response"],
        r"react|component|render|virtual":
            ["JSX", "Babel", "Virtual DOM", "Diff", "Real DOM"],
        r"cicd|pipeline|deploy|build.*test":
            ["Push code", "CI triggered", "Tests", "Build", "Deploy", "Live"],
        r"sql|query|select|from":
            ["App", "SQL query", "DB engine", "Table scan", "Result"],
    }
    for pattern, steps in flows.items():
        if re.search(pattern, combined):
            return steps
    return ["Input", "Process", "Output", "Result"]


def render_flow_diagram(t: float, style: str = "auto", *,
                        title: str = "",
                        flow_steps: list[str] | None = None,
                        definition: str = "",
                        animate_packet: bool = True,
                        **_) -> Image.Image:
    """Clean flow diagram on light gray background.

    Boxes are white with solid colored borders.
    Arrow draws itself with proper stroke.
    ONE traveling dot at end (solid, no glow trail).
    """
    F = THEME_FLOW
    img = solid_bg(F["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    _scene_title_bar(img, title, t, F["bg"], (15, 23, 42), (37, 99, 235))
    _progress_strip(draw, t, F["step_borders"][0])

    if not flow_steps:
        flow_steps = _default_flow_steps(title, definition)

    n = len(flow_steps)
    # Layout: fit steps horizontally with arrows between
    arrow_w = 36
    min_box_w = 160
    # Total width must fit W - 2*pad
    pad = 60
    available_w = W - 2 * pad
    # box_w * n + arrow_w * (n-1) = available_w
    box_w = min(240, max(min_box_w, (available_w - arrow_w * (n - 1)) // n))
    box_h = 100
    total_w = n * box_w + (n - 1) * arrow_w
    start_x = (W - total_w) // 2
    cy_box = H // 2 - box_h // 2 + 20  # center vertically

    centers: list[tuple[int, int]] = []
    for si, step_text in enumerate(flow_steps):
        bx = start_x + si * (box_w + arrow_w)
        cx_step = bx + box_w // 2
        cy_step = cy_box + box_h // 2
        centers.append((cx_step, cy_step))

        step_t = sequence_offset(t, si, n, overlap=0.3)
        fill_col = F["step_colors"][si % len(F["step_colors"])]
        border_col = F["step_borders"][si % len(F["step_borders"])]

        # Box pops in with scale (no glow)
        box_t = spring(clamp(step_t * 1.5), 250, 24)
        alpha = int(255 * ease_out(clamp(step_t * 2)))

        bw_s = int(box_w * max(0.02, box_t))
        bh_s = int(box_h * max(0.02, box_t))
        bx_s = cx_step - bw_s // 2
        by_s = cy_step - bh_s // 2

        if bw_s > 20:
            # White fill with solid border
            draw.rounded_rectangle(
                [bx_s, by_s, bx_s + bw_s, by_s + bh_s], 10,
                fill=(*fill_col[:3], int(240 * box_t)),
                outline=(*border_col[:3], int(255 * box_t)),
                width=2)

            # Step number badge in border color
            if box_t > 0.3:
                bdg_r = 14
                draw.ellipse([bx_s - bdg_r, by_s - bdg_r,
                               bx_s + bdg_r, by_s + bdg_r],
                             fill=(*border_col[:3], int(220 * box_t)))
                draw.text((bx_s, by_s), str(si + 1),
                          font=_tf(18, True), fill=(255, 255, 255), anchor="mm")

            # Label — dark text, proper wrapping
            if box_t > 0.4 and alpha > 60:
                label_draw = ImageDraw.Draw(img)
                label_lines = textwrap.wrap(step_text, width=max(1, bw_s // 14))
                lh2 = 32
                start_y2 = cy_step - (len(label_lines[:3]) * lh2) // 2
                for li, ln in enumerate(label_lines[:3]):
                    label_draw.text((cx_step, start_y2 + li * lh2), ln,
                                   font=_tf(26 if len(label_lines) > 1 else 28, li == 0),
                                   fill=(*F["text"][:3], alpha), anchor="mm")

        # Arrow to next step — simple line + arrowhead
        if si < n - 1:
            arr_t = sequence_offset(t, si + 0.6, n, overlap=0.4)
            if arr_t > 0.02:
                ax0 = bx_s + bw_s + 2
                ax1 = bx_s + bw_s + arrow_w - 4
                ay = cy_step
                stroke_line(draw, (ax0, ay), (ax1, ay),
                           (*F["arrow"][:3], int(220 * arr_t)), 2, arr_t)
                if arr_t > 0.6:
                    arrowhead(draw, (ax1, ay), (ax0, ay),
                             F["arrow"][:3], 10, (arr_t - 0.6) / 0.4)

    # Traveling dot — solid circle, no glow trail
    if animate_packet and t > 0.65 and len(centers) >= 2:
        pkt_t = phase(t, 0.65, 1.0)
        # Simple interpolation along path
        total_seg = len(centers) - 1
        seg_t = pkt_t * total_seg
        seg_i = min(int(seg_t), total_seg - 1)
        seg_frac = seg_t - seg_i
        p0 = centers[seg_i]
        p1 = centers[min(seg_i + 1, len(centers) - 1)]
        dot_x = int(p0[0] + (p1[0] - p0[0]) * ease_out(seg_frac))
        dot_y = int(p0[1] + (p1[1] - p0[1]) * ease_out(seg_frac))
        dot_r = 10
        # Solid dot, border_color of current step
        dc = F["step_borders"][seg_i % len(F["step_borders"])]
        draw.ellipse([dot_x - dot_r, dot_y - dot_r,
                      dot_x + dot_r, dot_y + dot_r], fill=dc)

    # Definition below boxes
    if definition and t > 0.78:
        ann_t = phase(t, 0.78, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  80, cy_box + box_h + 60, W - 160,
                  _tf(30), (100, 116, 139, int(210 * ann_t)),
                  line_height=46, max_lines=2)

    return img

# ══════════════════════════════════════════════════════════════════════════════
# 4. TERMINAL — Dracula-inspired deep navy
# ══════════════════════════════════════════════════════════════════════════════

def render_terminal(t: float, style: str = "auto", *,
                   title: str = "",
                   code: str = "",
                   definition: str = "",
                   output: str = "",
                   **_) -> Image.Image:
    """Deep navy terminal with Dracula colors.

    Commands type in line by line. Output appears in cyan.
    Error output in red. No glowing text.
    """
    T = THEME_TERMINAL
    img = solid_bg(T["bg"])
    draw = ImageDraw.Draw(img, "RGBA")
    _progress_strip(draw, t, T["prompt"])

    bx, by = 60, 60
    bw, bh = W - 120, H - 160

    # Window slides down from top
    slide = int((1 - spring(clamp(t * 5), 180, 22)) * (-(bh + 20)))
    aby = by + slide

    # Window body
    draw.rounded_rectangle([bx, aby, bx + bw, aby + bh], 12,
                           fill=T["chrome"])

    # Title bar
    tb_h = 44
    draw.rounded_rectangle([bx, aby, bx + bw, aby + tb_h], 12, fill=T["title_bar"])
    draw.rectangle([bx, aby + 24, bx + bw, aby + tb_h], fill=T["title_bar"])

    # Traffic lights — correct spacing (14px diameter, 8px gap)
    tl_data = [(255, 95, 86), (255, 189, 46), (39, 201, 63)]
    for ci, tc in enumerate(tl_data):
        cx2 = bx + 18 + ci * 24
        cy2 = aby + 22
        r = 7
        draw.ellipse([cx2 - r, cy2 - r, cx2 + r, cy2 + r], fill=tc)

    # Window title
    draw.text((bx + bw // 2, aby + 22), f"bash — {title or 'terminal'}  —  120×30",
              font=_tf(22), fill=(160, 165, 180), anchor="mm")

    # Content area
    content_x = bx + 20
    content_y = aby + tb_h + 10
    cf = code_font(30)
    lh = 44

    all_cmd_lines = [l for l in (code or "").strip().splitlines() if l.strip()]
    out_lines = [l for l in (output or "").strip().splitlines() if l.strip()]
    n_cmd = len(all_cmd_lines)
    n_out = len(out_lines)

    # Phase: 0–0.65 type commands, 0.6–1.0 show output
    cmd_progress = clamp(t / 0.65) if t < 0.65 else 1.0
    out_progress = phase(t, 0.60, 1.0)

    visible_cmd = max(1, min(n_cmd, int(math.ceil(n_cmd * cmd_progress * 1.2))))
    visible_out = max(0, min(n_out, int(n_out * ease_out(out_progress))))

    for i, line in enumerate(all_cmd_lines[:visible_cmd]):
        ly = content_y + i * lh
        if ly + lh > aby + bh - 10:
            break
        is_typing = (i == visible_cmd - 1 and cmd_progress < 0.98)

        # Prompt in green, no glow
        draw.text((content_x, ly), "$ ", font=cf, fill=T["prompt"])

        try:
            prompt_w = int(draw.textlength("$ ", font=cf))
        except Exception:
            prompt_w = 44

        cmd_x = content_x + prompt_w
        if is_typing:
            line_frac = clamp((n_cmd * cmd_progress * 1.2 - i))
            chars = max(0, int(len(line) * clamp(line_frac)))
            draw.text((cmd_x, ly), line[:chars], font=cf, fill=T["command"])
            # Blinking cursor at 1 Hz
            if int(t * 60) % 60 < 30:
                try:
                    cw2 = int(draw.textlength(line[:chars], font=cf))
                except Exception:
                    cw2 = chars * 18
                draw.rectangle([cmd_x + cw2 + 1, ly + 4,
                                 cmd_x + cw2 + 3, ly + 36], fill=T["command"])
        else:
            draw.text((cmd_x, ly), line, font=cf, fill=T["command"])

    out_start_y = content_y + visible_cmd * lh + 8
    for i, oline in enumerate(out_lines[:visible_out]):
        ly = out_start_y + i * lh
        if ly + lh > aby + bh - 10:
            break
        alpha = int(255 * ease_out(clamp(out_progress * 2 - i / max(1, n_out))))
        # Error lines in red, regular output in cyan
        is_error = any(w in oline.lower() for w in
                       ("error", "fatal", "failed", "not found", "permission denied"))
        col = T["error"] if is_error else T["output"]
        draw.text((content_x + 8, ly), oline, font=cf,
                  fill=(*col[:3], alpha))

    # Explanation below window
    if definition and t > 0.65:
        exp_t = phase(t, 0.65, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  80, aby + bh + 24, W - 160,
                  _tf(32), (200, 210, 230, int(210 * exp_t)),
                  line_height=48, max_lines=2)

    return img


# ══════════════════════════════════════════════════════════════════════════════
# 5. ERROR / FIX — Ant Design semantic light panels
# ══════════════════════════════════════════════════════════════════════════════

def render_error_fix(t: float, style: str = "auto", *,
                    title: str = "",
                    error_msg: str = "",
                    fix_msg: str = "",
                    error_code: str = "",
                    fix_code: str = "",
                    definition: str = "",
                    language: str = "javascript",
                    **_) -> Image.Image:
    """Light background error/fix panels using Ant Design semantic colors.

    Left: pink/red tinted panel. Right: green tinted panel.
    Code inside uses dark editor on light background.
    Readable text everywhere — dark on light, not white on dark-red.
    """
    E = THEME_ERROR
    img = solid_bg((255, 255, 255))
    draw = ImageDraw.Draw(img, "RGBA")

    _scene_title_bar(img, title, t, (255, 255, 255), (15, 23, 42), (220, 38, 38))
    _progress_strip(draw, t, E["fix_border"])

    pad = 48
    panel_y = 90
    panel_h = H - panel_y - 70
    panel_w = (W - pad * 3) // 2

    for pi, (pmsg, pcode, pbg, pbdr, phdr_col, ptext, panel_label, icon_char) in enumerate([
        (error_msg, error_code, E["error_bg"], E["error_border"],
         E["error_header"], E["error_text"], "Error", "✗"),
        (fix_msg,   fix_code,   E["fix_bg"],   E["fix_border"],
         E["fix_header"],   E["fix_text"],   "Fix",   "✓"),
    ]):
        px = pad + pi * (panel_w + pad)
        # Slide in from sides
        slide = int((1 - spring(clamp(t * 4 - pi * 0.4), 220, 24))
                    * ((-1 if pi == 0 else 1) * (panel_w + 40)))
        actual_x = px + slide

        if abs(slide) > panel_w + 10:
            continue

        panel_t = ease_out(clamp(t * 3 - pi * 0.3))

        # Panel body — light tinted bg, solid border
        draw.rounded_rectangle(
            [actual_x, panel_y, actual_x + panel_w, panel_y + panel_h], 12,
            fill=pbg[:3])
        draw.rounded_rectangle(
            [actual_x, panel_y, actual_x + panel_w, panel_y + panel_h], 12,
            outline=pbdr[:3], width=3)

        # Header strip — solid header_color, white text
        hdr_h = 56
        draw.rounded_rectangle(
            [actual_x, panel_y, actual_x + panel_w, panel_y + hdr_h], 12,
            fill=phdr_col[:3])
        draw.rectangle(
            [actual_x, panel_y + 36, actual_x + panel_w, panel_y + hdr_h],
            fill=phdr_col[:3])
        draw.text((actual_x + panel_w // 2, panel_y + 28),
                  f"{icon_char}  {panel_label}",
                  font=_tf(36, True), fill=(255, 255, 255), anchor="mm")

        # Message text — dark readable text, proper wrapping
        content_y = panel_y + hdr_h + 16
        if pmsg:
            msg_t = phase(t, 0.1 + pi * 0.08, 0.6)
            inner = ImageDraw.Draw(img)
            content_y = wrap_text(
                inner, pmsg,
                actual_x + 20, content_y, panel_w - 40,
                _tf(30), (*ptext[:3], int(230 * msg_t)),
                line_height=44, max_lines=5)
            content_y += 16

        # Code block — dark editor on the light panel
        if pcode and content_y < panel_y + panel_h - 60:
            code_t2 = phase(t, 0.15 + pi * 0.08, 0.95)
            code_lines = _tokenize(pcode, language)
            remaining_h = panel_y + panel_h - content_y - 16
            n_code_lines = len(code_lines)
            fs = max(20, min(26, remaining_h // max(1, n_code_lines) - 6))

            # Dark editor block
            draw.rounded_rectangle(
                [actual_x + 10, content_y,
                 actual_x + panel_w - 10, panel_y + panel_h - 10], 8,
                fill=THEME_CODE["editor_bg"])
            _draw_code_block(
                img, code_lines,
                x=actual_x + 10, y=content_y, w=panel_w - 20,
                h=remaining_h + 10,
                t=code_t2, font_size=fs, animate_mode="line_by_line")

    # Definition below panels
    if definition and t > 0.82:
        ann_t = phase(t, 0.82, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  80, panel_y + panel_h + 20, W - 160,
                  _tf(30), (100, 116, 139, int(190 * ann_t)),
                  line_height=46, max_lines=2)

    return img

# ══════════════════════════════════════════════════════════════════════════════
# 6. KINETIC DEFINITION — clean white bg
# ══════════════════════════════════════════════════════════════════════════════

def render_kinetic_definition(t: float, style: str = "auto", *,
                              title: str = "",
                              definition: str = "",
                              code: str = "",
                              language: str = "text",
                              **_) -> Image.Image:
    """Clean white background: large term flies in, definition in dark text.

    Term: 96px bold, single accent color, NO glow.
    Definition: 40px regular, #374151, proper word-by-word reveal.
    Underline: solid 4px accent color.
    """
    L = THEME_LIGHT
    img = solid_bg(L["bg"])
    draw = ImageDraw.Draw(img, "RGBA")
    _progress_strip(draw, t, L["accent"])

    # Title flies in from top
    title_t = spring(clamp(t * 4), 220, 22)
    title_y = int(lerp(-80, 180, title_t))
    alpha = int(255 * ease_out(clamp(t * 4)))
    draw.text((W // 2, title_y), title, font=_tf(88, True),
              fill=(*L["accent"][:3], alpha), anchor="mm")

    # Solid underline — no wave, no glow
    if title_t > 0.6:
        ul_t = phase(t, 0.2, 0.55)
        # Measure title width roughly
        try:
            tw = int(draw.textlength(title, font=_tf(88, True)))
        except Exception:
            tw = len(title) * 52
        ul_w = int(min(W - 400, tw) * ul_t)
        if ul_w > 0:
            draw.rectangle(
                [W // 2 - ul_w // 2, title_y + 58,
                 W // 2 + ul_w // 2, title_y + 62],
                fill=L["accent2"][:3])

    # Definition — word-by-word reveal, proper dark text
    if definition and t > 0.15:
        words = definition.split()
        n_words = len(words)
        lines_def = textwrap.wrap(definition, width=52)
        y_start = 300
        word_idx = 0
        def_draw = ImageDraw.Draw(img)
        for li, line in enumerate(lines_def[:6]):
            line_words = line.split()
            # Measure line for centering
            try:
                lw = int(def_draw.textlength(line, font=_tf(42)))
            except Exception:
                lw = len(line) * 24
            lx = W // 2 - lw // 2
            ly2 = y_start + li * 60

            for wi, word in enumerate(line_words):
                global_wi = word_idx + wi
                word_t = phase(t,
                               0.15 + global_wi * (0.55 / max(1, n_words)),
                               0.85)
                wt_ease = spring(clamp(word_t * 2), 300, 24)
                wy = int(lerp(ly2 + 28, ly2, wt_ease))
                wa = int(255 * ease_out(clamp(word_t * 3)))
                # Alternate: every 4th word gets accent2 color for variety
                col = L["text"][:3] if wi % 4 != 1 else L["accent2"][:3]
                def_draw.text((lx, wy), word + " ", font=_tf(42),
                              fill=(*col, wa))
                try:
                    bbox = def_draw.textbbox((lx, wy), word + " ", font=_tf(42))
                    lx = bbox[2]
                except Exception:
                    lx += len(word) * 25 + 10
            word_idx += len(line_words)

    # Optional code snippet at bottom
    if code and t > 0.55:
        code_t2 = phase(t, 0.55, 1.0)
        code_lines = _tokenize(code, language)
        n_cl = len(code_lines)
        snippet_h = min(260, n_cl * 36 + 30)
        snippet_x = W // 2 - 500
        snippet_y = H - snippet_h - 60
        slide_up = int((1 - ease_out(clamp(code_t2 * 2))) * 50)
        sy2 = snippet_y + slide_up

        draw.rounded_rectangle(
            [snippet_x, sy2, snippet_x + 1000, sy2 + snippet_h], 10,
            fill=THEME_CODE["editor_bg"])
        _draw_code_block(
            img, code_lines,
            x=snippet_x, y=sy2 + 10, w=1000, h=snippet_h - 20,
            t=code_t2, font_size=28, animate_mode="full")

    return img


# ══════════════════════════════════════════════════════════════════════════════
# 7. COMPARISON (before / after)
# ══════════════════════════════════════════════════════════════════════════════

def render_comparison(t: float, style: str = "auto", *,
                      title: str = "",
                      before_code: str = "",
                      after_code: str = "",
                      before_label: str = "Before",
                      after_label: str = "After",
                      language: str = "html",
                      definition: str = "",
                      diff_lines: list[int] | None = None,
                      **_) -> Image.Image:
    """Side-by-side before/after with git-diff highlights."""
    img = solid_bg((255, 255, 255))
    draw = ImageDraw.Draw(img, "RGBA")

    _scene_title_bar(img, title, t, (255, 255, 255), (15, 23, 42), (37, 99, 235))
    _progress_strip(draw, t, (37, 99, 235))

    pad = 50
    panel_y = 90
    panel_h = H - panel_y - 70
    panel_w = (W - pad * 3) // 2

    for pi, (pcode, plabel, border_col, hdr_col) in enumerate([
        (before_code, before_label, (220, 38, 38),   (254, 226, 226)),
        (after_code,  after_label,  (22, 163, 74),   (220, 252, 231)),
    ]):
        px = pad + pi * (panel_w + pad)
        slide_x = int((1 - spring(clamp(t * 4 - pi * 0.4), 220, 24))
                      * ((-1 if pi == 0 else 1) * 240))
        actual_x = px + slide_x

        panel_t = ease_out(clamp(t * 3 - pi * 0.3))

        # Panel
        draw.rounded_rectangle(
            [actual_x, panel_y, actual_x + panel_w, panel_y + panel_h], 12,
            fill=(255, 255, 255))
        draw.rounded_rectangle(
            [actual_x, panel_y, actual_x + panel_w, panel_y + panel_h], 12,
            outline=(*border_col, int(220 * panel_t)), width=3)

        # Header
        hdr_h = 54
        draw.rounded_rectangle(
            [actual_x, panel_y, actual_x + panel_w, panel_y + hdr_h], 12,
            fill=(*hdr_col[:3], int(240 * panel_t)))
        draw.rectangle(
            [actual_x, panel_y + 36, actual_x + panel_w, panel_y + hdr_h],
            fill=(*hdr_col[:3], int(240 * panel_t)))
        icon = "✗" if pi == 0 else "✓"
        icon_col = border_col
        draw.text((actual_x + panel_w // 2, panel_y + 27),
                  f"{icon}  {plabel}",
                  font=_tf(36, True), fill=(*icon_col, int(255 * panel_t)), anchor="mm")

        if pcode:
            code_t2 = phase(t, 0.1 + pi * 0.08, 0.95)
            code_lines = _tokenize(pcode, language)
            # diff highlights on after panel
            if diff_lines and pi == 1:
                dl_draw = ImageDraw.Draw(img, "RGBA")
                for dl in diff_lines:
                    if 0 <= dl < len(code_lines):
                        dl_t = phase(t, 0.4, 0.8)
                        line_top = panel_y + hdr_h + 8 + dl * 32
                        dl_draw.rectangle(
                            [actual_x, line_top, actual_x + panel_w, line_top + 30],
                            fill=(220, 252, 231, int(120 * dl_t)))
                        dl_draw.rectangle(
                            [actual_x, line_top, actual_x + 4, line_top + 30],
                            fill=(*border_col, int(220 * dl_t)))

            fs2 = max(18, min(26, (panel_h - hdr_h - 20) // max(1, len(code_lines)) - 4))
            # Dark editor inside each panel
            draw.rounded_rectangle(
                [actual_x + 6, panel_y + hdr_h + 6,
                 actual_x + panel_w - 6, panel_y + panel_h - 6], 8,
                fill=THEME_CODE["editor_bg"])
            _draw_code_block(
                img, code_lines,
                x=actual_x + 6, y=panel_y + hdr_h + 6,
                w=panel_w - 12, h=panel_h - hdr_h - 12,
                t=code_t2, font_size=fs2, animate_mode="line_by_line")

    # Center divider
    div_t = phase(t, 0.05, 0.4)
    div_x = W // 2
    div_h = int((H - panel_y - 70) * div_t)
    draw.rectangle([div_x - 1, panel_y, div_x + 1, panel_y + div_h],
                  fill=(203, 213, 225))

    if definition and t > 0.82:
        ann_t = phase(t, 0.82, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  80, panel_y + panel_h + 16, W - 160,
                  _tf(30), (100, 116, 139, int(190 * ann_t)),
                  line_height=46, max_lines=2)

    return img

# ══════════════════════════════════════════════════════════════════════════════
# 8. VARIABLE MEMORY DIAGRAM
# ══════════════════════════════════════════════════════════════════════════════

def _default_variables(title: str, code: str, language: str) -> list[dict]:
    tl = title.lower()
    if any(w in tl for w in ("const", "let", "var", "variable", "type")):
        return [
            {"name": "name",   "value": '"Alice"', "type": "string"},
            {"name": "age",    "value": "25",       "type": "number"},
            {"name": "active", "value": "true",     "type": "boolean"},
        ]
    if any(w in tl for w in ("object", "dict", "map", "hash")):
        return [
            {"name": "user",  "value": "{ ... }",   "type": "object", "heap": True},
            {"name": "ptr",   "value": "→ user",    "type": "ref",    "points_to": "user"},
        ]
    if any(w in tl for w in ("array", "list", "items")):
        return [
            {"name": "nums",  "value": "[1,2,3,4]", "type": "array"},
            {"name": "first", "value": "1",           "type": "number"},
            {"name": "len",   "value": "4",           "type": "number"},
        ]
    return [
        {"name": "x", "value": "10", "type": "number"},
        {"name": "y", "value": "20", "type": "number"},
        {"name": "z", "value": "x + y", "type": "expression"},
    ]


def render_variable_memory(t: float, style: str = "auto", *,
                           title: str = "",
                           variables: list[dict] | None = None,
                           definition: str = "",
                           code: str = "",
                           language: str = "javascript",
                           **_) -> Image.Image:
    """Variable memory diagram on white background."""
    L = THEME_LIGHT
    D = THEME_DIAGRAM
    img = solid_bg(L["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    _scene_title_bar(img, title, t, L["bg"], L["text"], L["accent"])
    _progress_strip(draw, t, L["accent"])

    if not variables:
        variables = _default_variables(title, code, language)

    stack_vars = [v for v in variables if not v.get("heap")]
    heap_vars  = [v for v in variables if v.get("heap")]

    var_col_pool = [
        ((37, 99, 235), (255, 255, 255)),
        ((16, 185, 129), (255, 255, 255)),
        ((124, 58, 237), (255, 255, 255)),
        ((234, 88, 12), (255, 255, 255)),
    ]

    var_positions: dict[str, tuple] = {}
    for vi, var in enumerate(stack_vars):
        var_t = sequence_offset(t, vi, max(len(stack_vars), 1), overlap=0.3)
        vx, vy = 80, 110 + vi * 160
        fill_col, text_col = var_col_pool[vi % len(var_col_pool)]
        box_t = spring(clamp(var_t * 2), 280, 24)
        alpha = int(255 * ease_out(clamp(var_t * 2)))
        box_w, box_h = 340, 130

        if box_t > 0.05:
            draw.rounded_rectangle(
                [vx, vy, vx + box_w, vy + box_h], 10,
                fill=(*fill_col, int(220 * box_t)),
                outline=(*fill_col, int(255 * box_t)), width=2)
            if box_t > 0.3:
                draw.text((vx + box_w // 2, vy + 36), var["name"],
                          font=_tf(26, True),
                          fill=(*text_col, int(230 * box_t)), anchor="mm")
                draw.line([(vx + 12, vy + 56), (vx + box_w - 12, vy + 56)],
                         fill=(*text_col, int(80 * box_t)), width=1)
            if box_t > 0.5:
                vt_val = clamp((var_t - 0.5) * 2)
                chars = max(0, int(len(str(var.get("value", ""))) * vt_val))
                val_str = str(var.get("value", ""))[:chars]
                draw.text((vx + box_w // 2, vy + 90), val_str,
                          font=code_font(32),
                          fill=(*text_col, int(220 * box_t)), anchor="mm")

        var_positions[var["name"]] = (vx + box_w, vy + box_h // 2)

    heap_positions: dict[str, tuple] = {}
    for hi, var in enumerate(heap_vars):
        heap_t = sequence_offset(t, len(stack_vars) + hi, len(variables), overlap=0.3)
        hx = W - 480
        hy = 110 + hi * 160
        fill_col, text_col = var_col_pool[(len(stack_vars) + hi) % len(var_col_pool)]
        box_t = spring(clamp(heap_t * 2), 250, 22)

        if box_t > 0.05:
            draw.rounded_rectangle(
                [hx, hy, hx + 360, hy + 130], 10,
                fill=(*fill_col, int(30 * box_t)),
                outline=(*fill_col, int(200 * box_t)), width=2)
            draw.text((hx + 180, hy + 36), var["name"],
                      font=_tf(28, True),
                      fill=(*fill_col, int(230 * box_t)), anchor="mm")
            draw.text((hx + 180, hy + 90), str(var.get("value", "")),
                      font=code_font(28),
                      fill=(15, 23, 42, int(200 * box_t)), anchor="mm")
        heap_positions[var["name"]] = (hx, hy + 65)

    # Pointer arrows
    for var in stack_vars:
        pts = var.get("points_to")
        if pts and pts in heap_positions and var["name"] in var_positions:
            arr_t = phase(t, 0.5, 0.9)
            p0 = var_positions[var["name"]]
            p1 = heap_positions[pts]
            bezier_arrow(draw, p0, (p0[0] + 60, p0[1]),
                        (p1[0] - 60, p1[1]), p1,
                        (37, 99, 235), 2, arr_t)

    # Code snippet
    if code and t > 0.0:
        code_x = 480
        code_w2 = W - code_x - (520 if heap_vars else 80)
        code_t2 = phase(t, 0.0, 0.85)
        lines_toks = _tokenize(code, language)
        fs = max(22, min(32, (H - 220) // max(1, len(lines_toks)) - 4))
        draw.rounded_rectangle(
            [code_x, 100, code_x + code_w2, H - 70], 12,
            fill=THEME_CODE["editor_bg"])
        _draw_code_block(img, lines_toks,
                         x=code_x, y=100, w=code_w2, h=H - 170,
                         t=code_t2, font_size=fs, animate_mode="typewriter")

    if definition and t > 0.75:
        ann_t = phase(t, 0.75, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  80, H - 56, W - 160,
                  _tf(28), (100, 116, 139, int(190 * ann_t)),
                  line_height=42, max_lines=1)

    return img


# ══════════════════════════════════════════════════════════════════════════════
# 9. CALL STACK
# ══════════════════════════════════════════════════════════════════════════════

def _default_call_stack(title: str) -> list[str]:
    tl = title.lower()
    if "recursion" in tl:
        return ["main()", "factorial(5)", "factorial(4)",
                "factorial(3)", "factorial(2)", "factorial(1)"]
    if "async" in tl or "fetch" in tl:
        return ["main()", "fetchData()", "fetch(url)", "[Promise pending]"]
    if "event" in tl:
        return ["main()", "addEventListener()", "onClick()", "handleClick()"]
    return ["main()", "functionA()", "functionB()", "innerFn()"]


def render_call_stack(t: float, style: str = "auto", *,
                     title: str = "",
                     frames: list[str] | None = None,
                     definition: str = "",
                     code: str = "",
                     language: str = "javascript",
                     **_) -> Image.Image:
    """Animated call stack on clean white background."""
    L = THEME_LIGHT
    img = solid_bg(L["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    _scene_title_bar(img, title, t, L["bg"], L["text"], L["accent"])
    _progress_strip(draw, t, L["accent"])

    if not frames:
        frames = _default_call_stack(title)

    visible = max(1, min(len(frames), int(len(frames) * ease_out(clamp(t * 1.4)))))
    sx, sy = 160, 110
    fw, fh, fgap = 500, 88, 6
    stack_base_y = sy + (len(frames) - 1) * (fh + fgap)

    draw.text((sx + fw // 2, sy - 30), "Call Stack",
              font=_tf(36, True),
              fill=(*L["accent"][:3], int(220 * phase(t, 0, 0.3))), anchor="mm")

    frame_colors = [
        (37, 99, 235),
        (16, 185, 129),
        (124, 58, 237),
        (234, 88, 12),
        (220, 38, 38),
        (13, 148, 136),
    ]

    for fi in range(visible):
        frame_name = frames[fi]
        fy = stack_base_y - fi * (fh + fgap)
        frame_t = sequence_offset(t, fi, len(frames), overlap=0.25)
        is_active = (fi == visible - 1)

        col = frame_colors[fi % len(frame_colors)]
        # Slide in from right
        slide = int((1 - spring(clamp(frame_t * 2), 240, 26)) * 300)
        fx = sx + slide

        draw.rounded_rectangle(
            [fx, fy, fx + fw, fy + fh], 8,
            fill=(*col, int(50 if is_active else 20) * int(ease_out(frame_t) * 10)),
            outline=(*col, int(240 if is_active else 100)),
            width=3 if is_active else 1)

        # Active frame label
        if is_active and frame_t > 0.4:
            # Bold left indicator
            draw.rectangle([fx, fy, fx + 5, fy + fh], fill=(*col, 255))

        draw.text((fx + 24, fy + fh // 2), frame_name,
                  font=code_font(28),
                  fill=(*col, int(240 * ease_out(frame_t))), anchor="lm")

    # Code on right
    if code:
        code_x2 = sx + fw + 80
        code_w2 = W - code_x2 - 60
        lines_toks = _tokenize(code, language)
        code_t2 = phase(t, 0.05, 0.9)
        fs2 = max(22, min(30, (H - 280) // max(1, len(lines_toks)) - 4))
        draw.rounded_rectangle(
            [code_x2, 100, code_x2 + code_w2, H - 60], 12,
            fill=THEME_CODE["editor_bg"])
        _draw_code_block(img, lines_toks,
                         x=code_x2, y=100, w=code_w2, h=H - 160,
                         t=code_t2, font_size=fs2,
                         highlight_line_idx=min(visible - 1, len(lines_toks) - 1),
                         animate_mode="line_by_line")

    if definition and t > 0.75:
        ann_t = phase(t, 0.75, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  80, H - 56, W - 160, _tf(28),
                  (100, 116, 139, int(180 * ann_t)),
                  line_height=42, max_lines=1)

    return img

# ══════════════════════════════════════════════════════════════════════════════
# 10. CONCEPT MAP (central concept + satellites)
# ══════════════════════════════════════════════════════════════════════════════

def _default_satellites(title: str, defn: str) -> list[str]:
    tl = (title + " " + defn).lower()
    if "html" in tl:   return ["Structure", "Semantics", "Elements", "Attributes", "Nesting"]
    if "css" in tl:    return ["Selectors", "Properties", "Box model", "Flexbox", "Grid"]
    if "javascript" in tl: return ["Variables", "Functions", "DOM", "Events", "Async"]
    if "git" in tl:    return ["Commit", "Branch", "Merge", "Push", "Pull"]
    if "react" in tl:  return ["Components", "Props", "State", "Hooks", "JSX"]
    return ["Concept A", "Concept B", "Concept C", "Concept D", "Concept E"]


def render_concept_map(t: float, style: str = "auto", *,
                       title: str = "",
                       satellites: list[str] | None = None,
                       definition: str = "",
                       **_) -> Image.Image:
    """Clean concept map on white background — no glow, solid colors."""
    L = THEME_LIGHT
    D = THEME_DIAGRAM
    img = solid_bg(L["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    _scene_title_bar(img, title, t, L["bg"], L["text"], L["accent"])
    _progress_strip(draw, t, L["accent"])

    if not satellites:
        satellites = _default_satellites(title, definition)

    cx2, cy2 = W // 2, H // 2 + 20
    core_r = 80

    # Core springs in — solid fill, no glow
    core_t = spring(clamp(t * 5), 200, 20)
    cr2 = int(core_r * core_t)
    if cr2 > 8:
        draw.ellipse([cx2 - cr2, cy2 - cr2, cx2 + cr2, cy2 + cr2],
                    fill=(*L["accent"][:3], int(220 * core_t)),
                    outline=(*L["accent"][:3], 255), width=3)

    # Title inside core
    if core_t > 0.5:
        words_c = title.split()
        for wi, word in enumerate(words_c[:2]):
            draw.text((cx2, cy2 - (len(words_c) - 1) * 16 + wi * 32), word,
                      font=_tf(28, True),
                      fill=(255, 255, 255, int(240 * core_t)), anchor="mm")

    sat_colors = [
        (37, 99, 235),   # blue
        (16, 185, 129),  # green
        (234, 88, 12),   # orange
        (124, 58, 237),  # purple
        (220, 38, 38),   # red
        (13, 148, 136),  # teal
    ]

    n_sat = len(satellites)
    for si, sat in enumerate(satellites):
        angle = (2 * math.pi * si / n_sat) - math.pi / 2
        orb_r = 290
        sat_t = sequence_offset(t, si, n_sat, overlap=0.3)
        sat_ease = spring(clamp(sat_t * 1.4), 240, 22)
        actual_r = int(orb_r * sat_ease)
        sat_x = cx2 + int(actual_r * math.cos(angle))
        sat_y = cy2 + int(actual_r * math.sin(angle))

        col = sat_colors[si % len(sat_colors)]

        # Connection line — thin, no glow
        line_t2 = sequence_offset(t, si, n_sat, overlap=0.4)
        stroke_line(draw, (cx2, cy2), (sat_x, sat_y),
                   (*D["connector_dark"][:3], int(160 * line_t2)), 2, line_t2)

        # Satellite node — solid fill, no glow
        sat_r2 = max(4, int(44 * sat_ease))
        node_alpha = int(255 * ease_out(clamp(sat_t * 2)))
        if sat_r2 > 8:
            draw.ellipse(
                [sat_x - sat_r2, sat_y - sat_r2,
                 sat_x + sat_r2, sat_y + sat_r2],
                fill=(*col, int(220 * sat_ease)),
                outline=(*col, 255), width=2)
            if sat_ease > 0.5:
                words_s = sat.split()
                for wi, word in enumerate(words_s[:2]):
                    draw.text((sat_x, sat_y - (len(words_s) - 1) * 12 + wi * 24),
                              word, font=_tf(22, True),
                              fill=(255, 255, 255, node_alpha), anchor="mm")

    if definition and t > 0.75:
        ann_t = phase(t, 0.75, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  80, H - 80, W - 160, _tf(30),
                  (100, 116, 139, int(200 * ann_t)),
                  line_height=46, max_lines=2)

    return img


# ══════════════════════════════════════════════════════════════════════════════
# 11. BROWSER WINDOW
# ══════════════════════════════════════════════════════════════════════════════

def _default_browser_content(title: str, defn: str) -> list[tuple[str, str]]:
    tl = title.lower()
    if "html" in tl or "doctype" in tl:
        return [("tag", "<!DOCTYPE html>"), ("tag", "<html lang='en'>"),
                ("tag", "  <head>"), ("tag", "    <title>Hello World</title>"),
                ("tag", "  </head>"), ("tag", "  <body>"),
                ("h1", "Hello, World!"), ("p", "This is a paragraph."),
                ("tag", "  </body>"), ("tag", "</html>")]
    if "css" in tl:
        return [("h1", "Styled Page"), ("p", "body { font-family: sans-serif; }"),
                ("p", "h1 { color: #2563eb; }"), ("p", "p  { line-height: 1.6; }")]
    if "flex" in tl:
        return [("h2", "Flexbox Layout"), ("bar", "Item 1"),
                ("bar", "Item 2"), ("bar", "Item 3")]
    return [("h1", title[:40]), ("p", defn[:60] if defn else "Content renders here.")]


def render_browser_window(t: float, style: str = "auto", *,
                          title: str = "",
                          url: str = "localhost:3000",
                          content_lines: list | None = None,
                          definition: str = "",
                          code: str = "",
                          language: str = "html",
                          **_) -> Image.Image:
    """Browser chrome with clean macOS-style title bar."""
    _CHROME  = (40, 44, 56)
    _TOOLBAR = (50, 54, 68)
    _PAGE    = (255, 255, 255)
    img = solid_bg((230, 232, 240))
    draw = ImageDraw.Draw(img, "RGBA")
    _progress_strip(draw, t, (37, 99, 235))

    bx, by = 60, 50
    bw, bh = W - 120, H - 140

    # Window slides down
    slide = int((1 - spring(clamp(t * 5), 180, 24)) * (-(bh + 30)))
    aby = by + slide

    # Window body
    draw.rounded_rectangle([bx, aby, bx + bw, aby + bh], 10, fill=_CHROME)

    # Chrome bar
    tb_h = 44
    draw.rounded_rectangle([bx, aby, bx + bw, aby + tb_h], 10, fill=_TOOLBAR)
    draw.rectangle([bx, aby + 24, bx + bw, aby + tb_h], fill=_TOOLBAR)

    # Traffic lights
    for ci, tc in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx3 = bx + 18 + ci * 24
        cy3 = aby + 22
        draw.ellipse([cx3 - 7, cy3 - 7, cx3 + 7, cy3 + 7], fill=tc)

    # URL bar types in
    url_x = bx + 110
    url_w = bw - 240
    draw.rounded_rectangle([url_x, aby + 9, url_x + url_w, aby + 35], 12,
                           fill=(30, 34, 46))
    full_url = f"http://{url}"
    url_t = phase(t, 0.05, 0.4)
    vis_len = max(0, int(len(full_url) * url_t))
    draw.text((url_x + 10, aby + 22), full_url[:vis_len],
              font=_tf(20), fill=(80, 200, 120), anchor="lm")

    # Page area
    page_y = aby + tb_h
    draw.rounded_rectangle([bx, page_y, bx + bw, aby + bh], 10, fill=_PAGE)
    draw.rectangle([bx, page_y, bx + bw, page_y + 20], fill=_PAGE)

    if not content_lines:
        content_lines = _default_browser_content(title, definition)

    for li, item in enumerate(content_lines[:14]):
        if isinstance(item, (list, tuple)) and len(item) == 2:
            ctype, ctext = item[0], item[1]
        else:
            ctype, ctext = "p", str(item)
        item_t = sequence_offset(t, li, len(content_lines), overlap=0.4)
        la = int(255 * ease_out(clamp(item_t * 2)))
        cy4 = page_y + 20 + li * 48
        if cy4 + 48 > aby + bh - 10:
            break

        page_draw = ImageDraw.Draw(img)
        if ctype == "h1":
            page_draw.text((bx + 24, cy4), ctext[:60],
                           font=_tf(38, True), fill=(15, 23, 42, la))
        elif ctype == "h2":
            page_draw.text((bx + 24, cy4), ctext[:60],
                           font=_tf(30, True), fill=(30, 41, 59, la))
        elif ctype == "p":
            page_draw.text((bx + 24, cy4), ctext[:80],
                           font=_tf(24), fill=(55, 65, 81, la))
        elif ctype == "tag":
            page_draw.text((bx + 24, cy4), ctext[:80],
                           font=code_font(24), fill=(150, 60, 190, la))
        elif ctype == "link":
            page_draw.text((bx + 24, cy4), ctext[:60],
                           font=_tf(24), fill=(37, 99, 235, la))
        elif ctype == "bar":
            w3 = min(int(bw * 0.5), len(ctext) * 10 + 60)
            page_draw.rounded_rectangle(
                [bx + 24, cy4 + 4, bx + 24 + w3, cy4 + 36], 4,
                fill=(219, 234, 254, la))
            page_draw.text((bx + 36, cy4 + 20), ctext,
                           font=_tf(22), fill=(37, 99, 235, la), anchor="lm")

    return img

# ══════════════════════════════════════════════════════════════════════════════
# 12. TIMELINE SEQUENCE
# ══════════════════════════════════════════════════════════════════════════════

def _default_timeline(title: str, defn: str) -> list[dict]:
    tl = (title + " " + defn).lower()
    if "git" in tl:
        return [{"label": "Init",   "sub": "git init",   "color": (37, 99, 235)},
                {"label": "Stage",  "sub": "git add",    "color": (16, 185, 129)},
                {"label": "Commit", "sub": "git commit", "color": (234, 88, 12)},
                {"label": "Push",   "sub": "git push",   "color": (37, 99, 235)},
                {"label": "Remote", "sub": "origin/main","color": (124, 58, 237)}]
    if "http" in tl or "request" in tl:
        return [{"label": "User types URL",  "color": (37, 99, 235)},
                {"label": "DNS lookup",       "color": (16, 185, 129)},
                {"label": "TCP connect",      "color": (124, 58, 237)},
                {"label": "HTTP GET",          "color": (234, 88, 12)},
                {"label": "Response",          "color": (16, 185, 129)},
                {"label": "Render",            "color": (37, 99, 235)}]
    if "cascade" in tl or "css" in tl:
        return [{"label": "Browser defaults", "color": (100, 116, 139)},
                {"label": "External CSS",      "color": (37, 99, 235)},
                {"label": "<style> block",      "color": (16, 185, 129)},
                {"label": "Inline style",       "color": (234, 88, 12)},
                {"label": "!important",         "color": (220, 38, 38)}]
    n = max(3, min(6, len(title.split()) + 2))
    return [{"label": f"Step {i+1}", "color": (37, 99, 235)} for i in range(n)]


def render_timeline(t: float, style: str = "auto", *,
                   title: str = "",
                   events: list[dict] | None = None,
                   definition: str = "",
                   **_) -> Image.Image:
    """Clean horizontal timeline on white background."""
    L = THEME_LIGHT
    img = solid_bg(L["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    _scene_title_bar(img, title, t, L["bg"], L["text"], L["accent"])
    _progress_strip(draw, t, L["accent"])

    if not events:
        events = _default_timeline(title, definition)

    n = len(events)
    tl_y = H // 2 + 40
    tl_x0 = 120
    tl_x1 = W - 120

    # Base line strokes itself
    line_t2 = phase(t, 0.0, 0.4)
    stroke_line(draw, (tl_x0, tl_y), (tl_x1, tl_y),
               (203, 213, 225, int(200 * line_t2)), 3, line_t2)

    for ei, event in enumerate(events):
        ev_t = sequence_offset(t, ei, n, overlap=0.35)
        ex = tl_x0 + int((tl_x1 - tl_x0) * ei / max(n - 1, 1))
        label_text = event.get("label", f"Step {ei+1}")
        sub_text   = event.get("sub", "")
        raw_col = event.get("color", (37, 99, 235))
        # Normalize: color might be string key or rgb tuple
        if isinstance(raw_col, str):
            col_map = {
                "accent":  (37, 99, 235),
                "accent2": (234, 88, 12),
                "green":   (22, 163, 74),
                "red":     (220, 38, 38),
                "purple":  (124, 58, 237),
                "muted":   (100, 116, 139),
            }
            col = col_map.get(raw_col, (37, 99, 235))
        else:
            col = tuple(raw_col[:3])

        # Dot pops in — solid fill, no glow
        dot_t = spring(clamp(ev_t * 1.5), 300, 20)
        dr = max(2, int(16 * dot_t))
        draw.ellipse([ex - dr, tl_y - dr, ex + dr, tl_y + dr],
                    fill=col, outline=col, width=1)

        # Label (alternating above/below)
        if ev_t > 0.4:
            la = int(255 * ease_out(clamp(ev_t - 0.3)))
            above = (ei % 2 == 0)
            loff = -(100 + 30 * (ei % 2)) if above else (40 + 30 * (ei % 2))
            # Connector stub
            draw.line([(ex, tl_y + (1 if loff > 0 else -1) * dr),
                       (ex, tl_y + loff // 2)],
                     fill=(*col, int(100 * dot_t)), width=1)
            draw.text((ex, tl_y + loff), label_text,
                      font=_tf(26, True), fill=(*col, la), anchor="mm")
            if sub_text:
                draw.text((ex, tl_y + loff + (32 if loff > 0 else -32)),
                          sub_text, font=_tf(20),
                          fill=(100, 116, 139, la // 2), anchor="mm")

    if definition and t > 0.78:
        ann_t = phase(t, 0.78, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  80, H - 80, W - 160, _tf(30),
                  (100, 116, 139, int(200 * ann_t)),
                  line_height=46, max_lines=2)

    return img


# ══════════════════════════════════════════════════════════════════════════════
# 13. CHECKLIST
# ══════════════════════════════════════════════════════════════════════════════

def _default_checklist(title: str, defn: str) -> list[str]:
    tl = title.lower()
    if "html" in tl:
        return ["Add <!DOCTYPE html>", "Write <html> root element",
                "Add <head> with <title>", "Add <body> with content",
                "Save as index.html", "Open in browser"]
    if "css" in tl:
        return ["Link stylesheet with <link>", "Write element selectors",
                "Set font and color", "Add padding and margin", "Test in browser"]
    if "git" in tl:
        return ["git init", "git add .", "git commit -m 'init'",
                "git remote add origin <url>", "git push -u origin main"]
    if "debug" in tl or "error" in tl:
        return ["Read the error message", "Find the line number",
                "Inspect in DevTools", "Form a hypothesis",
                "Make ONE change", "Re-test", "Check for regression"]
    items = defn.split()[:5] if defn else []
    return [f"Step {i+1}: {w.capitalize()}" for i, w in enumerate(items)] or ["Complete the task"]


def render_checklist(t: float, style: str = "auto", *,
                    title: str = "",
                    items: list[str] | None = None,
                    definition: str = "",
                    **_) -> Image.Image:
    """Animated checklist on white background."""
    L = THEME_LIGHT
    img = solid_bg(L["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    _scene_title_bar(img, title, t, L["bg"], L["text"], L["accent"])
    _progress_strip(draw, t, L["accent"])

    if not items:
        items = _default_checklist(title, definition)

    n = len(items)
    item_h = min(96, (H - 190) // max(1, n))
    start_y = max(100, (H - n * item_h) // 2)

    item_colors = [
        (37, 99, 235),
        (16, 185, 129),
        (234, 88, 12),
        (124, 58, 237),
        (220, 38, 38),
        (13, 148, 136),
    ]

    for ii, item_text in enumerate(items):
        item_t = sequence_offset(t, ii, n, overlap=0.25)
        slide_x = int((1 - spring(clamp(item_t * 1.5), 220, 24)) * (-320))
        alpha = int(255 * ease_out(clamp(item_t * 2)))

        ix = 100 + slide_x
        iy = start_y + ii * item_h
        iw = W - 200
        col = item_colors[ii % len(item_colors)]

        if item_t > 0.1:
            # Row card — white bg with colored left border
            draw.rounded_rectangle(
                [ix, iy + 4, ix + iw, iy + item_h - 4], 10,
                fill=(248, 250, 252), outline=(226, 232, 240), width=1)
            # Colored left accent
            draw.rounded_rectangle(
                [ix, iy + 4, ix + 6, iy + item_h - 4], 3, fill=(*col, int(255 * item_t)))

            # Checkbox circle
            box_t2 = spring(clamp(item_t * 1.8), 300, 22)
            box_r = max(4, int(22 * box_t2))
            bx2, by2 = ix + 36, iy + item_h // 2
            draw.ellipse([bx2 - box_r, by2 - box_r, bx2 + box_r, by2 + box_r],
                        outline=(*col, int(200 * box_t2)), width=2)

            # Check mark strokes itself
            if item_t > 0.55:
                tick_t = phase(item_t, 0.55, 0.9)
                tick_pts = [(bx2 - 9, by2 + 2), (bx2 - 2, by2 + 9), (bx2 + 9, by2 - 7)]
                stroke_path(draw, tick_pts, (*col, int(255 * tick_t)), 3, tick_t)

            # Text — dark, properly wrapped
            if alpha > 40:
                item_draw = ImageDraw.Draw(img)
                wrap_text(item_draw, item_text,
                          ix + 72, iy + item_h // 2 - 20, iw - 90,
                          _tf(32), (15, 23, 42, alpha),
                          line_height=40, max_lines=2)

    if definition and t > 0.82:
        ann_t = phase(t, 0.82, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  80, start_y + n * item_h + 16, W - 160,
                  _tf(30), (100, 116, 139, int(190 * ann_t)),
                  line_height=46, max_lines=2)

    return img

# ══════════════════════════════════════════════════════════════════════════════
# 14. PARTICLE INTRO (title + hook)
# ══════════════════════════════════════════════════════════════════════════════

def render_particle_intro(t: float, style: str = "auto", *,
                          title: str = "",
                          subtitle: str = "",
                          definition: str = "",
                          **_) -> Image.Image:
    """Clean intro card: dark background, title flies in, subtitle below."""
    # Use GitHub dark for intro
    img = solid_bg(THEME_CODE["bg"])
    draw = ImageDraw.Draw(img, "RGBA")
    _progress_strip(draw, t, THEME_CODE["accent"])

    # Minimal particle burst at center during 0–0.4
    if t < 0.5:
        burst_t = t / 0.5
        particle_burst(draw, W // 2, H // 2 - 60, THEME_CODE["accent"],
                      burst_t, n=16, max_radius=160)

    # Title assembles word by word
    words = title.split()
    title_font = _tf(80, True)
    try:
        total_w = sum(int(draw.textlength(w + " ", font=title_font)) for w in words)
    except Exception:
        total_w = len(title) * 46
    lx = W // 2 - total_w // 2

    for wi, word in enumerate(words):
        wt = phase(t, 0.1 + wi * 0.07, 0.65)
        wt_e = spring(clamp(wt * 2), 280, 22)
        alpha = int(255 * ease_out(clamp(wt * 3)))
        wy = int(lerp(H // 2 - 30, H // 2 - 80, wt_e))
        draw.text((lx, wy), word, font=title_font,
                  fill=(*THEME_CODE["text"][:3], alpha))
        try:
            bbox = draw.textbbox((lx, wy), word + " ", font=title_font)
            lx = bbox[2]
        except Exception:
            lx += len(word) * 46 + 14

    # Underline — solid 4px
    if t > 0.45:
        ul_t = phase(t, 0.45, 0.72)
        try:
            tw2 = int(draw.textlength(title, font=title_font))
        except Exception:
            tw2 = len(title) * 46
        ul_w = int(min(W - 300, tw2) * ul_t)
        if ul_w > 0:
            draw.rectangle(
                [W // 2 - ul_w // 2, H // 2 - 20,
                 W // 2 + ul_w // 2, H // 2 - 16],
                fill=THEME_CODE["accent"])

    # Subtitle
    if subtitle and t > 0.55:
        sub_t = phase(t, 0.55, 0.85)
        draw.text((W // 2, H // 2 + 60), subtitle, font=_tf(42),
                  fill=(*THEME_CODE["text"][:3], int(220 * sub_t)), anchor="mm")

    # Definition
    if definition and t > 0.68:
        def_t = phase(t, 0.68, 1.0)
        def_draw = ImageDraw.Draw(img)
        wrap_text(def_draw, definition,
                  W // 2 - 580, H // 2 + 110, 1160,
                  _tf(34), (*THEME_CODE["comment"][:3], int(210 * def_t)),
                  line_height=52, max_lines=3)

    return img


# ══════════════════════════════════════════════════════════════════════════════
# 15. SPOTLIGHT ZOOM
# ══════════════════════════════════════════════════════════════════════════════

def render_spotlight_zoom(t: float, style: str = "auto", *,
                          title: str = "",
                          base_visual_fn=None,
                          zoom_region_box: tuple | None = None,
                          definition: str = "",
                          **kwargs) -> Image.Image:
    """Render a base visual then zoom into a region."""
    if base_visual_fn is not None:
        try:
            base_img = base_visual_fn(0.5, style, title=title, **kwargs)
        except Exception:
            base_img = solid_bg(THEME_LIGHT["bg"])
    else:
        base_img = solid_bg(THEME_LIGHT["bg"])

    if zoom_region_box and t > 0.4:
        zoom_t = phase(t, 0.4, 1.0)
        base_img = zoom_region(base_img, zoom_region_box, zoom_t, max_scale=2.0)
        cx4 = zoom_region_box[0] + zoom_region_box[2] // 2
        cy4 = zoom_region_box[1] + zoom_region_box[3] // 2
        spotlight(base_img, cx4, cy4, 220, zoom_t * 0.5)

    draw = ImageDraw.Draw(base_img, "RGBA")
    _progress_strip(draw, t, (37, 99, 235))
    return base_img

# ══════════════════════════════════════════════════════════════════════════════
# INTELLIGENCE ENGINE — auto_visual() picks the right type
# ══════════════════════════════════════════════════════════════════════════════

# Decision table: (content_pattern, section_pattern, role_pattern, visual_type)
# Checked in order. First match wins.
_DECISION_TABLE: list[tuple[str, str, str, str]] = [
    # Role-forced types
    (r".*",           r".*", r"hook",          "particle_intro"),
    (r".*",           r".*", r"orientation",   "timeline_sequence"),
    (r".*",           r".*", r"recap",         "checklist"),
    (r".*",           r".*", r"knowledge_check","checklist"),
    (r".*",           r".*", r"misconception",  "error_fix"),

    # Concept NAME patterns — structural type (beats code content)
    (r"\bbox model\b|\bbox-sizing\b", r".*", r".*", "box_model"),
    # DOCTYPE specifically = code_editor (show the actual declaration syntax)
    (r"\bdoctype\b",                            r".*", r".*", "code_editor"),
    (r"\bnesting\b|\bnested elements?\b|\bparent.*child\b|\bchild.*parent\b",
                                                r".*", r".*", "tree_diagram"),
    (r"\bhtml.*head.*body\b|\bhead.*body\b|\bhtml structure\b|\bdocument tree\b|\bdom tree\b",
                                                r".*", r".*", "tree_diagram"),
    (r"\bsemantic\b.*\b(element|hierarch|html)\b|\b(element|hierarch)\b.*\bsemantic\b",
                                                r".*", r".*", "tree_diagram"),
    (r"\bfolder structure\b|\bproject structure\b|\bdirectory tree\b|\bfile.*folder\b|\bfolder.*file\b",
                                                r".*", r".*", "tree_diagram"),
    (r"\bclass hierarchy\b|\binheritance tree\b|\bobject.*oriented\b",
                                                r".*", r".*", "tree_diagram"),

    # Flow / pipeline
    (r"\bbrowser.*server\b|\bserver.*browser\b|\bhttp request\b|\brequest.*response\b",
                                                r".*", r".*", "flow_diagram"),
    (r"\bgit workflow\b|\bstage.*commit\b|\bcommit.*push\b",
                                                r".*", r".*", "flow_diagram"),
    (r"\bfetch.*api\b|\basync.*await\b|\bpromise.*chain\b",
                                                r".*", r".*", "flow_diagram"),
    (r"\bci.?cd\b|\bdeploy.*pipeline\b|\bbuild.*test.*deploy\b",
                                                r".*", r".*", "flow_diagram"),

    # Variable / memory
    (r"\bconst\b.*\blet\b|\blet\b.*\bvar\b|\bvariable.*declaration\b|\bblock.?scoped\b",
                                                r".*", r".*", "variable_memory"),
    (r"\bstack.*heap\b|\bheap.*stack\b|\bpointer\b|\breference.*object\b",
                                                r".*", r".*", "variable_memory"),

    # Call stack
    (r"\bcall stack\b|\bfunction call\b|\brecursion\b|\bstack frame\b",
                                                r".*", r".*", "call_stack"),

    # Error / fix
    (r"\bcommon (error|mistake)\b|\bdebug\b|\buncaught\b|\btypeerror\b|\bsyntaxerror\b",
                                                r".*", r".*", "error_fix"),

    # Timeline
    (r"\bhow the web works\b|\bhttp lifecycle\b|\bcss cascade\b|\bgit history\b",
                                                r".*", r".*", "timeline_sequence"),

    # Browser window
    (r"\brendered.*browser\b|\bbrowser.*renders?\b|\blive.*preview\b|\blocalhost\b",
                                                r".*", r".*", "browser_window"),

    # Concept map
    (r"\bwhat is html\b|\bwhat is css\b|\bwhat is javascript\b|\btopic overview\b",
                                                r".*", r".*", "concept_map"),

    # Checklist
    (r"\bsetup steps?\b|\bgetting started\b|\bhow to (create|setup|configure)\b",
                                                r".*", r".*", "checklist"),

    # Comparison
    (r"\bbefore.*after\b|\bwithout.*with\b|\bchanged from\b",
                                                r".*", r".*", "comparison"),

    # Code content checks (only if no concept-name pattern matched)
    (r"^\$\s|^>\s|\bmkdir\b|\btouch\b|^cd\s|^ls\b|^git\s|^npm\s",
                                                r".*", r".*", "terminal"),
    (r"def |class |__init__|self\.",             r".*", r".*", "code_editor"),
    (r"const |let |var |function\s*\(|=>|\bconsole\.",
                                                r".*", r".*", "code_editor"),
    (r"SELECT\s+\w|CREATE TABLE|INSERT INTO",   r".*", r".*", "code_editor"),
    (r"\{\s*[\w-]+\s*:\s*[\w#%]",              r".*", r".*", "code_editor"),
    (r"<!doctype|<html|<head>|<body>|</\w+>",   r".*", r".*", "code_editor"),
    (r"\bdoctype\b",                            r".*", r".*", "code_editor"),
    (r"\belements?\s+and\s+tags?\b|\btags?\s+and\s+elements?\b",
                                                r".*", r".*", "code_editor"),

    # Default
    (r".*",           r".*", r".*", "kinetic_definition"),
]


def auto_visual(
    concept_name: str = "",
    definition: str = "",
    code: str = "",
    language: str = "",
    section: str = "",
    role: str = "",
) -> str:
    """Return the best visual_type string for this content.

    Pass 1: match concept name + definition (structural type wins).
    Pass 2: match raw code content (terminal / code_editor detection).
    """
    name_defn = f"{concept_name} {definition}".lower()
    code_lower = code.lower()

    for content_pat, section_pat, role_pat, vtype in _DECISION_TABLE:
        s_match = re.search(section_pat, section, re.I) if section_pat != r".*" else True
        r_match = re.search(role_pat, role, re.I) if role_pat != r".*" else True
        if not s_match or not r_match:
            continue

        if content_pat == r".*":
            return vtype
        elif role_pat != r".*":
            if re.search(content_pat, name_defn + " " + code_lower, re.I | re.DOTALL):
                return vtype
        else:
            if re.search(content_pat, name_defn, re.I | re.DOTALL):
                return vtype
            if code_lower and re.search(content_pat, code_lower, re.I | re.DOTALL):
                return vtype

    return "kinetic_definition"


# ══════════════════════════════════════════════════════════════════════════════
# VISUAL TYPE MAP + DISPATCH
# ══════════════════════════════════════════════════════════════════════════════

def _render_box_model(t, style="auto", *, title="CSS box model", **_):
    from .course_diagrams import draw_css_box_model

    return draw_css_box_model(t, style, title)


VISUAL_TYPE_MAP: dict[str, callable] = {
    "box_model":         _render_box_model,
    "code_editor":       render_code_editor,
    "tree_diagram":      render_tree_diagram,
    "flow_diagram":      render_flow_diagram,
    "comparison":        render_comparison,
    "variable_memory":   render_variable_memory,
    "call_stack":        render_call_stack,
    "terminal":          render_terminal,
    "error_fix":         render_error_fix,
    "kinetic_definition":render_kinetic_definition,
    "concept_map":       render_concept_map,
    "browser_window":    render_browser_window,
    "timeline_sequence": render_timeline,
    "checklist":         render_checklist,
    "particle_intro":    render_particle_intro,
    "spotlight_zoom":    render_spotlight_zoom,
}


def render_visual(
    visual_type: str,
    t: float,
    style: str = "auto",
    *, strict=False, **ctx,
) -> Image.Image:
    """Dispatch to the named renderer. Falls back to kinetic_definition."""
    fn = VISUAL_TYPE_MAP.get(visual_type, render_kinetic_definition)
    try:
        return fn(t, style, **ctx)
    except Exception:
        if strict:
            raise
        # Never crash the pipeline — return plain fallback
        img = solid_bg(THEME_LIGHT["bg"])
        draw = ImageDraw.Draw(img)
        draw.text((W // 2, H // 2), ctx.get("title", visual_type),
                  font=_tf(60, True), fill=THEME_LIGHT["accent"][:3], anchor="mm")
        return img


def make_renderer(visual_type: str, **ctx) -> callable:
    """Return a bound fn(t, style, title) → Image for use in beat_visuals."""
    # Strip title from ctx so callers can pass it positionally without
    # hitting "multiple values for keyword argument 'title'".
    _ctx = {k: v for k, v in ctx.items() if k != "title"}
    _default_title = ctx.get("title", "")

    def _fn(t: float, style: str = "auto", title: str = "") -> Image.Image:
        return render_visual(visual_type, t, style,
                             title=title or _default_title, **_ctx)
    _fn.__name__ = f"vr_{visual_type}"
    return _fn


# ── backwards-compatible aliases for callers that import specific renderers ──
# (content_visual_engine, lesson_diagrams, etc. import these by name)
render_code_visual        = render_code_editor
render_tree_visual        = render_tree_diagram
render_definition_visual  = render_kinetic_definition
