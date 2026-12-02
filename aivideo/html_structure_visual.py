"""Render the structure of supplied HTML examples without executing them."""
import re
from html.parser import HTMLParser

from PIL import ImageDraw

from .technical_visuals import board_background
from .teaching_visuals import fitting_label, label


class ElementReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        parent = self.stack[-1] if self.stack else None
        self.elements.append(dict(tag=tag, parent=parent, text=""))
        if tag not in ("meta", "link", "br", "hr", "img", "input", "source", "area", "base", "col", "embed", "param", "track", "wbr"):
            self.stack.append(len(self.elements)-1)

    def handle_endtag(self, tag):
        for pos in range(len(self.stack)-1, -1, -1):
            if self.elements[self.stack[pos]]["tag"] == tag:
                del self.stack[pos:]
                break

    def handle_data(self, data):
        if self.stack:
            self.elements[self.stack[-1]]["text"] += data


def direct_html_example(scene):
    spec = scene.visual
    if spec.get("type") != "demo" or scene.teaching_role != "explain" or not spec.get("panels"):
        return
    source = spec["panels"][0].strip()
    if not source.startswith("<"):
        return
    reader = ElementReader()
    reader.feed(source)
    nodes = reader.elements
    if not nodes or len(nodes) > 7:
        return
    tag = nodes[0]["tag"]
    pattern = re.fullmatch(r"(<[a-zA-Z][^>]*>)([^<>]+)(</[a-zA-Z][^>]*>)", source)
    if pattern and tag in ("p", "h1", "h2", "h3", "span", "div", "strong", "em"):
        spec.update(type="html_anatomy", pieces=list(pattern.groups()),
                    layers=["opening tag", "visible content", "closing tag"])
    elif len(nodes)==2 and nodes[0]["text"].strip() and nodes[0]["text"]==nodes[1]["text"] and {n["tag"] for n in nodes} & {"h1","h2","h3"}:
        spec.update(type="html_semantics", elements=nodes,
                    layers=["source tags", "rendered text", "element roles"])
    elif tag=="html" and any(n["parent"] is not None for n in nodes):
        spec.update(type="html_tree", elements=nodes,
                    layers=["source markup", "parent-child branches", "element nodes"])


    anchors = {
        "html_anatomy": ["opening tag starts", "text is the paragraph", "slash in the closing tag"],
        "html_semantics": ["generic div", "h two element", "levels describe"],
        "html_tree": ["Now find", "first branch", "second branch"],
    }.get(spec["type"], [])
    if anchors and all(a.lower() in scene.narration.lower() for a in anchors):
        spec["guide_phrases"] = anchors


def draw_html_structure(scene, progress, style):
    spec = scene.visual
    frame = board_background(False).copy()
    draw = ImageDraw.Draw(frame)
    cues = spec.get("guide_reveal_fractions") or (0, .29, .57)
    white, mint, amber, blue = "#f1faff", "#7ee6c8", "#ffd08e", "#9acaff"
    fitting_label(draw, scene.title, 960, 85, 1720, white, 65)
    if spec["type"] == "html_anatomy":
        pieces = spec["pieces"]
        for i,(x,part,caption,color) in enumerate(zip((335,960,1585),pieces,("Opening tag","Visible content","Closing tag"),(mint,white,amber))):
            fraction = max(0,min(1,(progress-cues[i])*10))
            fitting_label(draw,part,x,470,555,color,63)
            if fraction:
                end = 565+round(90*fraction)
                draw.line((x,560,x,end), fill=color,width=5)
                if fraction==1:
                    fitting_label(draw,caption,x,688,560,color,44)
    elif spec["type"] == "html_semantics":
        for i,node in enumerate(spec["elements"]):
            x=465+i*990
            tag=node["tag"]
            heading=tag in ("h1","h2","h3")
            fitting_label(draw,"<"+tag+">",x,300,720,blue,60)
            if progress>=cues[i]:
                draw.line((x,402,x,440+int(85*min(1,(progress-cues[i])*8))),fill=mint,width=5)
                fitting_label(draw,node["text"],x,555,780,white,80 if heading else 48)
            if progress>=cues[2]:
                role="Heading level "+tag[1:] if heading else "Generic container" if tag=="div" else tag
                fitting_label(draw,role,x,765,800,amber,45)
    else:
        nodes=spec["elements"]
        centers={}
        for i,node in enumerate(nodes):
            parent=node["parent"]
            depth=0 if parent is None else centers[parent][2]+1
            x,y=660+depth*180,230+i*min(125,680//len(nodes))
            centers[i]=(x,y,depth)
            if progress < (cues[i] if len(nodes)==3 else i/len(nodes)):
                continue
            if parent is not None:
                px,py,_=centers[parent]
                draw.line((px,py,px,y,x,y), fill=blue,width=6)
            draw.ellipse((x-15,y-15,x+15,y+15),fill=mint)
            label(draw,x+36,y-28,"<"+node["tag"]+">",50,white,True)
        if spec["panels"][0].lower().startswith("<!doctype"):
            fitting_label(draw,"<!DOCTYPE html>",960,920,1400,amber,46)
    return frame
