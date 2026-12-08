"""animation_primitives.py — Per-frame motion engine for Tier-2 animation

WHAT THIS IS
------------
Every visual in the engine is a function of time t (0→1).
This module provides the mathematical building blocks that make elements
move, type, draw, travel, and morph — not just appear.

PRIMITIVES
----------
  Easing:
    spring(t, stiffness, damping)         — natural settle with optional bounce
    cubic_bezier(t, p1, p2)               — CSS-style cubic easing
    ease_out(t), ease_in_out(t)           — standard curves
    overshoot(t)                          — goes slightly past target, then back
    elastic(t)                            — elastic snap

  Motion:
    lerp(a, b, t)                         — linear interpolate scalar/tuple
    spring_lerp(a, b, t, ...)             — spring-eased interpolation
    sequence_offset(t, index, n, overlap) — stagger index items over total time

  Drawing:
    typewriter(draw, text, x, y, font, color, t, cps)   — chars per second
    stroke_line(draw, p0, p1, color, width, t)           — line draws itself
    stroke_path(draw, points, color, width, t)           — polyline draws itself
    bezier_curve(draw, p0, cp1, cp2, p1, color, w, t)   — smooth curve draws
    travel_dot(img, path, color, size, t)                — dot travels path
    particle_burst(draw, cx, cy, color, t, n)            — expanding particles
    glow_rect(img, x, y, w, h, color, alpha, blur)       — soft glow behind rect
    zoom_region(img, region, t)                          — camera zoom into region
    highlight_line(draw, x, y, w, h, color, t)           — slide-in line marker
    pulse_circle(draw, cx, cy, r, color, t)              — pulsing ring
    morph_text(draw, text_a, text_b, font, color, t)     — text morphs between states
    kinetic_word(draw, word, x, y, font, color, t, dir)  — word flies in from direction

USAGE
-----
Every public function takes `t` in [0, 1] as its last positional arg.
t=0 → start state, t=1 → end state.

For 24fps at 10 seconds, the renderer calls the function with
t = frame_number / (fps * duration).
"""
from __future__ import annotations
import math
import struct
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ── W/H constants ─────────────────────────────────────────────────────────────
W, H = 1920, 1080


# ══════════════════════════════════════════════════════════════════════════════
# EASING FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def ease_out(t: float) -> float:
    """Cubic ease-out: fast start, smooth stop."""
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in(t: float) -> float:
    t = clamp(t)
    return t ** 3


def ease_in_out(t: float) -> float:
    t = clamp(t)
    if t < 0.5:
        return 4 * t * t * t
    p = 2 * t - 2
    return 1 + 0.5 * p * p * p


def spring(t: float, stiffness: float = 180.0, damping: float = 20.0,
           mass: float = 1.0) -> float:
    """Physics-based spring: overshoots and settles.

    stiffness: 100=loose, 300=stiff
    damping:   10=bouncy, 30=overdamped (no bounce)
    """
    t = clamp(t)
    if t == 0:
        return 0.0
    if t == 1:
        return 1.0

    omega = math.sqrt(stiffness / mass)
    zeta = damping / (2 * math.sqrt(stiffness * mass))

    if zeta < 1.0:  # underdamped — bouncy
        omega_d = omega * math.sqrt(1 - zeta ** 2)
        envelope = math.exp(-zeta * omega * t)
        return 1.0 - envelope * (
            math.cos(omega_d * t) +
            (zeta / math.sqrt(1 - zeta ** 2)) * math.sin(omega_d * t)
        )
    else:  # overdamped — no bounce
        r1 = -omega * (zeta - math.sqrt(zeta ** 2 - 1))
        r2 = -omega * (zeta + math.sqrt(zeta ** 2 - 1))
        c2 = 1.0 / (r1 - r2)
        c1 = 1.0 - c2
        return 1.0 - (c1 * math.exp(r1 * t) + c2 * math.exp(r2 * t))


def overshoot(t: float, factor: float = 1.70158) -> float:
    """CSS ease-out-back: overshoots by `factor` then settles."""
    t = clamp(t)
    t = t - 1
    return t * t * ((factor + 1) * t + factor) + 1


def elastic(t: float, amplitude: float = 1.0, period: float = 0.4) -> float:
    """Elastic snap — element stretches past target then snaps back."""
    t = clamp(t)
    if t == 0 or t == 1:
        return t
    s = period / (2 * math.pi) * math.asin(1.0 / amplitude) if amplitude >= 1 else period / 4
    t -= 1
    return -(amplitude * 2 ** (10 * t) * math.sin((t - s) * (2 * math.pi) / period))


def bounce_out(t: float) -> float:
    t = clamp(t)
    n, d = 7.5625, 2.75
    if t < 1 / d:
        return n * t * t
    elif t < 2 / d:
        t -= 1.5 / d
        return n * t * t + 0.75
    elif t < 2.5 / d:
        t -= 2.25 / d
        return n * t * t + 0.9375
    else:
        t -= 2.625 / d
        return n * t * t + 0.984375


def cubic_bezier(t: float, x1: float, y1: float, x2: float, y2: float) -> float:
    """Approximate CSS cubic-bezier(x1,y1,x2,y2) easing."""
    t = clamp(t)
    # Newton-Raphson approximation
    cx = 3 * x1
    bx = 3 * (x2 - x1) - cx
    ax = 1 - cx - bx

    def sample_x(tt):
        return ((ax * tt + bx) * tt + cx) * tt

    def sample_y(tt):
        cy2 = 3 * y1
        by2 = 3 * (y2 - y1) - cy2
        ay2 = 1 - cy2 - by2
        return ((ay2 * tt + by2) * tt + cy2) * tt

    # Find tt such that sample_x(tt) ≈ t
    guess = t
    for _ in range(8):
        x = sample_x(guess) - t
        d = (3 * ax * guess + 2 * bx) * guess + cx
        if abs(d) < 1e-6:
            break
        guess -= x / d
    return sample_y(clamp(guess))


# Common CSS presets
ease        = lambda t: cubic_bezier(t, 0.25, 0.1, 0.25, 1.0)
ease_out_quint = lambda t: cubic_bezier(t, 0.22, 1.0, 0.36, 1.0)  # Figma default


# ══════════════════════════════════════════════════════════════════════════════
# INTERPOLATION
# ══════════════════════════════════════════════════════════════════════════════

def lerp(a, b, t: float):
    """Linear interpolate scalars or tuples."""
    if isinstance(a, (list, tuple)):
        return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))
    return a + (b - a) * t


def spring_lerp(a, b, t: float, stiffness: float = 200.0, damping: float = 22.0):
    """Spring-eased interpolation between a and b."""
    s = spring(t, stiffness, damping)
    return lerp(a, b, s)


def sequence_offset(t: float, index: int, total: int,
                    overlap: float = 0.4) -> float:
    """Stagger: item[index] animates from 0→1 offset within total time.

    overlap=0 → sequential  (each waits for previous)
    overlap=1 → simultaneous (all start at t=0)
    """
    if total <= 1:
        return ease_out(t)
    step = (1.0 - overlap) / (total - 1) if total > 1 else 1.0
    start = index * step
    end = start + overlap + step
    local_t = clamp((t - start) / max(end - start, 0.001))
    return ease_out(local_t)


def phase(t: float, start: float, end: float, curve=ease_out) -> float:
    """Remap global t to a sub-phase [start,end] with easing."""
    return curve(clamp((t - start) / max(end - start, 0.001)))


# ══════════════════════════════════════════════════════════════════════════════
# DRAWING PRIMITIVES
# ══════════════════════════════════════════════════════════════════════════════

def typewriter(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int, y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple,
    t: float,
    chars_per_second: float = 24.0,
    duration: float = 1.0,
    cursor: bool = True,
    cursor_color: tuple | None = None,
) -> int:
    """Draw text revealed character by character.

    Returns the x pixel position after the last drawn character.
    t=0 → no chars, t=1 → all chars visible.
    """
    if not text:
        return x
    n_visible = int(len(text) * clamp(t))
    visible_text = text[:n_visible]
    if visible_text:
        draw.text((x, y), visible_text, font=font, fill=color)

    # Measure width of drawn text to place cursor
    try:
        bbox = draw.textbbox((x, y), visible_text, font=font)
        cx = bbox[2] + 2
    except Exception:
        cx = x + n_visible * 14

    # Blinking cursor (blink at 1.5Hz — visible for first half of cycle)
    if cursor and t < 0.98:
        blink = (t * duration * 3.0) % 1.0 < 0.6
        if blink:
            ch = font.size if hasattr(font, 'size') else 32
            cc = cursor_color or color
            draw.rectangle([cx, y, cx + 3, y + ch], fill=cc)

    return cx


def stroke_line(
    draw: ImageDraw.ImageDraw,
    p0: tuple, p1: tuple,
    color: tuple, width: int,
    t: float,
    curve=ease_out,
) -> None:
    """Draw a line that grows from p0 toward p1 as t goes 0→1."""
    t = curve(clamp(t))
    ex = p0[0] + (p1[0] - p0[0]) * t
    ey = p0[1] + (p1[1] - p0[1]) * t
    if abs(ex - p0[0]) > 0.5 or abs(ey - p0[1]) > 0.5:
        draw.line([p0, (int(ex), int(ey))], fill=color, width=width)


def stroke_path(
    draw: ImageDraw.ImageDraw,
    points: list[tuple],
    color: tuple, width: int,
    t: float,
) -> None:
    """Draw a polyline that traces itself from start to end as t goes 0→1."""
    if len(points) < 2:
        return
    t = ease_out(clamp(t))
    # Total path length for proportion
    segs = []
    total = 0.0
    for i in range(len(points) - 1):
        d = math.hypot(points[i+1][0]-points[i][0], points[i+1][1]-points[i][1])
        segs.append(d)
        total += d
    if total < 1:
        return
    target = t * total
    drawn = 0.0
    for i, seg_len in enumerate(segs):
        if drawn >= target:
            break
        p0 = points[i]
        p1 = points[i + 1]
        remaining = target - drawn
        if remaining >= seg_len:
            draw.line([p0, p1], fill=color, width=width)
        else:
            frac = remaining / seg_len
            ep = (p0[0] + (p1[0]-p0[0])*frac, p0[1] + (p1[1]-p0[1])*frac)
            draw.line([p0, (int(ep[0]), int(ep[1]))], fill=color, width=width)
        drawn += seg_len


def arrowhead(
    draw: ImageDraw.ImageDraw,
    tip: tuple, tail: tuple,
    color: tuple, size: int,
    t: float,
) -> None:
    """Draw an arrowhead at `tip` pointing away from `tail`."""
    t = ease_out(clamp(t))
    if t < 0.05:
        return
    angle = math.atan2(tip[1] - tail[1], tip[0] - tail[0])
    spread = math.pi / 6
    s = size * t
    p1 = (tip[0] - s * math.cos(angle - spread),
          tip[1] - s * math.sin(angle - spread))
    p2 = (tip[0] - s * math.cos(angle + spread),
          tip[1] - s * math.sin(angle + spread))
    draw.polygon([tip, p1, p2], fill=color)


def animated_arrow(
    draw: ImageDraw.ImageDraw,
    p0: tuple, p1: tuple,
    color: tuple, width: int,
    t: float,
    head_size: int = 14,
) -> None:
    """Line + arrowhead that draws itself from p0 to p1."""
    stroke_line(draw, p0, p1, color, width, t)
    if t > 0.7:
        arrowhead(draw, p1, p0, color, head_size, (t - 0.7) / 0.3)


def travel_dot(
    img: Image.Image,
    path: list[tuple],
    color: tuple,
    size: int,
    t: float,
    trail_length: float = 0.15,
    glow: bool = True,
) -> None:
    """Draw a dot (+ trail) travelling along a path at time t."""
    if len(path) < 2:
        return
    t = clamp(t)
    # Build cumulative lengths
    segs = []
    total = 0.0
    for i in range(len(path) - 1):
        d = math.hypot(path[i+1][0]-path[i][0], path[i+1][1]-path[i][1])
        segs.append(d)
        total += d
    if total < 1:
        return

    def pos_at(frac):
        target = clamp(frac) * total
        acc = 0.0
        for i, sl in enumerate(segs):
            if acc + sl >= target:
                f = (target - acc) / max(sl, 0.001)
                return (path[i][0] + (path[i+1][0]-path[i][0])*f,
                        path[i][1] + (path[i+1][1]-path[i][1])*f)
            acc += sl
        return path[-1]

    cx, cy = pos_at(t)
    draw = ImageDraw.Draw(img)

    # Glow halo
    if glow:
        for r in range(size + 12, size - 1, -3):
            alpha = int(80 * (1 - (r - size) / 12))
            g_col = (*color[:3], alpha)
            # Use a temporary RGBA layer for the glow
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ld.ellipse([cx-r, cy-r, cx+r, cy+r], fill=g_col)
            img.paste(layer, mask=layer)

    # Trail
    trail_steps = 12
    for i in range(trail_steps):
        trail_t = t - trail_length * (i / trail_steps)
        if trail_t < 0:
            break
        tx, ty = pos_at(trail_t)
        alpha = int(255 * (1 - i / trail_steps) * 0.5)
        tr = max(2, size - i * 2)
        draw.ellipse([tx-tr, ty-tr, tx+tr, ty+tr],
                     fill=(*color[:3], alpha) if len(color) > 3 else color)

    # Main dot
    draw.ellipse([cx-size, cy-size, cx+size, cy+size], fill=color)


def particle_burst(
    draw: ImageDraw.ImageDraw,
    cx: int, cy: int,
    color: tuple,
    t: float,
    n: int = 12,
    max_radius: int = 80,
    fade_start: float = 0.4,
) -> None:
    """Starburst of particles expanding from (cx,cy)."""
    t = clamp(t)
    if t < 0.01 or t > 0.95:
        return
    for i in range(n):
        angle = (2 * math.pi * i / n) + (t * 0.5)
        # Each particle has slightly different speed
        speed = 0.8 + 0.4 * ((i * 7 + 3) % 5) / 5
        r = int(max_radius * ease_out(min(t * speed, 1.0)))
        px = cx + int(r * math.cos(angle))
        py = cy + int(r * math.sin(angle))
        # Fade out
        fade = 1.0 if t < fade_start else 1.0 - (t - fade_start) / (1.0 - fade_start)
        alpha = int(220 * fade)
        ps = max(2, int(8 * (1 - t * 0.6)))
        draw.ellipse([px-ps, py-ps, px+ps, py+ps],
                     fill=(*color[:3], alpha) if alpha < 255 else color[:3])


def glow_rect(
    img: Image.Image,
    x: int, y: int, w: int, h: int,
    color: tuple,
    alpha: float = 0.4,
    radius: int = 24,
    blur: int = 30,
) -> None:
    """Soft glowing background rectangle composited onto img."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    a = int(255 * clamp(alpha))
    ld.rounded_rectangle([x, y, x+w, y+h], radius,
                         fill=(*color[:3], a))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    # Composite
    if img.mode == "RGB":
        img_rgba = img.convert("RGBA")
        img_rgba.paste(layer, mask=layer)
        img.paste(img_rgba.convert("RGB"))
    else:
        img.paste(layer, mask=layer)


def highlight_line(
    draw: ImageDraw.ImageDraw,
    x: int, y: int, w: int, h: int,
    color: tuple,
    t: float,
    slide_from: str = "left",
) -> None:
    """Highlight bar that slides in from left/right to cover a line."""
    t = spring(clamp(t), stiffness=250, damping=25)
    if t < 0.02:
        return
    if slide_from == "left":
        bw = int(w * t)
        draw.rounded_rectangle([x, y, x + bw, y + h], 6,
                               fill=(*color[:3], int(80 * t)))
        # Left indicator
        iw = max(4, int(6 * t))
        draw.rounded_rectangle([x, y, x + iw, y + h], 3,
                               fill=(*color[:3], 220))
    else:
        bw = int(w * t)
        draw.rounded_rectangle([x + w - bw, y, x + w, y + h], 6,
                               fill=(*color[:3], int(80 * t)))


def pulse_circle(
    draw: ImageDraw.ImageDraw,
    cx: int, cy: int,
    max_r: int,
    color: tuple,
    t: float,
    rings: int = 3,
) -> None:
    """Concentric expanding rings (like a ping/sonar effect)."""
    for i in range(rings):
        offset = i / rings
        ring_t = (t + offset) % 1.0
        r = int(max_r * ring_t)
        alpha = int(200 * (1 - ring_t))
        if r > 1 and alpha > 10:
            draw.ellipse([cx-r, cy-r, cx+r, cy+r],
                         outline=(*color[:3], alpha), width=3)


def kinetic_word(
    draw: ImageDraw.ImageDraw,
    word: str,
    target_x: int, target_y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple,
    t: float,
    direction: str = "up",    # up / down / left / right
    distance: int = 60,
    scale_from: float = 0.0,
) -> None:
    """Word flies in from a direction with spring easing and optional scale."""
    t_e = spring(clamp(t), stiffness=220, damping=22)
    offsets = {
        "up":    (0, int(distance * (1 - t_e))),
        "down":  (0, -int(distance * (1 - t_e))),
        "left":  (int(distance * (1 - t_e)), 0),
        "right": (-int(distance * (1 - t_e)), 0),
    }
    ox, oy = offsets.get(direction, (0, 0))
    alpha = int(255 * ease_out(clamp(t * 2)))

    final_color = (*color[:3], alpha) if alpha < 255 else color[:3]

    # For scale we'd need RGBA layer
    if scale_from > 0 and t < 0.5:
        # Render to a temp layer, scale it, paste
        try:
            bbox = draw.textbbox((0, 0), word, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            sc = lerp(scale_from, 1.0, t_e)
            layer = Image.new("RGBA", (tw + 40, th + 20), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ld.text((20, 10), word, font=font, fill=(*color[:3], 255))
            new_w = max(1, int(tw * sc))
            new_h = max(1, int(th * sc))
            layer = layer.resize((new_w + 40, new_h + 20), Image.Resampling.LANCZOS)
            # Paste onto the draw's image — this is awkward with ImageDraw,
            # so just fall through to plain text for now
        except Exception:
            pass

    draw.text((target_x + ox, target_y + oy), word, font=font,
              fill=final_color)


def zoom_region(
    img: Image.Image,
    region: tuple,     # (x, y, w, h) of target region in original image
    t: float,
    max_scale: float = 1.6,
) -> Image.Image:
    """Zoom camera into `region` as t goes 0→1.

    Returns a new 1920×1080 image.
    At t=0: full frame. At t=1: zoomed to show `region` at max_scale.
    """
    t_e = ease_in_out(clamp(t))
    rx, ry, rw, rh = region

    # Interpolate crop box from full frame → region
    scale = lerp(1.0, max_scale, t_e)
    new_w = W / scale
    new_h = H / scale

    # Centre of region
    target_cx = rx + rw / 2
    target_cy = ry + rh / 2

    # Pan from frame centre to region centre
    start_cx, start_cy = W / 2, H / 2
    cx = lerp(start_cx, target_cx, t_e)
    cy = lerp(start_cy, target_cy, t_e)

    left   = int(clamp(cx - new_w / 2, 0, W - new_w))
    top    = int(clamp(cy - new_h / 2, 0, H - new_h))
    right  = int(left + new_w)
    bottom = int(top + new_h)

    cropped = img.crop((left, top, right, bottom))
    return cropped.resize((W, H), Image.Resampling.LANCZOS)


def morph_progress_bar(
    draw: ImageDraw.ImageDraw,
    x: int, y: int, w: int, h: int,
    t: float,
    color: tuple,
    bg_color: tuple = (40, 40, 60),
    label: str = "",
    font: ImageFont.FreeTypeFont | None = None,
) -> None:
    """Animated progress bar that fills from 0→100% as t goes 0→1."""
    draw.rounded_rectangle([x, y, x+w, y+h], h//2, fill=bg_color)
    filled = int(w * ease_out(clamp(t)))
    if filled > h:
        draw.rounded_rectangle([x, y, x+filled, y+h], h//2, fill=color)
    if label and font:
        draw.text((x + w + 16, y + h//2), label, font=font,
                  fill=color, anchor="lm")


def animated_number(
    draw: ImageDraw.ImageDraw,
    value: float,
    x: int, y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple,
    t: float,
    start: float = 0.0,
    decimals: int = 0,
    suffix: str = "",
) -> None:
    """Number counts up from `start` to `value` as t → 1."""
    current = lerp(start, value, ease_out(clamp(t)))
    text = f"{current:.{decimals}f}{suffix}"
    draw.text((x, y), text, font=font, fill=color, anchor="mm")


def code_line_appear(
    draw: ImageDraw.ImageDraw,
    line: str,
    x: int, y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple,
    t: float,
    mode: str = "typewriter",   # "typewriter" | "fade" | "slide_up"
) -> None:
    """Single code line appears with the given mode."""
    if mode == "typewriter":
        typewriter(draw, line, x, y, font, color, t, cursor=False)
    elif mode == "fade":
        alpha = int(255 * ease_out(clamp(t * 2)))
        draw.text((x, y), line, font=font,
                  fill=(*color[:3], alpha) if alpha < 255 else color[:3])
    elif mode == "slide_up":
        offset = int(30 * (1 - ease_out(clamp(t * 2))))
        alpha = int(255 * ease_out(clamp(t * 2)))
        draw.text((x, y - offset), line, font=font,
                  fill=(*color[:3], alpha) if alpha < 255 else color[:3])


def variable_box(
    draw: ImageDraw.ImageDraw,
    name: str, value: str,
    x: int, y: int,
    name_font: ImageFont.FreeTypeFont,
    val_font: ImageFont.FreeTypeFont,
    name_color: tuple,
    val_color: tuple,
    box_color: tuple,
    t: float,
    value_t: float | None = None,  # separate timing for value reveal
    w: int = 220, h: int = 110,
) -> None:
    """Animated variable box: box springs in, then value types in."""
    box_t = spring(clamp(t * 2), stiffness=280, damping=24)

    # Box drops in from above
    offset_y = int(40 * (1 - box_t))
    alpha = int(255 * ease_out(clamp(t * 3)))

    bx, by = x, y + offset_y
    draw.rounded_rectangle([bx, by, bx+w, by+h], 12,
                           fill=(*box_color[:3], int(50 * box_t)),
                           outline=(*box_color[:3], int(200 * box_t)),
                           width=2)

    # Variable name (label at top)
    if box_t > 0.3:
        draw.text((bx + w//2, by + 22), name, font=name_font,
                  fill=(*name_color[:3], int(220 * box_t)), anchor="mm")
        # Divider
        div_p = box_t
        draw.line([(bx + 10, by + 36), (bx + w - 10, by + 36)],
                  fill=(*box_color[:3], int(140 * div_p)), width=1)

    # Value (typed in after box appears)
    vt = clamp((value_t if value_t is not None else t) * 2 - 0.5)
    if vt > 0 and box_t > 0.5:
        typewriter(draw, value, bx + w//2 - len(value)*8, by + 58,
                   val_font, val_color, vt, cursor=(vt < 0.95))


def bezier_point(p0, p1, p2, p3, t):
    """Cubic Bezier point at t."""
    mt = 1 - t
    return (
        mt**3 * p0[0] + 3*mt**2*t * p1[0] + 3*mt*t**2 * p2[0] + t**3 * p3[0],
        mt**3 * p0[1] + 3*mt**2*t * p1[1] + 3*mt*t**2 * p2[1] + t**3 * p3[1],
    )


def bezier_arrow(
    draw: ImageDraw.ImageDraw,
    p0: tuple, cp1: tuple, cp2: tuple, p1: tuple,
    color: tuple, width: int,
    t: float,
    steps: int = 40,
    head_size: int = 14,
) -> None:
    """Smooth curved arrow that draws itself along a cubic bezier path."""
    t = ease_out(clamp(t))
    if t < 0.02:
        return
    n = max(2, int(steps * t))
    pts = [bezier_point(p0, cp1, cp2, p1, i / (steps - 1)) for i in range(n)]
    for i in range(len(pts) - 1):
        draw.line([
            (int(pts[i][0]), int(pts[i][1])),
            (int(pts[i+1][0]), int(pts[i+1][1]))
        ], fill=color, width=width)
    if t > 0.85 and len(pts) >= 2:
        arrowhead(draw, (int(pts[-1][0]), int(pts[-1][1])),
                  (int(pts[-2][0]), int(pts[-2][1])),
                  color, head_size, (t - 0.85) / 0.15)


def ripple_underline(
    draw: ImageDraw.ImageDraw,
    x: int, y: int, w: int,
    color: tuple,
    t: float,
    wave_amp: int = 4,
    freq: float = 2.0,
) -> None:
    """Wavy underline that draws itself L→R."""
    t = ease_out(clamp(t))
    drawn_w = int(w * t)
    pts = []
    for px in range(x, x + drawn_w, 2):
        wave = int(wave_amp * math.sin((px - x) / w * freq * math.pi * 2))
        pts.append((px, y + wave))
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=color, width=3)


def spotlight(
    img: Image.Image,
    cx: int, cy: int,
    radius: int,
    t: float,
    dim_alpha: float = 0.65,
) -> None:
    """Dim everything outside a circular spotlight."""
    t_e = ease_in_out(clamp(t))
    actual_r = int(radius * t_e)
    if actual_r < 10:
        return
    overlay = Image.new("RGBA", img.size, (0, 0, 8, int(255 * dim_alpha)))
    mask = Image.new("L", img.size, 255)
    md = ImageDraw.Draw(mask)
    md.ellipse([cx-actual_r, cy-actual_r, cx+actual_r, cy+actual_r], fill=0)
    # Soft edge — feather the mask
    mask = mask.filter(ImageFilter.GaussianBlur(radius // 6))
    overlay.putalpha(mask)
    if img.mode == "RGB":
        img_r = img.convert("RGBA")
        img_r.alpha_composite(overlay)
        img.paste(img_r.convert("RGB"))
    else:
        img.alpha_composite(overlay)


def diff_highlight(
    draw: ImageDraw.ImageDraw,
    x: int, y: int, w: int, h: int,
    kind: str,   # "add" | "remove" | "change"
    t: float,
) -> None:
    """Git-diff style line highlight: green=add, red=remove, yellow=change."""
    colors = {
        "add":    (40, 200, 100),
        "remove": (220, 70,  70),
        "change": (220, 180, 50),
    }
    col = colors.get(kind, (140, 140, 140))
    bar_t = spring(clamp(t * 2), stiffness=200, damping=28)
    alpha = int(50 * bar_t)
    draw.rounded_rectangle([x, y, x+w, y+h], 4,
                           fill=(*col, alpha))
    draw.rectangle([x, y, x+4, y+h], fill=(*col, int(220 * bar_t)))


def node_pop(
    draw: ImageDraw.ImageDraw,
    cx: int, cy: int,
    label: str,
    font: ImageFont.FreeTypeFont,
    color: tuple,
    t: float,
    radius: int = 36,
    shape: str = "circle",   # "circle" | "rect" | "diamond"
) -> None:
    """Node that springs in from a point with a pop effect."""
    t_e = spring(clamp(t), stiffness=350, damping=20)
    r = int(radius * t_e)
    alpha = int(255 * min(1, t * 4))
    if r < 2:
        return
    col = (*color[:3], alpha) if alpha < 255 else color[:3]
    outline = (*color[:3], int(200 * t_e))

    if shape == "circle":
        draw.ellipse([cx-r, cy-r, cx+r, cy+r],
                     fill=(*color[:3], int(40 * t_e)), outline=outline, width=3)
    elif shape == "diamond":
        pts = [(cx, cy-r), (cx+r, cy), (cx, cy+r), (cx-r, cy)]
        draw.polygon(pts, fill=(*color[:3], int(40*t_e)), outline=outline)
    else:
        draw.rounded_rectangle([cx-r, cy-r//2, cx+r, cy+r//2], r//3,
                               fill=(*color[:3], int(40*t_e)), outline=outline, width=2)

    if t_e > 0.4 and label:
        font_size = max(14, min(28, r))
        try:
            draw.text((cx, cy), label, font=font, fill=col, anchor="mm")
        except Exception:
            pass


def connection_line(
    draw: ImageDraw.ImageDraw,
    p0: tuple, p1: tuple,
    color: tuple, width: int,
    t: float,
    style: str = "straight",   # "straight" | "curved" | "dashed"
    label: str = "",
    font: ImageFont.FreeTypeFont | None = None,
) -> None:
    """Draw a connection between two nodes."""
    if style == "curved":
        # S-curve midpoint
        mx = (p0[0] + p1[0]) // 2
        my = (p0[1] + p1[1]) // 2
        cp1 = (p0[0], my)
        cp2 = (p1[0], my)
        bezier_arrow(draw, p0, cp1, cp2, p1, color, width, t)
    elif style == "dashed":
        t_e = ease_out(clamp(t))
        total_len = math.hypot(p1[0]-p0[0], p1[1]-p0[1])
        dash_len = 16
        gap_len = 8
        cycle = dash_len + gap_len
        n_cycles = int(total_len * t_e / cycle)
        for i in range(n_cycles + 1):
            start_frac = i * cycle / total_len
            end_frac = min((i * cycle + dash_len) / total_len, t_e)
            if start_frac > t_e:
                break
            sp = (p0[0] + (p1[0]-p0[0])*start_frac,
                  p0[1] + (p1[1]-p0[1])*start_frac)
            ep = (p0[0] + (p1[0]-p0[0])*end_frac,
                  p0[1] + (p1[1]-p0[1])*end_frac)
            draw.line([(int(sp[0]),int(sp[1])), (int(ep[0]),int(ep[1]))],
                     fill=color, width=width)
    else:
        animated_arrow(draw, p0, p1, color, width, t)

    # Label at midpoint
    if label and font and t > 0.6:
        mx = (p0[0] + p1[0]) // 2
        my = (p0[1] + p1[1]) // 2 - 18
        alpha = int(255 * phase(t, 0.6, 1.0))
        draw.text((mx, my), label, font=font,
                  fill=(*color[:3], alpha) if alpha < 255 else color[:3],
                  anchor="mm")
