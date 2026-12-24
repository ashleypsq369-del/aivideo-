"""lesson_diagrams.py
Purpose-built Pillow diagrams for every concept and scene type.

ANIMATION RULE: All primary content is visible from progress=0.
Animation reveals sequence, emphasis, and annotations. Nothing
should ever be blank on the first frame.

Every function returns a 1920×1080 PIL Image.RGB.
"""
from __future__ import annotations
import math
import re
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
    Items stagger but all start at floor opacity – never invisible."""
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
# DIAGRAMS – all content visible from progress=0
# ═══════════════════════════════════════════════════════════════════════════════

def draw_browser_server(progress, style="auto", title="browser/server mental model", visual=None):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    visual = visual or {}
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2, grn = T["accent"], T["accent2"], T["green"]
    request = str(visual.get("request_label") or visual.get("request") or "HTTP request")
    response = str(visual.get("response_label") or visual.get("response") or "HTTP response")
    address = str(visual.get("url") or visual.get("address") or "Web address")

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
    draw.text((120+bw2//2, cy+248), "Client software", font=_f(32),
              fill=_col(T["muted"], bp), anchor="mm")
    # Server box
    sx = W-120-bw2
    _card(draw, sx, cy, bw2, bh2, _col(T["card"], sp), 24,
          outline=_col(ac2, sp), ow=3)
    _paste_icon(img, "bootstrap/server", sx+bw2//2, cy+90, ac2, 100)
    draw.text((sx+bw2//2, cy+200), "SERVER", font=_f(44, True),
              fill=_col(ac2, sp), anchor="mm")
    draw.text((sx+bw2//2, cy+248), "Server software", font=_f(32),
              fill=_col(T["muted"], sp), anchor="mm")

    # Request arrow – appears with progress
    rp = _phase(progress, 0.2, 0.6, 0.0)
    if rp > 0.05:
        ax1, ax2 = 120+bw2+20, sx-20
        ay = cy+100
        arrow(draw, (ax1, ay), (ax2, ay), _col(ac, rp), rp)
        draw.text(((ax1+ax2)//2, ay-30), request[:48],
                  font=_f(30, True), fill=_col(ac, rp), anchor="mm")

    # Response arrow
    resp_p = _phase(progress, 0.5, 0.9, 0.0)
    if resp_p > 0.05:
        ax1, ax2 = sx-20, 120+bw2+20
        ay2 = cy+200
        arrow(draw, (ax1, ay2), (ax2, ay2), _col(grn, resp_p), resp_p)
        draw.text(((ax1+ax2)//2, ay2+28), response[:48],
                  font=_f(30, True), fill=_col(grn, resp_p), anchor="mm")

    # URL bar
    url_p = _phase(progress, 0.4, 0.8, 0.0)
    if url_p > 0.05:
        ux, uy, uw = 480, 180, 960
        _card(draw, ux, uy, uw, 52, _col(T["card"], url_p*0.5), 26,
              outline=_col(ac, url_p), ow=2)
        draw.text((ux+uw//2, uy+26), address[:60],
                  font=_f(28), fill=_col(T["text"], url_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_vscode_interface(progress, style="auto", title="VS Code interface", visual=None):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    visual = visual or {}
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2 = T["accent"], T["accent2"]
    dark, editor_bg, sidebar_bg, terminal_bg = (10,20,35),(18,36,58),(14,28,48),(8,16,30)

    win_x, win_y, win_w, win_h = 80, 150, W-160, H-220
    # Window frame – always visible
    draw.rounded_rectangle([win_x, win_y, win_x+win_w, win_y+win_h], 12,
                           fill=dark, outline=T["line"], width=2)
    draw.rounded_rectangle([win_x, win_y, win_x+win_w, win_y+42], 12, fill=(24,42,68))
    for i, col in enumerate([(220,80,80),(220,180,80),(80,180,100)]):
        draw.ellipse([win_x+16+i*26, win_y+13, win_x+30+i*26, win_y+27], fill=col)
    project = str(visual.get("project") or "Project workspace")
    draw.text((win_x+win_w//2, win_y+21), f"{project} – Visual Studio Code",
              font=_f(26), fill=T["muted"], anchor="mm")

    sidebar_w = 240
    sb_x, sb_y = win_x+1, win_y+43
    sb_h = win_h-44
    draw.rectangle([sb_x, sb_y, sb_x+sidebar_w, sb_y+sb_h], fill=sidebar_bg)
    draw.text((sb_x+16, sb_y+16), "EXPLORER", font=_f(26, True), fill=T["muted"])
    # Sidebar files – all visible from start, stagger with animation
    sp = _phase(progress, 0.0, 0.2)
    draw.text((sb_x+16, sb_y+52), f"▾  {project}", font=_f(28), fill=_col(T["text"], sp))
    raw_files = visual.get("files") or []
    if isinstance(raw_files, str):
        raw_files = [line.strip() for line in raw_files.splitlines() if line.strip()]
    files = [("", str(name), ac if i % 2 == 0 else ac2)
             for i, name in enumerate(raw_files[:6])]
    if not files:
        files = [("", "Lesson files appear here", T["muted"])]
    for fi, (icon, fname, fc) in enumerate(files):
        fp2 = _phase(progress, fi*0.1, fi*0.1+0.3, 0.3)
        fy = sb_y+90+fi*44
        draw.text((sb_x+40, fy), fname, font=_f(28), fill=_col(T["text"], fp2))
        if icon:
            _paste_icon(img, icon, sb_x+26, fy+10, fc, 20)

    # Editor pane – visible from start
    ed_p = _phase(progress, 0.0, 0.4, 0.2)
    ed_x, ed_w, ed_y = win_x+sidebar_w+1, win_w-sidebar_w-1, win_y+43
    ed_h = int((win_h-44)*0.68)
    draw.rectangle([ed_x, ed_y, ed_x+ed_w, ed_y+ed_h], fill=editor_bg)
    draw.rectangle([ed_x, ed_y, ed_x+ed_w, ed_y+34], fill=(22,40,65))
    draw.rounded_rectangle([ed_x+4, ed_y+4, ed_x+170, ed_y+32], 4, fill=(30,55,85),
                           outline=_col(ac, ed_p), width=1)
    filename = str(visual.get("file") or (raw_files[0] if raw_files else "Lesson file"))
    draw.text((ed_x+90, ed_y+18), filename[:24], font=_f(24),
              fill=_col(T["text"], ed_p), anchor="mm")
    raw_code = visual.get("code") or visual.get("source_code") or visual.get("code_lines") or []
    if isinstance(raw_code, str):
        raw_code = raw_code.splitlines()
    code_lines = [(str(line), ac if i % 2 else T["text"])
                  for i, line in enumerate(raw_code[:16])]
    if not code_lines:
        code_lines = [("Select a lesson file to view its code.", T["muted"])]
    cf = code_font(28)
    visible = max(3, int(len(code_lines)*min(1.0, progress*2 + 0.3)))
    for li, (line, col) in enumerate(code_lines[:visible]):
        ly = ed_y+50+li*38
        lp = _phase(progress, li*0.06, li*0.06+0.3, 0.2)
        draw.text((ed_x+10, ly), str(li+1) if raw_code else "", font=_f(22), fill=T["muted"])
        draw.text((ed_x+45, ly), line[:90], font=cf, fill=_col(col, lp))

    # Terminal – appears from progress=0.3
    term_p = _phase(progress, 0.3, 0.7, 0.0)
    if term_p > 0.05:
        term_y = win_y+43+ed_h+1
        term_h = win_h-44-ed_h-2
        draw.rectangle([ed_x, term_y, ed_x+ed_w, term_y+term_h], fill=terminal_bg)
        draw.rectangle([ed_x, term_y, ed_x+ed_w, term_y+28], fill=(12,22,38))
        draw.text((ed_x+12, term_y+14), "TERMINAL", font=_f(22, True),
                  fill=_col(T["accent"], term_p), anchor="lm")
        terminal_lines = visual.get("terminal") or []
        if isinstance(terminal_lines, str):
            terminal_lines = terminal_lines.splitlines()
        if terminal_lines:
            for ti, line in enumerate(terminal_lines[:3]):
                draw.text((ed_x+16, term_y+44+ti*34), str(line)[:90],
                          font=cf, fill=_col(T["text"], term_p))
        else:
            draw.text((ed_x+16, term_y+44), "Lesson commands appear here.",
                      font=cf, fill=_col(T["muted"], term_p))

    draw.text((win_x+sidebar_w//2, win_y-20), "FILE SIDEBAR",
              font=_f(26, True), fill=T["muted"], anchor="mm")
    draw.text((win_x+sidebar_w+(win_w-sidebar_w)//2, win_y-20), "EDITOR",
              font=_f(26, True), fill=T["muted"], anchor="mm")
    _progress_bar(draw, progress, T)
    return img


def draw_folder_tree(progress, style="auto", title="folders and files", visual=None):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    visual = visual or {}
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2 = T["accent"], T["accent2"]

    # Folder box – always visible
    fp = _phase(progress, 0.0, 0.25, 0.3)
    fx, fy, fw, fh = 480, 200, 960, 480
    _card(draw, fx, fy, fw, fh, _col(T["card"], fp), 20, outline=_col(ac, fp), ow=3)
    draw.rounded_rectangle([fx, fy-28, fx+280, fy+2], 10, fill=_col(T["line"], fp))
    project = str(visual.get("project") or "Project folder")
    draw.text((fx+140, fy-14), project[:28], font=_f(32, True),
              fill=_col(ac, fp), anchor="mm")
    _paste_icon(img, "bootstrap/folder-fill", fx+60, fy+60, ac, 60)

    # Files – stagger appearance
    raw_files = visual.get("files") or []
    if isinstance(raw_files, str):
        raw_files = [line.strip() for line in raw_files.splitlines() if line.strip()]
    raw_files = list(raw_files[:3]) or ["Lesson files appear here"]
    centers = [fx+200, fx+480, fx+760]
    files_data = [("", str(name), ac if i % 2 == 0 else ac2, centers[i], fy+160)
                  for i, name in enumerate(raw_files)]
    for fi, (icon, fname, fc, ix, iy) in enumerate(files_data):
        fp2 = _seq(progress, fi, len(files_data), 0.3)
        fw2 = 190
        _card(draw, ix-fw2//2, iy, fw2, 200, _col(T["card"], fp2*0.5), 14,
              outline=_col(T["line"], fp2), ow=2)
        if icon:
            _paste_icon(img, icon, ix, iy+60, fc, 64)
        else:
            draw.text((ix, iy+60), "FILE", font=_f(22, True),
                      fill=_col(fc, fp2), anchor="mm")
        draw.text((ix, iy+140), fname, font=_f(28, True),
                  fill=_col(T["text"], fp2), anchor="mm")
        draw.line([(ix, fy+120), (ix, iy)], fill=_col(T["line"], fp2*0.6), width=2)

    # Path annotation – always visible at low opacity, brightens
    path_p = _phase(progress, 0.1, 0.6, 0.2)
    path_label = str(visual.get("directory_path") or "Path depends on where the project is saved")
    draw.text((W//2, fy+fh+54), path_label[:64],
              font=code_font(40), fill=_col(ac, path_p), anchor="mm")
    draw.text((W//2, fy+fh+104), "A path names a location through folders to a file.",
              font=_f(32), fill=_col(T["muted"], path_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_pwd_ls(progress, style="auto", title="pwd and ls", visual=None):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    visual = visual or {}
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
    path = str(visual.get("directory_path") or "Path varies by project location")
    raw_files = visual.get("files") or []
    if isinstance(raw_files, str):
        raw_files = [line.strip() for line in raw_files.splitlines() if line.strip()]
    listing = "  ".join(str(name) for name in raw_files[:5]) or "Names depend on this folder's contents"
    _panel(80, 220, 840, 480, "SHELL – pwd",
           [("pwd", path, True),
            ("", "Prints the current working directory", False)], pw_p)
    _panel(1000, 220, 840, 480, "SHELL – ls",
           [("ls", listing, True),
            ("", "Lists entries in the current directory", False)], ls_p)

    # Annotation bar – always visible
    ann_p = _phase(progress, 0.3, 0.8, 0.3)
    draw.text((W//2, 760), "pwd = where you are  ·  ls = what is here",
              font=_f(40, True), fill=_col(T["accent2"], ann_p), anchor="mm")

    _progress_bar(draw, progress, T)
    return img


def draw_project_overview(progress, style="auto", deliverable="",
                           title="What you will build today", visual=None):
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    visual = visual or {}
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, ac2 = T["accent"], T["accent2"]

    # Folder box – always visible
    bx, by, bw, bh = 200, 200, 1200, 380
    box_p = _phase(progress, 0.0, 0.2, 0.3)
    _card(draw, bx, by, bw, bh, _col(T["card"], box_p), 24,
          outline=_col(ac, box_p), ow=3)
    draw.rounded_rectangle([bx, by-30, bx+360, by+4], 10,
                           fill=_col(T["line"], box_p))
    project = str(visual.get("project") or "Project folder")
    draw.text((bx+180, by-14), project[:28], font=_f(32, True),
              fill=_col(ac, box_p), anchor="mm")

    # Prefer filenames the lesson actually names. If none are supplied,
    # label the objects generically instead of showing a stock web project.
    files = visual.get("files") or re.findall(
        r"\b[\w./-]+\.(?:html?|css|js|ts|py|json|md|txt|csv)\b",
        str(deliverable or ""), re.I)
    if isinstance(files, str):
        files = [line.strip() for line in files.splitlines() if line.strip()]
    files = [str(name) for name in files[:3]] or ["Lesson file"]
    colors = [ac, "#4fc3f7", ac2]
    # Stagger at most three lesson-authored file names.
    files = [("", name, colors[i % len(colors)]) for i, name in enumerate(files)]
    for fi, (icon, fname, fc) in enumerate(files):
        fx = bx+180+fi*380
        fy2 = by+60
        fp2 = _seq(progress, fi, 3, 0.3)
        _card(draw, fx-100, fy2, 200, 190, _col(T["card"], fp2*0.5), 14,
              outline=_col(T["line"], fp2), ow=2)
        if icon:
            _paste_icon(img, icon, fx, fy2+60, fc, 72)
        else:
            draw.text((fx, fy2+60), "FILE", font=_f(24, True),
                      fill=_col(fc, fp2), anchor="mm")
        draw.text((fx, fy2+150), fname, font=_f(28, True),
                  fill=_col(T["text"], fp2), anchor="mm")

    # Show a terminal only when the lesson supplies commands or output.
    term_p = _phase(progress, 0.4, 0.8, 0.0)
    terminal = visual.get("terminal") or visual.get("commands") or []
    if isinstance(terminal, str):
        terminal = terminal.splitlines()
    if terminal and term_p > 0.05:
        tx, ty, tw, th = 200, 620, 1200, 190
        draw.rounded_rectangle([tx, ty, tx+tw, ty+th], 16, fill=(10,20,34),
                               outline=_col(T["line"], term_p), width=2)
        draw.text((tx+16, ty+20), "TERMINAL", font=code_font(30),
                  fill=_col(ac, term_p))
        for i, line in enumerate(terminal[:3]):
            draw.text((tx+16, ty+62+i*42), str(line)[:90],
                      font=code_font(28), fill=_col(T["text"], term_p))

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
    _title(draw, f"Guided practice – step {step_num} of {total_steps}", T,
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

        # Step text – always readable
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

    has_failure_evidence = bool(str(symptom or "").strip())

    # Do not turn an empty fallback into a claim that a real failure occurred.
    ban_p = _phase(progress, 0.0, 0.2, 0.4)
    bx, by, bw, bh = 80, 150, W-160, 90
    _card(draw, bx, by, bw, bh, _col(red, 0.2), 16, outline=_col(red, ban_p), ow=4)
    draw.text((W//2, by+bh//2),
              ("⚠  REPRODUCE THE LESSON'S OBSERVED FAILURE"
               if has_failure_evidence else "NO SPECIFIC FAILURE WAS PROVIDED – CHECK THE EVIDENCE"),
              font=_f(32, True), fill=_col(red, ban_p), anchor="mm")

    # Symptom card – always visible
    sym_p = _phase(progress, 0.0, 0.3, 0.3)
    sx, sy2, sw, sh = 120, 275, W-240, 340
    _card(draw, sx, sy2, sw, sh, _col(T["card"], sym_p), 24,
          outline=_col(red, sym_p), ow=3)
    draw.text((sx+30, sy2+24),
              "Observed symptom" if has_failure_evidence else "Start with an observation",
              font=_f(34, True),
              fill=_col(red, sym_p))
    draw.line([(sx+30, sy2+70), (sx+sw-30, sy2+70)], fill=T["line"], width=2)
    if symptom:
        fitting_label(draw, symptom, W//2, sy2+100, sw-80,
                      _col(T["text"], sym_p), 40)
    else:
        draw.text((W//2, sy2+200), "Record what you can actually observe before diagnosing it.",
                  font=_f(40), fill=_col(T["text"], sym_p), anchor="mm")

    # Rule
    rule_p = _phase(progress, 0.3, 0.7, 0.3)
    draw.text((120, 650),
              ("Rule: reproduce the same symptom before changing anything."
               if has_failure_evidence else "Rule: do not call it a failure until evidence shows a mismatch."),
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
                        title="Debugging: inspect evidence", visual=None):
    """Show the lesson's evidence when supplied; otherwise teach a neutral check."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    visual = visual or {}
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac = T["accent"]
    panel = (10, 20, 34)
    left_x, top, left_w, height = 80, 170, 820, 570
    right_x, right_w = 940, 900
    panel_p = _phase(progress, 0.0, 0.35, 0.3)
    _card(draw, left_x, top, left_w, height, panel, 18,
          outline=_col(T["line"], panel_p), ow=2)
    draw.text((left_x+28, top+24), "Evidence from this lesson",
              font=_f(32, True), fill=_col(T["muted"], panel_p))
    draw.line([(left_x+24, top+68), (left_x+left_w-24, top+68)],
              fill=T["line"], width=1)
    code = (visual.get("error_code") or visual.get("source_code")
            or visual.get("code") or "")
    if isinstance(code, (list, tuple)):
        code = "\n".join(str(line) for line in code)
    if code:
        for i, line in enumerate(str(code).splitlines()[:9]):
            lp = _seq(progress, i, min(9, len(str(code).splitlines())), 0.25)
            draw.text((left_x+30, top+94+i*46), line[:52], font=code_font(27),
                      fill=_col(T["text"], lp))
    else:
        evidence = visual.get("evidence") or visual.get("panels") or []
        if isinstance(evidence, str):
            evidence = [evidence]
        evidence = [str(item).strip() for item in evidence if str(item).strip()]
        if not evidence:
            evidence = ["Expected result", "Observed result", "A detail you can verify"]
        for i, line in enumerate(evidence[:6]):
            lp = _seq(progress, i, min(6, len(evidence)), 0.25)
            fitting_label(draw, line, left_x+left_w//2, top+110+i*72,
                          left_w-56, _col(T["text"], lp), 30)

    right_p = _phase(progress, 0.12, 0.55, 0.3)
    _card(draw, right_x, top, right_w, height, _col(T["card"], right_p), 22,
          outline=_col(ac, right_p), ow=3)
    draw.text((right_x+36, top+30), "Before you decide what to change",
              font=_f(35, True), fill=_col(ac, right_p))
    prompts = [
        "What result did you expect?",
        "What did the example actually do?",
        "Which visible detail supports your explanation?",
        "Treat a possible cause as a hypothesis until a check confirms it.",
    ]
    for i, line in enumerate(prompts):
        lp = _seq(progress, i, len(prompts), 0.3)
        fitting_label(draw, line, right_x+right_w//2, top+118+i*94,
                      right_w-80, _col(T["text"], lp), 32)
    _progress_bar(draw, progress, T)
    return img


def draw_debug_fix(progress, style="auto", title="Debugging: fix and verify", visual=None):
    """Compare lesson-authored code when present; never invent a fix or a pass."""
    T = _theme(style)
    img = _bg(T)
    draw = ImageDraw.Draw(img)
    visual = visual or {}
    _title(draw, title, T, _phase(progress, 0, 0.1))
    ac, green = T["accent"], T["green"]
    before = visual.get("error_code") or visual.get("source_code") or ""
    after = visual.get("fix_code") or visual.get("corrected_code") or ""
    if isinstance(before, (list, tuple)):
        before = "\n".join(str(line) for line in before)
    if isinstance(after, (list, tuple)):
        after = "\n".join(str(line) for line in after)

    left_x, right_x, top, panel_w, panel_h = 80, 980, 180, 860, 520
    for x, label, color in ((left_x, "Before", T["red"]),
                            (right_x, "After", green)):
        phase = _phase(progress, 0.0 if x == left_x else 0.25, 0.5, 0.25)
        _card(draw, x, top, panel_w, panel_h, (10, 20, 34), 18,
              outline=_col(color, phase), ow=3)
        draw.text((x+28, top+24), label, font=_f(34, True),
                  fill=_col(color, phase))
        draw.line([(x+24, top+72), (x+panel_w-24, top+72)], fill=T["line"], width=1)
        content = before if x == left_x else after
        if content:
            for i, line in enumerate(str(content).splitlines()[:8]):
                lp = _seq(progress, i, min(8, len(str(content).splitlines())), 0.25)
                draw.text((x+28, top+100+i*44), line[:54], font=code_font(26),
                          fill=_col(T["text"], lp))
        else:
            note = ("No before-version was supplied by this lesson." if x == left_x
                    else "No corrected version was supplied by this lesson.")
            fitting_label(draw, note, x+panel_w//2, top+220, panel_w-70,
                          _col(T["muted"], phase), 32)

    prompts = [
        "Make one evidence-based change, if a change is needed.",
        "Repeat the same check and compare expected with observed.",
        "Record the result; mark it successful only after you verify it.",
    ]
    for i, line in enumerate(prompts):
        phase = _seq(progress, i, len(prompts), 0.3)
        fitting_label(draw, line, W//2, 770+i*64, W-220,
                      _col(T["text"], phase), 30)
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
        # All cards start at 30% opacity – stagger to full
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

    # Task card – always visible
    task_p = _phase(progress, 0.0, 0.25, 0.3)
    _card(draw, 80, 160, W-160, 260, _col(T["card"], task_p), 24,
          outline=_col(ac, task_p), ow=3)
    draw.text((120, 192), "Your task", font=_f(38, True), fill=_col(ac, task_p))
    draw.line([(120, 240), (W-120, 240)], fill=T["line"], width=2)
    if deliverable:
        fitting_label(draw, deliverable, W//2, 268, W-280,
                      _col(T["text"], task_p), 44)

    # Conditions
    conditions = visual.get("_conditions") or [
        "Use the success criteria stated in this lesson.",
        "Show the result you actually observed.",
        "Explain the evidence for your decision.",
    ]
    for ci, cond in enumerate(conditions[:5]):
        cp2 = _seq(progress, ci, 5, 0.3)
        cy2 = 460+ci*72
        draw.rounded_rectangle([100, cy2, 148, cy2+44], 8,
                               fill=_col(ac2, 0.1), outline=_col(ac2, cp2*0.5), width=2)
        draw.text((124, cy2+22), "☐", font=_f(26), fill=_col(ac2, cp2), anchor="mm")
        draw.text((168, cy2+22), cond[:90], font=_f(34),
                  fill=_col(T["text"], cp2), anchor="lm")

    # Starter + rule – visible from 0.4
    rule_p = _phase(progress, 0.4, 0.8, 0.2)
    starter = str(visual.get("starter_asset") or "").strip()
    solution = str(visual.get("solution_asset") or "").strip()
    if starter:
        _card(draw, 80, 850, W//2-20, 110, _col(ac, 0.1), 16)
        draw.text((W//4, 905), f"📁  Starter: {starter}", font=_f(34),
                  fill=_col(T["muted"], rule_p), anchor="mm")
    if solution or visual.get("attempt_before_solution"):
        _card(draw, W//2+20, 850, W//2-100, 110, _col(grn, 0.12), 16)
        label = f"Review solution: {solution}" if solution else "Attempt before viewing the solution"
        draw.text((W*3//4, 905), f"🔒  {label}",
                  font=_f(30, True), fill=_col(grn, rule_p), anchor="mm")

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


def diagram_for_concept(concept_name, progress, style="auto", visual=None):
    key = concept_name.lower().strip()
    fn = CONCEPT_DIAGRAMS.get(key)
    if not fn:
        return None
    if fn in {draw_browser_server, draw_vscode_interface, draw_folder_tree, draw_pwd_ls}:
        return fn(progress, style, concept_name, visual or {})
    return fn(progress, style, concept_name)


def diagram_for_role(role, scene_data, progress, style="auto"):
    title = scene_data.get("title", "")
    visual = scene_data.get("visual", {})
    if role == "hook":
        return draw_project_overview(progress, style,
                                     visual.get("deliverable", ""), title, visual)
    if role == "orientation":
        return draw_lesson_route(progress, style, title)
    if role == "explain":
        return diagram_for_concept(title, progress, style, visual)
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
            return draw_debug_evidence(progress, style, title, visual)
        if "fix" in t or "verify" in t:
            return draw_debug_fix(progress, style, title, visual)
    if role == "recap":
        deliverable = visual.get("panels", [""])[0] if visual.get("panels") else ""
        return draw_recap_task(progress, style, title, deliverable, visual)
    return None
