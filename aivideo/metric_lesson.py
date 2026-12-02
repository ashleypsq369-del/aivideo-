"""A source-matched visual demonstration of the metric prefix kilo."""
import re

from .models import Scene, ScenePlan


def metric_lesson(source, topic, fmt, length, focus=""):
    if fmt != "deep_dive" or focus:
        return None
    mass = re.search(r"kilogram\s*\(\s*1,?000 grams", source, re.I)
    prefix = re.search(r"metric prefix meaning one thousand", source, re.I)
    if not mass or not prefix or (topic and not re.search(r"\b(?:kilo\w*|metric|prefix)\b", topic, re.I)):
        return None

    def scene(title, narration, role, unit, evidence, quantity=1, **visual):
        asset = "scale" if unit == "grams" else "ruler"
        return Scene("teaching", title, narration=narration, teaching_role=role,
                     source_excerpt=evidence, visual={"type": "metric_groups", "unit": unit,
                     "quantity": quantity, "assets": ["scale", "ruler"] if visual.get("overview") else [asset],
                     **visual})

    scenes = [
        scene("Kilo means one thousand",
              "Kilo means one thousand. One kilogram is one thousand grams, and one kilometer is one thousand meters. "
              "The prefix tells us the number. The unit tells us what we are measuring.",
              "hook", "grams", mass[0], overview=True),
        scene("Build a kilogram",
              "Imagine dividing that bag into ten equal portions of one hundred grams. "
              "Group the ten portions together and you have one thousand grams. That is one kilogram.",
              "explain", "grams", mass[0]),
        scene("Use the same rule for distance",
              "For example, imagine walking ten stretches of one hundred meters. "
              "Your total distance is one thousand meters, or one kilometer. "
              "Kilo tells you how many. The unit tells you what you are measuring.",
              "explain", "meters", prefix[0]),
    ]
    if length == "long" and (computing := re.search(r"A kilobyte.{1,180}?kibibyte used for 1,024", source, re.I)):
        scenes.append(Scene("teaching", "Kilobytes and kibibytes", teaching_role="explain",
                            narration="Data storage gives us a useful distinction. In standard SI usage, a kilobyte "
                                      "counts one thousand bytes. A kibibyte counts one thousand twenty-four. "
                                      "Some computing contexts have used kilobyte for that second count.",
                            source_excerpt=computing[0], visual={"type": "comparison",
                            "labels": ["1 kB = 1,000 bytes", "1 KiB = 1,024 bytes"]}))
    scenes += [
        scene("Predict the weight of two bags",
              "Imagine two of those one-kilogram bags. How many grams do they weigh together? "
              "Each bag has one thousand grams, so the two bags have two thousand grams in total.",
              "practice", "grams", mass[0], quantity=2, phase="recall"),
        scene("Carry the rule to a new unit",
              "First identify the unit. Then multiply the number before kilo by one thousand. "
              "For example, three kilometers means three groups of one thousand meters, or three thousand meters.",
              "recap", "meters", prefix[0], quantity=3, total_groups=True),
    ]
    return ScenePlan(topic or "What kilo means", scenes, format=fmt, length=length, focus=focus)


def draw_metric_groups(scene, progress, style):
    from PIL import ImageDraw
    from .composition import composition_surface, icon_mask
    from .teaching_visuals import fitting_label, label, W

    spec = scene.visual
    unit = spec["unit"]
    quantity = spec["quantity"]
    mass = unit == "grams"
    symbol, base = ("kg", "g") if mass else ("km", "m")
    frame, ink = composition_surface(spec, style)
    draw = ImageDraw.Draw(frame)
    fitting_label(draw, scene.title, W // 2, 98, 1600, ink, 72)
    accent = "#096858" if mass else "#305da8"
    if spec.get("overview"):
        for index, (asset, formula) in enumerate((("scale", "1 kg = 1,000 g"), ("ruler", "1 km = 1,000 m"))):
            if progress < index * .42:
                continue
            center = 480 + index * 960
            motion = min(1, (progress - index * .42) * 4)
            mask = icon_mask(asset)
            if mask is not None:
                frame.paste(ink, (center - 125, 305 + round(40 * (1 - motion))), mask.resize((250, 250)))
            fitting_label(draw, formula, center, 650, 840, ink, 70)
        return frame
    mask = icon_mask(spec["assets"][0])
    if mask is not None:
        frame.paste(ink, (170, 325), mask.resize((244, 244)))
    fitting_label(draw, f"{quantity} {symbol}", 292, 625, 330, ink, 93)
    if spec.get("question_only") or (spec.get("phase") == "recall" and progress < spec.get("answer_fraction", .6)):
        fitting_label(draw, f"? {unit}", 1120, 440, 1050, ink, 105)
        return frame
    if spec.get("total_groups"):
        for index in range(quantity):
            if progress < index * .24:
                break
            center = 715 + index * 380
            draw.line((center - 155, 478, center + 155, 478), fill=ink, width=9)
            fitting_label(draw, "1,000 m", center, 515, 310, ink, 49)
        if progress > .72:
            fitting_label(draw, "3 × 1,000 m = 3,000 m", 1120, 819, 1235, ink, 70)
        return frame
    visible = min(10 * quantity, max(1, int(1 + 12 * quantity * progress)))
    for row in range(quantity):
        y = 319 + row * 166
        for col in range(10):
            index = row * 10 + col
            x = 520 + col * 122
            if not mass and index < visible:
                draw.line((x, y + 80, x + 122, y + 80), fill=accent, width=14)
                draw.line((x, y + 47, x, y + 90), fill=accent, width=5)
                draw.line((x + 122, y + 47, x + 122, y + 90), fill=accent, width=5)
                label(draw, x + 61, y + 48, "100 m", 26, ink, True, "mm")
            elif index < visible:
                draw.rounded_rectangle((x, y, x + 110, y + 115), 13 if mass else 2, fill=accent)
                label(draw, x + 55, y + 53, "100", 29, "#ffffff", True, "mm")
                label(draw, x + 55, y + 86, base, 25, "#ffffff", False, "mm")
            elif mass:
                draw.rounded_rectangle((x, y, x + 110, y + 115), 13, outline=ink, width=2)
    if visible == quantity * 10:
        fitting_label(draw, f"{quantity} {symbol} = {quantity * 1000:,} {base}", 1120, 819, 1235, ink, 78)
    return frame
