"""Animated concept illustrations for introductory web development."""
import re

from PIL import Image, ImageDraw

from .teaching_visuals import arrow, fitting_label, label

BG = "#101d32"
PANEL = "#233b58"
INK = "#f6f4e9"
MINT = "#74e9cb"
GOLD = "#ffcb86"
BLUE = "#8dbbff"

CONCEPTS = (
    ("network", r"how (?:the )?web works|browser.{0,12}server|request and response"),
    ("tree", r"html structure|nesting|document tree"),
    ("paths", r"file paths|image paths|links.{0,20}navigation"),
    ("cascade", r"cascade|css foundations|css selectors"),
    ("script", r"first javascript|script loading|javascript execution|console logging"),
)


def concept_for(title):
    return next((name for name, pattern in CONCEPTS if re.search(pattern, title, re.I)), None)


def _box(draw, bounds, color=PANEL, radius=24):
    draw.rounded_rectangle(bounds, radius=radius, fill=color)


def _text(draw, value, x, y, size=43, color=INK):
    label(draw, x, y, value, size, color, True, "mm")


def _browser(draw, x, y, width, height):
    _box(draw, (x, y, x + width, y + height))
    _box(draw, (x + 14, y + 73, x + width - 14, y + height - 14), "#15273f", 15)
    for i, color in enumerate((GOLD, MINT, BLUE)):
        draw.ellipse((x + 30 + i * 26, y + 29, x + 45 + i * 26, y + 44), fill=color)
    _box(draw, (x + 124, y + 25, x + width - 27, y + 49), "#486481", 12)


def _step(progress, start, end):
    return min(1, max(0, (progress - start) / (end - start)))


def _network(draw, progress):
    _browser(draw, 150, 340, 480, 360)
    _box(draw, (201, 460, 565, 520), BLUE, 14)
    for i, width in enumerate((280, 312, 232)):
        _box(draw, (201, 556 + i * 35, 201 + width, 568 + i * 35), "#557492", 6)
    _text(draw, "Browser", 390, 758)
    for i in range(3):
        y = 354 + i * 111
        _box(draw, (1280, y, 1740, y + 94))
        draw.ellipse((1312, y + 34, 1338, y + 60), fill=MINT if i != 1 else GOLD)
        _box(draw, (1500, y + 36, 1690, y + 58), "#557492", 8)
    _text(draw, "Web server", 1510, 758)
    _text(draw, "HTTP request", 960, 386, 38, MINT)
    _text(draw, "HTTP response", 960, 661, 38, GOLD)
    arrow(draw, (678, 457), (1234, 457), MINT, _step(progress, .08, .47))
    arrow(draw, (1234, 586), (678, 586), GOLD, _step(progress, .48, .85))


def _tree(draw, progress):
    nodes = [
        (960, 321, "<html>", BLUE), (460, 515, "<head>", GOLD), (1300, 515, "<body>", MINT),
        (460, 766, "<title>", GOLD), (1040, 766, "<header>", MINT), (1560, 766, "<main>", MINT),
    ]
    connectors = [(0, 1), (0, 2), (1, 3), (2, 4), (2, 5)]
    for i, (parent, child) in enumerate(connectors):
        x1, y1, *_ = nodes[parent]
        x2, y2, _, color = nodes[child]
        arrow(draw, (x1, y1 + 58), (x2, y2 - 58), color, _step(progress, .08 + i * .1, .28 + i * .1))
    for i, (x, y, name, color) in enumerate(nodes):
        if i == 0 or progress > i * .095:
            _box(draw, (x - 167, y - 54, x + 167, y + 54), PANEL)
            _text(draw, name, x, y, 46, color)


def _paths(draw, progress):
    _box(draw, (112, 315, 867, 858))
    for i, (name, x) in enumerate((("project/", 165), ("index.html", 234), ("images/", 234), ("garden.jpg", 306))):
        y = 383 + i * 115
        color = GOLD if name.endswith("/") else BLUE
        if name.endswith("/"):
            _box(draw, (x, y - 12, x + 43, y + 18), color, 6)
            _box(draw, (x, y, x + 68, y + 51), color, 7)
        else:
            draw.polygon([(x, y - 8), (x + 37, y - 8), (x + 60, y + 13),
                          (x + 60, y + 51), (x, y + 51)], fill=color)
        label(draw, x + 93, y + 2, name, 41, INK)
    arrow(draw, (666, 747), (1005, 747), MINT, _step(progress, .22, .66))
    _browser(draw, 1010, 313, 796, 540)
    if progress > .28:
        _box(draw, (1085, 420, 1730, 732), "#78a8cb", 19)
        draw.ellipse((1537, 458, 1627, 548), fill=GOLD)
        draw.polygon([(1085, 699), (1250, 514), (1455, 705)], fill="#416767")
        draw.polygon([(1210, 732), (1505, 565), (1730, 694), (1730, 732)], fill="#568f75")
        for x in (1220, 1305, 1500, 1590):
            draw.line((x, 721, x, 650), fill="#326054", width=11)
            draw.ellipse((x - 30, 648, x + 9, 674), fill=MINT)
            draw.ellipse((x, 657, x + 34, 685), fill="#95d184")
        _text(draw, 'src="images/garden.jpg"', 1408, 782, 35, MINT)


def _cascade(draw, progress):
    rows = [("p", "color: blue", BLUE), (".intro", "color: teal", MINT)]
    for i, (selector, declaration, color) in enumerate(rows):
        y = 357 + i * 226
        _box(draw, (123, y, 897, y + 179), PANEL)
        _text(draw, selector, 292, y + 87, 54, color)
        _text(draw, declaration, 612, y + 87, 46)
        arrow(draw, (928, y + 87), (1190, 550), color, _step(progress, .12 + i * .25, .42 + i * .25))
        if i == 0 and progress > .62:
            draw.line((455, y + 91, 779, y + 91), fill=GOLD, width=5)
    _browser(draw, 1210, 316, 586, 495)
    _text(draw, "Computed style", 1503, 463)
    _text(draw, "Hello, web!", 1503, 599, 69, MINT if progress > .62 else BLUE)
    if progress > .62:
        _text(draw, ".intro is more specific", 1503, 723, 33, GOLD)


def _script(draw, progress):
    _box(draw, (120, 337, 770, 789))
    _text(draw, "script.js", 445, 410, 52, GOLD)
    _box(draw, (154, 470, 736, 704), "#14253a")
    _text(draw, 'console.log("Ready");', 445, 580, 38, MINT)
    _text(draw, "Load & run", 960, 487, 39, GOLD)
    arrow(draw, (804, 560), (1106, 560), GOLD, _step(progress, .14, .62))
    _browser(draw, 1140, 335, 671, 455)
    _text(draw, "DevTools Console", 1475, 471, 42, BLUE)
    if progress > .58:
        _box(draw, (1203, 545, 1748, 658), "#294763")
        label(draw, 1236, 580, "> Ready", 49, MINT, True)


RENDERERS = {"network": _network, "tree": _tree, "paths": _paths, "cascade": _cascade, "script": _script}


def render_web_visual(title, concept, progress):
    image = Image.new("RGB", (1920, 1080), BG)
    draw = ImageDraw.Draw(image)
    draw.ellipse((1330, -650, 2320, 340), fill="#172d49")
    fitting_label(draw, title, 960, 115, 1640, INK, 73)
    RENDERERS[concept](draw, progress)
    return image
