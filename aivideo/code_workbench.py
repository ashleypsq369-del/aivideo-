"""Animated source editor and observed result for code-bearing demonstrations."""
import re

from PIL import ImageDraw

from .composition import composition_surface
from .teaching_visuals import code_font, fitting_label, label

CODE = re.compile(r"<[/!]?[a-z][^>]*>|\b(?:const|let|for|if|def|class|import|SELECT|CREATE|FROM|git|npm|python|mkdir|cd|pwd|ls)\b|[{};]", re.I)


def code_bearing(text):
    lines = text.splitlines()
    return bool(CODE.search(text)) and (len(lines) >= 2 or "<" in text or ";" in text)


def draw_code_workbench(scene, progress, style="auto"):
    spec = scene.visual
    source, result = spec["panels"]
    frame, ink = composition_surface(spec, style)
    draw = ImageDraw.Draw(frame)
    fitting_label(draw, scene.title, 960, 86, 1690, ink, 64)
    # The three views refer to the same scene: file, changed code, observed result.
    draw.rounded_rectangle((72,184,1848,938),26,fill="#102239",outline="#4d7189",width=3)
    draw.rounded_rectangle((72,184,1848,258),26,fill="#203951")
    label(draw,118,203,"●  ●  ●",28,"#82b9bb")
    label(draw,292,204,"SOURCE  →  RESULT",29,"#eff7fb",True)
    draw.rectangle((88,270,383,921),fill="#162d42")
    label(draw,116,302,"PROJECT",29,"#83dacd",True)
    filename = "index.html" if "<" in source else "lesson.py" if re.search(r"\bdef\b",source) else "lesson.js" if re.search(r"\b(?:const|let)\b",source) else "source.txt"
    label(draw,116,370,"▸ " + filename,31,"#e9f2ff")
    label(draw,116,425,"▸ output",30,"#9ab4c8")
    draw.line((410,273,410,920),fill="#41657c",width=3)
    draw.line((1225,273,1225,920),fill="#41657c",width=3)
    label(draw,452,302,"EDIT ONE PART",29,"#83dacd",True)
    label(draw,1270,302,"OBSERVE",29,"#ffc786",True)
    lines = [line.expandtabs(2) for line in source.splitlines() if line.strip()] or [source]
    visible = min(len(lines),max(1,int(progress*(len(lines)+1))))
    for index,line in enumerate(lines[:min(visible,11)]):
        y=382+index*46
        label(draw,451,y,str(index+1).rjust(2),24,"#718da4")
        fitting_label(draw,line[:95],824,y,680,"#a9d9f9" if index==visible-1 else "#e8f2fb",29)
    if progress >= .45:
        draw.rounded_rectangle((1260,382,1797,833),20,fill="#eaf5f3")
        for index,line in enumerate(result.splitlines()[:7]):
            if progress < .52+index*.06: break
            fitting_label(draw,line[:95],1525,423+index*56,490,"#173b4a",30)
    draw.rounded_rectangle((434,868,1800,891),10,fill="#31536b")
    draw.rounded_rectangle((434,868,434+int(1366*min(1,progress)),891),10,fill="#7ae2cc")
    return frame
