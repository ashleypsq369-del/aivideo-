"""Next-lesson preview thumbnail generator.

Creates a 1920x1080 PNG teaser card that is:
  - saved as  <outdir>/next_lesson.png
  - referenced in timeline.json as  next_lesson_preview
  - displayed in the Studio Downloads tab

The card shows:
  - Lesson number and title
  - "Up next" banner in accent colour
  - Three bullet teaser lines from the next lesson's narration or bullets
  - Progress bar showing current position in the 130-lesson curriculum

Usage
-----
    from aivideo.next_lesson import generate_next_preview
    generate_next_preview(
        outdir     = "output/jobs/abc",
        lesson_id  = "L001",
        next_title = "HTML Elements & Nesting",
        next_bullets = ["Block vs inline elements",
                        "Nesting rules",
                        "Lists and links"],
        style      = "auto",
        total      = 130,
    )
"""

from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080

FONT_DIRS = [
    "C:/Windows/Fonts",
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/dejavu",
    "/Library/Fonts",
]


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    names = ["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold \
            else ["arial.ttf", "DejaVuSans.ttf"]
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    pass
    return ImageFont.load_default()


def _wrap(draw: ImageDraw.ImageDraw, text: str,
          font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        try:
            ok = draw.textlength(test, font=font) <= max_w
        except Exception:
            ok = True
        if ok:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _lesson_number(lesson_id: str) -> int:
    import re
    m = re.search(r"(\d+)", str(lesson_id))
    return int(m.group(1)) if m else 1


def generate_next_preview(
    outdir:       str,
    lesson_id:    str,
    next_title:   str,
    next_bullets: list[str] | None = None,
    style:        str = "auto",
    total:        int = 130,
) -> str | None:
    """Generate and save a next-lesson preview card.

    Returns the path of the saved PNG or None on failure.
    """
    try:
        from aivideo import style_tokens
        T = style_tokens.theme(style)
    except Exception:
        T = {
            "bg_top": (8, 20, 42), "bg_mid": (12, 28, 55), "bg_bot": (8, 20, 42),
            "accent": (56, 189, 248), "accent2": (251, 191, 36),
            "text": (241, 245, 249), "muted": (148, 163, 184),
            "card": (20, 32, 55), "dark": True,
        }

    img  = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)

    # Background gradient
    for y in range(H):
        t  = y / H
        t2 = t * 2 if t < 0.5 else (t - 0.5) * 2
        bg_a, bg_b = (T["bg_top"], T["bg_mid"]) if t < 0.5 else (T["bg_mid"], T["bg_bot"])
        c = tuple(int(bg_a[i] * (1 - t2) + bg_b[i] * t2) for i in range(3))
        draw.line([(0, y), (W, y)], fill=c)

    ac  = T["accent"]
    ac2 = T.get("accent2", (251, 191, 36))
    txt = T["text"]
    mu  = T["muted"]
    card = T["card"]

    # Card background
    draw.rounded_rectangle([80, 80, W - 80, H - 80], 24, fill=card)

    # "UP NEXT" banner
    draw.rectangle([80, 80, 480, 150], fill=ac2)
    draw.text((280, 115), "UP NEXT", font=_font(42, bold=True),
              fill=(10, 18, 35), anchor="mm")

    # Accent bar
    draw.rectangle([80, 150, 480, 158], fill=ac)

    # Lesson number
    n = _lesson_number(lesson_id) + 1
    draw.text((160, 240), f"LESSON {n:03d}", font=_font(52, bold=True),
              fill=ac, anchor="lm")

    # Title
    f_title = _font(80, bold=True)
    tlines  = _wrap(draw, next_title, f_title, W - 320)
    ty = 310
    for ln in tlines[:2]:
        draw.text((160, ty), ln, font=f_title, fill=txt)
        ty += 94

    # Accent separator
    draw.rectangle([160, ty + 12, 160 + 480, ty + 18], fill=ac2)

    # Teaser bullets
    f_b = _font(44)
    by  = ty + 54
    for bullet in (next_bullets or [])[:3]:
        bullet = bullet[:70]
        draw.text((188, by), "▸", font=f_b, fill=ac2)
        draw.text((236, by), bullet, font=f_b, fill=txt)
        by += 60

    # Progress bar
    current = _lesson_number(lesson_id)
    bw = W - 320
    bx, bar_y = 160, H - 150
    draw.text((bx, bar_y - 36), f"Your progress: Lesson {current} of {total}",
              font=_font(32), fill=mu)
    draw.rounded_rectangle([bx, bar_y, bx + bw, bar_y + 16], 8,
                           fill=tuple(c // 4 for c in ac))
    filled = max(16, int(bw * current / total))
    draw.rounded_rectangle([bx, bar_y, bx + filled, bar_y + 16], 8, fill=ac)
    # Dot at current position
    draw.ellipse([bx + filled - 10, bar_y - 7, bx + filled + 10, bar_y + 23],
                 fill=ac2)

    # "See you in the next lesson!" footer
    draw.text((W // 2, H - 68),
              "See you in the next lesson! 🚀",
              font=_font(38, bold=True), fill=ac2, anchor="mm")

    out_path = os.path.join(outdir, "next_lesson.png")
    img.save(out_path, optimize=True)
    return out_path
