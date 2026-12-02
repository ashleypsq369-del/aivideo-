"""Show each operation in a source-provided integer linear equation."""
import re

from PIL import ImageDraw

from .models import Scene

LINEAR = re.compile(r"\bsolve\s+(\d{1,2})\s*x\s*([+-])\s*(\d{1,2})\s*=\s*(-?\d{1,3})(?!\d|\.\d|\s*[+*/=-])",re.I)


def add_equation_example(plan, source):
    match = LINEAR.search(source)
    if not match or any(scene.visual.get("type")=="linear_equation" for scene in plan.scenes):
        return
    coefficient, magnitude, rhs = (int(match[i]) for i in (1,3,4))
    if coefficient < 2 or magnitude == 0:
        return
    offset = magnitude if match[2]=="+" else -magnitude
    adjusted = rhs-offset
    if adjusted % coefficient:
        return
    solution = adjusted//coefficient
    operation = "Subtract" if offset>0 else "Add"
    sign = "−" if offset>0 else "+"
    equations = [f"{coefficient}x {match[2]} {magnitude} = {rhs}",
                 f"{coefficient}x = {rhs} {sign} {magnitude} = {adjusted}",
                 f"x = {adjusted} ÷ {coefficient} = {solution}",
                 f"{coefficient} × ({solution}) {match[2]} {magnitude} = {rhs}"]
    scene = Scene("teaching","Solve one equation step by step",
        narration=(f"Start with the given equation. Think of equality as a balance with the same value on both sides. "
                   f"{operation} {magnitude} on both sides to undo the constant. Now the letter x is still multiplied by {coefficient}. "
                   f"Divide both sides by {coefficient} to find x equals {solution}. "
                   "Check the answer by putting it in the original equation and evaluating the left side."),
        source_excerpt=match[0],teaching_role="worked_example",
        visual={"type":"linear_equation","equations":equations,
                "steps":["Start with the source equation",f"{operation} {magnitude} on both sides",
                         f"Divide both sides by {coefficient}","Substitute to check"],
                "layers":["equality diagram","equation calculation","animated step guide"],
                "guide_phrases":["Start with the given equation",f"{operation} {magnitude} on both sides",
                                 "Divide both sides","Check the answer"]})
    index=next((i for i,s in enumerate(plan.scenes)
                if s.teaching_role in ("guided_practice","recap") or s.kind in ("quiz","flashcard","summary")),len(plan.scenes))
    plan.scenes.insert(index,scene)


def draw_equation(scene, progress, style):
    from .composition import composition_surface
    from .teaching_visuals import arrow, fitting_label, label

    spec = scene.visual
    frame, ink = composition_surface(spec,style)
    draw = ImageDraw.Draw(frame)
    cues = spec.get("guide_reveal_fractions") or (0,.27,.52,.78)
    active = max(0,sum(progress>=cue for cue in cues)-1)
    fitting_label(draw,scene.title,960,95,1720,ink,67)
    for index,(equation,step) in enumerate(zip(spec["equations"],spec["steps"])):
        if index>active:
            break
        y = 245+index*170
        color = "#237168" if index==active else "#20384d"
        draw.rounded_rectangle((120,y,1230,y+132),20,fill=color)
        fitting_label(draw,equation,673,y+30,1020,"#fff",58)
    y = 245+active*170
    arrow(draw,(1245,y+65),(1340,y+65),"#7de5d0")
    draw.rounded_rectangle((1360,250,1790,875),22,fill="#eaf4ee")
    label(draw,1395,286,"Keep both sides equal",31,"#1a473f",True)
    draw.line((1440,540,1710,540),fill="#37736d",width=10)
    draw.polygon(((1575,544),(1525,632),(1625,632)),fill="#37736d")
    for x in (1440,1710):
        draw.ellipse((x-36,486,x+36,538),fill="#d79a4d")
    fitting_label(draw,spec["steps"][active],1575,696,370,"#183642",37)
    return frame
