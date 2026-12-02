"""lesson_diagrams.py
Purpose-built Pillow diagrams for every concept and scene type.

ANIMATION RULE: All primary content is visible from progress=0.
Animation reveals sequence, emphasis, and annotations. Nothing
should ever be blank on the first frame.

Every function returns a 1920×1080 PIL Image.RGB.
"""
from __future__ import annotations
import math
import textwrap

from PIL import Image, ImageDraw

from .style_tokens import theme as _theme
from .teaching_visuals import font as _f, fitting_label, arrow, code_font

W, H = 1920, 1080


# ── helpers ───────────────────────────────────────────────────────────────────

def _clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))

def _ease(p):
    p = _clamp(p)
    return 1 - (1 - p) ** 3

def _phase(progress, start, end, floor=0.15):
    """Normalise progress within [start,end]. floor ensures always visible."""
    raw = _ease(_clamp((progress - start) / max(0.001, end - start)))
    return floor + raw * (1.0 - floor)

def _seq(progress, index, total, floor=0.15):
    """Alpha for item[index] in a sequence of total items.
    Items stagger but all start at floor opacity — never invisible."""
    start = index / (total + 1) * 0.7
    end   = start + 0.4
    return _phase(progress, start, end, floor)

def _bg(T):
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        c = tuple(int(T["bg_top"][i]*(1-t*2) + T["bg_mid"][i]*(t*2)) for i in range(3)) \
            if t < 0.5 else \
            tuple(int(T["bg_mid"][i]*(1-(t-.5)*2) + T["bg_bot"][i]*((t-.5)*2)) for i in range(3))
        draw.line([(0, y), (W, y)], fill=c)
    return img

def _title(draw, text, T, alpha=1.0):
    col = tuple(int(c * max(0.4, alpha)) for c in T["text"])
    fitting_label(draw, text, W//2, 42, 1760, col, 58)
    bar_alpha = int(255 * max(0.4, alpha))
    draw.rounded_rectangle([W//2-220, 116, W//2+220, 124], 4,
                           fill=(*T["accent"], bar_alpha))

def _progress_bar(draw, progress, T):
    bw, x0, y = W-160, 80, H-18
    draw.rounded_rectangle([x0, y, x0+bw, y+8], 4, fill=T["line"])
    draw.rounded_rectangle([x0, y, x0+max(4,int(bw*progress)), y+8], 4, fill=T["accent"])

def _card(draw, x, y, w, h, fill, radius=18, outline=None, ow=2):
    draw.rounded_rectangle([x, y, x+w, y+h], radius, fill=fill,
                           outline=outline, width=ow if outline else 0)

def _col(base, alpha):
    """Scale an RGB tuple by alpha."""
    return tuple(int(c * alpha) for c in base[:3])

def _paste_icon(frame, name, cx, cy, color, size=80):
    try:
        from .composition import icon_mask as _im
        mask = _im(name)
        if mask is None:
            raise ValueError("no mask")
        mask = mask.resize((size, size), Image.Resampling.LANCZOS)
        color_layer = Image.new("RGB", (size, size), color)
        frame.paste(color_layer, (cx - size//2, cy - size//2), mask)
    except Exception:
        draw = ImageDraw.Draw(frame)
        r = size // 2
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=color, width=3)


# ═══════════════════════════════════════════════════════════════════════════════
# DIAGRAMS — all content visible from progress=0
# ═══════════════════════════════════════════════════════════════════════════════

def draw_browser_server(progress, style="auto", title="browser/server mental model"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    # Both boxes always visible (floor=0.3)
    bp = _phase(progress, 0.0, 0.3, 0.3)
    sp = _phase(progress, 0.0, 0.3, 0.3)
    bw2, bh2 = 540, 320
    # Browser box
    _card(draw, 120, cy:=460, bw2, bh2, _col(T["card"], bp), 24,
          outline=_col(ac, bp), ow=3)
    _paste_icon(img, "bootstrap/browser-chrome", 120+bw2//2, cy+90, ac, 100)
    draw.text((120+bw2//2, cy+200), "BROWSER", font=_f(44, True),
              fill=_col(ac, bp), anchor="mm")
    draw.text((120+bw2//2, cy+248), "Your laptop", font=_f(32),
              fill=_col(T["muted"], bp), anchor="mm")
    # Server box
    sx = W-120-bw2
    _card(draw, sx, cy, bw2, bh2, _col(T["card"], sp), 24,
          outline=_col(ac2, sp), ow=3)
    _paste_icon(img, "bootstrap/server", sx+bw2//2, cy+90, ac2, 100)
    draw.text((sx+bw2//2, cy+200), "SERVER", font=_f(44, True),
              fill=_col(ac2, sp), anchor="mm")
    draw.text((sx+bw2//2, cy+248), "Remote machine", font=_f(32),
              fill=_col(T["muted"], sp), anchor="mm")

    # Request arrow — appears with progress
    rp = _phase(progress, 0.2, 0.6, 0.0)
    if rp > 0.05:
        ax1, ax2 = 120+bw2+20, sx-20
        ay = cy+100
        arrow(draw, (ax1, ay), (ax2, ay), _col(ac, rp), rp)
        draw.text(((ax1+ax2)//2, ay-30), "GET /index.html",
                  font=_f(30, True), fill=_col(ac, rp), anchor="mm")

    # Response arrow
    resp_p = _phase(progress, 0.5, 0.9, 0.0)
    if resp_p > 0.05:
        ax1, ax2 = sx-20, 120+bw2+20
        ay2 = cy+200
        arrow(draw, (ax1, ay2), (ax2, ay2), _col(grn, resp_p), resp_p)
        draw.text(((ax1+ax2)//2, ay2+28), "HTML response",
                  font=_f(30, True), fill=_col(grn, resp_p), anchor="mm")

    # URL bar
    url_p = _phase(progress, 0.4, 0.8, 0.0)
    if url_p > 0.05:
        ux, uy, uw = 480, 180, 960
        _card(draw, ux, uy, uw, 52, _col(T["card"], url_p*0.5), 26,
              outline=_col(ac, url_p), ow=2)
        draw.text((ux+uw//2, uy+26), "https://codelaunch.io/index.html",
                  font=_f(28), fill=_col(T["text"], url_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_vscode_interface(progress, style="auto", title="VS Code interface"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2 = T["accent"], T["accent2"]
    dark, editor_bg, sidebar_bg, terminal_bg = (10,20,35),(18,36,58),(14,28,48),(8,16,30)

    win_x, win_y, win_w, win_h = 80, 150, W-160, H-220
    # Window frame — always visible
    draw.rounded_rectangle([win_x, win_y, win_x+win_w, win_y+win_h], 12,
                           fill=dark, outline=T["line"], width=2)
    draw.rounded_rectangle([win_x, win_y, win_x+win_w, win_y+42], 12, fill=(24,42,68))
    for i, col in enumerate([(220,80,80),(220,180,80),(80,180,100)]):
        draw.ellipse([win_x+16+i*26, win_y+13, win_x+30+i*26, win_y+27], fill=col)
    draw.text((win_x+win_w//2, win_y+21), "codelaunch-site — VS Code",
              font=_f(26), fill=T["muted"], anchor="mm")

    sidebar_w = 240
    sb_x, sb_y = win_x+1, win_y+43
    sb_h = win_h-44
    draw.rectangle([sb_x, sb_y, sb_x+sidebar_w, sb_y+sb_h], fill=sidebar_bg)
    draw.text((sb_x+16, sb_y+16), "EXPLORER", font=_f(26, True), fill=T["muted"])
    # Sidebar files — all visible from start, stagger with animation
    sp = _phase(progress, 0.0, 0.2)
    draw.text((sb_x+16, sb_y+52), "▾  codelaunch-site", font=_f(28), fill=_col(T["text"], sp))
    files = [("devicon/html5","index.html",ac),("devicon/css3","style.css","#4fc3f7"),
             ("devicon/javascript","script.js",ac2)]
    for fi, (icon, fname, fc) in enumerate(files):
        fp2 = _phase(progress, fi*0.1, fi*0.1+0.3, 0.3)
        fy = sb_y+90+fi*44
        draw.text((sb_x+40, fy), fname, font=_f(28), fill=_col(T["text"], fp2))
        _paste_icon(img, icon, sb_x+26, fy+10, fc, 20)

    # Editor pane — visible from start
    ed_p = _phase(progress, 0.0, 0.4, 0.2)
    ed_x, ed_w, ed_y = win_x+sidebar_w+1, win_w-sidebar_w-1, win_y+43
    ed_h = int((win_h-44)*0.68)
    draw.rectangle([ed_x, ed_y, ed_x+ed_w, ed_y+ed_h], fill=editor_bg)
    draw.rectangle([ed_x, ed_y, ed_x+ed_w, ed_y+34], fill=(22,40,65))
    draw.rounded_rectangle([ed_x+4, ed_y+4, ed_x+170, ed_y+32], 4, fill=(30,55,85),
                           outline=_col(ac, ed_p), width=1)
    draw.text((ed_x+90, ed_y+18), "index.html", font=_f(24),
              fill=_col(T["text"], ed_p), anchor="mm")
    code_lines = [("<!DOCTYPE html>",T["muted"]),('<html lang="en">',ac),
                  ("  <head>",ac),('    <title>My Site</title>',ac2),
                  ("  </head>",ac),("  <body>",ac),("    <h1>Hello</h1>",T["text"]),
                  ("  </body>",ac),("</html>",ac)]
    cf = code_font(28)
    visible = max(3, int(len(code_lines)*min(1.0, progress*2 + 0.3)))
    for li, (line, col) in enumerate(code_lines[:visible]):
        ly = ed_y+50+li*38
        lp = _phase(progress, li*0.06, li*0.06+0.3, 0.2)
        draw.text((ed_x+10, ly), str(li+1), font=_f(22), fill=T["muted"])
        draw.text((ed_x+45, ly), line, font=cf, fill=_col(col, lp))

    # Terminal — appears from progress=0.3
    term_p = _phase(progress, 0.3, 0.7, 0.0)
    if term_p > 0.05:
        term_y = win_y+43+ed_h+1
        term_h = win_h-44-ed_h-2
        draw.rectangle([ed_x, term_y, ed_x+ed_w, term_y+term_h], fill=terminal_bg)
        draw.rectangle([ed_x, term_y, ed_x+ed_w, term_y+28], fill=(12,22,38))
        draw.text((ed_x+12, term_y+14), "TERMINAL", font=_f(22, True),
                  fill=_col(T["accent"], term_p), anchor="lm")
        draw.text((ed_x+16, term_y+44), "$ pwd", font=cf, fill=_col(ac, term_p))
        if term_p > 0.4:
            draw.text((ed_x+16, term_y+80), "/home/user/codelaunch-site",
                      font=cf, fill=_col(T["text"], term_p))

    draw.text((win_x+sidebar_w//2, win_y-20), "FILE SIDEBAR",
              font=_f(26, True), fill=T["muted"], anchor="mm")
    draw.text((win_x+sidebar_w+(win_w-sidebar_w)//2, win_y-20), "EDITOR",
              font=_f(26, True), fill=T["muted"], anchor="mm")
    _progress_bar(draw, progress, T)
    return img


def draw_folder_tree(progress, style="auto", title="folders and files"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2 = T["accent"], T["accent2"]

    # Folder box — always visible
    fp = _phase(progress, 0.0, 0.25, 0.3)
    fx, fy, fw, fh = 480, 200, 960, 480
    _card(draw, fx, fy, fw, fh, _col(T["card"], fp), 20, outline=_col(ac, fp), ow=3)
    draw.rounded_rectangle([fx, fy-28, fx+280, fy+2], 10, fill=_col(T["line"], fp))
    draw.text((fx+140, fy-14), "codelaunch-site/", font=_f(32, True),
              fill=_col(ac, fp), anchor="mm")
    _paste_icon(img, "bootstrap/folder-fill", fx+60, fy+60, ac, 60)

    # Files — stagger appearance
    files_data = [
        ("devicon/html5",    "index.html",   ac,          fx+200, fy+160),
        ("devicon/css3",     "style.css",    "#4fc3f7",   fx+480, fy+160),
        ("devicon/javascript","script.js",   ac2,         fx+760, fy+160),
    ]
    for fi, (icon, fname, fc, ix, iy) in enumerate(files_data):
        fp2 = _seq(progress, fi, 3, 0.3)
        fw2 = 190
        _card(draw, ix-fw2//2, iy, fw2, 200, _col(T["card"], fp2*0.5), 14,
              outline=_col(T["line"], fp2), ow=2)
        _paste_icon(img, icon, ix, iy+60, fc, 64)
        draw.text((ix, iy+140), fname, font=_f(28, True),
                  fill=_col(T["text"], fp2), anchor="mm")
        draw.line([(ix, fy+120), (ix, iy)], fill=_col(T["line"], fp2*0.6), width=2)

    # Path annotation — always visible at low opacity, brightens
    path_p = _phase(progress, 0.1, 0.6, 0.2)
    draw.text((W//2, fy+fh+54), "/home/user/codelaunch-site/",
              font=code_font(40), fill=_col(ac, path_p), anchor="mm")
    draw.text((W//2, fy+fh+104), "← full path from root to your project folder",
              font=_f(32), fill=_col(T["muted"], path_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_pwd_ls(progress, style="auto", title="pwd and ls"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2 = T["accent"], T["accent2"]
    terminal_bg = (10, 20, 34)
    cf = code_font(32)

    def _panel(x, y, w, h, header, lines_data, base_p):
        # Panel always visible
        draw.rounded_rectangle([x, y, x+w, y+h], 16, fill=terminal_bg,
                               outline=_col(T["line"], base_p), width=2)
        draw.rounded_rectangle([x, y, x+w, y+40], 16, fill=(20,38,62))
        for i, col in enumerate([(220,80,80),(220,180,80),(80,180,100)]):
            draw.ellipse([x+12+i*22, y+12, x+28+i*22, y+28], fill=col)
        draw.text((x+w//2, y+20), header, font=_f(26, True),
                  fill=_col(T["muted"], base_p), anchor="mm")
        for ci, (prompt, output, hi) in enumerate(lines_data):
            lp = _seq(progress, ci, len(lines_data), 0.3)
            ly = y+56+ci*72
            draw.text((x+16, ly), f"$ {prompt}", font=cf, fill=_col(ac, lp))
            out_col = ac if hi else T["text"]
            # Always show output at min 30% opacity
            draw.text((x+16, ly+36), output, font=cf,
                      fill=tuple(max(60, int(c*lp)) for c in out_col))

    pw_p = _phase(progress, 0.0, 0.3, 0.3)
    ls_p = _phase(progress, 0.0, 0.3, 0.3)
    _panel(80, 220, 840, 480, "BASH — pwd",
           [("pwd", "/home/user/codelaunch-site", True),
            ("", "← the working directory", False)], pw_p)
    _panel(1000, 220, 840, 480, "BASH — ls",
           [("ls", "index.html  script.js  style.css", True),
            ("", "3 files found — project is set up", False)], ls_p)

    # Annotation bar — always visible
    ann_p = _phase(progress, 0.3, 0.8, 0.3)
    draw.text((W//2, 760), "pwd = where you are  ·  ls = what is here",
              font=_f(40, True), fill=_col(T["accent2"], ann_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_project_overview(progress, style="auto", deliverable="",
                           title="What you will build today"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2 = T["accent"], T["accent2"]

    # Folder box — always visible
    bx, by, bw, bh = 200, 200, 1200, 380
    box_p = _phase(progress, 0.0, 0.2, 0.3)
    _card(draw, bx, by, bw, bh, _col(T["card"], box_p), 24,
          outline=_col(ac, box_p), ow=3)
    draw.rounded_rectangle([bx, by-30, bx+360, by+4], 10,
                           fill=_col(T["line"], box_p))
    draw.text((bx+180, by-14), "codelaunch-site/", font=_f(32, True),
              fill=_col(ac, box_p), anchor="mm")

    # Three files — stagger but start at 30% opacity
    files = [("devicon/html5","index.html",ac),
             ("devicon/css3","style.css","#4fc3f7"),
             ("devicon/javascript","script.js",ac2)]
    for fi, (icon, fname, fc) in enumerate(files):
        fx = bx+180+fi*380
        fy2 = by+60
        fp2 = _seq(progress, fi, 3, 0.3)
        _card(draw, fx-100, fy2, 200, 190, _col(T["card"], fp2*0.5), 14,
              outline=_col(T["line"], fp2), ow=2)
        _paste_icon(img, icon, fx, fy2+60, fc, 72)
        draw.text((fx, fy2+150), fname, font=_f(28, True),
                  fill=_col(T["text"], fp2), anchor="mm")

    # Terminal — appears from 0.4
    term_p = _phase(progress, 0.4, 0.8, 0.0)
    if term_p > 0.05:
        tx, ty, tw, th = 200, 620, 1200, 190
        draw.rounded_rectangle([tx, ty, tx+tw, ty+th], 16, fill=(10,20,34),
                               outline=_col(T["line"], term_p), width=2)
        draw.text((tx+16, ty+20), "$ pwd && ls", font=code_font(30),
                  fill=_col(ac, term_p))
        draw.text((tx+16, ty+62), "/home/user/codelaunch-site",
                  font=code_font(30), fill=_col(T["text"], term_p))
        draw.text((tx+16, ty+104), "index.html   script.js   style.css",
                  font=code_font(30), fill=_col(ac2, term_p))

    if deliverable:
        d_p = _phase(progress, 0.5, 0.9, 0.2)
        for li, line in enumerate(textwrap.wrap(deliverable, 80)[:2]):
            draw.text((W//2, 858+li*44), line, font=_f(34),
                      fill=_col(T["muted"], d_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_guided_step(progress, step_num, total_steps, step_text, all_steps,
                     style="auto"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, f"Guided practice — step {step_num} of {total_steps}", T,
           _phase(progress, 0, 0.1))
    ac, ac2 = T["accent"], T["accent2"]

    step_h = min(100, 700 // max(total_steps, 1))
    base_y = 180

    for si, s_text in enumerate(all_steps):
        is_current = (si+1 == step_num)
        is_done    = (si+1 <  step_num)
        sy = base_y + si*(step_h+12)

        # All rows start visible at 30% and animate to full
        sp2 = _seq(progress, si, total_steps, 0.3)

        fill    = _col(tuple(int(c*0.22) for c in ac), sp2) if is_current else \
                  _col(tuple(int(c*0.1)  for c in T["green"]), sp2) if is_done else \
                  _col(T["card"], sp2)
        outline = _col(ac, sp2) if is_current else \
                  _col(T["green"], sp2*0.5) if is_done else \
                  _col(T["line"], sp2*0.3)

        draw.rounded_rectangle([80, sy, W-80, sy+step_h], 16,
                               fill=fill, outline=outline, width=2)

        # Number circle
        cx2, ncy = 140, sy+step_h//2
        dot_col = _col(ac, sp2) if is_current else \
                  _col(T["green"], sp2) if is_done else \
                  _col(T["line"], sp2)
        draw.ellipse([cx2-26, ncy-26, cx2+26, ncy+26], fill=dot_col)
        draw.text((cx2, ncy), str(si+1), font=_f(32, True),
                  fill=(10,18,35), anchor="mm")

        # Step text — always readable
        truncated = s_text[:70]+("…" if len(s_text)>70 and not is_current else "")
        text_col = _col(T["text"], sp2) if is_current else _col(T["muted"], sp2*0.7)
        draw.text((180, sy+step_h//2), truncated,
                  font=_f(38 if is_current else 30, is_current),
                  fill=text_col, anchor="lm")

        # Tick
        if is_done and sp2 > 0.3:
            draw.text((W-110, sy+step_h//2), "✓", font=_f(36, True),
                      fill=_col(T["green"], sp2), anchor="mm")

    # Predict reminder
    pred_p = _phase(progress, 0.5, 0.9, 0.2)
    draw.rounded_rectangle([80, H-130, W-80, H-50], 16,
                           fill=tuple(int(c*0.15) for c in ac2))
    draw.text((W//2, H-90), "Predict the result before making the change. Compare after.",
              font=_f(36, True), fill=_col(ac2, pred_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_debug_failure(progress, symptom, style="auto",
                       title="Debugging: show the failure"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.1))
    red = T["red"]

    # Red banner — always visible
    ban_p = _phase(progress, 0.0, 0.2, 0.4)
    bx, by, bw, bh = 80, 150, W-160, 90
    _card(draw, bx, by, bw, bh, _col(red, 0.2), 16, outline=_col(red, ban_p), ow=4)
    draw.text((W//2, by+bh//2),
              "⚠  SHOW THIS FAILURE FIRST — DO NOT SKIP TO THE FIX",
              font=_f(32, True), fill=_col(red, ban_p), anchor="mm")

    # Symptom card — always visible
    sym_p = _phase(progress, 0.0, 0.3, 0.3)
    sx, sy2, sw, sh = 120, 275, W-240, 340
    _card(draw, sx, sy2, sw, sh, _col(T["card"], sym_p), 24,
          outline=_col(red, sym_p), ow=3)
    draw.text((sx+30, sy2+24), "Observed symptom", font=_f(34, True),
              fill=_col(red, sym_p))
    draw.line([(sx+30, sy2+70), (sx+sw-30, sy2+70)], fill=T["line"], width=2)
    if symptom:
        fitting_label(draw, symptom, W//2, sy2+100, sw-80,
                      _col(T["text"], sym_p), 40)
    else:
        draw.text((W//2, sy2+200), "The feature does not behave as expected.",
                  font=_f(40), fill=_col(T["text"], sym_p), anchor="mm")

    # Rule
    rule_p = _phase(progress, 0.3, 0.7, 0.3)
    draw.text((120, 650),
              "Rule: reproduce it reliably before changing anything.",
              font=_f(36, True), fill=_col(red, rule_p))

    # Debugging record fields
    rec_p = _phase(progress, 0.5, 0.9, 0.2)
    fields = ["Observed symptom","Expected behaviour","Evidence inspected","Hypothesis"]
    _card(draw, 120, 720, W-240, 150, _col(T["accent"], 0.1), 16)
    draw.text((W//2, 742), "Start your debugging record:",
              font=_f(30, True), fill=_col(T["accent"], rec_p), anchor="mm")
    for fi, field in enumerate(fields):
        fp2 = _seq(progress, fi, len(fields), 0.2)
        draw.text((160+fi*440, 790), f"☐  {field}",
                  font=_f(28), fill=_col(T["muted"], fp2))

    _progress_bar(draw, progress, T)
    return img


def draw_debug_evidence(progress, style="auto",
                        title="Debugging: inspect evidence"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, red, grn = T["accent"], T["red"], T["green"]

    # DevTools panel — always visible
    tool_p = _phase(progress, 0.0, 0.3, 0.3)
    tx, ty, tw, th = 80, 160, 820, 540
    draw.rounded_rectangle([tx, ty, tx+tw, ty+th], 16,
                           fill=(10,20,34), outline=_col(T["line"], tool_p), width=2)
    draw.text((tx+16, ty+16), "DevTools — Network / Console",
              font=_f(28, True), fill=_col(T["muted"], tool_p))
    draw.line([(tx+16, ty+50), (tx+tw-16, ty+50)], fill=T["line"], width=1)
    rows = [("GET /index.html","200 OK",grn),
            ("GET /style.css","404 Not Found",red),
            ("GET /script.js","200 OK",grn)]
    for li, (req, status, col) in enumerate(rows):
        lp = _seq(progress, li, 3, 0.3)
        ly = ty+70+li*80
        if "404" in status:
            draw.rounded_rectangle([tx+8, ly-6, tx+tw-8, ly+50], 8,
                                   fill=_col(red, 0.2*lp),
                                   outline=_col(red, lp), width=2)
        draw.text((tx+20, ly+10), req, font=code_font(28),
                  fill=_col(T["text"], lp))
        draw.text((tx+tw-120, ly+10), status, font=code_font(28),
                  fill=_col(col, lp), anchor="rt")

    ann_p = _phase(progress, 0.3, 0.7, 0.2)
    draw.text((tx+tw//2, ty+320), "▲ This request failed — inspect it",
              font=_f(28, True), fill=_col(red, ann_p), anchor="mm")

    # Hypothesis card — visible from start, brightens
    hyp_p = _phase(progress, 0.0, 0.4, 0.3)
    hx, hy, hw, hh = 960, 160, 880, 540
    _card(draw, hx, hy, hw, hh, _col(T["card"], hyp_p), 24,
          outline=_col(ac, hyp_p), ow=3)
    draw.text((hx+hw//2, hy+36), "Form a hypothesis",
              font=_f(38, True), fill=_col(ac, hyp_p), anchor="mm")
    draw.line([(hx+30, hy+70), (hx+hw-30, hy+70)], fill=T["line"], width=2)
    hyp_lines = ["What single change do you predict",
                 "will fix this symptom?","",
                 "Possible: the stylesheet href","path is wrong."]
    for li, line in enumerate(hyp_lines):
        if not line:
            continue
        lp = _seq(progress, li, 5, 0.3)
        draw.text((hx+40, hy+96+li*54), line, font=_f(34),
                  fill=_col(T["text"], lp))
    wr_p = _phase(progress, 0.5, 0.9, 0.2)
    _card(draw, hx+30, hy+hh-80, hw-60, 60, _col(T["accent2"], 0.15), 12)
    draw.text((hx+hw//2, hy+hh-50),
              "Write it down before touching the code",
              font=_f(28, True), fill=_col(T["accent2"], wr_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_debug_fix(progress, style="auto", title="Debugging: fix and verify"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, grn, red = T["accent"], T["green"], T["red"]

    # Diff panel — always visible
    diff_p = _phase(progress, 0.0, 0.3, 0.3)
    dx, dy, dw, dh = 80, 160, 840, 500
    draw.rounded_rectangle([dx, dy, dx+dw, dy+dh], 16,
                           fill=(10,20,34), outline=_col(T["line"], diff_p), width=2)
    draw.text((dx+16, dy+16), "One change — make it, then re-test",
              font=_f(28, True), fill=_col(T["muted"], diff_p))
    draw.line([(dx+16, dy+52), (dx+dw-16, dy+52)], fill=T["line"], width=1)

    before_p = _phase(progress, 0.0, 0.3, 0.3)
    draw.rectangle([dx+8, dy+70, dx+dw-8, dy+118], fill=(40,0,0))
    draw.text((dx+20, dy+86),
              '- <link rel="stylesheet" href="styles.css">',
              font=code_font(26), fill=_col(red, before_p))

    after_p = _phase(progress, 0.2, 0.5, 0.2)
    draw.rectangle([dx+8, dy+128, dx+dw-8, dy+176], fill=(0,30,0))
    draw.text((dx+20, dy+144),
              '+ <link rel="stylesheet" href="style.css">',
              font=code_font(26), fill=_col(grn, after_p))

    ann_p = _phase(progress, 0.3, 0.7, 0.2)
    draw.text((dx+dw//2, dy+210),
              "One character changed: 'styles' → 'style'",
              font=_f(30, True), fill=_col(ac, ann_p), anchor="mm")

    # Regression checks — always visible at low opacity
    reg_p = _phase(progress, 0.0, 0.4, 0.2)
    rx, ry, rw, rh = 980, 160, 860, 500
    _card(draw, rx, ry, rw, rh, _col(T["card"], reg_p), 24,
          outline=_col(grn, reg_p), ow=3)
    draw.text((rx+rw//2, ry+36), "Verify — does it work?",
              font=_f(38, True), fill=_col(grn, reg_p), anchor="mm")
    draw.line([(rx+30, ry+72), (rx+rw-30, ry+72)], fill=T["line"], width=2)
    checks = [("style.css loads correctly",True),
              ("Heading colour visible",True),
              ("Original test still passes",True),
              ("No new errors in console",True)]
    for ci, (chk, passed) in enumerate(checks):
        cp2 = _seq(progress, ci, 4, 0.3)
        cy2 = ry+100+ci*72
        col = grn if passed else red
        draw.ellipse([rx+40, cy2+8, rx+68, cy2+36], fill=_col(col, cp2))
        draw.text((rx+90, cy2+22), "✓" if passed else "✗",
                  font=_f(28, True), fill=(10,18,35), anchor="lm")
        draw.text((rx+120, cy2+22), chk, font=_f(32),
                  fill=_col(T["text"], cp2), anchor="lm")

    rec_p = _phase(progress, 0.6, 1.0, 0.2)
    _card(draw, 80, H-120, W-160, 70, _col(ac, 0.1), 16)
    draw.text((W//2, H-85), "Complete all 7 fields of the debugging record.",
              font=_f(34, True), fill=_col(ac, rec_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_lesson_route(progress, style="auto", title="Lesson route"):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2 = T["accent"], T["accent2"]

    segments = [
        ("1","Concepts",     "Understand\nthe terms",    "book",             ac),
        ("2","Demonstration","Watch step\nby step",      "bootstrap/terminal", ac2),
        ("3","Guided",       "Predict\nand act",         "tabler/list-check", ac),
        ("4","Debug Lab",    "Diagnose\nand fix",        "bug",              T["red"]),
        ("5","Independent",  "Build it\nyourself",       "bootstrap/check-circle", T["green"]),
        ("6","Review",       "Explain\nyour choices",    "tabler/message",   ac2),
    ]
    n = len(segments)
    card_w = (W-160-(n-1)*24)//n
    card_h, base_x, base_y = 340, 80, 300

    for si, (num, seg_title, desc, icon_name, col) in enumerate(segments):
        # All cards start at 30% opacity — stagger to full
        sp2 = _seq(progress, si, n, 0.3)
        cx = base_x+si*(card_w+24)
        _card(draw, cx, base_y, card_w, card_h, _col(col, 0.15*sp2), 20,
              outline=_col(col, sp2), ow=2)
        # Number circle
        draw.ellipse([cx+card_w//2-28, base_y+20, cx+card_w//2+28, base_y+76],
                    fill=_col(col, sp2))
        draw.text((cx+card_w//2, base_y+48), num, font=_f(36, True),
                  fill=(10,18,35), anchor="mm")
        # Icon
        _paste_icon(img, icon_name, cx+card_w//2, base_y+140, _col(col, sp2), 56)
        # Title
        draw.text((cx+card_w//2, base_y+200), seg_title, font=_f(32, True),
                  fill=_col(T["text"], sp2), anchor="mm")
        # Description
        for di, dline in enumerate(desc.split("\n")):
            draw.text((cx+card_w//2, base_y+244+di*34), dline, font=_f(26),
                      fill=_col(T["muted"], sp2), anchor="mm")
        # Arrow
        if si < n-1:
            arr_p = _seq(progress, si, n-1, 0.2)
            ax = cx+card_w+4
            ay = base_y+card_h//2
            draw.line([(ax, ay), (ax+20, ay)], fill=_col(T["line"], arr_p), width=3)
            draw.polygon([(ax+20,ay-8),(ax+20,ay+8),(ax+30,ay)],
                        fill=_col(T["line"], arr_p))

    _progress_bar(draw, progress, T)
    return img


def draw_recap_task(progress, style="auto", title="Independent task",
                    deliverable="", visual=None):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    visual = visual or {}
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]

    # Task card — always visible
    task_p = _phase(progress, 0.0, 0.25, 0.3)
    _card(draw, 80, 160, W-160, 260, _col(T["card"], task_p), 24,
          outline=_col(ac, task_p), ow=3)
    draw.text((120, 192), "Your task", font=_f(38, True), fill=_col(ac, task_p))
    draw.line([(120, 240), (W-120, 240)], fill=T["line"], width=2)
    if deliverable:
        fitting_label(draw, deliverable, W//2, 268, W-280,
                      _col(T["text"], task_p), 44)

    # Conditions
    conditions = visual.get("_conditions", [
        "Work from the starter project",
        "Do not copy the full solution",
        "Create at least one deliberate test",
        "Commit or save a final state",
        "Write a short reflection",
    ])
    for ci, cond in enumerate(conditions[:5]):
        cp2 = _seq(progress, ci, 5, 0.3)
        cy2 = 460+ci*72
        draw.rounded_rectangle([100, cy2, 148, cy2+44], 8,
                               fill=_col(ac2, 0.1), outline=_col(ac2, cp2*0.5), width=2)
        draw.text((124, cy2+22), "☐", font=_f(26), fill=_col(ac2, cp2), anchor="mm")
        draw.text((168, cy2+22), cond[:90], font=_f(34),
                  fill=_col(T["text"], cp2), anchor="lm")

    # Starter + rule — visible from 0.4
    rule_p = _phase(progress, 0.4, 0.8, 0.2)
    starter = visual.get("starter_asset", "L001_starter/")
    _card(draw, 80, 850, W//2-20, 110, _col(ac, 0.1), 16)
    draw.text((W//4, 905), f"📁  Starter: {starter}", font=_f(34),
              fill=_col(T["muted"], rule_p), anchor="mm")
    _card(draw, W//2+20, 850, W//2-100, 110, _col(grn, 0.12), 16)
    draw.text((W*3//4, 905), "🔒  Attempt BEFORE viewing solution",
              font=_f(32, True), fill=_col(grn, rule_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


# ── dispatch: concept name → diagram function ─────────────────────────────────

CONCEPT_DIAGRAMS = {
    "browser/server mental model": draw_browser_server,
    "browser server mental model": draw_browser_server,
    "vs code interface":           draw_vscode_interface,
    "folders and files":           draw_folder_tree,
    "pwd and ls":                  draw_pwd_ls,
}


def diagram_for_concept(concept_name, progress, style="auto"):
    key = concept_name.lower().strip()
    fn = CONCEPT_DIAGRAMS.get(key)
    return fn(progress, style, concept_name) if fn else None


def diagram_for_role(role, scene_data, progress, style="auto"):
    title = scene_data.get("title", "")
    visual = scene_data.get("visual", {})
    if role == "hook":
        return draw_project_overview(progress, style,
                                     visual.get("deliverable", ""), title)
    if role == "orientation":
        return draw_lesson_route(progress, style, title)
    if role == "explain":
        return diagram_for_concept(title, progress, style)
    if role == "guided_practice":
        return draw_guided_step(progress,
                                visual.get("_step_num", 1),
                                visual.get("_total_steps", 5),
                                title,
                                visual.get("_all_steps", [title]),
                                style)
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
        deliverable = visual.get("panels", [""])[0] if visual.get("panels") else ""
        return draw_recap_task(progress, style, title, deliverable, visual)
    return None
