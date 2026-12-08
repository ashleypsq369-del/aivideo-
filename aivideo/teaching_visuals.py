"""Illustrated teaching scenes rendered from trusted diagram primitives."""
from functools import lru_cache
import math

from PIL import Image, ImageDraw, ImageFont

from .slides import _font, _wrap

INK = "#182c2b"
MUTED = "#48635c"
PALETTE = {
    "farm": ("#f1f4e8", "#e0ead7", "#29684f"),
    "analogy": ("#f8efe5", "#f3dabe", "#98412e"),
    "recall": ("#edf0f8", "#e0e7fa", "#3a51a0"),
    "sequence": ("#eaf3f5", "#d4e8ec", "#225877"),
}
W, H = 1920, 1080


@lru_cache(maxsize=32)
def font(size, bold=False):
    return _font(size, bold=bold)


def label(draw, x, y, value, size=42, color=INK, bold=False, anchor="lt"):
    draw.text((x, y), value, font=font(size, bold), fill=color, anchor=anchor)


def arrow(draw, start, end, color, progress=1):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy) * progress
    if length < 4:
        return
    x, y = start[0] + dx * progress, start[1] + dy * progress
    angle = math.atan2(dy, dx)
    draw.line([start, (x, y)], fill=color, width=12)
    head = min(33, length)
    draw.polygon([(x, y), (x - head * math.cos(angle - 0.45), y - head * math.sin(angle - 0.45)),
                  (x - head * math.cos(angle + 0.45), y - head * math.sin(angle + 0.45))],
                 fill=color)


def farm(draw, phase, progress, answer_fraction):
    draw.rounded_rectangle((108, 260, 1812, 900), 36, fill="#dcead9")
    draw.rectangle((108, 485, 1812, 880), fill="#b47c54")
    draw.rectangle((108, 653, 1812, 880), fill="#855638")
    draw.line((108, 485, 1812, 485), fill="#4d7042", width=10)
    for i in range(85):
        x = 130 + (i * 137) % 1650
        y = 510 + (i * 67) % 352
        draw.ellipse((x, y, x + 11, y + 6), fill="#cca17b" if y < 650 else "#aa7655")

    lift = round(190 * min(1, progress * 1.6)) if phase in ("lift", "separate") else 0
    cy = 523 - lift
    draw.line((990, cy + 26, 990, cy - 162), fill="#285c39", width=16)
    for x, y in ((890, -144), (996, -165), (1051, -137)):
        draw.ellipse((x, cy + y, x + 100, cy + y + 34), fill="#407e49")
    for dx, dy in ((-86, 34), (-135, 65), (-48, 83), (25, 65), (84, 35)):
        draw.line((988, cy + 22, 988 + dx, cy + dy + 38), fill="#694327", width=13)
        draw.ellipse((955 + dx, cy + dy, 1045 + dx, cy + dy + 102),
                     fill="#e6b076", outline="#68432d", width=5)

    if phase == "roots":
        arrow(draw, (1370, 555), (1104, 572), "#fef6df", min(1, progress * 2))
        label(draw, 1392, 535, "Root cluster", color="#fff9ec", bold=True)
    elif phase == "recall":
        for y, text in ((590, "A"), (760, "B")):
            color = "#dfead7" if progress >= answer_fraction and text == "B" else "#fbe5cb"
            arrow(draw, (610, y), (790, y), color)
            label(draw, 543, y, text, 44, color, True, "mm")
        if progress >= answer_fraction:
            label(draw, 1200, 748, "Below the roots", color="#fff9ec", bold=True)
    else:
        x = 405 + round(385 * min(1, progress * 1.7)) if phase == "loosen" else 790
        y = 760 - lift
        draw.polygon([(x - 185, y + 25), (x + 260, y + 4), (x + 112, y + 53),
                      (x - 154, y + 64)], fill="#f0d787", outline="#493d2c", width=5)
        if phase == "loosen":
            arrow(draw, (260, 753), (x - 170, 753), "#fff2bd")
            label(draw, 1210, 750, "Blade path", color="#fff9ec", bold=True)
        else:
            arrow(draw, (1210, 708), (1210, 428), "#fff2bd", min(1, progress * 1.7))
            label(draw, 1248, 450, "Lift", color=INK, bold=True)
        if phase == "separate":
            for i in range(18):
                x = 738 + i * 27
                y = 605 + round((i * 23 + progress * 190) % 134)
                draw.ellipse((x, y, x + 13, y + 10), fill="#ebc18f")
    label(draw, 135, 420, "SOIL SURFACE", 29, MUTED, True)


def fitting_label(draw, value, x, y, width, color, size=43):
    for chosen in range(size, min(size, 28) - 1, -2):
        lines = _wrap(draw, value, font(chosen, True), width)
        if len(lines) <= 3 and all(draw.textlength(line, font=font(chosen, True)) <= width for line in lines):
            for index, line in enumerate(lines):
                label(draw, x, y + index * (chosen + 6), line, chosen, color, True, "mt")
            return
    raise ValueError("Teaching label exceeds its diagram bounds")


def draw_icon(draw, name, x, y, accent):
    """Draw an original schematic symbol in a 180-pixel square."""
    b = (x - 82, y - 82, x + 82, y + 82)
    if name in ("sun", "light", "circle"):
        draw.ellipse((x - 48, y - 48, x + 48, y + 48), fill=accent)
        if name != "circle":
            for n in range(8):
                a = n * math.pi / 4
                draw.line([(x + r * math.cos(a), y + r * math.sin(a)) for r in (62, 82)],
                          fill=accent, width=9)
    elif name == "water":
        draw.polygon([(x, y - 85), (x - 55, y + 18), (x + 55, y + 18)], fill=accent)
        draw.ellipse((x - 55, y - 22, x + 55, y + 86), fill=accent)
    elif name == "cloud":
        for dx, dy, r in ((-46, 18, 43), (0, -15, 58), (49, 17, 41)):
            draw.ellipse((x + dx - r, y + dy - r, x + dx + r, y + dy + r), fill=accent)
    elif name in ("plant", "person"):
        draw.line((x, y + 72, x, y - 23), fill=accent, width=17)
        if name == "person":
            draw.ellipse((x - 30, y - 83, x + 30, y - 23), fill=accent)
            draw.line((x - 56, y + 11, x + 56, y + 11), fill=accent, width=15)
        else:
            for dx in (-55, 5):
                draw.ellipse((x + dx, y - 64, x + dx + 52, y - 18), fill=accent)
    elif name == "clock":
        draw.ellipse(b, outline=accent, width=10)
        draw.line((x, y - 49, x, y, x + 41, y + 21), fill=accent, width=10)
    elif name == "arrow":
        arrow(draw, (x - 82, y), (x + 82, y), accent)
    elif name == "book":
        for dx in (-84, 3):
            draw.rounded_rectangle((x + dx, y - 59, x + dx + 80, y + 63),
                                   10, outline=accent, width=9)
    else:
        draw.rounded_rectangle((x - 85, y - 54, x + 85, y + 57), 14, outline=accent, width=11)
        if name == "machine":
            for dx in (-49, 49):
                draw.ellipse((x + dx - 21, y + 38, x + dx + 21, y + 80), fill=accent)
        elif name == "building":
            draw.polygon([(x - 85, y - 52), (x, y - 96), (x + 85, y - 52)], fill=accent)
            draw.rectangle((x - 19, y + 11, x + 19, y + 57), fill=accent)


@lru_cache(maxsize=32)
@lru_cache(maxsize=64)
def code_font(size):
    for name in ("consola.ttf", "DejaVuSansMono.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return font(size)


@lru_cache(maxsize=16)
def browser_capture(path):
    from PIL import ImageOps

    with Image.open(path) as capture:
        rgb = capture.convert("RGB")
        if all(high-low < 3 for low,high in rgb.getextrema()):
            return None
        return ImageOps.contain(rgb,(745,154),Image.Resampling.LANCZOS)


def render_demo(title, panels, progress, spec=None, style="auto"):
    from .composition import composition_surface, icon_mask

    image, ink = composition_surface(spec or {}, style)
    draw = ImageDraw.Draw(image)
    fitting_label(draw, title, W // 2, 110, 1650, ink, 76)
    spec = spec or {}
    if spec.get("document_tree"):
        lines = panels[0].splitlines()
        visible = min(len(lines),1+int(progress*(len(lines)+1)))
        for index,line in enumerate(lines[:visible]):
            color = "#ffd29c" if index == visible-1 else ink
            draw.text((135,302+index*92),line,font=code_font(42),fill=color)
        nodes = [(1275,320,"html"),(1065,550,"head"),(1490,550,"body")]
        for index,(x,y,value) in enumerate(nodes[:max(0,min(3,visible-1))]):
            if index:
                arrow(draw,(1275,425),(x,y-10),"#81e5d2")
            draw.rounded_rectangle((x-115,y,x+115,y+100),20,fill="#23455d")
            fitting_label(draw,value,x,y+23,205,"#fff",50)
        fitting_label(draw,"DOCTYPE requests standards mode",960,865,1600,ink,43)
        return image
    if spec.get("trace_path"):
        stops = ("about/index.html", "../  →  site/", "images/", "team.jpg")
        cues = spec.get("reveal_fractions")
        current = min(3,sum(progress>=cue for cue in cues)) if cues else min(3,int(progress*4))
        for index, stop in enumerate(stops):
            x = 75 + index*450
            draw.rounded_rectangle((x,430,x+390,600),24,fill="#246c70" if index==current else "#233a55")
            fitting_label(draw,stop,x+195,487,355,"#ffffff",40)
            if index and index<=current:
                arrow(draw,(x-55,515),(x-8,515),"#81e5d2")
            symbol = icon_mask(("devicon/html5","tabler/folder","tabler/folder","tabler/photo")[index])
            if symbol is not None:
                image.paste(ink,(x+165,345),symbol.resize((60,60)))
        fitting_label(draw,"../images/team.jpg",960,260,1450,ink,56)
        fitting_label(draw,("Start at the About page","Go up one folder","Open the images folder","Load the image")[current],
                      960,725,1500,ink,46)
        return image
    headings = spec.get("panel_headings", ("Example", "Result"))
    symbols = spec.get("panel_symbols", ())
    if len(symbols) == 2:
        for index, symbol in enumerate(symbols):
            if index == 1 and progress < .25:
                continue
            mask = icon_mask(symbol)
            if mask is not None:
                frame_x = 85+index*905
                image.paste(ink, (frame_x+398,194), mask.resize((48,48)))
        if progress >= .25:
            arrow(draw,(936,585),(983,585),"#81e5d2",min(1,(progress-.25)*6))
    for column, (heading, panel) in enumerate(zip(headings, panels)):
        x = 85 + column * 905
        draw.rounded_rectangle((x, 280, x + 845, 885), 28, fill="#1a2942")
        label(draw, x + 45, 335, heading, 42, "#81e5d2" if column == 0 else "#f8c582", True)
        draw.line((x + 45, 403, x + 795, 403), fill="#465973", width=3)
        capture = spec.get("browser_capture") if column else None
        if spec.get("repaired_panels") and progress >= .70:
            panel = spec["repaired_panels"][column]
            if capture:
                capture = spec["browser_repaired"]
        if capture:
            screenshot = browser_capture(capture)
            if screenshot is not None:
                image.paste(screenshot,(x+45,710))
        lines = panel.splitlines()
        if spec.get("min_code_px"):
            import textwrap
            size = spec["min_code_px"]
            capacity = int(745 / draw.textlength("M", font=code_font(size)))
            lines = [segment for original in lines for segment in
                     (textwrap.wrap(original.expandtabs(4), width=capacity, replace_whitespace=False,
                                    drop_whitespace=False, break_on_hyphens=False) or [""])]
        else:
            size = min(39, 1200 // max(1, *(len(line) for line in lines)))
        reveal = progress
        if spec.get("template"):
            start = (spec.get("reveal_fractions") or [.42])[0]
            reveal = max(0, (progress - start) / max(.01, 1 - start))
        visible = len(lines) if column == 0 else min(len(lines), int(reveal * (len(lines) + 2)))
        if column and spec.get("template") and progress >= start:
            visible = min(len(lines), 1 + int(reveal * len(lines)))
        highlight = min(visible - 1, int(progress * len(lines)))
        if spec.get("highlight_lines"):
            highlight = spec["highlight_lines"][column]
        first = 0
        if spec.get("min_code_px") and len(lines)>8:
            page = min((len(lines)-1)//8, int(progress*((len(lines)+7)//8))) if column==0 else max(0,visible-1)//8
            first = page*8
            label(draw,x+780,360,f"{page+1}/{(len(lines)+7)//8}",24,"#f3f7ff",anchor="rm")
        limit = 5 if capture else 8
        for index, line in enumerate(lines[first:min(visible,first+limit) if spec.get("min_code_px") else visible]):
            y = 456 + index * 49
            if index+first == highlight and line.strip():
                draw.rounded_rectangle((x + 30, y - 7, x + 815, y + 43), 10, fill="#29415d")
            draw.text((x + 45, y), line, font=code_font(size), fill="#f3f7ff")
    draw.rounded_rectangle((85, 972, 85 + max(4, int(1750 * progress)), 984), 6, fill="#81e5d2")
    return image


def save_visual_guide(previews, path):
    width, height, gutter = 960, 540, 24
    rows = (len(previews) + 1) // 2
    guide = Image.new("RGB", (width * 2 + gutter * 3, height * rows + gutter * (rows + 1)), "#101b30")
    for index, preview in enumerate(previews):
        with Image.open(preview) as image:
            tile = image.convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
        guide.paste(tile, (gutter + (index % 2) * (width + gutter), gutter + (index // 2) * (height + gutter)))
    guide.save(path)


def draw_iteration(scene, progress, style):
    from .composition import composition_surface
    frame, ink = composition_surface(scene.visual, style)
    draw = ImageDraw.Draw(frame)
    values = scene.visual["values"]
    active = min(len(values), int(progress * (len(values)+1)))
    fitting_label(draw, scene.title, 960, 92, 1650, ink, 68)
    fitting_label(draw, "Collection", 505, 245, 750, ink, 43)
    fitting_label(draw, "Console output", 1415, 245, 750, ink, 43)
    for i, value in enumerate(values):
        y = 355 + i * min(115, 510 // len(values))
        draw.rounded_rectangle((300,y,710,y+70), 13, fill="#246c70" if active==i else "#24384d")
        fitting_label(draw, value, 505, y+14, 390, "#ffffff", 38)
        if i < active:
            fitting_label(draw, value, 1415, y+14, 600, ink, 38)
    fitting_label(draw, "Loop complete" if active == len(values) else f"Pass {active+1} of {len(values)}",
                  960, 902, 1450, ink, 43)
    return frame


def draw_line_chart(draw, spec, progress, panel, accent):
    values = [float(item.rsplit("|", 1)[1]) for item in spec["labels"]]
    years = spec["years"]
    top, base, left, right = 325, 795, 230, 1680
    maximum = max(1, *values)
    span = years[-1] - years[0]
    points = [(left + (right - left) * (year - years[0]) / span,
               base - (base - top) * value / maximum)
              for year, value in zip(years, values)]
    for tick in range(5):
        y = base - (base - top) * tick / 4
        draw.line((left, y, right, y), fill=panel, width=3)
        label(draw, left - 18, y, f"{maximum * tick / 4:.4g}", 28, MUTED, anchor="rm")
    unit = spec.get("unit")
    if unit:
        label(draw, left, top - 62, unit, 31, MUTED)
    draw.line((left, top, left, base, right, base), fill=INK, width=4)
    reveal = min(1, max(0, progress) * 1.45)
    for index, ((x, y), year, value) in enumerate(zip(points, years, values)):
        label(draw, x, base + 43 + 39 * (index % 2), str(year), 25, MUTED, anchor="mt")
        threshold = (year - years[0]) / span
        if reveal >= threshold:
            draw.ellipse((x - 10, y - 10, x + 10, y + 10), fill=accent)
            label(draw, x, y - 22, f"{value:g}", 28, accent, True, "mb")
        if index == len(points) - 1 or reveal <= threshold:
            continue
        nx, ny = points[index + 1]
        segment = min(1, (reveal - threshold) / ((years[index + 1] - year) / span))
        draw.line((x, y, x + (nx - x) * segment, y + (ny - y) * segment),
                  fill=accent, width=9)


def draw_pictograph(draw, spec, progress, panel, accent):
    filled, total = spec["filled"], spec["total"]
    columns = min(10, total)
    rows = math.ceil(total / columns)
    gap = min(142, 640 // max(1, rows))
    visible = min(filled, math.floor(filled * min(1, max(0, progress) * 1.5)))
    for index in range(total):
        row, column = divmod(index, columns)
        row_length = min(columns, total - row * columns)
        x = W / 2 + (column - (row_length - 1) / 2) * gap
        y = 488 + (row - (rows - 1) / 2) * gap
        color = accent if index < visible else panel
        draw.rounded_rectangle((x - 45, y - 45, x + 45, y + 45), 22,
                               fill=color, outline=accent, width=3)
    label(draw, W // 2, 817, f"{visible} of {total}", 62, accent, True, "mm")
    fitting_label(draw, spec["caption"], W // 2, 893, 1500, INK, 38)


def draw_exploded_stack(draw, spec, progress, panel, accent):
    names = spec["labels"]
    spread = 1 - (1 - min(1, progress * 1.6)) ** 3
    separation = (min(119, 360 / (len(names) - 1)) - 19) * spread + 19
    for index in reversed(range(len(names))):
        y = 545 + (index - (len(names) - 1) / 2) * separation
        left, center, right = (398, y), (750, y + 110), (1102, y)
        top = (750, y - 110)
        draw.polygon((left, center, (750, y + 132), (398, y + 22)), fill=accent)
        draw.polygon((center, right, (1102, y + 22), (750, y + 132)), fill=MUTED)
        draw.polygon((left, top, right, center), fill=panel, outline=accent, width=4)
        if spread >= .8:
            draw.line((1102, y, 1250, y), fill=accent, width=3)
            label(draw, 1272, y, names[index], 27, INK, True, "lm")
    label(draw, W // 2, 894, "Layers shown from top to bottom", 34, MUTED, anchor="mt")


def draw_css_lesson(scene, progress, style):
    from .composition import composition_surface, icon_mask

    spec = scene.visual
    frame, ink = composition_surface(spec, style)
    draw = ImageDraw.Draw(frame)
    concept = spec["css_preview"]
    changed = progress >= .55
    mint = "#81e5d2"
    fitting_label(draw, scene.title, 960, 86, 1700, ink, 66)
    for x, name, caption in ((85,"code-xml","Stylesheet rule"),(1055,"panels-top-left","Browser preview")):
        mask = icon_mask(name)
        if mask:
            frame.paste(mint,(x,233),mask.resize((48,48)))
        label(draw,x+64,240,caption,39,ink,True)
    draw.rounded_rectangle((85,310,865,804),26,fill="#172a41")
    lines = spec["teaching_code"].splitlines()
    active = min(len(lines)-1,int(progress*len(lines)))
    for index, line in enumerate(lines):
        size = min(35, int(700/max(1,len(line))/.62))
        y = 362+index*65
        if index == active:
            draw.rounded_rectangle((104,y-8,845,y+47),10,fill="#304e66")
        draw.text((122,y),line,font=code_font(size),fill="#eef6ff")
    arrow(draw,(880,515),(1025,515),mint,min(1,progress*2))
    draw.rounded_rectangle((1055,310,1835,804),26,fill="#f6f8f6")
    draw.rounded_rectangle((1055,310,1835,385),26,fill="#314658")
    label(draw,1110,334,"index.html",31,"#fff",True)
    if concept == "spacing and typography":
        left = 1230 if changed else 1105
        width = 420 if changed else 675
        label(draw,left,440,"Home     Projects     Contact" if changed else "Home Projects Contact",30,"#22526b",True)
        for index, fraction in enumerate((1,.91,.96,.55)):
            y = 555+index*(42 if changed else 27)
            draw.rounded_rectangle((left,y,left+width*fraction,y+13),6,fill="#597488")
    else:
        ordinary = "#5b2472" if changed and concept=="cascade" else "#24366a"
        urgent = "#087666" if changed else "#24366a"
        if changed and concept=="properties and values":
            urgent = "#5b2472"
        label(draw,1115,485,"Office opens at nine.",43,ordinary)
        label(draw,1115,592,"Registration closes Friday.",43,urgent,True)
        if changed:
            label(draw,1117,689,"Style applied",30,"#075943",True)
    fitting_label(draw,spec["labels"][int(changed)],960,919,1700,ink,42)
    return frame


def render_teaching_frame(scene, progress, style="auto"):
    frame = render_teaching_layers(scene,progress,style)
    terms = scene.visual.get("term_cards", [])
    if not terms:
        return frame
    from .composition import composition_surface

    cues = scene.visual.get("term_reveal_fractions") or [i/(len(terms)+1) for i in range(1,len(terms)+1)]
    active = sum(progress>=cue for cue in cues)
    out,_ = composition_surface(scene.visual,style)
    out.paste(frame.resize((1664,936),Image.Resampling.BILINEAR),(128,0))
    if active:
        card = terms[min(active,len(terms))-1]
        draw = ImageDraw.Draw(out)
        draw.rounded_rectangle((146,944,1774,1053),20,fill="#173a4a")
        fitting_label(draw,card["term"]+"  ·  "+card["definition"],960,976,1540,"#eefaff",35)
    return out


def render_teaching_layers(scene, progress, style="auto"):
    hero = render_hero_frame(scene, progress, style)
    evidence = scene.visual.get("evidence_panel")
    if not evidence:
        return hero
    from .composition import composition_surface

    frame, ink = composition_surface(scene.visual,style)
    draw = ImageDraw.Draw(frame)
    frame.paste(hero.resize((1232,693),Image.Resampling.BILINEAR),(45,194))
    draw.rounded_rectangle((1315,194,1875,885),26,fill="#edf5f2")
    label(draw,1355,231,evidence["origin"],32,"#21594e",True)
    evidence_font = font(34)
    lines = _wrap(draw,evidence["text"],evidence_font,480)
    for index,line in enumerate(lines[:9]):
        label(draw,1355,300+index*44,line,34,"#183642")
    phrases = scene.visual["guide_phrases"]
    cues = scene.visual.get("guide_reveal_fractions") or [i/(len(phrases)+1) for i in range(1,len(phrases)+1)]
    active = sum(progress>=cue for cue in cues)
    if active:
        draw.rounded_rectangle((424,924,1496,1010),24,fill="#1d4d52")
        phrase = phrases[min(active,len(phrases))-1]
        fitting_label(draw,phrase,960,943,1010,"#fff",36)
        arrow(draw,(365,966),(409,966),"#88ddce",min(1,progress*4))
    else:
        label(draw,960,953,"Follow the highlighted narration",33,ink,False,"mt")
    return frame


def render_hero_frame(scene, progress, style="auto"):
    # ── New rich visual renderers (scene_visuals.py) ──────────────────────────
    # Try the manuscript-aware illustrated renderer first. If it returns None,
    # fall through to the existing type-specific renderers below.
    try:
        from .scene_visuals import draw_scene_visual
        result = draw_scene_visual(scene, progress, style)
        if result is not None:
            return result
    except Exception:
        pass  # Never let visual upgrades break existing renders

    spec = scene.visual
    # Scenes driven by desktop_steps are rendered by lesson_studio.html at
    # video time. For the static preview thumbnail, generate a simple dark
    # desktop-chrome placeholder so it's clear it's a live-rendered scene.
    if not spec.get("type") and spec.get("desktop_steps"):
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGB", (1280, 720), (15, 20, 30))
        draw = ImageDraw.Draw(img)
        # Title bar
        draw.rectangle([0, 0, 1280, 36], fill=(30, 35, 48))
        draw.text((12, 8), scene.title or "Scene", fill=(200, 210, 230),
                  font=ImageFont.load_default())
        # Desktop chrome hint
        draw.rectangle([80, 50, 1180, 580], fill=(22, 28, 42), outline=(50, 60, 80))
        draw.text((90, 56), "LESSON", fill=(90, 110, 160), font=ImageFont.load_default())
        return img
    kind = spec.get("type", "sequence")
    addresses = spec.get("labels", [])
    if kind == "comparison" and len(addresses) == 2 and any(str(v).startswith("file:///") for v in addresses) and any(str(v).startswith(("http://", "https://")) for v in addresses):
        from .technical_visuals import board_background
        frame = board_background(False).copy()
        draw = ImageDraw.Draw(frame)
        split = (spec.get("reveal_fractions") or [0, .42])[-1]
        split = min(.95, max(.05, split))
        hosted = progress >= split
        phase = (progress-split)/(1-split) if hosted else progress/split
        accent = "#ffbf75" if hosted else "#73e3ce"
        fitting_label(draw, scene.title, 960, 92, 1650, "#eff9ff", 65)
        draw.rounded_rectangle((125,335,800,740),24,fill="#ecf5f5")
        draw.rectangle((145,365,780,432),fill="#d0e1e6")
        address = next(v for v in addresses if v.startswith(("http://","https://") if hosted else "file:///"))
        label(draw,174,378,address,34,"#203e50")
        label(draw,180,524,"index.html",58,"#17384a",True)
        draw.line((180,635,595,635),fill="#8ab1b5",width=8)
        if hosted:
            for y in (400,494,588):
                draw.rounded_rectangle((1370,y,1740,y+74),12,fill="#315168",outline=accent,width=3)
                draw.ellipse((1400,y+26,1420,y+46),fill=accent)
            caption = "Server"
        else:
            draw.polygon([(1370,460),(1370,400),(1490,400),(1525,440),(1740,440),(1740,650),(1370,650)],fill="#ecb15c")
            label(draw,1410,520,"index.html",40,"#37291d",True)
            caption = "Local folder"
        fitting_label(draw,caption,1550,720,510,"#eefaff",42)
        arrow(draw,(825,480),(1340,480),accent)
        arrow(draw,(1340,610),(825,610),accent)
        fitting_label(draw,"Request" if hosted else "Read file",1080,410,410,accent,34)
        fitting_label(draw,"HTML response" if hosted else "HTML contents",1080,650,430,accent,34)
        outward = phase < .5
        x = round(825+515*(phase*2 if outward else (1-phase)*2))
        y = 480 if outward else 610
        draw.ellipse((x-13,y-13,x+13,y+13),fill="white")
        return frame
    if kind == "recall" and spec.get("css_cascade_preview"):
        from .technical_visuals import board_background
        frame = board_background(False).copy()
        draw = ImageDraw.Draw(frame)
        revealed = progress >= spec.get("answer_fraction", .6)
        edited = progress >= min(.16, spec.get("answer_fraction", .6))
        fitting_label(draw, scene.title, 960, 94, 1660, "#f0f8ff", 64)
        label(draw, 160, 300, "style.css", 40, "#78dfcc", True)
        draw.text((160, 438), "p { color: " + ("purple" if edited else "navy") + "; }", font=code_font(42), fill="#fff3cf")
        draw.text((160, 556), ".urgent { color: teal; }", font=code_font(42), fill="#94eee1")
        draw.rounded_rectangle((950,270,1770,765),24,fill="#f9f7ef")
        label(draw, 1010, 318, "Project updates", 50, "#182e40", True)
        draw.line((1010,415,1700,415), fill="#bccbcf", width=3)
        label(draw, 1010, 470, "The draft is ready.", 47, "purple" if revealed else "navy")
        label(draw, 1010, 593, "Urgent: check the deadline.", 44, "teal")
        fitting_label(draw, "The class selector keeps the urgent paragraph teal." if revealed else "On reload, which paragraph will change?", 960, 870, 1660, "#e9f5ff", 45)
        return frame
    if kind == "foundation_workspace":
        from .foundation_workspace import draw_foundation_workspace

        return draw_foundation_workspace(scene, progress, style)
    if kind == "code_workbench":
        from .code_workbench import draw_code_workbench

        return draw_code_workbench(scene, progress, style)
    if kind == "click_counter":
        from .event_visual import draw_click_counter

        return draw_click_counter(scene, progress, style)
    if kind in ("html_anatomy", "html_semantics", "html_tree"):
        from .html_structure_visual import draw_html_structure

        return draw_html_structure(scene, progress, style)
    if kind == "console_trace":
        from .javascript_workshop import draw_console_trace

        return draw_console_trace(scene, progress, style)
    if kind == "javascript_workbench":
        from .javascript_workshop import draw_javascript_workbench

        return draw_javascript_workbench(scene,progress,style)
    if kind in ("browser_navigation","browser_title_demo"):
        from .html_workshop import draw_browser_lesson

        return draw_browser_lesson(scene,progress,style)
    if kind == "technical_workflow":
        from .technical_visuals import draw_technical_workflow

        return draw_technical_workflow(scene,progress,style)
    if kind == "straight_line_graph":
        from .graph_lesson import draw_straight_line

        return draw_straight_line(scene,progress,style)
    if kind == "triangle_area":
        from .geometry_lesson import draw_triangle_area

        return draw_triangle_area(scene,progress,style)
    if kind == "linear_equation":
        from .equation_lesson import draw_equation

        return draw_equation(scene,progress,style)
    if kind == "vector_addition":
        from .vector_lesson import draw_vector_addition

        return draw_vector_addition(scene,progress,style)
    if kind == "layered_explainer":
        from .composition import composition_surface, icon_mask

        frame, ink = composition_surface(spec, style)
        draw = ImageDraw.Draw(frame)
        intent, excerpt = spec["labels"]
        fitting_label(draw,scene.title,960,93,1690,ink,68)
        draw.rounded_rectangle((115,330,630,807),28,fill="#234455")
        symbol = icon_mask(spec["assets"][0])
        if symbol is not None:
            frame.paste("#96e7d9",(277,430),symbol.resize((190,190)))
        else:
            draw_icon(draw,"book",372,515,"#96e7d9")
        fitting_label(draw,intent.replace("_"," ").title(),372,655,455,"#fff",42)
        draw.rounded_rectangle((815,330,1805,807),28,fill="#eef5f2")
        evidence_origin = spec.get("evidence_origin", "Narration excerpt")
        label(draw,872,385,evidence_origin,34,"#24574e",True)
        fitting_label(draw,excerpt,1310,470,875,"#223d48",49)
        cues = spec.get("reveal_fractions") or [i/(len(spec["beat_phrases"])+1)
                                                for i in range(1,len(spec["beat_phrases"])+1)]
        beat = sum(progress >= cue for cue in cues)
        arrow(draw,(660,562),(795,562),"#96e7d9",min(1,progress*3))
        if beat:
            phrase = spec["beat_phrases"][min(beat,len(spec["beat_phrases"]))-1]
            fitting_label(draw,phrase,960,886,1630,ink,45)
        return frame
    if spec.get("tool_workflow"):
        from .composition import composition_surface
        frame, ink = composition_surface(spec, style)
        draw = ImageDraw.Draw(frame)
        tool = spec["tool_workflow"]
        fitting_label(draw,scene.title,960,90,1720,ink,68)
        draw.rounded_rectangle((120,250,1800,902),26,fill="#17283e")
        title = {"editor":"VS Code · editor walkthrough","terminal":"PowerShell · example session",
                 "network":"Browser DevTools · Network"}[tool]
        label(draw,164,282,title,44,"#ecf5ff",True)
        draw.line((154,354,1768,354),fill="#6b869c",width=3)
        if tool=="editor":
            draw.rectangle((152,380,590,843),fill="#213650")
            label(draw,182,408,"EXPLORER",34,"#81e5d2",True)
            labels = ["File → Open Folder","site/","index.html","style.css","script.js"]
            for index,value in enumerate(labels[:min(5,1+int(progress*6))]):
                label(draw,182,474+index*61,value,37,"#fff")
            label(draw,652,412,"index.html   ·   Editor tab",39,"#81e5d2",True)
            label(draw,652,530,"<h1>My site</h1>",42,"#f4c082")
            label(draw,652,770,"Terminal panel opens below the editor",35,"#c9d9eb")
        elif tool=="terminal":
            commands = (["PS> pwd","C:\\Users\\Learner\\site","PS> ls","index.html   style.css   script.js"]
                        if scene.title.startswith("Match") else
                        ["PS> mkdir site","PS> cd site","PS> New-Item index.html,style.css,script.js","PS> pwd",
                         "C:\\Users\\Learner\\site","PS> ls","index.html   style.css   script.js"])
            position=min(len(commands)-1,int(progress*len(commands)))
            for index,command in enumerate(commands[:position+1]):
                visible=command
                if index==position and command.startswith("PS>"):
                    fraction=progress*len(commands)-position
                    visible=command[:max(4,int(len(command)*fraction))]
                draw.text((180,394+index*62),visible,font=code_font(37),fill="#81e5d2" if command.startswith("PS>") else "#fff")
        else:
            fixed=progress>=.62
            label(draw,180,414,"Name",39,"#81e5d2",True)
            label(draw,1030,414,"Result",39,"#81e5d2",True)
            label(draw,180,515,"index.html",43,"#fff")
            label(draw,1030,515,"Loaded",43,"#fff")
            label(draw,180,646,"style.css" if fixed else "styles.css",43,"#fff")
            label(draw,1030,646,"Loaded · heading turns teal" if fixed else "File missing",43,
                  "#81e5d2" if fixed else "#ff9b99")
        return frame
    if spec.get("css_preview"):
        return draw_css_lesson(scene, progress, style)
    if kind == "image_path_repair":
        from .composition import composition_surface
        frame, ink = composition_surface(spec, style)
        draw = ImageDraw.Draw(frame)
        fixed = progress >= .68
        fitting_label(draw, scene.title, 960, 85, 1700, ink, 68)
        path = "../images/team.jpg" if fixed else "images/team.jpg"
        resolved = "/images/team.jpg" if fixed else "/about/images/team.jpg"
        fitting_label(draw, f'src="{path}"', 960, 236, 1700, ink, 48)
        draw.rounded_rectangle((150,365,1770,900),30,fill="#eef5f3")
        draw.rounded_rectangle((150,365,1770,458),26,fill="#253c50")
        label(draw,220,395,"Browser   /about/index.html",38,"#ffffff",True)
        label(draw,225,515,"About our team",57,"#1a3145",True)
        draw.rounded_rectangle((216,605,1165,825),16,fill="#deebe9")
        label(draw,246,621,"DevTools · Network",33,"#1a3145",True)
        label(draw,246,684,resolved,37,"#1a3145",True)
        label(draw,246,747,"Loaded" if fixed else "Failed · file missing",33,
              "#185746" if fixed else "#8a353e",True)
        if fixed:
            draw.rounded_rectangle((1230,506,1630,787),18,fill="#c3dfd6")
            for x,y,color in ((1325,610,"#277368"),(1535,610,"#315979"),(1430,575,"#a86134")):
                draw.ellipse((x-34,y-34,x+34,y+34),fill="#e2a788")
                draw.rounded_rectangle((x-62,y+39,x+62,y+138),30,fill=color)
        else:
            draw.rounded_rectangle((1230,506,1630,787),18,outline="#9a4449",width=5)
            draw.line((1350,573,1510,717),fill="#9a4449",width=10)
            draw.line((1510,573,1350,717),fill="#9a4449",width=10)
        fitting_label(draw,"Image loaded" if fixed else "Image missing",960,945,1600,ink,48)
        return frame
    if kind == "iteration_trace":
        return draw_iteration(scene, progress, style)
    if kind == "rule_diagram":
        from .conditional_lesson import draw_rule

        return draw_rule(scene, progress, style)
    if kind == "expression_trace":
        from .expression_visual import draw_expression

        return draw_expression(scene, progress, style)
    if kind == "mechanism":
        from .mechanisms import draw_mechanism

        return draw_mechanism(scene, progress, style)
    if kind == "metric_groups":
        from .metric_lesson import draw_metric_groups

        return draw_metric_groups(scene, progress, style)
    if kind == "grouped_pipeline":
        from .composition import draw_grouped_pipeline

        return draw_grouped_pipeline(scene.title, spec, progress, style)
    if kind in ("data_table", "sketch_collage"):
        from .composition import draw_collage, draw_table

        return (draw_table if kind == "data_table" else draw_collage)(scene.title, spec, progress, style)
    if kind == "demo":
        return render_demo(scene.title, spec["panels"], progress, spec, style)
    if kind == "water_landscape":
        from .cycle_visuals import render_water_landscape

        return render_water_landscape(scene, progress)
    if kind == "web_concept":
        from .web_visuals import render_web_visual

        return render_web_visual(scene.title, spec["concept"], progress)
    answer_fraction = spec.get("answer_fraction", 0.60)
    theme = "recall" if spec.get("phase") == "recall" else "farm" if kind == "cassava" else kind
    colors = {
        "before_after": ("#edf2ef", "#dce9e2", "#245748"),
        "bar_chart": ("#edf1fa", "#dce5f8", "#365890"),
        "line_chart": ("#edf1fa", "#c6d6ed", "#365890"),
        "pictograph": ("#eef6f1", "#d9e9df", "#29684f"),
        "country_map": ("#edf3f6", "#cfe3ea", "#25596b"),
        "exploded_stack": ("#edf3f6", "#cfe3ea", "#25596b"),
        "isometric_route": ("#edf3f6", "#cfe3ea", "#25596b"),
        "illustration": ("#f2eee1", "#eadfc5", "#82502c"),
        "timeline": ("#f4eee2", "#ead9b8", "#865121"),
        "cycle": ("#e8f2e7", "#cfe5ca", "#31693c"),
        "comparison": ("#f2ecfa", "#e5d5f2", "#63478b"),
        "mapping": PALETTE["analogy"],
        "worked_example": ("#ebeff8", "#d7e0f5", "#325284"),
        "cause_effect": ("#f8efe7", "#f2d9c7", "#92522c"),
    }
    background, panel, accent = PALETTE[theme] if theme in PALETTE else colors[theme]
    if style in ("whiteboard", "classic", "kawaii"):
        background, panel = {"whiteboard": ("#fbfaf4", "#eeebe0"),
                             "classic": ("#eff2f6", "#dce4ed"),
                             "kawaii": ("#fff0f5", "#f8ddec")}[style]
    tokens = spec.get("teacher_tokens") if style == "auto" else None
    ink, muted = INK, MUTED
    minimum, radius = 28, 25
    if tokens:
        background = tokens["background"]
        panel = background
        ink = muted = tokens["text"]
        from .qa.persona_checks import contrast_ratio

        accent = next((color for color in tokens["palette"] if contrast_ratio(color, background) >= 4.5), ink)
        minimum, radius = tokens["min_text_px"], tokens["corner_radius"]
    image = Image.new("RGB", (W, H), background)
    draw = ImageDraw.Draw(image)
    fitting_label(draw, scene.title, W // 2, 96, 1660, ink, 78)
    if spec.get("teaching_code"):
        for index, line in enumerate(spec["teaching_code"].splitlines()):
            label(draw, 140, 800+index*42, line, 31, ink)
    if kind == "sequence" and spec.get("sequence_symbols"):
        from .composition import icon_mask

        symbols = spec["sequence_symbols"]
        step = 1640 / len(symbols)
        centers = [int(140 + (index+.5)*step) for index in range(len(symbols))]
        cues = spec.get("guide_reveal_fractions") or [index/len(symbols) for index in range(len(symbols))]
        for index, (name, value, x) in enumerate(zip(symbols, spec["labels"], centers)):
            fraction = max(0, min(1, (progress-cues[index])*7))
            size = 120 + round(32*fraction)
            draw.ellipse((x-100,370,x+100,570),fill=panel)
            symbol = icon_mask(name)
            if symbol is not None:
                image.paste(accent,(x-size//2,470-size//2),symbol.resize((size,size)))
            if fraction:
                draw.arc((x-104,366,x+104,574),-90,-90+round(359*fraction),fill=accent,width=7)
            fitting_label(draw,value,x,628,int(step)-24,ink,max(minimum,42))
            if index and progress >= cues[index-1]:
                arrow(draw,(centers[index-1]+111,470),(x-111,470),accent,
                      min(1,(progress-cues[index-1])/max(.01,cues[index]-cues[index-1])))
    elif kind == "cassava":
        farm(draw, spec["phase"], progress, answer_fraction)
    elif kind == "analogy":
        for x in (108, 998):
            draw.rounded_rectangle((x, 274, x + 810, 875), 35, fill=panel)
        draw.ellipse((230, 620, 775, 738), fill="#fff9ee", outline="#a06e48", width=6)
        x = 255 + round(130 * min(1, progress * 2))
        draw.polygon([(x, 638), (x + 311, 638), (x + 264, 674), (x, 665)], fill="#707d81")
        draw.rectangle((442, 510, 631, 637), fill="#bc844c")
        draw.rectangle((442, 508, 631, 548), fill="#ffe7bb")
        draw.rectangle((1110, 510, 1690, 680), fill="#a66e49")
        for x in (1352, 1411, 1469):
            draw.ellipse((x, 542, x + 54, 633), fill="#e9b37d", outline="#754c2b", width=4)
        arrow(draw, (1210, 660), (1510, 660), "#fff1be", min(1, progress * 1.8))
        for x, value in zip((513, 1403), spec["labels"]):
            fitting_label(draw, value, x, 791, 710, accent)
    elif kind == "line_chart":
        draw_line_chart(draw, spec, progress, panel, accent)
    elif kind == "pictograph":
        draw_pictograph(draw, spec, progress, panel, accent)
    elif kind == "country_map":
        from .country_maps import draw_country_map

        draw_country_map(image, spec, progress)
    elif kind == "exploded_stack":
        draw_exploded_stack(draw, spec, progress, panel, accent)
    elif kind == "isometric_route":
        from .isometric import draw_isometric_route

        draw_isometric_route(image, spec, progress)
    elif kind == "bar_chart":
        pairs = [(name.strip(), float(value)) for name, _, value in
                 (item.partition("|") for item in spec["labels"]) if value]
        if not pairs:
            raise ValueError("Bar charts need numeric values.")
        maximum = max(1, *(value for _, value in pairs))
        left, base, height = 200, 825, 430
        slot = 1520 // len(pairs)
        draw.line((left, 365, left, base, 1720, base), fill=ink, width=5)
        for tick in range(5):
            proportion = tick / 4
            y = base - proportion * height
            draw.line((left, y, 1720, y), fill=panel, width=3)
            label(draw, left - 20, y, f"{maximum * proportion:.4g}", 25, muted, anchor="rm")
        for i, (name, value) in enumerate(pairs):
            center = left + slot * i + slot // 2
            scale = min(1, max(0, progress * 3 - i * 0.25))
            y = base - height * value / maximum * scale
            draw.rounded_rectangle((center - slot * 0.28, y, center + slot * 0.28, base),
                                   12, fill=accent)
            fitting_label(draw, name, center, 865, slot - 24, ink, 34)
            if scale >= 1:
                label(draw, center, y - 18, f"{value:g}", 35, accent, True, "mb")
    elif kind == "before_after":
        cues = spec.get("reveal_fractions") or (0.05, 0.52)
        for i, (state, value) in enumerate(zip(("Before", "After"), spec["labels"])):
            left = 114 + 890 * i
            draw.rounded_rectangle((left, 339, left + 802, 760), 34, fill=panel)
            if progress >= cues[i]:
                label(draw, left + 57, 415, state, 38, accent, True)
                fitting_label(draw, value, left + 401, 535, 660, ink, 55)
        if progress > cues[1]:
            arrow(draw, (923, 550), (998, 550), accent, min(1, (progress - cues[1]) / .10))
    elif kind == "cycle":
        values = spec["labels"]
        points = [(960 + 600 * math.cos(i * math.tau / len(values) - math.pi / 2),
                   607 + 275 * math.sin(i * math.tau / len(values) - math.pi / 2))
                  for i in range(len(values))]
        cues = spec.get("reveal_fractions")
        count = sum(progress >= time for time in cues) if cues else min(len(values), 1 + int(progress * len(values)))
        for i in range(count if count == len(values) else count - 1):
            a, b = points[i], points[(i + 1) % len(points)]
            arrow(draw, (a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25),
                  (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75), accent)
        for (x, y), value in zip(points[:count], values):
            draw.rounded_rectangle((x - 200, y - 68, x + 200, y + 68), 32, fill=panel)
            fitting_label(draw, value, x, y - 50, 372, ink, 34)
    else:
        values = spec["labels"]
        weights = spec.get("weights", [1] * len(values))
        if kind == "recall":
            visible = 2 if progress >= answer_fraction else 1
        elif spec.get("reveal_fractions"):
            visible = sum(progress >= time for time in spec["reveal_fractions"])
        else:
            elapsed = progress * sum(weights)
            visible = sum(elapsed >= sum(weights[:i]) for i in range(len(weights)))
        gap = 42
        width = (1704 - (len(values) - 1) * gap) // len(values)
        for i, value in enumerate(values):
            x = 108 + i * (width + gap)
            if i >= visible:
                continue
            draw.line((x + 38, 689, x + width - 38, 689), fill=accent, width=4)
            if i and kind not in ("comparison", "recall", "illustration"):
                arrow(draw, (x - gap + 5, 535), (x - 5, 535), accent)
            if kind == "illustration":
                from .composition import icon_mask

                icons = spec.get("icons", ["box"] * len(values))
                enter = min(1.0, max(0.0, (progress - i / len(values)) * 3.5))
                icon_y = 465 + round(30 * (1 - enter) ** 2)
                assets = spec.get("assets", [])
                mask = icon_mask(assets[i]) if i < len(assets) else None
                if mask is None:
                    draw_icon(draw, icons[i], x + width // 2, icon_y, accent)
                else:
                    image.paste(accent, (x + width // 2 - 76, icon_y - 76), mask.resize((152, 152)))
                line = round((width - 76) * enter)
                if line:
                    draw.rounded_rectangle((x + 38, 701, x + 38 + line, 705), 2, fill=accent)
            if kind not in ("comparison", "mapping", "illustration"):
                assets = spec.get("assets", [])
                if i < len(assets):
                    from .composition import icon_mask
                    mask = icon_mask(assets[i])
                else:
                    mask = None
                if mask is None:
                    label(draw, x + width // 2, 453, str(i + 1), 55, accent, True, "mm")
                else:
                    image.paste(accent, (x + width//2 - 36, 415), mask.resize((72,72)))
            fitting_label(draw, value, x + width // 2, 575 if kind == "illustration" else 530,
                          width - 42, ink, max(38, minimum))
    if scene.citations and kind != "country_map":
        label(draw, 108, 945, scene.citations[0]["title"], 29, muted)
    if kind == "recall" and "pause_start" in spec and spec["pause_start"] <= progress < answer_fraction:
        remaining = math.ceil(spec["pause_seconds"]*(answer_fraction-progress)/(answer_fraction-spec["pause_start"]))
        fitting_label(draw, f"Think it through · {remaining}s",960,847,1500,accent,48)
    return image
