"""A local visual demonstration of a click handler that increments a counter."""
import re
from PIL import ImageDraw
from .technical_visuals import board_background
from .teaching_visuals import fitting_label


def direct_counter(scene):
    spec = scene.visual
    if spec.get("type") not in ("demo", "layered_explainer") or scene.teaching_role != "explain":
        return
    source = (spec.get("panels") or [""])[0]
    count = re.search(r"\blet\s+(\w+)\s*=\s*(\d{1,6})\s*;", source)
    if not count:
        return
    variable, initial = count.groups()
    # Match the complete simple callback. Other events and conditional handlers need their own model.
    callback = re.search(r"(\w+)\.addEventListener\(\s*['\"]click['\"]\s*,\s*\(\s*\)\s*=>\s*\{?\s*"
                         + re.escape(variable) + r"\s*(?:\+\+|\+=\s*1)\s*;?\s*\}?\s*\)", source[count.end():])
    if callback:
        spec.update(type="click_counter", target=callback[1], variable=variable, initial=int(initial),
                    layers=["click target and pointer", "handler invocation", "counter value"])


def draw_click_counter(scene, progress, style):
    frame = board_background(False).copy()
    draw = ImageDraw.Draw(frame)
    spec = scene.visual
    fitting_label(draw,scene.title,960,90,1730,"#edfaff",65)
    fitting_label(draw,spec["target"],370,315,530,"#9adbcf",44)
    pressed = .27 <= progress < .42
    top = 460 if pressed else 446
    draw.rounded_rectangle((155,top,585,top+145),50,fill="#278779" if pressed else "#85e5cc")
    fitting_label(draw,"Click",370,top+35,340,"#102d38",56)
    t=min(1,progress/.29)
    x,y=round(635-230*t),round(780-215*t)
    draw.polygon([(x,y),(x+10,y+70),(x+29,y+48),(x+57,y+47)],fill="white",outline="#23394e",width=3)
    draw.line((610,520,1290,520),fill="#33566a",width=6)
    if progress>=.3:
        pulse=min(1,(progress-.3)/.37)
        px=610+int(pulse*680)
        draw.ellipse((px-18,502,px+18,538),fill="#ffc080")
    fitting_label(draw,"click handler",950,380,605,"#ffc080",48)
    fitting_label(draw,spec["variable"]+"++",950,615,610,"#edfaff",48)
    draw.ellipse((1325,375,1615,665),outline="#9acaff",width=10)
    fitting_label(draw,str(spec["initial"]+int(progress>=.67)),1470,454,230,"#edfaff",77)
    fitting_label(draw,spec["variable"],1470,718,565,"#9acaff",48)
    return frame
