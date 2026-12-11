"""Certificate of completion generator — original design, no templates.

Generates a 1920x1358 (A4-landscape @ 163dpi) PNG certificate per lesson
completion, styled to match the lesson_studio visual identity.

Usage
-----
    from aivideo.certificates import generate_certificate
    generate_certificate(
        outdir     = "output/jobs/abc",
        learner    = "Alex Rodriguez",
        lesson_id  = "L001",
        lesson_title = "How the Web Works, VS Code, Files & Terminal",
        band       = "Foundation",
        profile    = "visual learner",
        teacher    = "guide",
        date       = "2026-12-08",
    )
"""

from __future__ import annotations

import os
from datetime import date as _date

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1358

FONT_DIRS = [
    "C:/Windows/Fonts",
    "/usr/share/fonts/truetype/dejavu",
    "/Library/Fonts",
]

# Elegant serif for formal certificates
_SERIF_BOLD = ["timesbd.ttf", "DejaVuSerif-Bold.ttf", "Georgia Bold.ttf"]
_SERIF     = ["times.ttf", "DejaVuSerif.ttf", "Georgia.ttf"]
_SANS      = ["arial.ttf", "DejaVuSans.ttf"]


def _font(candidates, size):
    for d in FONT_DIRS:
        for n in candidates:
            p = os.path.join(d, n)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    pass
    return ImageFont.load_default()


def _wrap(draw, text, font, max_w):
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


def generate_certificate(
    outdir:       str,
    learner:      str            = "Learner",
    lesson_id:    str            = "L001",
    lesson_title: str            = "",
    band:         str            = "Foundation",
    profile:      str            = "",
    teacher:      str            = "",
    completion_date: str         = "",
    curriculum_name: str         = "Mayoba CodeLaunch",
    total_lessons: int           = 130,
    lesson_number: int | None    = None,
) -> str | None:
    """Generate and save a completion certificate PNG.

    Returns the path or None on failure.
    """
    try:
        import re
        if lesson_number is None:
            m = re.search(r"(\d+)", lesson_id)
            lesson_number = int(m.group(1)) if m else 1
        if not completion_date:
            completion_date = _date.today().isoformat()

        # ── Canvas: warm parchment ─────────────────────────────────────────
        img = Image.new("RGB", (W, H), (250, 247, 240))
        d = ImageDraw.Draw(img)

        INK    = (44, 62, 80)      # dark slate
        GOLD   = (176, 141, 60)    # antique gold
        ACCENT = (52, 108, 152)    # steel blue
        FAINT  = (120, 130, 140)

        # Double border
        d.rectangle([40, 40, W - 40, H - 40], outline=INK, width=3)
        d.rectangle([56, 56, W - 56, H - 56], outline=GOLD, width=1)

        # Corner ornaments (simple geometric rosettes)
        for cx, cy in [(90, 90), (W - 90, 90), (90, H - 90), (W - 90, H - 90)]:
            for r in (28, 20, 12):
                d.ellipse([cx - r, cy - r, cx + r, cy + r],
                          outline=GOLD, width=2)
            d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=GOLD)

        cx = W // 2

        # ── Header ─────────────────────────────────────────────────────────
        d.text((cx, 190), curriculum_name.upper(),
               font=_font(_SANS, 54), fill=ACCENT, anchor="mm")
        d.text((cx, 250), "Web Development Curriculum",
               font=_font(_SANS, 30), fill=FAINT, anchor="mm")

        # Rule
        d.rectangle([cx - 320, 290, cx + 320, 294], fill=GOLD)

        # ── Title ──────────────────────────────────────────────────────────
        d.text((cx, 380), "CERTIFICATE OF COMPLETION",
               font=_font(_SERIF_BOLD, 72), fill=INK, anchor="mm")

        # ── Recipient ──────────────────────────────────────────────────────
        d.text((cx, 490), "This certifies that",
               font=_font(_SERIF, 36), fill=FAINT, anchor="mm")

        # Learner name (large, serif)
        f_name = _font(_SERIF_BOLD, 96)
        name_lines = _wrap(d, learner, f_name, W - 500)[:2]
        ny = 580
        for ln in name_lines:
            d.text((cx, ny), ln, font=f_name, fill=INK, anchor="mm")
            ny += 110

        # Underline flourish
        d.rectangle([cx - 360, ny - 30, cx + 360, ny - 26], fill=GOLD)

        # ── Lesson info ─────────────────────────────────────────────────────
        d.text((cx, ny + 20), "has successfully completed",
               font=_font(_SERIF, 36), fill=FAINT, anchor="mm")

        f_lesson = _font(_SERIF_BOLD, 56)
        title = lesson_title or f"Lesson {lesson_id}"
        tl = _wrap(d, title, f_lesson, W - 400)[:2]
        ly = ny + 90
        for ln in tl:
            d.text((cx, ly), ln, font=f_lesson, fill=ACCENT, anchor="mm")
            ly += 70

        # ── Metadata row ───────────────────────────────────────────────────
        meta_y = ly + 90
        meta = []
        if band:
            meta.append(f"{band} Track")
        if profile:
            meta.append(f"Completed as a {profile}")
        if teacher:
            meta.append(f"Guided by the {teacher.title()}")
        meta_text = "  ·  ".join(meta)
        if meta_text:
            d.text((cx, meta_y), meta_text,
                   font=_font(_SANS, 32), fill=INK, anchor="mm")
            meta_y += 50

        # Progress
        pct = round(100 * lesson_number / total_lessons)
        d.text((cx, meta_y),
               f"Lesson {lesson_number} of {total_lessons}  ·  {pct}% of the curriculum",
               font=_font(_SANS, 28), fill=FAINT, anchor="mm")

        # Progress bar
        bar_w = 600
        bx, by = cx - bar_w // 2, meta_y + 40
        d.rounded_rectangle([bx, by, bx + bar_w, by + 10], 5,
                           fill=(220, 215, 205))
        filled = max(12, int(bar_w * lesson_number / total_lessons))
        d.rounded_rectangle([bx, by, bx + filled, by + 10], 5, fill=GOLD)

        # ── Footer ────────────────────────────────────────────────────────
        foot_y = H - 220
        d.text((cx - 400, foot_y), completion_date,
               font=_font(_SERIF, 34), fill=INK, anchor="mm")
        d.text((cx + 400, foot_y), "AIVideo Studio",
               font=_font(_SERIF, 34), fill=INK, anchor="mm")

        # Sign lines
        d.line([(cx - 530, foot_y - 30), (cx - 270, foot_y - 30)], fill=INK, width=2)
        d.line([(cx + 270, foot_y - 30), (cx + 530, foot_y - 30)], fill=INK, width=2)
        d.text((cx - 400, foot_y - 60), "Date",
               font=_font(_SANS, 24), fill=FAINT, anchor="mm")
        d.text((cx + 400, foot_y - 60), "Generated by",
               font=_font(_SANS, 24), fill=FAINT, anchor="mm")

        # Seal
        seal_cx, seal_cy = cx, foot_y - 140
        for r in (70, 58, 46):
            d.ellipse([seal_cx - r, seal_cy - r, seal_cx + r, seal_cy + r],
                      outline=GOLD, width=3)
        d.ellipse([seal_cx - 38, seal_cy - 38, seal_cx + 38, seal_cy + 38],
                  fill=GOLD)
        d.text((seal_cx, seal_cy - 12), "✓", font=_font(_SERIF_BOLD, 56),
               fill=(250, 247, 240), anchor="mm")
        d.text((seal_cx, seal_cy + 22), "COMPLETE", font=_font(_SANS, 18),
               fill=(250, 247, 240), anchor="mm")

        out_path = os.path.join(outdir, "certificate.png")
        img.save(out_path, optimize=True)
        return out_path

    except Exception:
        return None
