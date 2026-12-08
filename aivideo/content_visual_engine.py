"""content_visual_engine.py — General Content-to-Visual Engine

PURPOSE
-------
Given a manuscript concept (name, definition, demo code, language), this
engine automatically decides WHAT to show and BUILDS the visual frame.

It works for EVERY lesson in the 130-lesson course without hardcoding
anything lesson-specific. The decision is driven entirely by the
content that arrives from the manuscript.

CONTENT TYPES DETECTED
-----------------------
  code        → Animated code editor: code types in character by character,
                with syntax highlight, line-by-line reveal, before/after split
  tree        → Animated hierarchy / nesting tree (HTML, folder, class tree)
  flow        → Animated left-to-right flow diagram (request→response, pipeline)
  comparison  → Side-by-side before / after panels
  definition  → Concept card: term + plain-English definition + icon
  terminal    → Command + output reveal animation
  error       → Red error panel + green fix panel side by side

HOW TO ADD A NEW CONTENT TYPE
------------------------------
1. Add a detection rule to _detect_content_type() — one regex line.
2. Add a renderer function below named _render_<type>().
3. No other file needs changing.

INTEGRATION
-----------
Called from:
  beat_visuals.analyse_narration()   — for 'explain' role sentences
  manuscript_scene_builder._build_concept_scenes() — for concept frames

Signature for all public renderers:
  fn(progress: float, style: str, title: str, **ctx) → PIL.Image.Image

ctx keys (all optional — engine uses whatever is available):
  code        : str   — the demo code snippet
  language    : str   — "html", "css", "javascript", "python", "bash", ...
  definition  : str   — full plain-English definition
  before_code : str   — code before the change
  after_code  : str   — code after the change
  error_msg   : str   — error message text
  fix_msg     : str   — fix explanation
  tree_nodes  : list  — [{label, parent, color}] for a tree diagram
  flow_steps  : list  — [str] for a flow/pipeline diagram
  concept_name: str   — overrides title if set
"""
from __future__ import annotations
import math
import re
import textwrap
from dataclasses import dataclass, field
from typing import Any

from PIL import Image, ImageDraw

from .style_tokens import theme as _theme
from .lesson_diagrams import (
    _bg, _title, _progress_bar, _card, _col, _clamp, _ease, _phase, _seq,
    W, H,
)
from .teaching_visuals import font as _f, fitting_label, code_font


# ══════════════════════════════════════════════════════════════════════════════
# CONTENT TYPE DETECTION
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class ContentType:
    kind: str               # "code", "tree", "flow", "comparison", "definition", "terminal", "error"
    language: str = "text"
    confidence: float = 1.0
    hints: dict = field(default_factory=dict)


# Language detection patterns (order = priority)
_LANG_PATTERNS: list[tuple[str, str]] = [
    (r"<!doctype|<html|<head>|<body>|<div|<span|<p>|<a\s|<img|</\w+>", "html"),
    (r"\{\s*[\w-]+\s*:\s*[\w#\d%]+", "css"),
    (r"function\s+\w+\s*\(|const\s+\w+\s*=|let\s+\w+\s*=|=>\s*\{|\bdocument\.", "javascript"),
    (r"def\s+\w+\s*\(|import\s+\w+|print\s*\(|__init__|self\.", "python"),
    (r"\$\s+\w|mkdir|cd\s+\w|touch\s+\w|ls\s|npm\s|pip\s|git\s", "bash"),
    (r"SELECT\s+\w|\bCREATE\s+TABLE\b|\bINSERT\s+INTO\b|\bFROM\s+\w+\s+WHERE\b", "sql"),
]

# Content-type detection patterns (order = priority)
_TYPE_PATTERNS: list[tuple[str, str]] = [
    # Terminal commands always use terminal renderer
    (r"^\$\s|^>\s|mkdir\s|touch\s|^cd\s|^ls\b|^pwd\b|^git\s|^npm\s|^pip\s|^python\s+-", "terminal"),
    # Error/fix pattern
    (r"uncaught|typeerror|syntaxerror|referenceerror|not defined|unexpected token"
     r"|traceback|does not exist|failed to|cannot read prop", "error"),
    # Before/after: has two code blocks or explicit before/after markers
    (r"before:|after:|was:|now:|changed from|changed to", "comparison"),
    # Tree: indented structure or nesting language — check BEFORE generic code
    (r"<html>|<head>|<body>|nested|parent.*child|tree|hierarchy|folder.*file|file.*folder"
     r"|nesting|semantic.*element|element.*semantic|html.*structure|document.*structure"
     r"|\bfolder\b|\bdirectory\b|\bproject structure\b", "tree"),
    # Flow: steps or arrows or pipeline — check BEFORE generic code
    (r"→|->|step \d|first.*then|request.*response|input.*output|A →|pipeline"
     r"|browser.*server|server.*browser|http request|get request|send.*receive"
     r"|git.*workflow|stage.*commit|fetch.*api|async.*await", "flow"),
    # Code: anything with actual code syntax
    (r"[<>\{\}\[\]();]|def |class |const |function |SELECT |FROM ", "code"),
    # Default
    (r".", "definition"),
]


def _detect_language(text: str) -> str:
    low = text.lower()
    for pattern, lang in _LANG_PATTERNS:
        if re.search(pattern, text, re.I):
            return lang
    return "text"


def detect_content_type(
    concept_name: str,
    definition: str,
    code: str = "",
    language: str = "",
    extra: dict | None = None,
) -> ContentType:
    """Decide what kind of visual best illustrates this concept.

    Priority: explicit code > structural keywords > definition fallback.
    """
    extra = extra or {}
    combined = f"{concept_name} {definition} {code}"

    # Detect language from code if not given
    if not language and code:
        language = _detect_language(code)
    if not language:
        language = _detect_language(definition)

    # Match content type
    for pattern, kind in _TYPE_PATTERNS:
        if re.search(pattern, combined, re.I):
            return ContentType(kind=kind, language=language, hints=extra)

    return ContentType(kind="definition", language=language, hints=extra)


# ══════════════════════════════════════════════════════════════════════════════
# SYNTAX HIGHLIGHTER (lightweight, no Pygments dependency)
# ══════════════════════════════════════════════════════════════════════════════

# Maps token type → palette key
_SYNTAX: dict[str, list[tuple[str, str]]] = {
    "html": [
        (r"(?:</?)([\w]+)", "accent2"),          # tag names
        (r"(\w+)=", "accent"),                   # attribute names
        (r'"[^"]*"', "string"),                  # attribute values
        (r"<!--.*?-->", "comment"),              # comments
        (r"<!DOCTYPE[^>]*>", "muted"),           # doctype
    ],
    "css": [
        (r"[\w-]+(?=\s*:)", "accent"),           # properties
        (r":\s*([^;{}\n]+)", "string"),          # values
        (r"[.#][\w-]+", "accent2"),             # selectors
        (r"/\*.*?\*/", "comment"),               # comments
    ],
    "javascript": [
        (r"\b(const|let|var|function|return|if|else|for|while|class|import|export|async|await)\b",
         "keyword"),
        (r'"[^"]*"|\'[^\']*\'|`[^`]*`', "string"),
        (r"\b\d+(\.\d+)?\b", "number"),
        (r"//.*$", "comment"),
    ],
    "python": [
        (r"\b(def|class|return|import|from|if|elif|else|for|while|with|as|try|except|True|False|None)\b",
         "keyword"),
        (r'"[^"]*"|\'[^\']*\'', "string"),
        (r"\b\d+(\.\d+)?\b", "number"),
        (r"#.*$", "comment"),
    ],
    "bash": [
        (r"^[$>]\s*", "muted"),                  # prompt
        (r"\b(mkdir|cd|ls|pwd|touch|git|npm|pip|python|echo|cat|rm|cp|mv)\b", "accent"),
        (r'"[^"]*"|\'[^\']*\'', "string"),
        (r"#.*$", "comment"),
    ],
    "sql": [
        (r"\b(SELECT|FROM|WHERE|INSERT|UPDATE|DELETE|CREATE|TABLE|JOIN|ON|AS|AND|OR)\b",
         "keyword"),
        (r"'[^']*'", "string"),
        (r"\b\d+\b", "number"),
        (r"--.*$", "comment"),
    ],
}


def _tokenise(line: str, language: str) -> list[tuple[str, str]]:
    """Return a list of (text, palette_key) for one line."""
    rules = _SYNTAX.get(language, [])
    if not rules:
        return [(line, "text")]

    # Mark positions
    spans: list[tuple[int, int, str]] = []
    for pattern, key in rules:
        for m in re.finditer(pattern, line, re.I | re.MULTILINE):
            spans.append((m.start(), m.end(), key))

    if not spans:
        return [(line, "text")]

    # Sort by start, resolve overlaps (first match wins)
    spans.sort(key=lambda s: s[0])
    tokens: list[tuple[str, str]] = []
    pos = 0
    used: list[tuple[int, int, str]] = []
    for start, end, key in spans:
        if start < pos:
            continue
        used.append((start, end, key))
        pos = end

    pos = 0
    for start, end, key in used:
        if pos < start:
            tokens.append((line[pos:start], "text"))
        tokens.append((line[start:end], key))
        pos = end
    if pos < len(line):
        tokens.append((line[pos:], "text"))
    return tokens or [(line, "text")]


# ══════════════════════════════════════════════════════════════════════════════
# SHARED DRAWING HELPERS
# ══════════════════════════════════════════════════════════════════════════════

_EDITOR_BG   = (18, 18, 28)
_EDITOR_LINE = (30, 30, 48)
_EDITOR_GUTTER = (45, 45, 65)

_LANG_LABEL: dict[str, str] = {
    "html": "HTML", "css": "CSS", "javascript": "JavaScript", "python": "Python",
    "bash": "Terminal", "sql": "SQL", "text": "Code",
}

_PALETTE_EXTRAS: dict[str, tuple[int, int, int]] = {
    "keyword":  (207, 142, 255),
    "string":   (152, 215, 136),
    "number":   (248, 180, 100),
    "comment":  (100, 120, 140),
    "muted":    (140, 140, 160),
}


def _get_color(key: str, T: dict) -> tuple:
    if key in T and isinstance(T[key], (list, tuple)) and len(T[key]) >= 3:
        return tuple(T[key][:3])
    return _PALETTE_EXTRAS.get(key, T.get("text", (220, 220, 220)))


def _draw_code_editor(
    img: Image.Image,
    draw: ImageDraw.ImageDraw,
    T: dict,
    code: str,
    language: str,
    x: int, y: int, w: int, h: int,
    progress: float,
    highlight_line: int = -1,
    show_cursor: bool = True,
    title_bar: str = "",
) -> None:
    """Draw an animated VS Code-like editor panel with syntax highlighting.

    progress controls how many lines have been 'typed':
      0.0 → 0 lines visible
      1.0 → all lines visible
    """
    lines = code.strip().splitlines()
    if not lines:
        return

    # Editor chrome
    draw.rounded_rectangle([x, y, x+w, y+h], 14, fill=_EDITOR_BG)

    # Title bar
    tb_h = 44
    draw.rounded_rectangle([x, y, x+w, y+tb_h], radius=14,
                            fill=tuple(int(c*0.6) for c in _EDITOR_BG))
    draw.rectangle([x, y+28, x+w, y+tb_h], fill=_EDITOR_BG)
    # Traffic lights
    for ci, cc in enumerate([(255,90,80),(255,190,50),(40,210,80)]):
        draw.ellipse([x+14+ci*24, y+13, x+28+ci*24, y+27], fill=cc)
    # Language label in tab
    lang_text = title_bar or _LANG_LABEL.get(language, language.upper())
    draw.text((x+w//2, y+22), lang_text, font=_f(22), fill=(160,160,180), anchor="mm")

    # Gutter + content area
    gutter_w = 56
    draw.rectangle([x, y+tb_h, x+gutter_w, y+h], fill=_EDITOR_GUTTER)
    draw.line([(x+gutter_w, y+tb_h), (x+gutter_w, y+h)], fill=_EDITOR_LINE, width=1)

    n = len(lines)
    max_lines = max(1, (h - tb_h - 20) // 44)
    line_h = min(44, (h - tb_h - 20) // max(1, n))
    font_size = min(32, max(18, line_h - 10))
    cf = code_font(font_size)

    # How many lines to show (animated)
    visible_count = max(1, min(n, int(math.ceil(n * min(progress * 1.4, 1.0)))))

    for i, line in enumerate(lines[:visible_count]):
        lx = x + gutter_w + 14
        ly = y + tb_h + 10 + i * line_h

        # Current line highlight
        is_current = (i == visible_count - 1 and progress < 0.98)
        if is_current:
            draw.rectangle([x + gutter_w + 1, ly - 2, x + w - 1, ly + line_h - 2],
                           fill=_EDITOR_LINE)

        # Gutter line number
        draw.text((x + gutter_w - 10, ly + line_h//2 - font_size//2),
                  str(i + 1), font=code_font(font_size - 6),
                  fill=_EDITOR_GUTTER[0]+40, anchor="rm")

        # Tokenised line
        tokens = _tokenise(line, language)
        tx = lx
        for token_text, token_key in tokens:
            if not token_text:
                continue
            color = _get_color(token_key, T)
            draw.text((tx, ly), token_text, font=cf, fill=color)
            # Approximate width: code_font is monospace-ish
            tx += len(token_text) * (font_size * 0.62)

        # Blinking cursor on last visible line
        if is_current and show_cursor:
            cursor_x = int(tx + 2)
            cursor_y = ly
            draw.rectangle([cursor_x, cursor_y, cursor_x+3, cursor_y+font_size+4],
                           fill=(220, 220, 220))

    # Partial last line typing effect (if progress < 1)
    if progress < 0.95 and visible_count < n:
        # Draw a dim "ghost" of the next line, partially typed
        pass  # cursor placement above handles this


def _draw_annotation(
    draw: ImageDraw.ImageDraw,
    T: dict,
    text: str,
    x: int, y: int, w: int,
    alpha: float = 1.0,
    accent: bool = False,
) -> None:
    """Draw a callout annotation with arrow indicator."""
    if alpha < 0.05 or not text:
        return
    col = _get_color("accent" if accent else "text", T)
    col = tuple(int(c * alpha) for c in col)
    # Background pill
    tw = min(w - 40, len(text) * 20 + 40)
    draw.rounded_rectangle([x - tw//2, y - 24, x + tw//2, y + 24],
                            16, fill=tuple(int(c * 0.18 * alpha) for c in T["accent"]))
    fitting_label(draw, text, x, y, tw - 20, col, 32)


# ══════════════════════════════════════════════════════════════════════════════
# RENDERERS  (one per ContentType.kind)
# ══════════════════════════════════════════════════════════════════════════════

def render_code_visual(
    progress: float,
    style: str = "auto",
    title: str = "",
    *,
    code: str = "",
    language: str = "text",
    definition: str = "",
    annotation: str = "",
    **_kw,
) -> Image.Image:
    """Animated code editor: code types in line by line.

    Left panel: description card (concept name + definition)
    Right panel: animated code editor with syntax highlighting
    """
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)

    _title(draw, title, T, _phase(progress, 0, 0.3))
    _progress_bar(draw, progress, T)

    if not code:
        # Fall through to definition renderer
        return render_definition_visual(progress, style, title,
                                        definition=definition, **_kw)

    # Layout: left description card, right code editor
    left_x, card_y, card_w, card_h = 60, 150, 680, 820
    right_x, editor_y, editor_w, editor_h = 780, 150, 1100, 820

    # ── Left: concept description ──────────────────────────────────────────
    desc_p = _phase(progress, 0.0, 0.3)
    _card(draw, left_x, card_y, card_w, card_h,
          tuple(int(c * 0.12) for c in T["accent"]), 20)

    # Concept label
    draw.text((left_x + card_w//2, card_y + 60),
              title,
              font=_f(52, True),
              fill=tuple(int(c * desc_p) for c in T["accent"]),
              anchor="mm")

    # Definition wrapped
    if definition:
        defn_words = definition.split()
        # Show first 2 sentences
        defn_short = " ".join(defn_words[:45])
        if len(defn_words) > 45:
            defn_short += "…"
        lines = textwrap.wrap(defn_short, width=32)
        for li, line in enumerate(lines[:10]):
            ly = card_y + 150 + li * 52
            alpha = _phase(progress, 0.1 + li * 0.04, 0.5 + li * 0.03)
            draw.text((left_x + 30, ly), line,
                      font=_f(36),
                      fill=tuple(int(c * alpha) for c in T["text"]))

    # Language badge
    lang_badge = _LANG_LABEL.get(language, language.upper())
    badge_p = _phase(progress, 0.05, 0.25)
    draw.rounded_rectangle([left_x + 20, card_y + card_h - 70,
                             left_x + 20 + len(lang_badge)*18 + 24,
                             card_y + card_h - 30],
                            12, fill=tuple(int(c * 0.4 * badge_p) for c in T["accent"]))
    draw.text((left_x + 32, card_y + card_h - 50),
              lang_badge, font=_f(28, True),
              fill=tuple(int(c * badge_p) for c in T["accent"]))

    # ── Right: animated code editor ────────────────────────────────────────
    editor_p = _phase(progress, 0.1, 1.0)
    _draw_code_editor(
        img, draw, T,
        code=code,
        language=language,
        x=right_x, y=editor_y, w=editor_w, h=editor_h,
        progress=editor_p,
        title_bar=_LANG_LABEL.get(language, ""),
    )

    # Annotation callout (appears after code is mostly typed)
    if annotation:
        ann_p = _phase(progress, 0.70, 1.0)
        _draw_annotation(draw, T, annotation,
                         right_x + editor_w//2, editor_y + editor_h + 36,
                         editor_w, ann_p, accent=True)

    return img


def render_tree_visual(
    progress: float,
    style: str = "auto",
    title: str = "",
    *,
    tree_nodes: list[dict] | None = None,
    definition: str = "",
    code: str = "",
    language: str = "html",
    **_kw,
) -> Image.Image:
    """Animated hierarchy / nesting tree.

    Nodes fade in top-to-bottom. Lines draw after nodes appear.
    If tree_nodes is not provided, it is inferred from code (HTML) or
    from the concept name (folder structure, class hierarchy, etc.).
    """
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)

    _title(draw, title, T, _phase(progress, 0, 0.3))
    _progress_bar(draw, progress, T)

    # Build default tree if none provided
    if not tree_nodes:
        tree_nodes = _infer_tree_nodes(title, code, language)

    if not tree_nodes:
        return render_definition_visual(progress, style, title,
                                        definition=definition)

    # Tree layout: compute positions
    nodes_with_pos = _layout_tree(tree_nodes)
    if not nodes_with_pos:
        return render_definition_visual(progress, style, title,
                                        definition=definition)

    total = len(nodes_with_pos)
    for ni, node in enumerate(nodes_with_pos):
        np_ = _seq(progress, ni, total, floor=0.15)
        nx, ny = node["x"], node["y"]
        label = node["label"]
        parent = node.get("parent_pos")
        col = node.get("color", T["accent"])
        if isinstance(col, str):
            col = T.get(col, T["accent"])

        # Line to parent
        if parent:
            px, py = parent
            draw.line([(px, py + 28), (nx, ny - 28)],
                      fill=_col(T["line"], min(1.0, np_ * 1.5)), width=3)

        # Node box
        bw = max(160, len(label) * 20)
        box_alpha = np_
        draw.rounded_rectangle(
            [nx - bw//2, ny - 30, nx + bw//2, ny + 30],
            14,
            fill=tuple(int(c * 0.22 * box_alpha) for c in col),
            outline=tuple(int(c * box_alpha) for c in col),
            width=2,
        )
        draw.text((nx, ny), label, font=code_font(28),
                  fill=tuple(int(c * box_alpha) for c in col), anchor="mm")

    # Definition annotation
    if definition:
        ann_p = _phase(progress, 0.75, 1.0)
        lines = textwrap.wrap(definition[:120], width=70)
        for li, ln in enumerate(lines[:2]):
            draw.text((W//2, H - 110 + li*46), ln,
                      font=_f(34), anchor="mm",
                      fill=tuple(int(c * ann_p) for c in T["text"]))

    return img


def render_flow_visual(
    progress: float,
    style: str = "auto",
    title: str = "",
    *,
    flow_steps: list[str] | None = None,
    definition: str = "",
    **_kw,
) -> Image.Image:
    """Animated left-to-right flow diagram.

    Steps appear one by one, with arrows between them.
    """
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)

    _title(draw, title, T, _phase(progress, 0, 0.3))
    _progress_bar(draw, progress, T)

    if not flow_steps:
        flow_steps = _infer_flow_steps(title, definition)

    n = len(flow_steps)
    if n == 0:
        return render_definition_visual(progress, style, title,
                                        definition=definition)

    # Horizontal layout centred on the frame
    step_w = min(300, (W - 200) // n)
    step_h = 160
    total_w = n * step_w + (n - 1) * 60
    start_x = (W - total_w) // 2
    cy = H // 2 - 40

    for si, step_text in enumerate(flow_steps):
        sp = _seq(progress, si, n, floor=0.15)
        sx = start_x + si * (step_w + 60)
        col = T["accent"] if si % 2 == 0 else T["accent2"]

        # Step box
        draw.rounded_rectangle(
            [sx, cy - step_h//2, sx + step_w, cy + step_h//2],
            18,
            fill=tuple(int(c * 0.22 * sp) for c in col),
            outline=tuple(int(c * sp) for c in col),
            width=3,
        )
        # Step label (wrapped)
        lines = textwrap.wrap(step_text, width=16)
        for li, ln in enumerate(lines[:3]):
            ly = cy - (len(lines)-1)*22 + li*44
            draw.text((sx + step_w//2, ly), ln,
                      font=_f(32 if len(lines) > 1 else 36, bold=(li==0)),
                      fill=tuple(int(c * sp) for c in col), anchor="mm")

        # Step number badge
        draw.ellipse([sx, cy - step_h//2 - 20, sx + 36, cy - step_h//2 + 16],
                     fill=tuple(int(c * 0.6 * sp) for c in col))
        draw.text((sx + 18, cy - step_h//2 - 2), str(si+1),
                  font=_f(24, True), fill=(255,255,255), anchor="mm")

        # Arrow to next step
        if si < n - 1:
            arrow_p = _seq(progress, si + 0.5, n, floor=0.1)
            ax = sx + step_w + 4
            ay = cy
            # Simple arrow: line + arrowhead
            draw.line([(ax, ay), (ax + 52, ay)],
                      fill=tuple(int(c * arrow_p) for c in T["accent"]), width=4)
            draw.polygon([(ax+52, ay-10), (ax+52, ay+10), (ax+66, ay)],
                         fill=tuple(int(c * arrow_p) for c in T["accent"]))

    # Definition annotation
    if definition:
        ann_p = _phase(progress, 0.75, 1.0)
        lines = textwrap.wrap(definition[:120], width=80)
        for li, ln in enumerate(lines[:2]):
            draw.text((W//2, cy + step_h//2 + 60 + li*46), ln,
                      font=_f(34), anchor="mm",
                      fill=tuple(int(c * ann_p) for c in T["text"]))

    return img


def render_comparison_visual(
    progress: float,
    style: str = "auto",
    title: str = "",
    *,
    before_code: str = "",
    after_code: str = "",
    before_label: str = "Before",
    after_label: str = "After",
    language: str = "text",
    definition: str = "",
    **_kw,
) -> Image.Image:
    """Side-by-side before/after code comparison.

    Left panel = before (red-tinted). Right panel = after (green-tinted).
    """
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)

    _title(draw, title, T, _phase(progress, 0, 0.3))
    _progress_bar(draw, progress, T)

    if not before_code and not after_code:
        return render_definition_visual(progress, style, title,
                                        definition=definition)

    pad = 60
    panel_w = (W - pad * 3) // 2
    panel_h = 740
    panel_y = 160

    for pi, (panel_code, panel_label, tint) in enumerate([
        (before_code or "", before_label, (200, 60, 60)),
        (after_code or "", after_label, (60, 200, 100)),
    ]):
        px = pad + pi * (panel_w + pad)
        pp = _phase(progress, 0.0 + pi * 0.1, 0.9 + pi * 0.05)

        # Tinted background
        draw.rounded_rectangle([px, panel_y, px + panel_w, panel_y + panel_h],
                               18,
                               fill=tuple(int(c * 0.08 * pp) for c in tint))

        # Label strip at top
        draw.rounded_rectangle([px, panel_y, px + panel_w, panel_y + 54],
                               18,
                               fill=tuple(int(c * 0.5 * pp) for c in tint))
        draw.text((px + panel_w//2, panel_y + 27), panel_label,
                  font=_f(36, True),
                  fill=tuple(int(c * pp) for c in (240, 240, 240)), anchor="mm")

        # Code (use code editor without title bar)
        if panel_code:
            _draw_code_editor(
                img, draw, T,
                code=panel_code,
                language=language,
                x=px, y=panel_y + 60, w=panel_w, h=panel_h - 60,
                progress=pp,
                title_bar="",
            )

    return img


def render_definition_visual(
    progress: float,
    style: str = "auto",
    title: str = "",
    *,
    definition: str = "",
    code: str = "",
    language: str = "text",
    icon_name: str = "",
    **_kw,
) -> Image.Image:
    """Concept definition card.

    Large term in accent colour, definition below, optional small
    code snippet or icon to the right.
    """
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)

    _title(draw, title, T, _phase(progress, 0, 0.3))
    _progress_bar(draw, progress, T)

    has_code = bool(code and len(code.strip()) > 10)
    card_w = 820 if has_code else 1400
    card_x = (W - card_w) // 2
    card_y = 180
    card_h = 740

    # Main card
    card_p = _phase(progress, 0.0, 0.25)
    _card(draw, card_x, card_y, card_w, card_h,
          tuple(int(c * 0.12 * card_p) for c in T["accent"]), 24)

    # Title / term
    term_p = _phase(progress, 0.05, 0.35)
    draw.text((card_x + card_w//2, card_y + 90),
              title,
              font=_f(68, True),
              fill=tuple(int(c * term_p) for c in T["accent"]),
              anchor="mm")

    # Accent underline
    ul_w = min(card_w - 80, len(title) * 46)
    draw.rounded_rectangle(
        [card_x + card_w//2 - ul_w//2, card_y + 136,
         card_x + card_w//2 + ul_w//2, card_y + 142],
        3,
        fill=tuple(int(c * term_p) for c in T["accent2"]),
    )

    # Definition (sentence by sentence reveal)
    if definition:
        import re as _re
        sentences = [s.strip() for s in _re.split(r"(?<=[.!?])\s+", definition)
                     if len(s.strip()) > 4]
        y_start = card_y + 180
        for si, sent in enumerate(sentences[:5]):
            sent_p = _phase(progress, 0.1 + si * 0.12, 0.45 + si * 0.1)
            lines = textwrap.wrap(sent, width=48 if has_code else 72)
            for li, ln in enumerate(lines[:3]):
                ly = y_start + si * 110 + li * 48
                if ly + 50 > card_y + card_h:
                    break
                draw.text((card_x + 40, ly), ln,
                          font=_f(38 if has_code else 42),
                          fill=tuple(int(c * sent_p) for c in T["text"]))

    # Optional small code snippet
    if has_code:
        code_x = card_x + card_w + 60
        code_w = W - code_x - 60
        code_h = card_h
        code_p = _phase(progress, 0.2, 1.0)
        _draw_code_editor(
            img, draw, T,
            code=code,
            language=language,
            x=code_x, y=card_y, w=code_w, h=code_h,
            progress=code_p,
            title_bar=_LANG_LABEL.get(language, ""),
        )

    return img


def render_terminal_visual(
    progress: float,
    style: str = "auto",
    title: str = "",
    *,
    code: str = "",
    definition: str = "",
    **_kw,
) -> Image.Image:
    """Terminal session: prompt + command + output reveal."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)

    _title(draw, title, T, _phase(progress, 0, 0.3))
    _progress_bar(draw, progress, T)

    # Terminal window
    tx, ty, tw, th = 200, 160, W - 400, 700
    _card(draw, tx, ty, tw, th, _EDITOR_BG, 18)

    # Title bar
    draw.rounded_rectangle([tx, ty, tx+tw, ty+42], 18, fill=(40, 40, 60))
    draw.rectangle([tx, ty+28, tx+tw, ty+42], fill=(40, 40, 60))
    for ci, cc in enumerate([(255,90,80),(255,190,50),(40,210,80)]):
        draw.ellipse([tx+14+ci*24, ty+10, tx+28+ci*24, ty+24], fill=cc)
    draw.text((tx+tw//2, ty+21), "Terminal", font=_f(22),
              fill=(160,160,180), anchor="mm")

    # Lines
    lines = (code or "").strip().splitlines()
    if not lines:
        lines = [f"$ {title.lower()}"]

    visible = max(1, int(len(lines) * min(1.0, progress * 1.4)))
    lh = min(52, (th - 60) // max(1, len(lines)))
    fs = min(36, max(20, lh - 10))
    cf = code_font(fs)

    for i, line in enumerate(lines[:visible]):
        lx = tx + 24
        ly = ty + 50 + i * lh
        # Colour: prompt lines in accent, output in text
        is_cmd = line.startswith("$") or line.startswith(">")
        col = tuple(T["accent"]) if is_cmd else (160, 220, 160)
        draw.text((lx, ly), line, font=cf, fill=col)

    # Description below
    if definition:
        def_p = _phase(progress, 0.6, 1.0)
        lines2 = textwrap.wrap(definition[:160], width=80)
        for li, ln in enumerate(lines2[:2]):
            draw.text((W//2, ty + th + 50 + li*52), ln,
                      font=_f(36), anchor="mm",
                      fill=tuple(int(c * def_p) for c in T["text"]))

    return img


def render_error_visual(
    progress: float,
    style: str = "auto",
    title: str = "",
    *,
    error_msg: str = "",
    fix_msg: str = "",
    code: str = "",
    definition: str = "",
    **_kw,
) -> Image.Image:
    """Error + fix panel: left=broken (red), right=fixed (green).

    Used for common errors section of any manuscript.
    """
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)

    _title(draw, title, T, _phase(progress, 0, 0.3))
    _progress_bar(draw, progress, T)

    pad = 60
    panel_w = (W - pad * 3) // 2
    panel_y, panel_h = 160, 760

    # Error panel (left)
    err_p = _phase(progress, 0.0, 0.5)
    draw.rounded_rectangle([pad, panel_y, pad + panel_w, panel_y + panel_h],
                           18, fill=(60, 10, 10))
    draw.rounded_rectangle([pad, panel_y, pad + panel_w, panel_y + 56],
                           18, fill=(180, 40, 40))
    draw.rectangle([pad, panel_y + 38, pad + panel_w, panel_y + 56],
                   fill=(180, 40, 40))
    draw.text((pad + panel_w//2, panel_y + 28), "✗  Common Mistake",
              font=_f(36, True), fill=(255, 200, 200), anchor="mm")

    err_lines = textwrap.wrap(error_msg or "Error not specified", width=38)
    for li, ln in enumerate(err_lines[:8]):
        draw.text((pad + 24, panel_y + 72 + li * 54), ln,
                  font=_f(36), fill=tuple(int(c * err_p) for c in (255, 160, 160)))

    # Fix panel (right)
    fix_x = pad * 2 + panel_w
    fix_p = _phase(progress, 0.35, 0.95)
    draw.rounded_rectangle([fix_x, panel_y, fix_x + panel_w, panel_y + panel_h],
                           18, fill=(10, 40, 20))
    draw.rounded_rectangle([fix_x, panel_y, fix_x + panel_w, panel_y + 56],
                           18, fill=(40, 160, 80))
    draw.rectangle([fix_x, panel_y + 38, fix_x + panel_w, panel_y + 56],
                   fill=(40, 160, 80))
    draw.text((fix_x + panel_w//2, panel_y + 28), "✓  How to Fix It",
              font=_f(36, True), fill=(180, 255, 200), anchor="mm")

    fix_lines = textwrap.wrap(fix_msg or fix_msg or definition or "Review the concept", width=38)
    for li, ln in enumerate(fix_lines[:8]):
        draw.text((fix_x + 24, panel_y + 72 + li * 54), ln,
                  font=_f(36), fill=tuple(int(c * fix_p) for c in (160, 255, 180)))

    return img


# ══════════════════════════════════════════════════════════════════════════════
# TREE INFERENCE HELPERS
# ══════════════════════════════════════════════════════════════════════════════

_HTML_TREE_DEFAULTS: dict[str, list[dict]] = {
    "doctype": [
        {"label": "<!DOCTYPE html>", "parent": None, "color": "muted"},
        {"label": "<html>",          "parent": "<!DOCTYPE html>", "color": "accent"},
        {"label": "<head>",          "parent": "<html>",          "color": "accent2"},
        {"label": "<body>",          "parent": "<html>",          "color": "accent"},
    ],
    "html head body": [
        {"label": "<html>",   "parent": None,     "color": "accent"},
        {"label": "<head>",   "parent": "<html>", "color": "accent2"},
        {"label": "<body>",   "parent": "<html>", "color": "accent"},
        {"label": "<title>",  "parent": "<head>", "color": "muted"},
        {"label": "<meta>",   "parent": "<head>", "color": "muted"},
        {"label": "<header>", "parent": "<body>", "color": "accent2"},
        {"label": "<main>",   "parent": "<body>", "color": "accent"},
        {"label": "<footer>", "parent": "<body>", "color": "muted"},
    ],
    "nesting": [
        {"label": "outer",   "parent": None,    "color": "accent"},
        {"label": "inner 1", "parent": "outer", "color": "accent2"},
        {"label": "inner 2", "parent": "outer", "color": "accent2"},
        {"label": "deepest", "parent": "inner 1", "color": "muted"},
    ],
    "semantic": [
        {"label": "<header>",  "parent": None,       "color": "accent"},
        {"label": "<nav>",     "parent": "<header>", "color": "accent2"},
        {"label": "<main>",    "parent": None,        "color": "accent"},
        {"label": "<article>", "parent": "<main>",   "color": "accent2"},
        {"label": "<section>", "parent": "<main>",   "color": "accent2"},
        {"label": "<footer>",  "parent": None,        "color": "muted"},
    ],
}

_FOLDER_TREE_DEFAULTS = [
    {"label": "project/",    "parent": None,        "color": "accent"},
    {"label": "index.html",  "parent": "project/",  "color": "accent2"},
    {"label": "style.css",   "parent": "project/",  "color": "accent2"},
    {"label": "script.js",   "parent": "project/",  "color": "accent2"},
    {"label": "images/",     "parent": "project/",  "color": "muted"},
]


def _infer_tree_nodes(title: str, code: str, language: str) -> list[dict]:
    """Return a default tree node list based on content."""
    tl = title.lower()

    # Try matching known HTML trees
    for key, nodes in _HTML_TREE_DEFAULTS.items():
        if any(w in tl for w in key.split()):
            return nodes

    # Folder / file structure
    if any(w in tl for w in ("folder", "directory", "structure", "project")):
        return _FOLDER_TREE_DEFAULTS

    # Parse simple HTML to extract tree
    if language == "html" and code:
        return _parse_html_tree(code)

    return []


def _parse_html_tree(html: str) -> list[dict]:
    """Extract a simplified tag tree from an HTML snippet."""
    tags = re.findall(r"<(/?)(\w+)", html)
    nodes: list[dict] = []
    stack: list[str] = []
    seen: set[str] = set()

    COLORS = ["accent", "accent2", "muted", "accent", "accent2"]
    for close, tag in tags:
        if close:
            if stack and stack[-1] == tag:
                stack.pop()
            continue
        label = f"<{tag}>"
        if label in seen:
            label = f"<{tag}> ({len([n for n in nodes if n['label'].startswith(f'<{tag}>')])+1})"
        seen.add(f"<{tag}>")
        parent = f"<{stack[-1]}>" if stack else None
        nodes.append({"label": label, "parent": parent,
                      "color": COLORS[len(stack) % len(COLORS)]})
        stack.append(tag)
        if len(nodes) >= 10:
            break

    return nodes


def _layout_tree(nodes: list[dict]) -> list[dict]:
    """Assign (x, y) positions and parent_pos to each node for rendering."""
    # Build adjacency
    label_to_node: dict[str, dict] = {}
    for n in nodes:
        label_to_node[n["label"]] = dict(n)

    # Find roots (parent=None)
    roots = [n for n in nodes if n.get("parent") is None]
    if not roots:
        # treat first as root
        roots = [nodes[0]]

    # BFS level assignment
    leveled: list[list[dict]] = []
    visited: set[str] = set()
    queue = [(n, 0) for n in roots]
    level_map: dict[str, int] = {}

    for node, lv in queue:
        lbl = node["label"]
        if lbl in visited:
            continue
        visited.add(lbl)
        while len(leveled) <= lv:
            leveled.append([])
        leveled[lv].append(node)
        level_map[lbl] = lv
        # children
        children = [n for n in nodes if n.get("parent") == lbl and n["label"] not in visited]
        queue.extend((c, lv + 1) for c in children)

    if not leveled:
        return []

    # Assign x/y
    n_levels = len(leveled)
    result: list[dict] = []
    y_step = min(160, (H - 300) // max(1, n_levels))

    for li, level_nodes in enumerate(leveled):
        y = 180 + li * y_step
        n_in_level = len(level_nodes)
        x_step = min(300, (W - 200) // max(1, n_in_level))
        x_start = W//2 - (n_in_level - 1) * x_step // 2

        for ni, node in enumerate(level_nodes):
            nx = x_start + ni * x_step
            parent_label = node.get("parent")
            parent_pos = None
            if parent_label:
                # find parent's position
                for r in result:
                    if r["label"] == parent_label:
                        parent_pos = (r["x"], r["y"])
                        break

            out = dict(node)
            out["x"] = nx
            out["y"] = y
            out["parent_pos"] = parent_pos
            result.append(out)

    return result


# ══════════════════════════════════════════════════════════════════════════════
# FLOW INFERENCE
# ══════════════════════════════════════════════════════════════════════════════

_KNOWN_FLOWS: list[tuple[str, list[str]]] = [
    ("browser.*server|request.*response|http",
     ["Browser", "→ HTTP Request", "Server", "→ Response", "Browser renders"]),
    ("git.*workflow|stage.*commit|commit.*push",
     ["Working files", "git add", "Staging area", "git commit", "Local repo", "git push", "Remote"]),
    ("css.*cascade|cascade",
     ["Browser defaults", "External CSS", "Internal <style>", "Inline style", "Applied"]),
    ("render.*component|component.*render|react",
     ["JSX", "Babel", "Virtual DOM", "React.render()", "Real DOM"]),
    ("fetch.*api|api.*fetch|async.*await",
     ["JavaScript", "fetch(url)", "Network request", "JSON response", ".then() / await", "Update DOM"]),
    ("dns",
     ["Browser", "DNS lookup", "IP address", "TCP connection", "HTTP request", "Response"]),
    ("cicd|ci/cd|pipeline.*deploy",
     ["Push code", "CI triggered", "Run tests", "Build artifact", "Deploy", "Live"]),
    ("sql.*query|select.*from",
     ["Application", "SQL query", "Database engine", "Table scan", "Result rows", "Return"]),
]


def _infer_flow_steps(title: str, definition: str) -> list[str]:
    combined = (title + " " + definition).lower()
    for pattern, steps in _KNOWN_FLOWS:
        if re.search(pattern, combined, re.I):
            return steps
    # Generic 4-step default
    return ["Start", "Process", "Result", "Done"]


# ══════════════════════════════════════════════════════════════════════════════
# PUBLIC DISPATCH
# ══════════════════════════════════════════════════════════════════════════════

_RENDERER_MAP: dict[str, Any] = {
    "code":        render_code_visual,
    "tree":        render_tree_visual,
    "flow":        render_flow_visual,
    "comparison":  render_comparison_visual,
    "definition":  render_definition_visual,
    "terminal":    render_terminal_visual,
    "error":       render_error_visual,
}


def render_concept(
    progress: float,
    style: str = "auto",
    title: str = "",
    *,
    concept_name: str = "",
    definition: str = "",
    code: str = "",
    language: str = "",
    before_code: str = "",
    after_code: str = "",
    error_msg: str = "",
    fix_msg: str = "",
    tree_nodes: list | None = None,
    flow_steps: list | None = None,
    annotation: str = "",
    role: str = "",
    section: str = "",
    **extra,
) -> Image.Image:
    """Main entry point. Uses visual_renderers.auto_visual() to pick the best
    visual type, then dispatches to that renderer.

    Call this from beat_visuals and manuscript_scene_builder.
    """
    from .visual_renderers import auto_visual, render_visual

    effective_title = concept_name or title

    # Use the full intelligence engine
    vtype = auto_visual(
        concept_name=effective_title,
        definition=definition,
        code=code or before_code or after_code,
        language=language,
        section=section,
        role=role,
    )

    # Override for explicit before/after or error
    if before_code and after_code:
        vtype = "comparison"
    if error_msg:
        vtype = "error_fix"

    return render_visual(
        vtype, progress, style,
        title=effective_title,
        definition=definition,
        code=code,
        language=language or "text",
        before_code=before_code,
        after_code=after_code,
        error_msg=error_msg,
        fix_msg=fix_msg,
        tree_nodes=tree_nodes,
        flow_steps=flow_steps,
        annotation=annotation,
        **extra,
    )


def make_concept_renderer(
    concept_name: str,
    definition: str = "",
    code: str = "",
    language: str = "",
    before_code: str = "",
    after_code: str = "",
    error_msg: str = "",
    fix_msg: str = "",
    tree_nodes: list | None = None,
    flow_steps: list | None = None,
    annotation: str = "",
    role: str = "",
    section: str = "",
) -> callable:
    """Return a renderer function bound to this concept's data.

    Uses auto_visual() to pick the best visual type at bind time.
    fn(progress, style, title) → Image — compatible with beat_visuals.
    """
    from .visual_renderers import auto_visual, render_visual

    vtype = auto_visual(
        concept_name=concept_name,
        definition=definition,
        code=code or before_code or after_code,
        language=language,
        section=section,
        role=role,
    )
    if before_code and after_code:
        vtype = "comparison"
    if error_msg:
        vtype = "error_fix"

    ctx = dict(
        concept_name=concept_name,
        definition=definition,
        code=code,
        language=language or "text",
        before_code=before_code,
        after_code=after_code,
        error_msg=error_msg,
        fix_msg=fix_msg,
        tree_nodes=tree_nodes,
        flow_steps=flow_steps,
        annotation=annotation,
    )

    def _renderer(progress: float, style: str = "auto", title: str = "") -> Image.Image:
        return render_visual(vtype, progress, style,
                             title=title or concept_name, **ctx)

    _renderer.__name__ = f"vr_{vtype}_{concept_name.lower().replace(' ', '_')[:30]}"
    return _renderer
