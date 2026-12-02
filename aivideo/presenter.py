"""Local shaded 3D presenter busts and speech-to-mouth animation."""
import json
import math
import os
from functools import lru_cache
from pathlib import Path
import shutil
import subprocess

import numpy as np
from PIL import Image


def face_for_voice(voice):
    return "male" if voice in ("am_michael", "bm_george") else "female"


def mouth_cues(audio_path):
    root = Path(__file__).resolve().parents[1] / "tools" / "rhubarb"
    exe = os.getenv("AIVIDEO_RHUBARB") or shutil.which("rhubarb") or next(root.glob("*/rhubarb.exe"), None)
    if not exe:
        return []
    try:
        result = subprocess.run([str(exe), "-r", "phonetic", "-f", "json", str(audio_path)],
                                capture_output=True, check=True, timeout=120)
        return [(float(c["start"]), float(c["end"]), c["value"])
                for c in json.loads(result.stdout)["mouthCues"]]
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return []


@lru_cache(maxsize=48)
def portrait(face, mouth="X", blink=False):
    """Orthographic surface renderer with a depth buffer and directional lighting."""
    size = 288
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    x = (x - size/2) / 104
    y = (y - 128) / 104
    depth = np.full(x.shape,-10.)
    background = np.clip(1 - .3*np.hypot(x+.55,y+.65), 0, 1)
    rgb = np.array([18,34,48]) + background[:,:,None]*np.array([24,38,38])
    male = face == "male"
    skin = (191,132,99) if male else (195,132,100)
    hair = (59,43,37) if male else (53,37,33)

    def surface(z, mask, tint):
        mask = mask & (z > depth)
        dy, dx = np.gradient(z*104)
        norm = np.sqrt(1+dx*dx+dy*dy)
        light = np.clip((dx*.43+dy*.52+.72)/norm,0,1)
        shade = (.58+.52*light)[:,:,None]
        rgb[mask] = (np.asarray(tint)*shade)[mask]
        depth[mask] = z[mask]

    def oval(cx,cy,cz,rx,ry,rz,color,tilt=0,cut=None):
        u = (x-cx)*math.cos(tilt)+(y-cy)*math.sin(tilt)
        v = -(x-cx)*math.sin(tilt)+(y-cy)*math.cos(tilt)
        radius = 1-(u/rx)**2-(v/ry)**2
        mask = radius>0
        if cut is not None:
            mask &= cut
        surface(cz+rz*np.sqrt(np.maximum(radius,0)),mask,color)

    if not male:
        oval(0,.01,-.18,.70,1.03,.39,hair)
    oval(0,1.43,-.12,1.15,.65,.60,(48,93,105) if male else (58,102,88))
    oval(0,.77,.06,.234,.38,.33,skin)
    for side in (-1,1):
        oval(side*.505,.00,.04,.11,.18,.135,skin)
    width = (.55 if male else .525)*(1-.16*np.clip(y+.02,0,1))
    radius = 1-(x/width)**2-((y+.13)/.79)**2
    z = .13+.45*np.sqrt(np.maximum(0,radius))
    def bump(cx,cy,sx,sy):
        return np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
    z += .17*bump(0,-.07,.10,.30)+.21*bump(0,.065,.13,.10)+.05*bump(0,.46,.20,.12)
    for side in (-1,1):
        z += .065*bump(side*.29,.055,.17,.15)-.075*bump(side*.21,-.23,.14,.084)
    surface(z,radius>0,skin)
    for side in (-1,1):
        cx = side*.21
        oval(cx,-.23,.482,.119,.052 if not blink else .010,.056,(241,228,211) if not blink else hair)
        if not blink:
            oval(cx,-.23,.536,.040,.042,.012,(67,57,43))
            oval(cx,-.23,.548,.019,.024,.008,(28,25,23))
            oval(cx-.011,-.245,.556,.009,.009,.003,(248,243,226))
        oval(cx,-.337,.543,.127,.023 if male else .018,.020,hair,side*.08)
        oval(side*.063,.106,.735,.030,.015,.014,(106,61,49))
    spread, opening = {"A":(.16,.004),"B":(.17,.018),"C":(.165,.052),"D":(.14,.095),
                       "E":(.116,.062),"F":(.084,.043),"G":(.148,.022),"H":(.155,.045),
                       "X":(.15,.006)}.get(mouth,(.15,.006))
    oval(0,.288,.575,spread+.020,opening+.032,.046,(162,85,78))
    oval(0,.285,.622,spread,opening,.014,(69,38,40))
    if mouth in ("B","C","D","G","H"):
        oval(0,.285-opening*.44,.637,spread*.83,opening*.28,.004,(230,212,188))
    hairline = -.52 + .16*np.abs(x) + .07*np.sin(x*6)
    oval(0,-.32,.10,.565,.70,.57,hair,cut=(y<hairline)|(np.abs(x)>.485))
    for i in range(8):
        cx=-.39+i*.103
        oval(cx,-.68-.07*math.cos(cx*4),.37,.115,.22,.17,
             (hair[0]+i%3*3,hair[1]+i%3*2,hair[2]),.55 if male else -.38)
    return Image.fromarray(np.uint8(np.clip(rgb,0,255)))
