"""course_diagrams.py
Purpose-built illustrated diagrams for every concept type across the
130-lesson CodeLaunch course. CL01â€“CL06 coverage.

Each function returns a 1920Ã—1080 PIL Image.RGB.
Progress 0â†’1 controls animation.

Covers:
  CL01 Web Foundations   â€” HTML structure, CSS box model, Flexbox, Grid,
                           Responsive, Git/GitHub, DNS/HTTPS
  CL02 JavaScript        â€” Variables/types, conditions, loops, functions,
                           arrays, objects, DOM, events, fetch/async
  CL03 Python            â€” Variables, conditions, loops, functions, OOP,
                           files, APIs, pandas
  CL04 Databases/API     â€” SQL, relationships, FastAPI, auth, migrations
  CL05 Full Stack        â€” React, Next.js, TypeScript, state management
  CL06 Professional      â€” Architecture, testing, CI/CD, Docker, observability
"""
from __future__ import annotations
import math
import textwrap

from PIL import Image, ImageDraw

from .style_tokens import theme as _theme
from .teaching_visuals import font as _f, fitting_label, arrow, code_font
from .lesson_diagrams import (
    _bg, _title, _progress_bar, _card, _paste_icon,
    _clamp, _ease, _phase, _seq, _col, W, H,
    draw_browser_server, draw_vscode_interface,
    draw_folder_tree, draw_pwd_ls,
    draw_recap_task,
)


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# CL01 â€” WEB FOUNDATIONS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

def draw_html_structure(progress, style="auto", title="HTML structure") -> Image.Image:
    """DOCTYPE â†’ html â†’ head/body tree with element labels."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2 = T["accent"], T["accent2"]

    nodes = [
        (W//2, 190, "<!DOCTYPE>", T["muted"], None),
        (W//2, 310, "<html>", ac, W//2),
        (480, 450, "<head>", ac2, W//2),
        (W-480, 450, "<body>", ac, W//2),
        (280, 590, "<title>", T["muted"], 480),
        (680, 590, "<meta>", T["muted"], 480),
        (W-680, 590, "<header>", ac2, W-480),
        (W-280, 590, "<main>", ac, W-480),
    ]
    for ni, (nx, ny, label, col, parent_x) in enumerate(nodes):
        np2 = _phase(progress, 0.1 + ni*0.07, 0.4 + ni*0.06)
        if np2 < 0.05:
            continue
        # Line to parent
        if parent_x is not None:
            py = ny - 140
            draw.line([(parent_x, py), (nx, ny-24)], fill=T["line"], width=2)
        # Node box
        bw = max(140, len(label)*18)
        draw.rounded_rectangle([nx-bw//2, ny-24, nx+bw//2, ny+24], 12,
                               fill=tuple(int(c*0.2*np2) for c in col),
                               outline=tuple(int(c*np2) for c in col), width=2)
        draw.text((nx, ny), label, font=code_font(28),
                  fill=tuple(int(c*np2) for c in col), anchor="mm")

    # Annotation
    ann_p = _phase(progress, 0.70, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 760), "Every HTML document is a tree of nested elements",
                  font=_f(38, True),
                  fill=tuple(int(c*ann_p) for c in T["accent2"]), anchor="mm")
    _progress_bar(draw, progress, T)
    return img


def draw_css_box_model(progress, style="auto", title="CSS box model") -> Image.Image:
    """Nested rectangles: content â†’ padding â†’ border â†’ margin."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    cx, cy = W//2, 540
    layers = [
        (280, (60,80,110),    "MARGIN",  T["muted"]),
        (220, (30,55,88),     "BORDER",  ac2),
        (160, (20,42,70),     "PADDING", ac),
        (100, (15,30,55),     "CONTENT", grn),
    ]
    for li, (half, fill, label, col) in enumerate(layers):
        lp = _phase(progress, 0.1 + li*0.14, 0.4 + li*0.12)
        if lp < 0.05:
            continue
        draw.rounded_rectangle([cx-half, cy-half*0.6, cx+half, cy+half*0.6],
                               8 if li > 1 else 0,
                               fill=tuple(int(c*lp) for c in fill),
                               outline=tuple(int(c*lp) for c in col), width=3)
        # Label to the right
        if lp > 0.4:
            lx = cx + half + 20
            draw.text((lx, cy - half*0.6 + 10), label, font=_f(32, True),
                      fill=tuple(int(c*lp) for c in col))

    # Dimension annotations
    ann_p = _phase(progress, 0.68, 1.0, 0.3)
    if ann_p > 0:
        notes = [
            (cx, cy+310, "margin: space outside the border", T["muted"]),
            (cx, cy+358, "border: the visible line", ac2),
            (cx, cy+406, "padding: space inside the border", ac),
            (cx, cy+454, "content: your text or image", grn),
        ]
        for nx, ny, text, col in notes:
            np2 = _phase(progress, 0.70, 1.0, 0.3)
            draw.text((nx, ny), text, font=_f(30),
                      fill=tuple(int(c*np2) for c in col), anchor="mt")

    _progress_bar(draw, progress, T)
    return img


def draw_flexbox(progress, style="auto", title="Flexbox") -> Image.Image:
    """Flex container with items, axis labels, gap annotation."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2 = T["accent"], T["accent2"]

    # Container
    cont_p = _phase(progress, 0.1, 0.35, 0.3)
    cx, cy, cw, ch = 160, 240, 1600, 400
    if cont_p > 0:
        draw.rounded_rectangle([cx, cy, cx+cw, cy+ch], 16,
                               fill=tuple(int(c*0.1) for c in ac),
                               outline=tuple(int(c*cont_p) for c in ac), width=3)
        draw.text((cx+16, cy+10), "display: flex;  gap: 1rem;  align-items: center;",
                  font=code_font(26),
                  fill=tuple(int(c*cont_p) for c in T["muted"]))

    # Flex items
    items = ["Item 1", "Item 2", "Item 3", "Item 4"]
    item_w, gap = 310, 32
    total = len(items)*item_w + (len(items)-1)*gap
    start_x = cx + (cw - total)//2
    for ii, label in enumerate(items):
        ip = _phase(progress, 0.28 + ii*0.07, 0.55 + ii*0.06)
        if ip < 0.05:
            continue
        ix = start_x + ii*(item_w+gap)
        draw.rounded_rectangle([ix, cy+60, ix+item_w, cy+ch-60], 12,
                               fill=tuple(int(c*0.25*ip) for c in ac2),
                               outline=tuple(int(c*ip) for c in ac2), width=2)
        draw.text((ix+item_w//2, cy+ch//2), label, font=_f(34, True),
                  fill=tuple(int(c*ip) for c in T["text"]), anchor="mm")

    # Axis arrows
    ax_p = _phase(progress, 0.60, 0.85, 0.3)
    if ax_p > 0:
        # Main axis â†’
        ay = cy + ch + 50
        arrow(draw, (cx, ay), (cx+cw, ay), ac, ax_p)
        draw.text((cx+cw//2, ay+28), "main axis â†’  (justify-content)",
                  font=_f(28), fill=tuple(int(c*ax_p) for c in ac), anchor="mt")
        # Cross axis â†“
        ax2 = cx - 60
        arrow(draw, (ax2, cy), (ax2, cy+ch), ac2, ax_p)
        draw.text((ax2-12, cy+ch//2), "cross\naxis", font=_f(24),
                  fill=tuple(int(c*ax_p) for c in ac2), anchor="rm")

    _progress_bar(draw, progress, T)
    return img


def draw_css_grid(progress, style="auto", title="CSS Grid") -> Image.Image:
    """Grid container with column tracks, fr units, and auto-fit label."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2 = T["accent"], T["accent2"]

    # Container
    gx, gy, gw, gh = 120, 200, 1680, 580
    cont_p = _phase(progress, 0.1, 0.35, 0.3)
    if cont_p > 0:
        draw.rounded_rectangle([gx, gy, gx+gw, gy+gh], 16,
                               fill=tuple(int(c*0.08) for c in ac),
                               outline=tuple(int(c*cont_p) for c in ac), width=3)
        draw.text((gx+16, gy+10),
                  "display: grid;  grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr));  gap: 1.5rem;",
                  font=code_font(24), fill=tuple(int(c*cont_p) for c in T["muted"]))

    # Grid cells
    cols, rows = 4, 2
    cell_w = (gw - 80) // cols
    cell_h = (gh - 80) // rows
    for ci in range(cols*rows):
        row, col = divmod(ci, cols)
        cp = _phase(progress, 0.28+ci*0.04, 0.60+ci*0.03, 0.3)
        if cp < 0.05:
            continue
        ix = gx + 40 + col*(cell_w+8)
        iy = gy + 50 + row*(cell_h+8)
        draw.rounded_rectangle([ix, iy, ix+cell_w-8, iy+cell_h-8], 10,
                               fill=tuple(int(c*0.2*cp) for c in ac2),
                               outline=tuple(int(c*cp) for c in ac2), width=2)
        draw.text((ix+(cell_w-8)//2, iy+(cell_h-8)//2), f"Item {ci+1}",
                  font=_f(32, True),
                  fill=tuple(int(c*cp) for c in T["text"]), anchor="mm")

    # fr annotation
    ann_p = _phase(progress, 0.72, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, gy+gh+50), "1fr = one equal share of available space",
                  font=_f(36, True),
                  fill=tuple(int(c*ann_p) for c in ac), anchor="mm")
        draw.text((W//2, gy+gh+96), "auto-fit = as many columns as fit at the minimum width",
                  font=_f(32), fill=tuple(int(c*ann_p) for c in T["muted"]), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_responsive_design(progress, style="auto", title="Responsive design") -> Image.Image:
    """Three device frames (phone, tablet, desktop) showing same content adapting."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    devices = [
        (220, 220, 200, 500, "PHONE\n375px", ac, 1),
        (620, 180, 400, 540, "TABLET\n768px", ac2, 2),
        (1120, 160, 700, 560, "DESKTOP\n1280px", grn, 3),
    ]
    for dx, dy, dw, dh, label, col, cols in devices:
        di = devices.index((dx, dy, dw, dh, label, col, cols))
        dp = _phase(progress, 0.1 + di*0.12, 0.42 + di*0.10)
        if dp < 0.05:
            continue
        # Device frame
        draw.rounded_rectangle([dx, dy, dx+dw, dy+dh], 20,
                               fill=tuple(int(c*0.1) for c in col),
                               outline=tuple(int(c*dp) for c in col), width=3)
        # Label
        for li, lpart in enumerate(label.split("\n")):
            draw.text((dx+dw//2, dy+dh+16+li*32), lpart, font=_f(28, True),
                      fill=tuple(int(c*dp) for c in col), anchor="mt")
        # Simulated content blocks
        bh = (dh - 60) // 3
        for bi in range(min(3, cols+1)):
            by2 = dy+30+bi*(bh+6)
            bw2 = dw-24 if cols == 1 else (dw-30)//min(cols, 2) if bi > 0 else dw-24
            bx2 = dx+12 + (bi%2)*((dw-30)//2+6) if cols > 1 and bi > 0 else dx+12
            draw.rounded_rectangle([bx2, by2, bx2+bw2, by2+bh-6], 8,
                                   fill=tuple(int(c*0.2*dp) for c in col))

    # Media query annotation
    mq_p = _phase(progress, 0.68, 0.95, 0.3)
    if mq_p > 0:
        code_txt = "@media (min-width: 48rem) { .layout { columns: 2; } }"
        draw.text((W//2, 820), code_txt, font=code_font(30),
                  fill=tuple(int(c*mq_p) for c in ac), anchor="mm")
        draw.text((W//2, 866), "Write mobile styles first. Add breakpoints as content needs them.",
                  font=_f(30), fill=tuple(int(c*mq_p) for c in T["muted"]), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_git_workflow(progress, style="auto", title="Git workflow") -> Image.Image:
    """Working tree â†’ staging â†’ commit â†’ remote flow."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    stages = [
        (160,  "Working\ntree",   "edited files",           ac2),
        (580,  "Staging\narea",   "git add .",              ac),
        (1000, "Local\nrepository","git commit -m 'msg'",   grn),
        (1420, "Remote\n(GitHub)","git push origin main",   ac2),
    ]
    cy = 480
    for si, (sx, stage_title, cmd, col) in enumerate(stages):
        sp = _phase(progress, 0.1+si*0.12, 0.42+si*0.10, 0.3)
        if sp < 0.05:
            continue
        sw = 300
        # Box
        draw.rounded_rectangle([sx, cy-120, sx+sw, cy+120], 20,
                               fill=tuple(int(c*0.15*sp) for c in col),
                               outline=tuple(int(c*sp) for c in col), width=3)
        # Stage name
        for li, part in enumerate(stage_title.split("\n")):
            draw.text((sx+sw//2, cy-70+li*44), part, font=_f(36, True),
                      fill=tuple(int(c*sp) for c in col), anchor="mm")
        # Command
        draw.text((sx+sw//2, cy+60), cmd, font=code_font(24),
                  fill=tuple(int(c*sp) for c in T["muted"]), anchor="mm")
        # Arrow to next
        if si < len(stages)-1:
            ax_p = _phase(progress, 0.28+si*0.12, 0.55+si*0.10, 0.3)
            if ax_p > 0:
                arrow(draw, (sx+sw+8, cy), (stages[si+1][0]-8, cy), T["line"], ax_p)

    # Status/log annotation
    ann_p = _phase(progress, 0.70, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 680), "git status Â· git log Â· git diff â€” check before every commit",
                  font=_f(32), fill=tuple(int(c*ann_p) for c in T["muted"]), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_dns_https(progress, style="auto", title="DNS and HTTPS") -> Image.Image:
    """Domain â†’ DNS lookup â†’ IP â†’ HTTPS encrypted connection."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    # Step 1: type URL
    s1p = _phase(progress, 0.1, 0.35, 0.3)
    if s1p > 0:
        draw.rounded_rectangle([80, 220, 600, 320], 16,
                               fill=tuple(int(c*0.1) for c in ac),
                               outline=tuple(int(c*s1p) for c in ac), width=2)
        draw.text((340, 270), "codelaunch.io", font=code_font(36),
                  fill=tuple(int(c*s1p) for c in ac), anchor="mm")
        draw.text((340, 340), "1. You type a domain", font=_f(28),
                  fill=tuple(int(c*s1p) for c in T["muted"]), anchor="mm")

    # Arrow to DNS
    s2p = _phase(progress, 0.30, 0.52, 0.3)
    if s2p > 0:
        arrow(draw, (610, 270), (790, 270), T["line"], s2p)
        draw.rounded_rectangle([800, 210, 1120, 330], 16,
                               fill=tuple(int(c*0.1) for c in ac2),
                               outline=tuple(int(c*s2p) for c in ac2), width=2)
        draw.text((960, 265), "DNS Server", font=_f(32, True),
                  fill=tuple(int(c*s2p) for c in ac2), anchor="mm")
        draw.text((960, 310), "codelaunch.io â†’ 93.184.216.34", font=code_font(24),
                  fill=tuple(int(c*s2p) for c in T["muted"]), anchor="mm")
        draw.text((960, 360), "2. DNS resolves domain to IP", font=_f(28),
                  fill=tuple(int(c*s2p) for c in T["muted"]), anchor="mm")

    # Arrow to server
    s3p = _phase(progress, 0.50, 0.72, 0.3)
    if s3p > 0:
        arrow(draw, (1130, 270), (1310, 270), T["line"], s3p)
        draw.rounded_rectangle([1320, 210, 1840, 330], 16,
                               fill=tuple(int(c*0.1) for c in grn),
                               outline=tuple(int(c*s3p) for c in grn), width=2)
        _paste_icon(img, "bootstrap/server", 1580, 268, grn, 50)
        draw.text((1580, 350), "3. HTTPS connection", font=_f(28),
                  fill=tuple(int(c*s3p) for c in grn), anchor="mm")

    # HTTPS lock
    lock_p = _phase(progress, 0.68, 0.92, 0.3)
    if lock_p > 0:
        draw.text((W//2, 480), "ðŸ”’  HTTPS encrypts all data between browser and server",
                  font=_f(36, True),
                  fill=tuple(int(c*lock_p) for c in grn), anchor="mm")
        draw.text((W//2, 540), "HTTP sends data in plain text â€” anyone on the network can read it",
                  font=_f(30), fill=tuple(int(c*lock_p) for c in T["red"]), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# CL02 â€” JAVASCRIPT
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

def draw_js_variables(progress, style="auto", title="Variables and types") -> Image.Image:
    """Three variable boxes: string, number, boolean with let/const labels."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    types = [
        ("const name = \"Mayoba\"", "string", "text in quotes", ac, 240),
        ("let count = 42",         "number", "integer or decimal", ac2, 740),
        ("let isReady = true",     "boolean", "true or false only", grn, 1240),
    ]
    for ti, (code_line, type_name, desc, col, tx) in enumerate(types):
        tp = _phase(progress, 0.12+ti*0.12, 0.44+ti*0.10, 0.3)
        if tp < 0.05:
            continue
        tw = 420
        # Card
        draw.rounded_rectangle([tx, 240, tx+tw, 620], 20,
                               fill=tuple(int(c*0.15*tp) for c in col),
                               outline=tuple(int(c*tp) for c in col), width=3)
        # Type badge
        draw.rounded_rectangle([tx+tw//2-70, 258, tx+tw//2+70, 302], 20,
                               fill=tuple(int(c*0.4*tp) for c in col))
        draw.text((tx+tw//2, 280), type_name, font=_f(28, True),
                  fill=(10,18,35), anchor="mm")
        # Code
        draw.text((tx+tw//2, 380), code_line, font=code_font(28),
                  fill=tuple(int(c*tp) for c in T["text"]), anchor="mm")
        # Description
        draw.text((tx+tw//2, 480), desc, font=_f(28),
                  fill=tuple(int(c*tp) for c in T["muted"]), anchor="mm")

    # typeof annotation
    ann_p = _phase(progress, 0.68, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 700), 'typeof name   â†’   "string"',
                  font=code_font(34),
                  fill=tuple(int(c*ann_p) for c in ac), anchor="mm")
        draw.text((W//2, 756), "typeof tells you which type a value is at runtime",
                  font=_f(30), fill=tuple(int(c*ann_p) for c in T["muted"]), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_js_dom(progress, style="auto", title="DOM and querySelector") -> Image.Image:
    """HTML tree on left â†’ JS querySelector on right â†’ highlighted element."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    # HTML side
    html_p = _phase(progress, 0.1, 0.42, 0.3)
    html_lines = [
        ("<body>", T["muted"], 0),
        ("  <h1 id=\"title\">Hello</h1>", grn, 1),
        ("  <p class=\"intro\">...</p>", ac, 1),
        ("  <button>Click</button>", ac2, 1),
        ("</body>", T["muted"], 0),
    ]
    if html_p > 0:
        draw.rounded_rectangle([80, 220, 760, 580], 16, fill=(10,20,34),
                               outline=tuple(int(c*html_p) for c in T["line"]), width=2)
        draw.text((90, 234), "index.html", font=_f(26, True),
                  fill=tuple(int(c*html_p) for c in T["muted"]))
        for li, (line, col, indent) in enumerate(html_lines):
            lp = _phase(progress, 0.14+li*0.05, 0.44+li*0.04, 0.3)
            if lp < 0.05:
                continue
            lx = 100 + indent*32
            draw.text((lx, 272+li*52), line, font=code_font(28),
                      fill=tuple(int(c*lp) for c in col))

    # Arrow
    arr_p = _phase(progress, 0.44, 0.62, 0.3)
    if arr_p > 0:
        arrow(draw, (772, 400), (900, 400), T["line"], arr_p)
        draw.text((836, 374), "JS", font=_f(28, True),
                  fill=tuple(int(c*arr_p) for c in T["muted"]), anchor="mm")

    # JS side
    js_p = _phase(progress, 0.55, 0.82, 0.3)
    js_lines = [
        ("const title =", T["muted"]),
        ('  document.querySelector("#title");', grn),
        ("", T["muted"]),
        ("title.textContent = \"New text\";", ac),
        ("title.classList.add(\"active\");", ac2),
    ]
    if js_p > 0:
        draw.rounded_rectangle([920, 220, 1840, 580], 16, fill=(10,20,34),
                               outline=tuple(int(c*js_p) for c in T["line"]), width=2)
        draw.text((930, 234), "script.js", font=_f(26, True),
                  fill=tuple(int(c*js_p) for c in T["muted"]))
        for li, (line, col) in enumerate(js_lines):
            lp = _phase(progress, 0.58+li*0.04, 0.84+li*0.03, 0.3)
            if lp < 0.05 or not line:
                continue
            draw.text((940, 272+li*52), line, font=code_font(28),
                      fill=tuple(int(c*lp) for c in col))

    ann_p = _phase(progress, 0.82, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 660), "querySelector returns a live reference to the element",
                  font=_f(34), fill=tuple(int(c*ann_p) for c in ac), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_js_array_methods(progress, style="auto", title="Array methods") -> Image.Image:
    """map, filter, reduce shown as pipeline with example values."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    # Input array
    inp_p = _phase(progress, 0.1, 0.32, 0.3)
    items = ["1", "2", "3", "4", "5"]
    bw2, bh2 = 90, 70
    base_x, base_y = 80, 340
    if inp_p > 0:
        draw.text((base_x + len(items)*bw2//2, base_y-32), "input array",
                  font=_f(28), fill=T["muted"], anchor="mm")
        for ii, item in enumerate(items):
            ip = _phase(progress, 0.1+ii*0.03, 0.32+ii*0.02, 0.3)
            if ip > 0:
                draw.rounded_rectangle([base_x+ii*bw2, base_y, base_x+ii*bw2+bw2-4, base_y+bh2],
                                       8, fill=tuple(int(c*0.2*ip) for c in T["line"]),
                                       outline=tuple(int(c*ip) for c in T["line"]), width=2)
                draw.text((base_x+ii*bw2+bw2//2, base_y+bh2//2), item, font=_f(34, True),
                          fill=tuple(int(c*ip) for c in T["text"]), anchor="mm")

    operations = [
        ("map(n => n*2)",    ["2","4","6","8","10"],  ac,  600),
        ("filter(n => n>5)", ["6","8","10"],           ac2, 850),
        ("reduce((a,b)=>a+b)","24",                    grn, 1100),
    ]
    for oi, (op_text, result, col, oy) in enumerate(operations):
        op = _phase(progress, 0.30+oi*0.14, 0.56+oi*0.12, 0.3)
        if op < 0.05:
            continue
        # Method label
        draw.text((540, oy+bh2//2), op_text, font=code_font(28),
                  fill=tuple(int(c*op) for c in col), anchor="lm")
        # Arrow
        arrow(draw, (500, oy+bh2//2), (540, oy+bh2//2), col, op)
        # Result
        if isinstance(result, list):
            for ri, r in enumerate(result):
                rx = 920 + ri*bw2
                draw.rounded_rectangle([rx, oy, rx+bw2-4, oy+bh2], 8,
                                       fill=tuple(int(c*0.25*op) for c in col),
                                       outline=tuple(int(c*op) for c in col), width=2)
                draw.text((rx+bw2//2, oy+bh2//2), r, font=_f(32, True),
                          fill=tuple(int(c*op) for c in T["text"]), anchor="mm")
        else:
            draw.rounded_rectangle([920, oy, 1060, oy+bh2], 8,
                                   fill=tuple(int(c*0.25*op) for c in col),
                                   outline=tuple(int(c*op) for c in col), width=2)
            draw.text((990, oy+bh2//2), result, font=_f(36, True),
                      fill=tuple(int(c*op) for c in T["text"]), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_fetch_async(progress, style="auto", title="fetch and async/await") -> Image.Image:
    """async function â†’ fetch â†’ await â†’ response â†’ data flow."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn, red = T["accent"], T["accent2"], T["green"], T["red"]

    code_lines = [
        ("async function loadData() {",   T["muted"]),
        ("  try {",                        T["muted"]),
        ("    const response = await",     T["text"]),
        ('      fetch("/api/items");',     ac),
        ("    const data = await",        T["text"]),
        ("      response.json();",        ac),
        ("    renderItems(data);",        grn),
        ("  } catch (error) {",           T["muted"]),
        ("    showError(error);",         red),
        ("  }",                            T["muted"]),
        ("}",                             T["muted"]),
    ]
    cf = code_font(28)
    for li, (line, col) in enumerate(code_lines):
        lp = _phase(progress, 0.1+li*0.055, 0.44+li*0.04, 0.3)
        if lp < 0.05:
            continue
        draw.text((100, 220+li*52), line, font=cf,
                  fill=tuple(int(c*lp) for c in col))

    # Timeline diagram on the right
    tl_p = _phase(progress, 0.52, 0.80, 0.3)
    if tl_p > 0:
        events = [
            ("Call fetch()",      0.0,  ac),
            ("Request sent â†’",    0.2,  T["muted"]),
            ("Waiting...",        0.45, T["muted"]),
            ("Response received", 0.65, grn),
            ("await .json()",     0.78, ac),
            ("renderItems()",     1.0,  grn),
        ]
        tx, ty, th = 1100, 220, 600
        draw.line([(tx+40, ty), (tx+40, ty+th)], fill=T["line"], width=3)
        for label, frac, col in events:
            ey = ty + int(th*frac)
            ep = _phase(progress, 0.52 + frac*0.28, 0.82 + frac*0.18)
            if ep < 0.05:
                continue
            draw.ellipse([tx+28, ey-12, tx+52, ey+12],
                        fill=tuple(int(c*ep) for c in col))
            draw.text((tx+68, ey), label, font=_f(30),
                      fill=tuple(int(c*ep) for c in col), anchor="lm")

    ann_p = _phase(progress, 0.80, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 920), "async/await is syntax sugar over Promises â€” the code pauses at each await",
                  font=_f(32), fill=tuple(int(c*ann_p) for c in T["muted"]), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# CL03 â€” PYTHON
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

def draw_python_data_types(progress, style="auto", title="Python data types") -> Image.Image:
    """str, int, float, bool, list, dict shown as labelled boxes."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    types = [
        ('name = "Mayoba"',   "str",  ac,  120, 260),
        ('age = 25',          "int",  ac2, 520, 260),
        ('score = 98.5',      "float",grn, 920, 260),
        ('active = True',     "bool", T["purple"], 1320, 260),
        ('items = [1,2,3]',   "list", ac,  320, 540),
        ('data = {"k":"v"}',  "dict", ac2, 920, 540),
    ]
    for ti, (code_line, type_name, col, tx, ty) in enumerate(types):
        tp = _phase(progress, 0.1+ti*0.08, 0.40+ti*0.06, 0.3)
        if tp < 0.05:
            continue
        tw2, th2 = 360, 160
        draw.rounded_rectangle([tx, ty, tx+tw2, ty+th2], 16,
                               fill=tuple(int(c*0.15*tp) for c in col),
                               outline=tuple(int(c*tp) for c in col), width=2)
        draw.rounded_rectangle([tx+tw2//2-50, ty+10, tx+tw2//2+50, ty+42], 20,
                               fill=tuple(int(c*0.5*tp) for c in col))
        draw.text((tx+tw2//2, ty+26), type_name, font=_f(26, True),
                  fill=(10,18,35), anchor="mm")
        draw.text((tx+tw2//2, ty+90), code_line, font=code_font(26),
                  fill=tuple(int(c*tp) for c in T["text"]), anchor="mm")

    ann_p = _phase(progress, 0.74, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 780), 'type(name)  â†’  <class "str">   |   type(age)  â†’  <class "int">',
                  font=code_font(30),
                  fill=tuple(int(c*ann_p) for c in ac), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_oop_classes(progress, style="auto", title="Classes and objects") -> Image.Image:
    """Class definition on left â†’ two instances on right."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    # Class definition
    class_p = _phase(progress, 0.1, 0.44, 0.3)
    class_lines = [
        ("class Dog:",                 ac),
        ("    def __init__(self,name):",T["muted"]),
        ("        self.name = name",   T["text"]),
        ("",                           T["muted"]),
        ("    def speak(self):",       T["muted"]),
        ('        return f"{self.name} says Woof"', T["text"]),
    ]
    if class_p > 0:
        draw.rounded_rectangle([80, 220, 820, 620], 16, fill=(10,20,34),
                               outline=tuple(int(c*class_p) for c in ac), width=3)
        draw.text((90, 236), "class definition â€” blueprint", font=_f(26, True),
                  fill=tuple(int(c*class_p) for c in T["muted"]))
        for li, (line, col) in enumerate(class_lines):
            lp = _phase(progress, 0.14+li*0.05, 0.44+li*0.04, 0.3)
            if lp < 0.05 or not line:
                continue
            draw.text((100, 278+li*52), line, font=code_font(28),
                      fill=tuple(int(c*lp) for c in col))

    # Arrow
    arr_p = _phase(progress, 0.46, 0.62, 0.3)
    if arr_p > 0:
        arrow(draw, (832, 420), (920, 420), T["line"], arr_p)
        draw.text((876, 400), "new\ninstance", font=_f(24),
                  fill=T["muted"], anchor="mm")

    # Two instances
    inst_p = _phase(progress, 0.56, 0.82, 0.3)
    if inst_p > 0:
        for ii, (var, name, col, iy) in enumerate([
            ('buddy = Dog("Buddy")', "buddy.speak() â†’ 'Buddy says Woof'", ac2, 280),
            ('rex = Dog("Rex")',     "rex.speak()   â†’ 'Rex says Woof'",   grn, 480),
        ]):
            ip = _phase(progress, 0.56+ii*0.10, 0.84+ii*0.08, 0.3)
            if ip < 0.05:
                continue
            draw.rounded_rectangle([940, iy, 1840, iy+140], 16,
                                   fill=tuple(int(c*0.15*ip) for c in col),
                                   outline=tuple(int(c*ip) for c in col), width=2)
            draw.text((960, iy+30), var, font=code_font(28),
                      fill=tuple(int(c*ip) for c in col))
            draw.text((960, iy+80), name, font=code_font(26),
                      fill=tuple(int(c*ip) for c in T["text"]))

    ann_p = _phase(progress, 0.82, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 720), "Each instance has its own data. All instances share the same methods.",
                  font=_f(32), fill=tuple(int(c*ann_p) for c in T["muted"]), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# CL04 â€” DATABASES / API
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

def draw_sql_relations(progress, style="auto", title="SQL relationships") -> Image.Image:
    """Two tables (users, posts) with foreign key arrow."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2 = T["accent"], T["accent2"]

    def _table(x, y, name, cols, col, p):
        if p < 0.05:
            return
        tw2, row_h = 500, 48
        th2 = row_h * (len(cols)+1)
        draw.rounded_rectangle([x, y, x+tw2, y+th2], 12,
                               fill=tuple(int(c*0.1) for c in col),
                               outline=tuple(int(c*p) for c in col), width=2)
        # Header
        draw.rounded_rectangle([x, y, x+tw2, y+row_h], 12,
                               fill=tuple(int(c*0.35*p) for c in col))
        draw.text((x+tw2//2, y+row_h//2), name, font=_f(32, True),
                  fill=tuple(int(c*p) for c in T["text"]), anchor="mm")
        for ci, (cname, ctype) in enumerate(cols):
            cy2 = y + row_h*(ci+1)
            if ci % 2 == 0:
                draw.rectangle([x+1, cy2, x+tw2-1, cy2+row_h],
                               fill=tuple(int(c*0.05) for c in col))
            draw.text((x+16, cy2+row_h//2), cname, font=code_font(26),
                      fill=tuple(int(c*p) for c in T["text"]), anchor="lm")
            draw.text((x+tw2-16, cy2+row_h//2), ctype, font=code_font(24),
                      fill=tuple(int(c*p) for c in T["muted"]), anchor="rm")

    t1p = _phase(progress, 0.1, 0.44, 0.3)
    _table(140, 260, "users", [
        ("id",    "INTEGER PK"),
        ("email", "TEXT"),
        ("name",  "TEXT"),
    ], ac, t1p)

    t2p = _phase(progress, 0.36, 0.68, 0.3)
    _table(1240, 260, "posts", [
        ("id",      "INTEGER PK"),
        ("user_id", "INTEGER FK"),
        ("title",   "TEXT"),
        ("body",    "TEXT"),
    ], ac2, t2p)

    # FK arrow
    fk_p = _phase(progress, 0.62, 0.86, 0.3)
    if fk_p > 0:
        arrow(draw, (1240, 364), (650, 364), T["line"], fk_p)
        draw.text((950, 340), "FOREIGN KEY (user_id) REFERENCES users(id)",
                  font=code_font(26),
                  fill=tuple(int(c*fk_p) for c in T["line"]), anchor="mm")
        draw.text((950, 420), "one user â†’ many posts",
                  font=_f(30), fill=tuple(int(c*fk_p) for c in T["muted"]), anchor="mm")

    ann_p = _phase(progress, 0.84, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 720), "SELECT users.name, posts.title FROM users JOIN posts ON users.id = posts.user_id",
                  font=code_font(28),
                  fill=tuple(int(c*ann_p) for c in ac), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_rest_api(progress, style="auto", title="REST API design") -> Image.Image:
    """HTTP verbs Ã— resource table (GET/POST/PUT/DELETE)."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn, red = T["accent"], T["accent2"], T["green"], T["red"]

    headers = ["Method", "URL", "Action", "Status"]
    rows = [
        ("GET",    "/users",      "List all users",    "200 OK",         ac),
        ("GET",    "/users/42",   "Get one user",      "200 OK",         ac),
        ("POST",   "/users",      "Create a user",     "201 Created",    grn),
        ("PUT",    "/users/42",   "Replace a user",    "200 OK",         ac2),
        ("DELETE", "/users/42",   "Delete a user",     "204 No Content", red),
    ]
    col_widths = [200, 320, 440, 320]
    tx, ty, row_h = 80, 220, 68

    # Header row
    head_p = _phase(progress, 0.1, 0.30, 0.3)
    if head_p > 0:
        cx2 = tx
        for hi, (h, cw) in enumerate(zip(headers, col_widths)):
            draw.rectangle([cx2, ty, cx2+cw, ty+row_h],
                           fill=tuple(int(c*0.2*head_p) for c in T["line"]))
            draw.text((cx2+cw//2, ty+row_h//2), h, font=_f(32, True),
                      fill=tuple(int(c*head_p) for c in T["accent"]), anchor="mm")
            cx2 += cw

    # Data rows
    for ri, (method, url, action, status, col) in enumerate(rows):
        rp = _phase(progress, 0.26+ri*0.10, 0.54+ri*0.08, 0.3)
        if rp < 0.05:
            continue
        ry = ty + row_h*(ri+1)
        cx2 = tx
        for ci, (cell, cw) in enumerate(zip([method, url, action, status], col_widths)):
            cell_col = col if ci == 0 else T["text"] if ci < 3 else grn if "200" in cell or "201" in cell or "204" in cell else red
            draw.text((cx2+cw//2, ry+row_h//2), cell, font=code_font(26),
                      fill=tuple(int(c*rp) for c in cell_col), anchor="mm")
            cx2 += cw
        # Row divider
        draw.line([(tx, ry+row_h), (tx+sum(col_widths), ry+row_h)],
                 fill=T["line"], width=1)

    ann_p = _phase(progress, 0.82, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 790), "URL = resource name  Â·  HTTP method = what to do with it",
                  font=_f(34), fill=tuple(int(c*ann_p) for c in T["muted"]), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# CL05 â€” REACT / NEXT.JS
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

def draw_react_component(progress, style="auto", title="React components") -> Image.Image:
    """Component tree: App â†’ Header + Main â†’ Card Ã— 3."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    nodes = [
        (W//2,    200, "<App />",     ac,   None,      60),
        (480,     360, "<Header />",  ac2,  W//2,      50),
        (W-480,   360, "<Main />",    ac,   W//2,      50),
        (680,     520, "<Card />",    grn,  W-480,     44),
        (W-480,   520, "<Card />",    grn,  W-480,     44),
        (W-280,   520, "<Card />",    grn,  W-480,     44),
        (480,     520, "<NavLink />", ac2,  480,       40),
    ]
    for ni, (nx, ny, label, col, px, font_size) in enumerate(nodes):
        np2 = _phase(progress, 0.1+ni*0.08, 0.40+ni*0.07, 0.3)
        if np2 < 0.05:
            continue
        bw3 = max(160, len(label)*14)
        # Line to parent
        if px is not None:
            parent = [(n[0], n[1]) for n in nodes if n[0]==px][0]
            draw.line([(px, parent[1]+26), (nx, ny-26)], fill=T["line"], width=2)
        draw.rounded_rectangle([nx-bw3//2, ny-26, nx+bw3//2, ny+26], 14,
                               fill=tuple(int(c*0.2*np2) for c in col),
                               outline=tuple(int(c*np2) for c in col), width=2)
        draw.text((nx, ny), label, font=code_font(font_size),
                  fill=tuple(int(c*np2) for c in col), anchor="mm")

    # Props annotation
    ann_p = _phase(progress, 0.74, 1.0, 0.3)
    if ann_p > 0:
        draw.text((W//2, 700), "Data flows down via props.  Events bubble up via callbacks.",
                  font=_f(34), fill=tuple(int(c*ann_p) for c in T["muted"]), anchor="mm")
        draw.text((W//2, 752), "<Card title=\"Hello\" onClick={handler} />",
                  font=code_font(30),
                  fill=tuple(int(c*ann_p) for c in ac), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# CL06 â€” PROFESSIONAL ENGINEERING
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

def draw_cicd_pipeline(progress, style="auto", title="CI/CD pipeline") -> Image.Image:
    """Push â†’ build â†’ test â†’ deploy flow."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, grn, red = T["accent"], T["accent2"], T["green"], T["red"]

    stages = [
        ("git push",   "Developer\npushes code", ac,   120),
        ("Build",      "Install deps\nrun compiler", ac2,  440),
        ("Test",       "Unit tests\nintegration", grn,  760),
        ("Deploy",     "Staging\nthen prod", ac,  1080),
        ("Monitor",    "Logs\nalerts",        ac2, 1400),
    ]
    cy2 = 480
    for si, (stage, detail, col, sx) in enumerate(stages):
        sp = _phase(progress, 0.1+si*0.11, 0.40+si*0.09, 0.3)
        if sp < 0.05:
            continue
        sw2 = 280
        draw.rounded_rectangle([sx, cy2-100, sx+sw2, cy2+100], 20,
                               fill=tuple(int(c*0.15*sp) for c in col),
                               outline=tuple(int(c*sp) for c in col), width=3)
        draw.text((sx+sw2//2, cy2-40), stage, font=_f(36, True),
                  fill=tuple(int(c*sp) for c in col), anchor="mm")
        for li, dline in enumerate(detail.split("\n")):
            draw.text((sx+sw2//2, cy2+10+li*36), dline, font=_f(28),
                      fill=tuple(int(c*sp) for c in T["muted"]), anchor="mm")
        if si < len(stages)-1:
            ax_p = _phase(progress, 0.22+si*0.11, 0.50+si*0.09, 0.3)
            if ax_p > 0:
                arrow(draw, (sx+sw2+6, cy2), (stages[si+1][3]-6, cy2), T["line"], ax_p)

    # Gate annotation
    gate_p = _phase(progress, 0.70, 0.95, 0.3)
    if gate_p > 0:
        draw.text((W//2, 680), "Each stage is a gate: test fails â†’ deploy is blocked",
                  font=_f(34, True),
                  fill=tuple(int(c*gate_p) for c in red), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# GENERIC CONCEPT DIAGRAMS (used when no specific diagram exists)
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

def draw_before_after(progress, style="auto", title="Before and after",
                      before="Before", after="After") -> Image.Image:
    """Generic before/after comparison â€” works for any concept."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2, red, grn = T["accent"], T["accent2"], T["red"], T["green"]

    # Before (left, fades in first)
    bef_p = _phase(progress, 0.1, 0.45, 0.3)
    if bef_p > 0:
        draw.rounded_rectangle([80, 220, 860, 760], 24,
                               fill=tuple(int(c*0.1) for c in red),
                               outline=tuple(int(c*bef_p) for c in red), width=3)
        draw.text((470, 270), "BEFORE", font=_f(40, True),
                  fill=tuple(int(c*bef_p) for c in red), anchor="mm")
        draw.line([(100, 310), (840, 310)], fill=T["line"], width=2)
        fitting_label(draw, before, 470, 360, 720,
                      tuple(int(c*bef_p) for c in T["text"]), 38)

    # Arrow
    arr_p = _phase(progress, 0.44, 0.62, 0.3)
    if arr_p > 0:
        arrow(draw, (875, 490), (1045, 490), T["line"], arr_p)

    # After (right, fades in second)
    aft_p = _phase(progress, 0.56, 0.86, 0.3)
    if aft_p > 0:
        draw.rounded_rectangle([1060, 220, 1840, 760], 24,
                               fill=tuple(int(c*0.1) for c in grn),
                               outline=tuple(int(c*aft_p) for c in grn), width=3)
        draw.text((1450, 270), "AFTER", font=_f(40, True),
                  fill=tuple(int(c*aft_p) for c in grn), anchor="mm")
        draw.line([(1080, 310), (1820, 310)], fill=T["line"], width=2)
        fitting_label(draw, after, 1450, 360, 720,
                      tuple(int(c*aft_p) for c in T["text"]), 38)

    _progress_bar(draw, progress, T)
    return img


def draw_concept_card(progress, style="auto", title="Concept",
                      definition="", example="") -> Image.Image:
    """Generic concept card: title + definition + concrete example."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.15, 0.3))
    ac, ac2 = T["accent"], T["accent2"]

    # Definition card
    def_p = _phase(progress, 0.12, 0.48, 0.3)
    if def_p > 0:
        draw.rounded_rectangle([120, 190, 1800, 540], 24,
                               fill=T["card"],
                               outline=tuple(int(c*def_p) for c in ac), width=3)
        draw.text((160, 220), "Definition", font=_f(36, True),
                  fill=tuple(int(c*def_p) for c in ac))
        draw.line([(160, 265), (1760, 265)], fill=T["line"], width=2)
        if definition:
            fitting_label(draw, definition, W//2, 290, 1580,
                          tuple(int(c*def_p) for c in T["text"]), 42)

    # Example card
    ex_p = _phase(progress, 0.46, 0.80, 0.3)
    if ex_p > 0 and example:
        draw.rounded_rectangle([120, 570, 1800, 820], 24,
                               fill=tuple(int(c*0.1) for c in ac2),
                               outline=tuple(int(c*ex_p) for c in ac2), width=3)
        draw.text((160, 598), "Example", font=_f(36, True),
                  fill=tuple(int(c*ex_p) for c in ac2))
        draw.line([(160, 643), (1760, 643)], fill=T["line"], width=2)
        fitting_label(draw, example, W//2, 668, 1580,
                      tuple(int(c*ex_p) for c in T["text"]), 40)

    _progress_bar(draw, progress, T)
    return img


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# DISPATCH TABLE â€” keyword â†’ diagram function
# Maps concept name fragments to the right diagram renderer.
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•

CONCEPT_DIAGRAM_MAP: list[tuple[str, callable]] = [
    # CL01 â€” Web foundations
    ("browser/server",          draw_browser_server),   # from lesson_diagrams
    ("browser server",          draw_browser_server),
    ("vs code",                 draw_vscode_interface), # from lesson_diagrams
    ("folders and files",       draw_folder_tree),      # from lesson_diagrams
    ("pwd and ls",              draw_pwd_ls),           # from lesson_diagrams
    ("html structure",          draw_html_structure),
    ("elements and tags",       draw_html_structure),
    ("element",                 draw_html_structure),
    ("nesting",                 draw_html_structure),
    ("css box model",           draw_css_box_model),
    ("box model",               draw_css_box_model),
    ("padding",                 draw_css_box_model),
    ("margin",                  draw_css_box_model),
    ("border",                  draw_css_box_model),
    ("box-sizing",              draw_css_box_model),
    ("flexbox",                 draw_flexbox),
    ("flex container",          draw_flexbox),
    ("main/cross axis",         draw_flexbox),
    ("css grid",                draw_css_grid),
    ("grid container",          draw_css_grid),
    ("fr units",                draw_css_grid),
    ("auto-fit",                draw_css_grid),
    ("responsive",              draw_responsive_design),
    ("media queries",           draw_responsive_design),
    ("mobile-first",            draw_responsive_design),
    ("viewport",                draw_responsive_design),
    ("git",                     draw_git_workflow),
    ("commit",                  draw_git_workflow),
    ("push/pull",               draw_git_workflow),
    ("status/log/diff",         draw_git_workflow),
    ("dns",                     draw_dns_https),
    ("https",                   draw_dns_https),
    ("domain",                  draw_dns_https),
    # CL02 â€” JavaScript
    ("variables",               draw_js_variables),
    ("strings/numbers",         draw_js_variables),
    ("data types",              draw_js_variables),
    ("dom tree",                draw_js_dom),
    ("queryselector",           draw_js_dom),
    ("textcontent",             draw_js_dom),
    ("classlist",               draw_js_dom),
    ("element references",      draw_js_dom),
    ("array methods",           draw_js_array_methods),
    ("map, filter",             draw_js_array_methods),
    ("some/every",              draw_js_array_methods),
    ("fetch",                   draw_fetch_async),
    ("async",                   draw_fetch_async),
    ("try/catch",               draw_fetch_async),
    ("request/response",        draw_fetch_async),
    # CL03 â€” Python
    ("python",                  draw_python_data_types),
    ("strings/numbers/booleans",draw_python_data_types),
    ("lists",                   draw_python_data_types),
    ("key/value",               draw_python_data_types),
    ("instances",               draw_oop_classes),
    ("class",                   draw_oop_classes),
    ("oop",                     draw_oop_classes),
    # CL04 â€” Databases/API
    ("sql",                     draw_sql_relations),
    ("entities",                draw_sql_relations),
    ("relationships",           draw_sql_relations),
    ("foreign key",             draw_sql_relations),
    ("crud",                    draw_rest_api),
    ("rest",                    draw_rest_api),
    ("resource design",         draw_rest_api),
    ("404/400",                 draw_rest_api),
    ("status codes",            draw_rest_api),
    # CL05 â€” React/Next.js
    ("react",                   draw_react_component),
    ("component",               draw_react_component),
    ("props",                   draw_react_component),
    ("data flow",               draw_react_component),
    ("children",                draw_react_component),
    # CL06 â€” Professional
    ("ci/cd",                   draw_cicd_pipeline),
    ("pipeline",                draw_cicd_pipeline),
    ("build",                   draw_cicd_pipeline),
    ("deploy",                  draw_cicd_pipeline),
    ("quality gates",           draw_cicd_pipeline),
]

# (lesson_diagrams functions imported at the top of this module)


def diagram_for_concept(concept_name: str, progress: float,
                        style: str = "auto") -> Image.Image | None:
    """Return the best diagram for a concept name, or None if no match.

    Checks CONCEPT_DIAGRAM_MAP in order â€” first keyword match wins.
    """
    key = concept_name.lower().strip()
    for keyword, fn in CONCEPT_DIAGRAM_MAP:
        if keyword in key:
            return fn(progress, style, concept_name)
    return None


def diagram_for_scene(role: str, title: str, visual: dict,
                      progress: float, style: str = "auto") -> Image.Image | None:
    """Full dispatch: role + concept title â†’ best diagram or None."""
    # 2. Role-specific diagrams that don't depend on concept name
    from .lesson_diagrams import (
        draw_project_overview, draw_guided_step,
        draw_debug_failure, draw_debug_evidence, draw_debug_fix,
        draw_lesson_route,
    )

    # Role checks come BEFORE concept-name matching so hook/orientation/
    # guided/misconception/recap always get their role-specific diagram
    # regardless of what keywords appear in the title.
    if role == "hook":
        return draw_project_overview(progress, style,
                                     visual.get("deliverable", ""), title)

    if role == "orientation":
        return draw_lesson_route(progress, style, title)

    if role == "guided_practice":
        return draw_guided_step(
            progress,
            visual.get("_step_num", 1),
            visual.get("_total_steps", 5),
            title,
            visual.get("_all_steps", [title]),
            style,
        )

    if role == "misconception":
        t = title.lower()
        panels = visual.get("panels", [""])
        symptom = panels[0] if panels else ""
        if "failure" in t or "show" in t:
            return draw_debug_failure(progress, symptom[:200], style, title)
        if "evidence" in t or "inspect" in t:
            return draw_debug_evidence(progress, style, title)
        if "fix" in t or "verify" in t:
            return draw_debug_fix(progress, style, title)

    if role == "recap":
        from .lesson_diagrams import draw_project_overview as _po
        # Show checklist / task handoff
        deliverable = visual.get("panels", [""])[0] if visual.get("panels") else title
        return draw_recap_task(progress, style, title, deliverable, visual)

    if role in ("worked_example", "explain") and not any(
        kw in title.lower() for kw in
        ("hook","orientation","step","debug","failure","evidence","fix","recap","independent")
    ):
        # Try concept-name match first
        result = diagram_for_concept(title, progress, style)
        if result is not None:
            return result

        # Command scenes: use the terminal renderer from scene_visuals
        if role == "worked_example" and "command:" in title.lower():
            from .scene_visuals import draw_terminal_scene
            from .models import Scene as _Scene
            # Build a minimal scene object for the renderer
            class _FakeScene:
                teaching_role = "worked_example"
                title = title
                narration = visual.get("narration", title)
                visual = dict(visual)
            return draw_terminal_scene(_FakeScene(), progress, style)

        # Generic worked example / explain
        result = diagram_for_concept(title, progress, style)
        return result

