"""Offline diagrams for common computing concepts."""
from functools import lru_cache
import re

from PIL import Image, ImageDraw

from .models import Scene

WORKFLOWS = (
    ("DNS lookup", ("dns","resolver","ip address"), ("Client","DNS resolver","IP address"),
     ("Ask for the domain name","Look up the answer","Return the address"),
     ("sends a request","cached answer","response contains"),
     "The client needs an address for the domain. It sends a request to a DNS resolver. "
     "The resolver may use a cached answer or look it up. In this example the response contains an IP address. "
     "That answer tells the client where it can try to connect next."),
    ("Compiler front end", ("compiler","tokens","abstract syntax tree"),
     ("Source code","Tokens","Abstract syntax tree"),
     ("Read the input","Group characters into tokens","Organise the syntax"),
     ("Start with source code","groups characters into tokens","abstract syntax tree"),
     "Start with source code. Lexical analysis groups characters into tokens. Parsing then applies the rules "
     "of the language to arrange those tokens into an abstract syntax tree. The tree describes the program's structure. "
     "Later compiler stages can use that structure to check and transform the program."),
    ("CPU instruction cycle", ("fetch","decode","execute","instruction"),
     ("Fetch","Decode","Execute"),
     ("Retrieve the instruction","Determine the operation","Carry out the operation"),
     ("Fetch retrieves","Decode determines","Execute carries"),
     "Fetch retrieves the instruction the processor will work on. Decode determines which operation the "
     "instruction specifies. Execute carries out that operation. These are logical stages. Real processors "
     "can overlap stages of different instructions, so this diagram traces one instruction without assuming "
     "that the entire processor handles only one at a time."),
    ("Database index lookup", ("database","index","query"),
     ("Query predicate","Index lookup","Matching rows"),
     ("Identify the search key","Find candidate entries","Return qualifying records"),
     ("starts with a condition","use an index","check the remaining conditions"),
     "The query starts with a condition, such as a match on a customer identifier. "
     "The database may use an index to find candidate entries for that identifier. "
     "It can then check the remaining conditions and return the qualifying rows. "
     "Whether it uses the index depends on the plan and the cost of retrieving those rows."),
    ("Cache miss", ("cache miss","cache line","main memory"),
     ("CPU request","Cache miss","Fill cache line"),
     ("Ask for data","Requested line is absent","Bring data from a lower level"),
     ("processor asks","cache miss means","fill the cache line"),
     "The processor asks for data at an address. A cache miss means the needed line is absent from the cache being checked. "
     "The request moves to the next level, which could be another cache or main memory. "
     "The system can fill the cache line with the returned data and supply the requested value to the processor."),
    ("Git snapshot workflow", ("working tree","staging","commit"),
     ("Working tree","Staging area","Commit"),
     ("Edit a file","Select the version to record","Save a snapshot"),
     ("edit a file","staging area holds","commit records"),
     "When you edit a file, the change is in the working tree. The staging area holds the versions you select for the next snapshot. "
     "A commit records that staged snapshot in the repository. "
     "If you edit a file again after staging it, the newer edit stays in the working tree until you stage it again."),
)


def add_technical_workflow(plan, source):
    from .composition import select_icon

    for title, terms, labels, actions, cues, narration in WORKFLOWS:
        if not all(re.search(r"(?<!\w)"+re.escape(term)+r"(?!\w)",source,re.I) for term in terms):
            continue
        if any(scene.title == title for scene in plan.scenes):
            continue
        evidence = [re.search(r"(?<!\w)"+re.escape(term)+r"(?!\w)",source,re.I)[0] for term in terms]
        scene = Scene("teaching",title,narration=narration,source_excerpt=evidence[0],teaching_role="explain",
                      visual={"type":"technical_workflow","labels":labels,"actions":actions,
                              "source_terms":evidence,"guide_phrases":cues,
                              "assets":[select_icon(name) for name in labels],
                              "layers":["technical diagram","source terminology","animated path"]})
        insert = next((i for i,s in enumerate(plan.scenes) if s.teaching_role in ("guided_practice","recap")
                       or s.kind in ("quiz","flashcard","summary")),len(plan.scenes))
        plan.scenes.insert(insert,scene)


@lru_cache(maxsize=2)
def board_background(light):
    """Plate artwork is generated from local drawing primitives."""
    top,bottom = ((224,240,235),(205,224,236)) if light else ((11,26,46),(15,53,66))
    plate = Image.new("RGB",(1920,1080))
    draw = ImageDraw.Draw(plate)
    for y in range(1080):
        color = tuple(round(a+(b-a)*y/1080) for a,b in zip(top,bottom))
        draw.line((0,y,1920,y),fill=color)
    color = "#b7d4d5" if light else "#25475a"
    for band in (0,1):
        for i in range(9):
            x = i*240-40
            y = 120+band*815+(i%3)*28
            draw.line((x-180,y,x,y,x+48,y-48,x+115,y-48),fill=color,width=3)
            draw.ellipse((x+107,y-56,x+123,y-40),outline=color,width=3)
    for x,y in ((1570,107),(225,960)):
        draw.rounded_rectangle((x,y,x+120,y+110),15,outline=color,width=4)
        for dx in range(18,110,19):
            draw.line((x+dx,y-15,x+dx,y),fill=color,width=4)
            draw.line((x+dx,y+110,x+dx,y+125),fill=color,width=4)
    return plate


def draw_technical_workflow(scene,progress,style):
    from .composition import icon_mask
    from .teaching_visuals import arrow,fitting_label,label

    spec = scene.visual
    light = style in ("whiteboard","classic","kawaii","anime")
    frame = board_background(light).copy()
    draw = ImageDraw.Draw(frame)
    ink = "#132f43" if light else "#edf9ff"
    accent = "#177863" if light else "#7ce7cd"
    cues = spec.get("guide_reveal_fractions") or (.05,.34,.66)
    active = min(2,max(0,sum(progress>=cue for cue in cues)-1))
    fitting_label(draw,scene.title,960,86,1450,ink,68)
    for index,(name,action) in enumerate(zip(spec["labels"],spec["actions"])):
        x = 110+index*600
        color = "#d3ece5" if light else "#173749"
        draw.rounded_rectangle((x,334,x+500,720),28,fill=color,outline=accent if index==active else None,width=5)
        mask = icon_mask(spec["assets"][index])
        if mask is not None:
            frame.paste(accent,(x+210,387),mask.resize((80,80)))
        fitting_label(draw,name,x+250,518,450,ink,42)
        fitting_label(draw,action,x+250,625,450,ink,33)
        if index and index<=active:
            arrow(draw,(x-90,528),(x-12,528),accent,min(1,(progress-cues[index])*7))
    if scene.title == "DNS lookup" and active >= 1:
        label(draw,112,752,"Cache hit → use saved answer",35,ink,True)
        label(draw,990,752,"Cache miss → look it up",35,ink,True)
    label(draw,118,820,"Terms in this example",34,accent,True)
    fitting_label(draw,"  ·  ".join(spec["source_terms"]),960,895,1520,ink,37)
    return frame
