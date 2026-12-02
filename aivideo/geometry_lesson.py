"""Explain triangle area with a matched rectangle and a diagonal split."""
from decimal import Decimal
import re

from PIL import ImageDraw

from .models import Scene

DIMENSIONS = re.compile(
    r"\b(?:a |the )?triangle (?:has |with )?(?:a )?base(?: of| =)? "
    r"([1-9]\d?(?:\.\d{1,2})?)\s*(cm|mm|m)\b.{0,22}?\b(?:perpendicular )?height(?: of| =)? "
    r"([1-9]\d?(?:\.\d{1,2})?)\s*\2\b", re.I)


def add_triangle_example(plan, source):
    match = DIMENSIONS.search(source)
    if not match or not re.search(r"\barea\b",source,re.I):
        return
    if any(scene.visual.get("type")=="triangle_area" for scene in plan.scenes):
        return
    base, unit, height = match.groups()
    unit = unit.lower()
    units = {"cm":"centimetres","mm":"millimetres","m":"metres"}
    area = format((Decimal(base)*Decimal(height)/2).normalize(),"f")
    narration = (f"The base is {base} {units[unit]}. The perpendicular height is {height} {units[unit]}. "
                 "Use those same lengths to make a rectangle. The diagonal divides it into two triangles of equal area. "
                 f"Multiply the base by the height, then divide by two. That gives {area} square {units[unit]}. "
                 "Using a right triangle here makes it easy to see the half. For a tilted triangle, measure height at a right angle to the base.")
    scene = Scene("teaching","Why triangle area is half",narration=narration,source_excerpt=match[0],
                  teaching_role="worked_example",visual={"type":"triangle_area","base":base,"height":height,
                  "area":area,"unit":unit,"layers":["geometry diagram","area calculation","animated diagonal guide"],
                  "guide_phrases":["base is","make a rectangle","diagonal divides","divide by two"]})
    index=next((i for i,s in enumerate(plan.scenes)
                if s.teaching_role in ("guided_practice","recap") or s.kind in ("quiz","flashcard","summary")),len(plan.scenes))
    plan.scenes.insert(index,scene)


def draw_triangle_area(scene, progress, style):
    from .composition import composition_surface
    from .teaching_visuals import fitting_label, label

    spec=scene.visual
    frame,ink=composition_surface(spec,style)
    draw=ImageDraw.Draw(frame)
    cues=spec.get("guide_reveal_fractions") or (0,.23,.48,.73)
    fitting_label(draw,scene.title,960,91,1700,ink,69)
    left,top,right,bottom=260,320,1070,770
    draw.polygon([(left,top),(left,bottom),(right,bottom)],fill="#276c6a")
    label(draw,665,806,f"Base: {spec['base']} {spec['unit']}",42,ink,True,"mt")
    label(draw,235,535,f"{spec['height']} {spec['unit']}",38,ink,True,"rm")
    draw.line([(left+48,bottom),(left+48,bottom-48),(left,bottom-48)],fill="#fff",width=4)
    if progress>=cues[1]:
        draw.rectangle((left,top,right,bottom),outline="#8ee8d7",width=6)
    if progress>=cues[2]:
        ratio=min(1,(progress-cues[2])*5)
        draw.line((left,top,left+(right-left)*ratio,top+(bottom-top)*ratio),fill="#ffc78b",width=9)
    draw.rounded_rectangle((1175,320,1770,770),25,fill="#edf5f2")
    label(draw,1214,374,"Area of a triangle",41,"#183642",True)
    fitting_label(draw,"Base × height ÷ 2",1470,478,515,"#21594e",48)
    if progress>=cues[3]:
        fitting_label(draw,f"{spec['base']} × {spec['height']} ÷ 2",1470,593,515,"#183642",46)
        fitting_label(draw,f"= {spec['area']} {spec['unit']}²",1470,674,515,"#183642",48)
    return frame
