"""Animate an explicitly supplied two-dimensional vector addition."""
import re

from PIL import ImageDraw

from .models import Scene

PAIR = r"\(\s*(-?\d{1,2})\s*,\s*(-?\d{1,2})\s*\)"
ADDITION = re.compile(PAIR + r"\s*\+\s*" + PAIR)


def add_vector_example(plan, source):
    if not re.search(r"\bvector(?:s| addition)?\b",source,re.I):
        return
    match = ADDITION.search(source)
    if not match or any(s.visual.get("type")=="vector_addition" for s in plan.scenes):
        return
    x, y, u, v = map(int,match.groups())
    if (x,y)==(0,0) or (u,v)==(0,0) or (x+u,y+v)==(0,0):
        return
    narration = (f"The first vector moves {x} units horizontally and {y} vertically. "
                 f"The second vector starts at the end of the first, then moves {u} horizontally and {v} vertically. "
                 f"The result points directly from the origin to the final endpoint. "
                 f"Add horizontal coordinates to get {x+u} and vertical coordinates to get {y+v}.")
    scene = Scene("teaching","Add vectors tip to tail",narration=narration,source_excerpt=match[0],
                  teaching_role="worked_example",visual={"type":"vector_addition","vectors":[[x,y],[u,v]],
                  "layers":["coordinate diagram","component calculation","animated vector guide"],
                  "guide_phrases":["first vector moves","second vector starts","result points"]})
    index = next((i for i,s in enumerate(plan.scenes) if s.teaching_role in ("guided_practice","recap")
                  or s.kind in ("quiz","flashcard","summary")),len(plan.scenes))
    plan.scenes.insert(index,scene)


def draw_vector_addition(scene, progress, style):
    from .composition import composition_surface
    from .teaching_visuals import arrow, fitting_label, label

    spec = scene.visual
    frame, ink = composition_surface(spec,style)
    draw = ImageDraw.Draw(frame)
    (x,y),(u,v) = spec["vectors"]
    total = x+u,y+v
    largest = max(1,abs(x),abs(y),abs(total[0]),abs(total[1]))
    scale = 300 / largest
    origin = (600,565)
    end_a = (600+x*scale,565-y*scale)
    end_total = (600+total[0]*scale,565-total[1]*scale)
    mint, gold, blue = "#7ce8ce","#f8c17d","#98c5ff"
    fitting_label(draw,scene.title,960,89,1750,ink,66)
    draw.rounded_rectangle((85,208,1115,915),24,fill="#1a3147")
    draw.line((143,565,1055,565),fill="#97aebd",width=3)
    draw.line((600,252,600,877),fill="#97aebd",width=3)
    label(draw,1023,583,"x",31,"#edf5fa")
    label(draw,620,258,"y",31,"#edf5fa")
    label(draw,618,585,"0",29,"#edf5fa")
    cues = spec.get("guide_reveal_fractions") or (.08,.37,.67)
    arrows = [(origin,end_a,mint),(end_a,end_total,gold),(origin,end_total,blue)]
    for cue,(start,end,color) in zip(cues,arrows):
        amount = min(1,max(0,(progress-cue)*6))
        arrow(draw,start,end,color,amount)
    draw.rounded_rectangle((1180,208,1820,915),24,fill="#edf5f2")
    label(draw,1225,260,"Add each coordinate",41,"#183642",True)
    values = [(f"First vector  ({x}, {y})",mint),
              (f"Second vector  ({u}, {v})",gold),
              (f"Result  ({total[0]}, {total[1]})",blue)]
    for i,((text,color),cue) in enumerate(zip(values,cues)):
        if progress>=cue:
            draw.ellipse((1227,388+i*125,1255,416+i*125),fill=color,outline="#395566",width=2)
            label(draw,1280,376+i*125,text,38,"#183642")
    if progress>=cues[-1]:
        label(draw,1225,806,f"({x} + {u}, {y} + {v})",39,"#21594e",True)
    return frame
