"""Teach explicit conditions, time limits and state changes without supplying a missing branch."""
import re

from PIL import ImageDraw

from .composition import composition_surface, icon_mask, select_icon
from .models import Scene, ScenePlan
from .teaching_visuals import arrow, fitting_label


def read_rule(sentence):
    clause = sentence.rstrip(".").strip()
    context = ""
    if match := re.fullmatch(r"(In [^,]{2,45}), (.+)", clause, re.I):
        context, clause = match.groups()
    if match := re.fullmatch(r"If ([^,]+), (?:then )?(.+)", clause, re.I):
        mode, labels = "if", list(match.groups())
    elif match := re.fullmatch(r"(.+?) only (?:if|when) (.+)", clause, re.I):
        mode, labels = "requires", list(match.groups())
    elif match := re.fullmatch(r"(.+?) until (.+)", clause, re.I):
        mode, labels = "until", list(match.groups())
    elif match := re.fullmatch(r"(.+?) (closes|opens|starts|ends|cancels|pauses|resumes|activates|deactivates) (.+)", clause, re.I):
        mode, labels = "state", [match[1], match[3]]
    else:
        return None
    if any(len(label) > 76 or re.search(r"[;.!?]|\b(?:unless|otherwise|except)\b", label, re.I)
           for label in labels):
        return None
    role_icons = {"if": ("bell-ring", "flag"), "requires": ("file-output", "list-checks"),
                  "until": ("calendar-clock", "timer"), "state": ("circle-play", "history")}[mode]
    assets = []
    for label, fallback in zip(labels, role_icons):
        assets.append(select_icon(label, used=assets, fallback=fallback))
    return {"type": "rule_diagram", "mode": mode, "labels": labels, "context": context,
            "action": match[2].lower() if mode == "state" else "",
            "assets": assets, "evidence": sentence}


def deliver(rule):
    a, b = rule["labels"]
    a = a[0].lower()+a[1:] if a.startswith(("A ", "An ", "The ")) else a
    if rule["mode"] == "if":
        return "What triggers the change", f"The trigger here is this: {a}. Once that happens, {b}."
    if rule["mode"] == "requires":
        return "Check the prerequisite", (f"Start with the outcome: {a}. For that to be possible, "
                f"this condition must hold: {b}. Checking the condition alone does not prove the outcome occurred.")
    if rule["mode"] == "until":
        return "Where the rule ends", (f"Look for the endpoint first: {b}. Before that point, {a}. "
                                      "The marker shows how long that statement applies.")
    return "Which state changes", (f"Locate {b}. Now trace the arrow back to the event. "
            f"{a[:1].upper()+a[1:]} {rule['action']} it.")


def conditional_lesson(source, topic, fmt, length, focus):
    if fmt != "deep_dive" or length != "default" or focus:
        return None
    statements = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", source) if s.strip()]
    if not 2 <= len(statements) <= 6:
        return None
    rules = [read_rule(s) for s in statements]
    if not all(rules) or not any(r["mode"] in ("if", "requires") for r in rules):
        return None
    title = topic or (rules[0]["context"][3:].capitalize() if rules[0]["context"] else "How the rules work")
    opening = ("By the end, you can trace what changes and identify the condition attached to each change. "
               "Follow the arrows to see which way each rule works.")
    scenes = [Scene("title", title, narration=opening, teaching_role="hook")]
    for rule in rules:
        heading, voice = deliver(rule)
        if rule["context"]:
            voice = rule["context"] + ", " + voice[0].lower() + voice[1:]
        scenes.append(Scene("teaching", heading, narration=voice, visual=rule,
                            teaching_role="explain", source_excerpt=rule["evidence"]))
    return ScenePlan(title, scenes, format=fmt, length=length)


def draw_rule(scene, progress, style):
    spec = scene.visual
    image, ink = composition_surface(spec, style)
    draw = ImageDraw.Draw(image)
    mode = spec["mode"]
    headings = {"if": ("Trigger", "Consequence"), "requires": ("Outcome", "Required condition"),
                "until": ("In effect", "Endpoint"), "state": ("Event", "Affected object")}[mode]
    fitting_label(draw, scene.title, 960, 100, 1660, ink, 68)
    for i, center in enumerate((450, 1470)):
        if i and progress < .47:
            continue
        fitting_label(draw, headings[i], center, 310, 700, ink, 40)
        mask = icon_mask(spec["assets"][i])
        if mask is not None:
            image.paste(ink, (center-75, 414), mask.resize((150, 150)))
        fitting_label(draw, spec["labels"][i], center, 632, 720, ink, 48)
    amount = min(1, max(0, (progress-.12)/.45))
    arrow(draw, (643, 490), (1277, 490), ink, amount)
    if mode == "until" and amount:
        x = 643 + 634*amount
        draw.line((643, 545, 1277, 545), fill=ink, width=3)
        for tick in range(9):
            tick_x = 643 + 634*tick/8
            draw.line((tick_x, 545, tick_x, 562), fill=ink, width=3)
        draw.ellipse((x-17,528,x+17,562), fill=ink)
    if mode == "requires":
        mask = icon_mask("lock-keyhole")
        if mask is not None:
            image.paste(ink, (920, 530), mask.resize((80, 80)))
    if mode == "state" and progress >= .65:
        states = {"closes": "Closed", "opens": "Open", "starts": "Started", "ends": "Ended",
                  "cancels": "Cancelled", "pauses": "Paused", "resumes": "Resumed",
                  "activates": "Active", "deactivates": "Inactive"}
        fitting_label(draw, states[spec["action"]], 1470, 836, 600, ink, 44)
    if mode in ("requires", "state"):
        fitting_label(draw, spec["action"] or "requires", 960, 400, 400, ink, 38)
    return image
