"""Turn explicit transfers and transformations in prose into animated diagrams."""
import math
import re

from PIL import ImageDraw

from .composition import composition_surface, icon_mask, select_icon
from .models import Scene, ScenePlan
from .teaching_visuals import arrow, fitting_label


PHRASE = r"[A-Za-z][\w-]*(?: [\w-]+){0,6}?"
CLAUSE = re.compile(
    rf"(?P<actor>{PHRASE}) (?P<verb>sends|delivers|transmits|passes|transfers|"
    rf"converts|transforms|translates|turns) (?P<input>{PHRASE}) "
    rf"(?P<link>into|to) (?P<output>{PHRASE})", re.I)
TRANSFER = {"sends", "delivers", "transmits", "passes", "transfers"}
PARTS = re.compile(rf"(?P<whole>{PHRASE}) (?:consists of|is made up of|contains) "
                   r"(?P<parts>[\w ,'-]+)", re.I)


def relations(text):
    found = []
    for sentence in re.split(r"(?<=[.!?])\s+|[\n;]+", text):
        clause = sentence.strip().rstrip(".")
        parts = PARTS.fullmatch(clause)
        if parts and not re.search(r"\b(?:not|if|when|may|can|or|sometimes|which)\b", clause, re.I):
            members = re.split(r",\s*(?:and\s+)?|\s+and\s+", parts["parts"])
            if 2 <= len(members) <= 5 and all(re.fullmatch(PHRASE, name) for name in members):
                terms = [parts["whole"], *members]
                labels = [re.sub(r"^(?:a|an|the) ", "", name, flags=re.I) for name in terms]
                found.append({"type": "mechanism", "mode": "parts", "labels": labels,
                              "terms": terms, "evidence": clause, "assets": [select_icon(x) for x in labels]})
                continue
        match = CLAUSE.fullmatch(clause)
        if not match:
            continue
        actor, verb, item, link, target = match.groups()
        if re.search(r"\b(?:not|never|if|when|may|might|can|sometimes|and|or|which|unless)\b", clause, re.I):
            continue
        transfer = verb.lower() in TRANSFER
        if transfer and link.lower() != "to":
            continue
        names = [actor, item, target]
        labels = [re.sub(r"^(?:a|an|the) ", "", name, flags=re.I) for name in names]
        found.append({"type": "mechanism", "mode": "transfer" if transfer else "conversion",
                      "labels": labels, "terms": names, "verb": verb.lower(), "evidence": clause,
                      "assets": [select_icon(label) for label in labels]})
    return found


def mechanism_lesson(source, topic, fmt, length, focus):
    if fmt != "deep_dive" or length != "default" or focus:
        return None
    steps = relations(source)
    # Only take over an entire lesson when all its prose is accounted for.
    if not 2 <= len(steps) <= 6:
        return None
    remainder = source
    for step in steps:
        remainder = remainder.replace(step["evidence"], "", 1)
    if re.search(r"\w", remainder):
        return None
    scenes = []
    for step in steps:
        actor, item, target = step["terms"][:3]
        subject = actor[0].upper() + actor[1:]
        if step["mode"] == "parts":
            title = f"Inside {actor.lower()}"
            voice = (f"Look inside {actor}. The diagram picks out {len(step['labels'])-1} parts. "
                     f"Locate {item} first. The other branches lead to " + " and ".join(step["terms"][2:]) + ".")
        elif step["mode"] == "transfer":
            title = f"Follow {item}"
            voice = (f"Watch where {item} goes. Its destination is {target}. "
                     f"{subject} starts that transfer. Follow the moving marker to see who receives it.")
        else:
            title = f"Inside {actor.lower()}"
            voice = (f"Start with {item}. {subject} changes its form. "
                     f"At the output, what we have is {target}. Compare the input with the result.")
        scenes.append(Scene("teaching", title, narration=voice, visual=step,
                            source_excerpt=step["evidence"], teaching_role="explain"))
    first, last = steps[0], steps[-1]
    title = topic or f"How {first['terms'][0].lower()} works"
    scenes.insert(0, Scene("title", title, teaching_role="hook",
                          narration=f"By the end you can trace the roles of {first['terms'][0].lower()} and {last['terms'][0].lower()}."))
    if first["mode"] == "conversion" and last["mode"] == "transfer":
        scenes.append(Scene("teaching", "What changes along the way", teaching_role="recap",
                            source_excerpt=last["evidence"],
                            narration=f"There are two different jobs here. A conversion changes {first['labels'][1]} "
                                      f"into {first['labels'][2]}. In a transfer, follow where {last['terms'][1]} goes. "
                                      f"The receiving end in this example is {last['terms'][2]}.",
                            visual={"type": "comparison", "labels": [f"Convert {first['labels'][1]}",
                                                                    f"Deliver {last['labels'][1]}"]}))
    return ScenePlan(title, scenes, format=fmt, length=length, focus=focus)


def direct_mechanisms(plan, source):
    steps = relations(source)
    used = set()
    for scene in plan.scenes:
        if scene.visual.get("type") not in ("sequence", "illustration", "local_illustration",
                                             "sketch_collage", "cause_effect", "worked_example"):
            continue
        narration = scene.narration.casefold()
        for step in steps:
            evidence = step["evidence"]
            if evidence in used:
                continue
            mentioned = sum(bool(re.search(r"\b" + re.escape(term.casefold()) + r"\b", narration))
                            for term in step["labels"])
            if mentioned == len(step["labels"]) or (mentioned >= 2 and evidence.casefold() in scene.source_excerpt.casefold()):
                scene.kind = "teaching"
                scene.visual = step
                scene.source_excerpt = evidence
                used.add(evidence)
                break


def draw_mechanism(scene, progress, style):
    spec = scene.visual
    frame, ink = composition_surface(spec, style)
    draw = ImageDraw.Draw(frame)
    fitting_label(draw, scene.title, 960, 99, 1670, ink, 72)
    actor, item, target = spec["labels"][:3]

    def symbol(index, x, y, size):
        mask = icon_mask(spec["assets"][index])
        if mask is not None:
            frame.paste(ink, (int(x-size/2), int(y-size/2)), mask.resize((size, size)))

    t = min(1, max(0, (progress - .12) / .73))
    if spec["mode"] == "parts":
        symbol(0, 960, 336, 162)
        fitting_label(draw, actor, 960, 437, 950, ink, 49)
        members = spec["labels"][1:]
        for index, name in enumerate(members):
            amount = min(1, max(0, progress * (len(members) + 1) - index))
            if amount <= 0:
                continue
            x = 160 + (index + .5) * 1600 / len(members)
            arrow(draw, (960, 510), (x, 655), ink, amount)
            symbol(index+1, x, 750, max(8, int(amount*115)))
            fitting_label(draw, name, int(x), 858, int(1500/len(members)), ink, 38)
    elif spec["mode"] == "transfer":
        arrow(draw, (410, 592), (1490, 592), ink, min(1, progress * 4))
        symbol(0, 270, 545, 180)
        symbol(2, 1650, 545, 180)
        x = 458 + 1004 * t
        symbol(1, x, 481 - 76 * math.sin(math.pi * t), 110)
        fitting_label(draw, item, int(x), 272, 670, ink, 48)
        for x, name in ((270, actor), (1650, target)):
            fitting_label(draw, name, x, 715, 465, ink, 48)
    else:
        # Input enters the device. A different object emerges on the other side.
        symbol(0, 960, 520, 215)
        fitting_label(draw, actor, 960, 735, 650, ink, 54)
        for x, name in ((330, item), (1590, target)):
            fitting_label(draw, name, x, 735, 555, ink, 46)
        arrow(draw, (390, 548), (790, 548), ink, min(1, progress * 4))
        arrow(draw, (1130, 548), (1530, 548), ink, min(1, max(0, 2*t-1)))
        if t < .5:
            symbol(1, 310 + 1000*t, 443, 128)
        else:
            symbol(2, 1110 + 980*(t-.5), 443, 128)
    return frame
