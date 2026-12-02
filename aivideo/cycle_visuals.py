"""Source-checked water-cycle storyboard and illustrated landscape."""
from functools import lru_cache
import math
import re

from PIL import Image, ImageDraw

from .models import Scene, ScenePlan
from .teaching_visuals import arrow, fitting_label, label

STAGES = (
    ("Evaporation", r"evaporat(?:e[sd]?|ion|ing)"),
    ("Condensation", r"condens(?:e[sd]?|ation|ing)"),
    ("Precipitation", r"precipitation|rain(?:fall)?"),
    ("Collection", r"collect(?:ion|s|ed)?|runoff|rivers?"),
)
LANDSCAPE = (
    [(380, 705), (360, 608), (408, 492), (552, 382)],
    [(744, 348), (891, 306), (1008, 295), (1148, 338)],
    [(1415, 377), (1518, 444), (1514, 557), (1444, 635)],
    [(1321, 753), (1173, 799), (1011, 840), (708, 838)],
)
LABELS = ((398, 552), (937, 336), (1574, 520), (1040, 832))


def water_cycle_plan(source, topic, length):
    if any(not re.search(r"\b(?:" + expression + r")\b", source, re.I) for _, expression in STAGES):
        return None
    title = topic or "The water cycle"
    stages = [name for name, _ in STAGES]
    return ScenePlan(title, [
        Scene("title", title, narration="How does water make its way from the surface to the sky and back?",
              teaching_role="hook"),
        Scene("teaching", "Follow water through the landscape",
              narration="In evaporation, liquid water becomes water vapor and rises. During condensation, "
                        "cooling turns the vapor into droplets that form clouds. In precipitation, water "
                        "falls back to the surface. During collection, water gathers in rivers, lakes, "
                        "and oceans. From there, it can evaporate again.",
              visual={"type": "water_landscape", "labels": stages, "beat_phrases": stages},
              teaching_role="explain"),
        Scene("teaching", "Predict the next stage",
              narration="What happens when water vapor cools enough to form droplets? That's condensation.",
              visual={"type": "recall", "labels": ["Water vapor cools into droplets?", "Condensation"]},
              teaching_role="practice"),
    ], length=length)


@lru_cache(maxsize=1)
def landscape():
    canvas = Image.new("RGB", (1920, 1080), "#e7f0f0")
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((166, 266, 353, 453), fill="#f2c66c")
    draw.polygon([(735, 781), (1095, 453), (1265, 594), (1509, 398), (1872, 776)], fill="#9ab1aa")
    draw.polygon([(1358, 531), (1509, 398), (1662, 555), (1518, 509), (1463, 549)], fill="#f7faf9")
    draw.polygon([(0, 855), (580, 792), (972, 693), (1370, 658), (1665, 714),
                  (1920, 708), (1920, 1080), (0, 1080)], fill="#77a186")
    draw.polygon([(1454, 663), (1536, 676), (1315, 754), (1114, 764), (923, 856),
                  (630, 904), (485, 845), (844, 807), (1081, 726), (1309, 710)], fill="#438b9d")
    draw.ellipse((-190, 719, 790, 1219), fill="#367c91")
    for y, x, length in ((812, 72, 136), (900, 318, 210), (971, 124, 264), (965, 480, 137)):
        draw.arc((x, y, x + length, y + 24), 10, 170, fill="#a1cbd0", width=4)
    for x, y, size in ((684, 765, 80), (1760, 696, 98), (1660, 707, 67), (1113, 684, 56)):
        draw.rectangle((x - 5, y, x + 5, y + size // 2), fill="#5e6c4e")
        draw.polygon([(x, y - size), (x - size // 2, y + 10), (x + size // 2, y + 10)], fill="#396c5d")
    return canvas


def _cloud(draw, x, y):
    for dx, dy, width, height in ((0, 38, 221, 84), (57, 0, 120, 111), (141, 26, 127, 93)):
        draw.ellipse((x + dx, y + dy, x + dx + width, y + dy + height), fill="#ffffff")


def _draw_flow(draw, controls, fraction):
    """Draw a growing cubic curve and its tangent arrow."""
    if fraction <= 0:
        return
    samples = []
    for index in range(25):
        t = fraction * index / 24
        weights = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3)
        samples.append(tuple(sum(weight * point[axis] for weight, point in zip(weights, controls))
                             for axis in (0, 1)))
    color = "#174f60"
    draw.line(samples, fill=color, width=10, joint="curve")
    tip, tail = samples[-1], samples[-2]
    angle = math.atan2(tip[1] - tail[1], tip[0] - tail[0])
    arrow(draw, (tip[0] - 34 * math.cos(angle), tip[1] - 34 * math.sin(angle)), tip, color)


def render_water_landscape(scene, progress):
    frame = landscape().copy()
    draw = ImageDraw.Draw(frame)
    fitting_label(draw, scene.title, 960, 99, 1670, "#203638", 72)
    cues = scene.visual.get("reveal_fractions") or [0.06, .28, .51, .73]
    if progress >= cues[1]:
        _cloud(draw, 1001, 193)
        _cloud(draw, 1202, 214)
    if progress >= cues[2]:
        for index in range(11):
            x, y = 1337 + (index * 31) % 267, 410 + (index * 43) % 161
            y += int((progress - cues[2]) * 90)
            draw.line((x, y, x - 12, y + 29), fill="#438b9d", width=6)
    for index, (cue, controls, position, value) in enumerate(zip(cues, LANDSCAPE, LABELS, scene.visual["labels"])):
        if progress < cue:
            continue
        _draw_flow(draw, controls, min(1, (progress - cue) / .07))
        x, y = position
        fill = "#174f60" if index + 1 == len(cues) or progress < cues[index + 1] else "#38656b"
        draw.rounded_rectangle((x - 158, y - 32, x + 158, y + 32), 16, fill=fill)
        label(draw, x, y, value, 37, "#ffffff", True, "mm")
    return frame
