"""Rich illustrated scene visuals for every manuscript scene role.

Each function takes (scene, progress 0-1, style) and returns a PIL Image.
These replace plain title/bullet slides with animated diagrams that
illustrate the narration beat by beat.

Visual grammar
--------------
  progress 0.00–0.15  : background + title appear
  progress 0.15–0.50  : main content builds element by element
  progress 0.50–0.85  : highlight / cue phrase / annotation appears
  progress 0.85–1.00  : hold final state

All frames are 1920 × 1080 RGB.
"""
from __future__ import annotations
import math
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .style_tokens import theme as _theme
from .teaching_visuals import fitting_label, font as _tfont, arrow, code_font

W, H = 1920, 1080


# ── helpers ───────────────────────────────────────────────────────────────────

def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))

def _ease(p: float) -> float:
    """Cubic ease-out."""
    p = _clamp(p)
    return 1 - (1 - p) ** 3

def _phase(progress: float, start: float, end: float) -> float:
    """Normalise progress within a sub-phase [start, end] → 0..1."""
    return _ease(_clamp((progress - start) / max(0.001, end - start)))

def _bg(T: dict) -> Image.Image:
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        if t < 0.5:
            c = tuple(int(T["bg_top"][i] * (1 - t * 2) + T["bg_mid"][i] * (t * 2)) for i in range(3))
        else:
            c = tuple(int(T["bg_mid"][i] * (1 - (t - .5) * 2) + T["bg_bot"][i] * ((t - .5) * 2)) for i in range(3))
        draw.line([(0, y), (W, y)], fill=c)
    return img

def _title(draw: ImageDraw.ImageDraw, text: str, T: dict, progress: float) -> None:
    """Fade-in title bar at top."""
    alpha = _phase(progress, 0.0, 0.18)
    if alpha < 0.05:
        return
    col = tuple(int(c * alpha) for c in T["text"])
    fitting_label(draw, text, W // 2, 56, 1760, col, 60)

def _progress_bar(draw: ImageDraw.ImageDraw, progress: float, T: dict) -> None:
    bw, x0, y = W - 160, 80, H - 18
    draw.rounded_rectangle([x0, y, x0 + bw, y + 8], 4, fill=T["line"])
    filled = max(4, int(bw * progress))
    draw.rounded_rectangle([x0, y, x0 + filled, y + 8], 4, fill=T["accent"])

def _card(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int,
          fill: tuple, radius: int = 20) -> None:
    draw.rounded_rectangle([x, y, x + w, y + h], radius, fill=fill)

def _bullet_line(draw: ImageDraw.ImageDraw, x: int, y: int, text: str,
                 T: dict, size: int = 38, alpha: float = 1.0) -> None:
    color = tuple(int(c * alpha) for c in T["text"])
    dot_color = tuple(int(c * alpha) for c in T["accent"])
    draw.ellipse([x - 10, y + size // 2 - 6, x + 4, y + size // 2 + 8], fill=dot_color)
    draw.text((x + 20, y), text, font=_tfont(size), fill=color)

def _code_block(draw: ImageDraw.ImageDraw, frame: Image.Image,
                x: int, y: int, w: int, h: int,
                code: str, T: dict, progress: float,
                highlight_line: int = -1) -> None:
    """Animated code block: lines appear one by one."""
    _card(draw, x, y, w, h, T["card"], 16)
    lines = code.strip().splitlines()
    visible = max(1, int(len(lines) * min(1.0, progress * 1.5)))
    line_h = min(52, (h - 40) // max(1, len(lines)))
    size = min(34, int(line_h * 0.72))
    cf = code_font(size)
    for i, line in enumerate(lines[:visible]):
        ly = y + 20 + i * line_h
        if i == highlight_line or (highlight_line == -1 and i == visible - 1):
            draw.rounded_rectangle([x + 8, ly - 4, x + w - 8, ly + line_h - 4],
                                   8, fill=tuple(int(c * 0.18) for c in T["accent"]))
        draw.text((x + 20, ly), line, font=cf,
                  fill=T["accent"] if i == visible - 1 and progress < 0.95 else T["text"])


# ── concept explanation ───────────────────────────────────────────────────────

def draw_concept_scene(scene, progress: float, style: str = "auto") -> Image.Image:
    """Animated concept card: icon + definition + instructor prompt reveal."""
    T = _theme(style)
    frame = _bg(T)
    draw = ImageDraw.Draw(frame)

    spec = scene.visual
    title = scene.title
    definition = scene.narration
    sentences = [s.strip() for s in definition.split(". ") if s.strip()]

    _title(draw, title, T, progress)

    # Left panel: animated icon / symbol
    icon_p = _phase(progress, 0.1, 0.4)
    _card(draw, 80, 160, 580, 820, T["card"], 28)

    # Animated geometric symbol based on concept intent
    intent = spec.get("intent", "explain_how")
    _draw_concept_symbol(draw, 370, 540, intent, T, icon_p)

    # Right panel: definition sentences appear one by one
    panel_p = _phase(progress, 0.25, 0.85)
    _card(draw, 700, 160, 1140, 820, T["card"], 28)

    # Section header
    draw.text((740, 200), "Definition", font=_tfont(36, True), fill=T["accent"])
    draw.line([(740, 252), (1800, 252)], fill=T["line"], width=2)

    visible_sentences = max(1, int(len(sentences) * panel_p * 1.2))
    y = 280
    for i, sentence in enumerate(sentences[:visible_sentences]):
        alpha = 1.0 if i < visible_sentences - 1 else min(1.0, panel_p * 2)
        col = tuple(int(c * alpha) for c in T["text"])
        lines = textwrap.wrap(sentence + ("." if not sentence.endswith(".") else ""), 54)
        for line in lines:
            draw.text((740, y), line, font=_tfont(38), fill=col)
            y += 50
        y += 12

    # Beat phrase / cue at bottom
    beat_p = _phase(progress, 0.6, 0.9)
    if beat_p > 0.05:
        phrases = spec.get("beat_phrases", [])
        if phrases:
            idx = min(len(phrases) - 1, int(beat_p * len(phrases)))
            phrase = phrases[idx]
            cue_alpha = min(1.0, beat_p * 3)
            cue_col = tuple(int(c * cue_alpha) for c in T["accent2"])
            draw.rounded_rectangle([80, 1000, 1840, 1058], 12,
                                   fill=tuple(int(c * 0.15) for c in T["accent2"]))
            fitting_label(draw, phrase, W // 2, 1016, 1700, cue_col, 36)

    _progress_bar(draw, progress, T)
    return frame


def _draw_concept_symbol(draw: ImageDraw.ImageDraw, cx: int, cy: int,
                          intent: str, T: dict, progress: float) -> None:
    """Draw an animated symbol appropriate to the intent."""
    r = int(160 * _ease(progress))
    ac = T["accent"]
    ac2 = T["accent2"]

    if intent in ("define", "name_the_parts"):
        # Open book shape
        for side, dx in (("left", -1), ("right", 1)):
            x0 = cx + dx * 20
            pts = [(x0, cy - r), (cx + dx * r, cy - r // 2),
                   (cx + dx * r, cy + r // 2), (x0, cy + r)]
            draw.polygon(pts, fill=ac if side == "right" else ac2, outline=T["line"], width=3)
        draw.line([(cx, cy - r), (cx, cy + r)], fill=T["line"], width=5)

    elif intent in ("sequence", "explain_how"):
        # Three connected circles
        for i, (ox, oy) in enumerate([(-r, 0), (0, -r // 2), (r, 0)]):
            p_i = _clamp(progress * 3 - i * 0.6)
            ri = int(40 * _ease(p_i))
            if ri < 4:
                continue
            col = ac if i == 1 else ac2
            draw.ellipse([cx + ox - ri, cy + oy - ri, cx + ox + ri, cy + oy + ri], fill=col)
            if i < 2 and p_i > 0.5:
                nx, ny = [(-r, 0), (0, -r // 2), (r, 0)][i + 1]
                arrow(draw, (cx + ox, cy + oy), (cx + nx, cy + ny), T["line"], min(1, (p_i - 0.5) * 2))

    elif intent in ("compare",):
        # Two rectangles with arrow between
        rw, rh = int(130 * _ease(progress)), int(90 * _ease(progress))
        draw.rounded_rectangle([cx - rw - 20, cy - rh, cx - 20, cy + rh], 12, fill=ac)
        draw.rounded_rectangle([cx + 20, cy - rh, cx + rw + 20, cy + rh], 12, fill=ac2)
        if progress > 0.5:
            arrow(draw, (cx - 15, cy), (cx + 15, cy), T["text"], min(1, (progress - 0.5) * 4))

    elif intent in ("code_or_commands",):
        # Terminal prompt >_
        draw.rectangle([cx - r, cy - r // 2, cx + r, cy + r // 2], fill=T["card"])
        p = _ease(progress)
        txt = ">_"[:max(1, int(2 * p))]
        draw.text((cx - r + 20, cy - 22), txt, font=code_font(60), fill=ac)

    elif intent in ("cause_and_effect",):
        # Arrow through two shapes
        p = _ease(progress)
        draw.ellipse([cx - r, cy - 50, cx - r // 3, cy + 50], fill=ac)
        draw.ellipse([cx + r // 3, cy - 50, cx + r, cy + 50], fill=ac2)
        if p > 0.3:
            arrow(draw, (cx - r // 3 + 10, cy), (cx + r // 3 - 10, cy), T["text"],
                  min(1, (p - 0.3) * 2))

    else:
        # Default: pulsing hexagon
        pts = [(int(cx + r * math.cos(math.pi / 2 + i * math.pi / 3)),
                int(cy + r * math.sin(math.pi / 2 + i * math.pi / 3))) for i in range(6)]
        draw.polygon(pts, outline=ac, width=6)
        inner_r = int(r * 0.55 * _ease(max(0, progress - 0.2)))
        if inner_r > 8:
            inner_pts = [(int(cx + inner_r * math.cos(math.pi / 2 + i * math.pi / 3)),
                          int(cy + inner_r * math.sin(math.pi / 2 + i * math.pi / 3)))
                         for i in range(6)]
            draw.polygon(inner_pts, fill=ac2)


# ── terminal / demo scene ─────────────────────────────────────────────────────

def draw_terminal_scene(scene, progress: float, style: str = "auto") -> Image.Image:
    """Animated terminal session showing demo commands line by line."""
    T = _theme(style)
    frame = _bg(T)
    draw = ImageDraw.Draw(frame)

    spec = scene.visual
    _title(draw, scene.title, T, progress)

    # Terminal window chrome
    _card(draw, 80, 150, 1760, 880, (12, 22, 38), 20)
    _card(draw, 80, 150, 1760, 56, (28, 48, 72), 20)
    # Traffic lights
    for i, col in enumerate([(220, 80, 80), (220, 180, 80), (80, 180, 100)]):
        draw.ellipse([116 + i * 36, 165, 144 + i * 36, 193], fill=col)
    draw.text((240, 160), scene.visual.get("demo_language", "bash").upper() + "  —  Terminal",
              font=_tfont(30, True), fill=(148, 163, 184))

    # Command output
    panels = spec.get("panels", ["", ""])
    code = panels[0] if panels else ""
    expected = panels[1] if len(panels) > 1 else ""
    lines = code.strip().splitlines()

    # Phase 1: commands appear immediately — all visible from first frame
    cmd_p = _phase(progress, 0.0, 0.5)
    visible_cmds = max(1, int(len(lines) * min(1.0, progress * 1.5 + 0.3)))

    cf = code_font(40)
    prompt_col = T["accent"]
    output_col = (200, 230, 200)
    y = 230
    for i, line in enumerate(lines[:visible_cmds]):
        # Prompt
        draw.text((120, y), "$ ", font=cf, fill=prompt_col)
        # Command with typewriter on the last visible line
        if i == visible_cmds - 1 and cmd_p < 0.9:
            chars = max(1, int(len(line) * (cmd_p * len(lines) - i)))
            draw.text((168, y), line[:chars], font=cf, fill=T["text"])
        else:
            draw.text((168, y), line, font=cf, fill=T["text"])
        y += 58

    # Phase 2: output appears from 0.4
    out_p = _phase(progress, 0.40, 0.75)
    if out_p > 0.0 and expected.strip():
        y += 20
        out_lines = expected.strip().splitlines()
        visible_out = max(1, int(len(out_lines) * out_p * 1.3))
        for line in out_lines[:visible_out]:
            draw.text((168, y), line, font=cf, fill=output_col)
            y += 54

    # Phase 3: narration cue at bottom
    cue_p = _phase(progress, 0.75, 1.0)
    if cue_p > 0.05:
        phrases = spec.get("beat_phrases", [])
        if not phrases:
            # Pull from narration sentences
            phrases = [s.strip() for s in scene.narration.split(". ") if s.strip()][:3]
        if phrases:
            idx = min(len(phrases) - 1, int(cue_p * len(phrases)))
            phrase = phrases[idx]
            draw.rounded_rectangle([80, 1004, 1840, 1058], 12,
                                   fill=tuple(int(c * 0.2) for c in T["accent"]))
            fitting_label(draw, phrase, W // 2, 1018, 1700, T["accent2"], 36)

    _progress_bar(draw, progress, T)
    return frame


# ── debugging lab scene ───────────────────────────────────────────────────────

def draw_debug_scene(scene, progress: float, style: str = "auto") -> Image.Image:
    """Animated debugging scene: show failure → evidence → diagnosis → fix."""
    T = _theme(style)
    frame = _bg(T)
    draw = ImageDraw.Draw(frame)

    spec = scene.visual
    _title(draw, scene.title, T, progress)

    panels = spec.get("panels", ["Observed symptom", "Diagnose and fix using evidence."])
    symptom = panels[0] if panels else "Feature does not behave as expected."
    fix = panels[1] if len(panels) > 1 else "Inspect evidence. Make one change. Re-test."

    # Four-stage debug flow
    stages = [
        ("🔴  Observe", symptom[:80], T["red"]),
        ("🔍  Inspect", "Open DevTools. Find the evidence.", T["accent"]),
        ("💡  Hypothesise", "What single change would fix this?", T["accent2"]),
        ("✅  Fix & Re-test", fix[:80], T["green"]),
    ]

    stage_p = _phase(progress, 0.1, 0.9)
    visible = max(1, int(len(stages) * stage_p * 1.1))

    card_w, card_h = 820, 200
    positions = [(80, 180), (1020, 180), (80, 430), (1020, 430)]

    for i, ((sx, sy), (label_txt, body, col)) in enumerate(zip(positions, stages)):
        if i >= visible:
            continue
        alpha_i = _ease(min(1.0, stage_p * len(stages) - i))

        # Card background
        fill = tuple(int(c * 0.12) for c in col)
        draw.rounded_rectangle([sx, sy, sx + card_w, sy + card_h], 20, fill=fill,
                                outline=tuple(int(c * alpha_i) for c in col), width=3)

        # Stage label
        label_col = tuple(int(c * alpha_i) for c in col)
        draw.text((sx + 24, sy + 18), label_txt, font=_tfont(40, True), fill=label_col)

        # Body text
        body_col = tuple(int(c * alpha_i) for c in T["text"])
        lines = textwrap.wrap(body, 42)
        for j, line in enumerate(lines[:3]):
            draw.text((sx + 24, sy + 72 + j * 44), line,
                      font=_tfont(34), fill=body_col)

    # Connecting arrows between stages
    if stage_p > 0.3:
        arrow_p = _phase(progress, 0.3, 0.6)
        # → between col 1 and col 2
        arrow(draw, (900, 280), (1020, 280), T["muted"], min(1, arrow_p * 2))
    if stage_p > 0.6:
        arrow_p2 = _phase(progress, 0.6, 0.85)
        # ↓ from row 1 to row 2 (left side)
        arrow(draw, (490, 380), (490, 430), T["muted"], min(1, arrow_p2 * 3))
        # ↓ from row 1 to row 2 (right side)
        arrow(draw, (1430, 380), (1430, 430), T["muted"], min(1, arrow_p2 * 3))

    # 7-field debugging record appears as checklist at bottom
    record_p = _phase(progress, 0.75, 1.0)
    if record_p > 0.05:
        fields = ["Observed symptom", "Expected behaviour", "Evidence inspected",
                  "Hypothesis", "Single change made", "Result after re-test", "Regression check"]
        draw.rounded_rectangle([80, 680, 1840, 980], 20,
                                fill=tuple(int(c * 0.08) for c in T["accent"]))
        draw.text((120, 700), "Debugging record", font=_tfont(34, True), fill=T["accent"])
        visible_fields = max(1, int(len(fields) * record_p * 1.2))
        for j, field in enumerate(fields[:visible_fields]):
            col_f = tuple(int(c * min(1, record_p * 2)) for c in T["text"])
            row, col_idx = divmod(j, 4)
            fx = 120 + col_idx * 440
            fy = 748 + row * 80
            draw.ellipse([fx, fy + 10, fx + 16, fy + 26], fill=T["green"])
            draw.text((fx + 26, fy), field, font=_tfont(32), fill=col_f)

    _progress_bar(draw, progress, T)
    return frame


# ── guided practice scene ─────────────────────────────────────────────────────

def draw_guided_scene(scene, progress: float, style: str = "auto") -> Image.Image:
    """Animated step-by-step guided practice: each step reveals in sequence."""
    T = _theme(style)
    frame = _bg(T)
    draw = ImageDraw.Draw(frame)

    spec = scene.visual
    _title(draw, scene.title, T, progress)

    # Steps from visual labels or narration sentences
    steps = spec.get("labels", [])
    if not steps:
        steps = [s.strip() for s in scene.narration.split(". ") if len(s.strip()) > 10][:5]
    if not steps:
        steps = ["Open the starter project.", "Make the change.", "Test the result.",
                 "Compare with the prediction.", "Explain your reasoning."]

    step_p = _phase(progress, 0.12, 0.88)
    visible = max(1, int(len(steps) * step_p * 1.15))
    active = min(visible - 1, len(steps) - 1)

    card_w = 1680
    card_h = min(140, (780 // len(steps)) - 16)
    base_y = 180

    for i, step in enumerate(steps):
        if i >= visible:
            continue
        sy = base_y + i * (card_h + 18)
        is_active = (i == active)
        alpha = _ease(min(1.0, step_p * len(steps) - i))

        # Card
        if is_active:
            fill = tuple(int(c * 0.22) for c in T["accent"])
            outline = T["accent"]
        else:
            fill = T["card"]
            outline = T["line"]

        draw.rounded_rectangle([120, sy, 120 + card_w, sy + card_h], 18,
                                fill=fill, outline=outline, width=2 if is_active else 1)

        # Step number
        num_col = T["accent"] if is_active else T["muted"]
        draw.text((148, sy + card_h // 2 - 20), f"{i + 1}",
                  font=_tfont(48, True), fill=tuple(int(c * alpha) for c in num_col))

        # Step text
        text_col = tuple(int(c * alpha) for c in (T["text"] if is_active else T["muted"]))
        wrapped = textwrap.wrap(step.rstrip("."), 70)
        text_y = sy + card_h // 2 - len(wrapped) * 22
        for line in wrapped[:2]:
            draw.text((210, text_y), line, font=_tfont(38 if is_active else 34),
                      fill=text_col)
            text_y += 46

        # Tick for completed steps
        if i < active:
            draw.ellipse([1744, sy + 30, 1784, sy + 70], fill=T["green"])
            draw.text((1764, sy + 42), "✓", font=_tfont(28, True),
                      fill=(10, 18, 35), anchor="mm")

    # Prediction prompt
    pred_p = _phase(progress, 0.70, 1.0)
    if pred_p > 0.1:
        y_pred = base_y + len(steps) * (card_h + 18) + 24
        if y_pred < 950:
            pred_alpha = min(1.0, pred_p * 2)
            pred_col = tuple(int(c * pred_alpha) for c in T["accent2"])
            draw.rounded_rectangle([120, y_pred, 120 + card_w, y_pred + 72], 16,
                                   fill=tuple(int(c * 0.15) for c in T["accent2"]))
            fitting_label(draw, "Predict the result before you run the code.",
                          W // 2, y_pred + 18, 1600, pred_col, 38)

    _progress_bar(draw, progress, T)
    return frame


# ── knowledge check / recall scene ───────────────────────────────────────────

def draw_recall_scene(scene, progress: float, style: str = "auto") -> Image.Image:
    """Question with animated reveal of answer after pause fraction."""
    T = _theme(style)
    frame = _bg(T)
    draw = ImageDraw.Draw(frame)

    spec = scene.visual
    answer_fraction = spec.get("answer_fraction", 0.55)
    revealed = progress >= answer_fraction

    _title(draw, scene.title, T, progress)

    # Question bubble (appears 0.1 → 0.4)
    q_p = _phase(progress, 0.10, 0.40)
    _card(draw, 160, 200, 1600, 300, T["card"], 24)
    labels = spec.get("labels", [])
    question = labels[0] if labels else "What would you predict?"
    q_col = tuple(int(c * q_p) for c in T["text"])
    fitting_label(draw, question, W // 2, 300, 1500, q_col, 48)

    # Countdown bar (0.4 → answer_fraction)
    if not revealed and progress > 0.4:
        bar_p = _phase(progress, 0.4, answer_fraction)
        bw = int(1600 * (1 - bar_p))
        draw.rounded_rectangle([160, 540, 160 + bw, 560], 6, fill=T["accent2"])
        draw.text((W // 2, 592), "Think before continuing…",
                  font=_tfont(36), fill=T["muted"], anchor="mm")

    # Answer reveal
    if revealed:
        rev_p = _phase(progress, answer_fraction, min(1.0, answer_fraction + 0.3))
        _card(draw, 160, 580, 1600, 340, tuple(int(c * 0.15) for c in T["green"]), 24)
        draw.rounded_rectangle([160, 580, 160 + 1600, 582], 2, fill=T["green"])
        answer = labels[1] if len(labels) > 1 else "Here is the answer."
        ans_col = tuple(int(c * min(1.0, rev_p * 2)) for c in T["text"])
        fitting_label(draw, answer, W // 2, 680, 1500, ans_col, 46)
        # Green checkmark
        if rev_p > 0.5:
            draw.text((W // 2, 880), "✓  Revealed", font=_tfont(40, True),
                      fill=T["green"], anchor="mm")

    _progress_bar(draw, progress, T)
    return frame


# ── independent task / recap scene ───────────────────────────────────────────

def draw_recap_scene(scene, progress: float, style: str = "auto") -> Image.Image:
    """Task handoff: deliverable on screen, success criteria, starter location."""
    T = _theme(style)
    frame = _bg(T)
    draw = ImageDraw.Draw(frame)

    spec = scene.visual
    _title(draw, scene.title, T, progress)

    panels = spec.get("panels", ["", ""])
    deliverable = panels[0] if panels else scene.narration[:160]
    evidence = panels[1] if len(panels) > 1 else "Show your result. Explain one decision."

    # Phase 1: deliverable card
    del_p = _phase(progress, 0.10, 0.50)
    _card(draw, 100, 180, 1720, 320, T["card"], 24)
    draw.text((140, 210), "Your task", font=_tfont(38, True), fill=T["accent"])
    draw.line([(140, 258), (1780, 258)], fill=T["line"], width=2)
    del_col = tuple(int(c * del_p) for c in T["text"])
    fitting_label(draw, deliverable, W // 2, 278, 1620, del_col, 46)

    # Phase 2: evidence/success criteria
    ev_p = _phase(progress, 0.45, 0.80)
    _card(draw, 100, 540, 1720, 240, tuple(int(c * 0.12) for c in T["accent2"]), 24)
    draw.text((140, 570), "Evidence to show", font=_tfont(38, True),
              fill=tuple(int(c * ev_p) for c in T["accent2"]))
    ev_col = tuple(int(c * ev_p) for c in T["text"])
    fitting_label(draw, evidence, W // 2, 620, 1620, ev_col, 42)

    # Phase 3: starter asset location
    asset_p = _phase(progress, 0.75, 1.0)
    if asset_p > 0.05:
        starter = spec.get("starter_asset", "")
        if not starter:
            starter = scene.visual.get("manuscript_section", "starter/")
        _card(draw, 100, 820, 840, 100, T["card"], 16)
        draw.text((140, 842), "📁  " + starter, font=_tfont(36),
                  fill=tuple(int(c * asset_p) for c in T["muted"]))
        # "Do not reveal solution" reminder
        _card(draw, 980, 820, 840, 100, tuple(int(c * 0.1) for c in T["red"]), 16)
        draw.text((1020, 842), "🔒  Attempt before solution",
                  font=_tfont(34),
                  fill=tuple(int(c * asset_p) for c in T["muted"]))

    _progress_bar(draw, progress, T)
    return frame


# ── hook / opening scene ──────────────────────────────────────────────────────

def draw_hook_scene(scene, progress: float, style: str = "auto") -> Image.Image:
    """Opening hook: lesson title + outcome + retrieval question reveal."""
    T = _theme(style)
    frame = _bg(T)
    draw = ImageDraw.Draw(frame)

    spec = scene.visual
    narration = scene.narration

    # Animated title (large, centred)
    title_p = _phase(progress, 0.0, 0.30)
    title = scene.title
    t_col = tuple(int(c * title_p) for c in T["text"])
    fitting_label(draw, title, W // 2, 180, 1700, t_col, 80)

    # Accent bar under title
    if title_p > 0.5:
        bar_w = int(600 * min(1.0, (title_p - 0.5) * 4))
        draw.rounded_rectangle([W // 2 - bar_w // 2, 310,
                                 W // 2 + bar_w // 2, 322], 4, fill=T["accent"])

    # Outcome sentence
    out_p = _phase(progress, 0.28, 0.60)
    sentences = [s.strip() for s in narration.split(". ") if s.strip()]
    if sentences:
        out_col = tuple(int(c * out_p) for c in T["accent"])
        fitting_label(draw, sentences[0], W // 2, 380, 1600, out_col, 48)

    # Retrieval questions appear as cards
    q_p = _phase(progress, 0.55, 0.92)
    questions = [s.strip() for s in sentences[1:] if "?" in s][:2]
    if not questions and len(sentences) > 1:
        questions = sentences[1:3]

    for i, q in enumerate(questions):
        qy = 540 + i * 190
        q_alpha = _ease(_clamp(q_p * 2 - i * 0.6))
        _card(draw, 160, qy, 1600, 150,
              tuple(int(c * 0.15) for c in T["accent"]), 20)
        q_col = tuple(int(c * q_alpha) for c in T["text"])
        draw.text((200, qy + 16), f"Q{i+1}:", font=_tfont(38, True),
                  fill=tuple(int(c * q_alpha) for c in T["accent"]))
        fitting_label(draw, q, W // 2, qy + 60, 1480, q_col, 40)

    # By-the-end statement
    end_p = _phase(progress, 0.85, 1.0)
    if end_p > 0.05:
        end_col = tuple(int(c * end_p) for c in T["accent2"])
        fitting_label(draw, "By the end you will be able to do this.",
                      W // 2, 940, 1600, end_col, 40)

    _progress_bar(draw, progress, T)
    return frame


# ── dispatch ──────────────────────────────────────────────────────────────────

def draw_scene_visual(scene, progress: float, style: str = "auto") -> Image.Image:
    """Route to the best illustrated diagram for this scene.

    Priority:
    1. course_diagrams.diagram_for_scene — full course visual library
       (600+ concept mappings across CL01–CL06)
    2. scene role renderers in this file (hook, recall, guided, etc.)
    3. Existing teaching_visuals / slides renderers (fallthrough → None)
    """
    # 1. Full course visual library
    try:
        from .course_diagrams import diagram_for_scene
        result = diagram_for_scene(
            scene.teaching_role or "",
            scene.title,
            scene.visual,
            progress,
            style,
        )
        if result is not None:
            return result
    except Exception:
        pass  # Never let a diagram error block the render
    role = scene.teaching_role or ""
    vtype = scene.visual.get("type", "")

    # Always use specialised renderers for specific visual types
    if vtype in ("recall",) or role == "knowledge_check":
        return draw_recall_scene(scene, progress, style)

    if role in ("hook", "orientation") and vtype not in (
        "demo", "foundation_workspace", "code_workbench", "sketch_collage"
    ):
        return draw_hook_scene(scene, progress, style)

    if role == "explain" and vtype not in (
        "demo", "code_workbench", "web_concept", "technical_workflow",
        "iteration_trace", "html_anatomy", "html_semantics", "html_tree",
        "console_trace", "javascript_workbench", "browser_navigation",
        "browser_title_demo", "image_path_repair", "mechanism",
        "layered_explainer",
    ):
        return draw_concept_scene(scene, progress, style)

    if role == "worked_example" and vtype in ("demo",):
        # Check if it's a code demo (not HTML/CSS panels)
        panels = scene.visual.get("panels", [])
        code = panels[0] if panels else ""
        if any(cmd in code for cmd in ("mkdir", "cd", "touch", "git", "npm", "pip",
                                       "python", "node", "const ", "def ", "class ")):
            return draw_terminal_scene(scene, progress, style)

    if role == "misconception":
        return draw_debug_scene(scene, progress, style)

    if role == "guided_practice" and vtype in ("sequence", "demo"):
        return draw_guided_scene(scene, progress, style)

    if role == "recap":
        return draw_recap_scene(scene, progress, style)

    # Fall through to existing renderer
    return None
