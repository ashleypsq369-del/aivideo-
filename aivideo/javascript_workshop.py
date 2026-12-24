"""Beginner demonstrations for the first browser JavaScript lesson."""
from functools import lru_cache
from pathlib import Path
import re

from PIL import ImageFont

from .models import Scene
from .expression_visual import expression_spec


def javascript_scenes():
    examples = [
        ("script loading", "Connect HTML to JavaScript",
         '<script src="script.js" defer></script>', "index.html → script.js → browser runs it",
         "Start with two files in the same folder. The HTML file describes the page. The JavaScript file contains instructions for the browser. The script tag connects them. Its source address says to look for script dot JS beside the HTML file. Defer lets the browser read the document first and then run the script. Save both files and reload the page. Editing the JavaScript on disk does not rerun the current page by itself. Reloading gives the browser another chance to read and run the saved file."),
        ("simple statements", "Predict what the browser computes",
         'const total = 3 + 4;\nconsole.log(total);', "3 + 4 → 7 → display in Console",
         "These are two simple statements. A statement is an instruction the browser can execute. For the first one, the browser evaluates the addition on the right and gives the result the name total. Const declares a name that cannot be reassigned. On the second line, the browser looks up that name and passes its value to console dot log. The value is seven. Predict what changes if you replace four with six. Only the stored result and the printed value change. The two statements still run in the same order."),
        ("console", "Find the result in the Console",
         'console.log("Script loaded");\nconsole.log(3 + 4);', "Page: unchanged\nConsole: Script loaded, then 7",
         "The Console is a place to inspect messages from your page. Console dot log sends a message there. It does not insert text into the web page, so the page can look unchanged while the script works. Open the Console and reload. The first message confirms that execution reached the first line. The number under it comes from the next line. Change the message to Page restarted and reload again. Seeing that new text proves the browser is running the version you just saved."),
        ("DevTools", "Trace the script request",
         '<script src="scripts.js" defer></script>\n<script src="script.js" defer></script>', "Wrong address → request failed\nCorrect address → script loads",
         "DevTools is the browser's inspection panel. The Console shows messages and errors. Network shows requests for files the page needs. Open Network, reload, and look for the script request. The page asks for scripts dot JS, with an extra s, but the file in the folder is script dot JS. Because that request fails, the browser has no script to run. Fix the address, save the HTML, and reload. Verify that the request now succeeds, then check the Console for your message. The two panels provide different evidence about the same fix."),
        ("debugging cycle", "Change one thing and test again",
         'const total = 3 + 6;\nconsole.log(totl);', "Before: ReferenceError\nAfter logging total: 9",
         "Use a debugging cycle when the file loads but the expected message is missing. First observe the ReferenceError. A name in the running code has no matching declaration. The browser says it cannot find the name used on the second line. Next test a possible explanation, called a hypothesis. Perhaps the name on the second line differs from the declaration. Compare totl with total. Correct just that spelling and run the same input again. Now the Console prints nine. That confirms why this case failed. If the error persisted, you would check the line number and whether the revised file was saved."),
        ("script loading", "Connect the project and verify each layer",
         'index.html\nstyle.css\nscript.js', "HTML: heading visible\nCSS: heading styled\nJS: message in Console",
         "Start with your Week One webpage. Confirm that the browser shows the heading from HTML. Next use the linked stylesheet to give the heading a visible colour, and verify the page still loads. Then connect the JavaScript file and log a message with the page name. Test one layer at a time. If the heading appears but has the default colour, inspect the stylesheet request. If the page is styled but the Console has no message, inspect script loading and check for an error on the first line that should run."),
        ("simple statements", "Test another input independently",
         'const tickets = 4 + 5;\nconsole.log(tickets);', "Predict 9\nChange 5 to 8 → predict 12",
         "Make another version using two quantities from your own page. Write the expected total before you run the script. Reload and compare your result with the Console. Then change just one quantity and repeat the test. If the browser still prints the old value, check you saved the file the script tag actually points to. Explain the job of each line in your own words. Your evidence is a working page, a successful script request and two console results that agree with your predictions. Finally test a value of zero. Keep one quantity unchanged and set the other to zero. The printed value should now equal the unchanged quantity. If it appears twice, clear the Console and reload once. That gives you one fresh run to inspect."),
    ]
    workbenches = {
        "Connect HTML to JavaScript": ("loader",["file describes the page","script tag connects","Save both files"]),
        "Find the result in the Console": ("console",["Open the Console","number under it","Change the message"]),
        "Trace the script request": ("network",["open Network","request fails","reload"]),
        "Change one thing and test again": ("debug",["First observe","Correct just that spelling","prints nine"]),
        "Connect the project and verify each layer": ("project",["shows the heading","linked stylesheet","connect the JavaScript file"]),
        "Test another input independently": ("inputs",["expected total","change just one quantity","value of zero"]),
    }
    scenes = []
    for concept,title,code,result,spoken in examples:
        visual = {"type":"demo","panels":[code,result],"panel_headings":["Source","Evidence in the browser"],
                  "explains_concepts":[concept]}
        if title == "Predict what the browser computes":
            visual.update(expression_spec("3 + 4"))
        else:
            mode,cues = workbenches[title]
            visual.update(type="javascript_workbench",mode=mode,guide_phrases=cues,
                          layers=["syntax-highlighted editor","browser tool or output","animated code-to-result guide"])
        scenes.append(Scene("teaching",title,narration=spoken,teaching_role="explain",source_excerpt=concept,visual=visual))
    return scenes


@lru_cache(maxsize=32)
def _editor_font(size):
    path = Path(__file__).resolve().parents[1] / "visual_library" / "JetBrainsMono-Regular.ttf"
    return ImageFont.truetype(str(path), size)


@lru_cache(maxsize=128)
def _source_line(line, width):
    from PIL import Image, ImageDraw

    layer = Image.new("RGBA", (width, 55))
    draw = ImageDraw.Draw(layer)
    font = _editor_font(34)
    size = min(34, int(34 * width / max(1, font.getlength(line))))
    font = _editor_font(max(12, size))
    x = 0
    for token in re.findall(r'"[^"]*"|[a-zA-Z_]+|[0-9]+|.', line):
        color = "#eefaff"
        if token.startswith('"'):
            color = "#8fe8bd"
        elif token.isdigit():
            color = "#ffca8e"
        elif token in {"console", "const", "script", "h1", "color", "log"}:
            color = "#a8c6ff"
        draw.text((x, 0), token, font=font, fill=color)
        x += font.getlength(token)
    return layer


@lru_cache(maxsize=3)
def _computing_icon(name):
    from PIL import Image, ImageDraw

    icon = Image.new("RGBA", (72, 72))
    draw = ImageDraw.Draw(icon)
    if name == "folder":
        draw.rounded_rectangle((3, 12, 36, 44), radius=6, fill="#437eac")
        draw.rounded_rectangle((3, 21, 68, 62), radius=6, fill="#437eac")
        draw.rounded_rectangle((5, 28, 68, 61), radius=5, fill="#82d4f4")
    elif name == "file":
        draw.polygon([(12,5),(44,5),(60,21),(60,66),(12,66)], fill="#e1f1ed")
        draw.polygon([(44,5),(60,21),(44,21)], fill="#76b0bf")
        for y in (32,41,50):
            draw.line((21,y,49,y), fill="#46758a", width=3)
    else:
        draw.rounded_rectangle((2,9,69,54), radius=5, fill="#90bcce")
        draw.rectangle((8,15,63,46), fill="#284b65")
        draw.line((36,54,36,62),fill="#90bcce",width=5)
        draw.line((23,64,49,64),fill="#90bcce",width=5)
    return icon


def _draw_file_route(frame, draw, mode, phase, progress):
    from .teaching_visuals import arrow, label

    nodes = [(165, "folder", "Project"), (430, "file", "script.js"), (695, "monitor", "Browser")]
    for index, (x, art, caption) in enumerate(nodes):
        icon = _computing_icon(art)
        frame.paste(icon, (x, 700), icon)
        label(draw, x+36, 784, caption, 26, "#c6e0ef", False, "mt")
        if index < 2:
            arrow(draw, (x+91, 738), (x+237, 738), "#7ae4cb", min(1, max(0, progress*4-index)))
    if mode == "network" and phase < 2:
        draw.line((567,717,602,755), fill="#ff9e9b", width=7)
        draw.line((602,717,567,755), fill="#ff9e9b", width=7)


def draw_javascript_workbench(scene,progress,style):
    from PIL import ImageDraw
    from .technical_visuals import board_background
    from .teaching_visuals import arrow,fitting_label,label

    spec=scene.visual
    mode=spec["mode"]
    cues=spec.get("guide_reveal_fractions") or (.10,.42,.72)
    phase=min(2,max(0,sum(progress>=cue for cue in cues)-1))
    frame=board_background(style in ("classic","whiteboard","kawaii","anime")).copy()
    draw=ImageDraw.Draw(frame)
    ink="#eefaff" if style not in ("classic","whiteboard","kawaii","anime") else "#183849"
    mint,amber,coral="#79e3cf","#ffca8e","#ff9e9b"
    fitting_label(draw,scene.title,960,100,1720,ink,66)
    for x,w in ((95,800),(1005,820)):
        draw.rounded_rectangle((x+13,294,x+w+13,893),29,fill="#0b2132")
        draw.rounded_rectangle((x,275,x+w,876),29,fill="#152d45",outline="#456780",width=2)
        draw.rounded_rectangle((x,275,x+w,360),29,fill="#29475e")
    filename="index.html" if mode in ("loader","network","project") else "script.js"
    if mode == "project":
        filename = ("index.html", "style.css", "script.js")[phase]
    label(draw,140,300,filename,37,mint,True)
    label(draw,1050,300,{"network":"DevTools · Network","loader":"Browser · Script loading",
                         "project":"Browser · Project preview"}.get(mode,"DevTools · Console"),37,amber,True)
    code=spec["panels"][0].splitlines()
    if mode == "project":
        code = [
            ["<h1>My Week One page</h1>"],
            ["h1 {", "  color: #177969;", "}"],
            ['console.log("Week One page loaded");'],
        ][phase]
    elif mode == "console" and phase == 2:
        code[0] = 'console.log("Page restarted");'
    elif mode=="network":
        code=[code[0 if phase<2 else 1]]
    elif mode=="debug" and phase>=1:
        code[1]="console.log(total);"
    elif mode=="inputs" and phase:
        code[0]=f"const tickets = 4 + {8 if phase==1 else 0};"
    active=min(len(code)-1,phase)
    for i,line in enumerate(code):
        y=427+i*78
        if i==active:
            draw.rounded_rectangle((116,y-12,875,y+54),14,fill="#2d546b")
        label(draw,140,y,str(i+1),32,"#97b5ce")
        line_image = _source_line(line, 650)
        frame.paste(line_image, (204, y), line_image)
    if mode in ("network", "loader"):
        _draw_file_route(frame, draw, mode, phase, progress)
    arrow(draw,(908,554),(991,554),mint,min(1,progress*3))
    # Carry a visible pulse from the edited source to its result on each cue.
    start = cues[phase]
    stop = cues[phase + 1] if phase + 1 < len(cues) else 1.0
    travel = (progress - start) / max(0.001, stop - start)
    if 0 <= travel <= 1:
        px = 905 + int(85 * min(1, travel * 3))
        draw.ellipse((px-8,546,px+8,562), fill=amber)
    if mode=="network":
        label(draw,1052,419,"Name",34,mint,True)
        label(draw,1500,419,"Status",34,mint,True)
        filename="script.js" if phase==2 else "scripts.js"
        color=mint if phase==2 else coral
        label(draw,1052,520,filename,43,"#f5fbff")
        label(draw,1500,520,"Loaded" if phase==2 else "Failed",40,color,True)
    elif mode=="project":
        draw.rounded_rectangle((1050,403,1770,708),15,fill="#ecf8f1")
        label(draw,1125,468,"My Week One page",64,"#177969" if phase else "#203a53",True)
        if phase==2:
            label(draw,1060,756,"> Week One page loaded",35,mint)
    else:
        outputs={"loader":["Read index.html","Request script.js","Execute script.js"],
                 "console":["Script loaded","7","Page restarted"],
                 "debug":["ReferenceError: totl is not defined","Saved: console.log(total)","9"],
                 "inputs":["9","12","4"]}[mode]
        visible = outputs[:phase+1]
        if mode == "debug":
            visible = [outputs[0]] if phase < 2 else ["9"]
        if mode == "console" and phase == 2:
            visible = ["Page restarted", "7"]
        for i,line in enumerate(visible):
            color=coral if mode=="debug" and phase<2 else mint if i==phase else "#f0f7ff"
            label(draw,1050,430+i*78,"> "+line,35,color,i==phase)
    return frame

def select_console_trace(scene):
    """Recognize a complete numeric example using only its supplied code and output."""
    spec = scene.visual
    panels = spec.get("panels", [])
    if spec.get("type") != "demo" or len(panels) != 2:
        return
    match = re.fullmatch(
        r"\s*const\s+([A-Za-z_$][\w$]*)\s*=\s*(-?\d{1,7})\s*\+\s*(-?\d{1,7})\s*;?"
        r"\s*console\.log\(\s*\1\s*\)\s*;?\s*", panels[0])
    if match and str(int(match[2]) + int(match[3])) == panels[1].strip():
        spec.update(type="console_trace", variable=match[1], operands=[match[2], match[3]],
                    layers=["source expression", "named value", "console output"])


def draw_console_trace(scene, progress, style):
    from PIL import ImageDraw
    from .technical_visuals import board_background
    from .teaching_visuals import fitting_label, label

    frame = board_background(False).copy()
    draw = ImageDraw.Draw(frame)
    spec = scene.visual
    left, right = spec["operands"]
    value = spec["panels"][1].strip()
    fitting_label(draw, scene.title, 960, 95, 1740, "#eefaff", 62)
    fitting_label(draw, spec["panels"][0].splitlines()[0], 960, 245, 1610, "#baddff", 52)
    travel = min(1, max(0, (progress - .1) / .34))
    for x, number, color in [(520, left, "#7ae4cb"), (1400, right, "#ffc280")]:
        cx = round(x + (960 - x) * travel)
        if travel < 1:
            draw.ellipse((cx-84,396,cx+84,564),fill=color)
            fitting_label(draw, number, cx, 440, 140, "#102638", 54)
    if travel >= 1:
        fitting_label(draw, spec["variable"] + " = " + value, 960, 425, 1500, "#7ae4cb", 76)
    draw.rounded_rectangle((290,670,1630,908),24,fill="#102336",outline="#49849b",width=3)
    label(draw,340,704,"Console",38,"#a8c6ff",True)
    if progress >= .64:
        label(draw,340,790,"> " + value,65,"#e8fff5",True)
    return frame
