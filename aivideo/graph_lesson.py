"""Render a source-provided straight-line equation as a moving point."""
import re

from PIL import ImageDraw

from .models import Scene

LINE = re.compile(r"\bgraph\s+y\s*=\s*(-?\d{1,2})\s*x\s*([+-])\s*(\d{1,2})(?!\w|\.\d|\s*[+*/^=-])",re.I)


def add_graph_example(plan, source):
    match = LINE.search(source)
    if not match or any(scene.visual.get("type")=="straight_line_graph" for scene in plan.scenes):
        return
    slope = int(match[1])
    intercept = int(match[3]) * (1 if match[2]=="+" else -1)
    narration = (f"Start at the vertical axis, where x is zero. The graph crosses it at {intercept}. "
                 f"Move one unit to the right. Multiply that input by {slope} and add {intercept}. "
                 f"The output is {slope+intercept}. Now move one unit farther to the right. "
                 f"The output is {2*slope+intercept}. The slope tells you how much the output changes "
                 "for each one-unit increase in the input.")
    scene = Scene("teaching","Trace the line one input at a time",narration=narration,
                  source_excerpt=match[0],teaching_role="explain",
                  visual={"type":"straight_line_graph","slope":slope,"intercept":intercept,
                          "layers":["coordinate graph","computed coordinates","animated point and guides"],
                          "guide_phrases":["vertical axis","Move one unit","move one unit farther"]})
    index = next((i for i,s in enumerate(plan.scenes) if s.teaching_role in ("guided_practice","recap")
                  or s.kind in ("quiz","flashcard","summary")),len(plan.scenes))
    plan.scenes.insert(index,scene)


def draw_straight_line(scene, progress, style):
    from .composition import composition_surface
    from .teaching_visuals import fitting_label, label

    spec = scene.visual
    m,b = spec["slope"], spec["intercept"]
    frame,ink = composition_surface(spec,style)
    draw = ImageDraw.Draw(frame)
    fitting_label(draw,scene.title,960,88,1680,ink,66)
    draw.rounded_rectangle((85,207,1100,903),24,fill="#192f44")
    draw.rounded_rectangle((1160,207,1835,903),24,fill="#edf5f2")
    low,high = min(0,b-m,b+3*m)-1, max(0,b-m,b+3*m)+1
    xy = lambda x,y: (290 + 238*x, 822 - (y-low)*515/(high-low))
    dark_light = "#d2e4ee"
    draw.line((xy(-.7,0),xy(3.1,0)),fill=dark_light,width=3)
    draw.line((xy(0,low),xy(0,high)),fill=dark_light,width=3)
    for value in sorted({round(low+(high-low)*i/5) for i in range(6)}):
        _, py = xy(0,value)
        draw.line((277,py,296,py),fill=dark_light,width=2)
        if value:
            label(draw,264,py,str(value),27,dark_light,anchor="rm")
    for x in (0,1,2,3):
        px,py = xy(x,0)
        label(draw,px+10,py+10,str(x),29,dark_light)
    label(draw,1040,xy(3,0)[1]-42,"x",32,dark_light,True)
    label(draw,305,274,"y",32,dark_light,True)
    draw.line((xy(-.7,b-.7*m),xy(3.1,b+3.1*m)),fill="#72dbc8",width=7)
    cues = spec.get("guide_reveal_fractions") or (.08,.31,.65)
    active = min(2,max(0,sum(progress>=cue for cue in cues)-1))
    position = active if active==0 else active-1+min(1,max(0,(progress-cues[active])*7))
    px,py = xy(position,m*position+b)
    draw.line((xy(position,0),(px,py),xy(0,m*position+b)),fill="#ffc981",width=3)
    draw.ellipse((px-14,py-14,px+14,py+14),fill="#ffc981")
    sign = "+" if b>=0 else "−"
    label(draw,1210,273,f"y = {m}x {sign} {abs(b)}",53,"#174343",True)
    for x in range(active+1):
        y = 445+x*120
        text = f"x = {x}  →  y = {m} × {x} {sign} {abs(b)} = {m*x+b}"
        fitting_label(draw,text,1495,y,580,"#183642",39)
    return frame
