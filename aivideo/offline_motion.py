"""Offline scene planning for literal transfer statements and heart motion."""
import re
from html import escape

from .visual_assets import catalog

# Only accept affirmative statements with bounded noun phrases.
NOUN = r"[a-z][\w-]*(?: [a-z][\w-]*){0,2}?"
TRANSFER = re.compile(
    rf"(?:(?:the|a|an) )?(?P<cargo>{NOUN}) (?P<verb>flows?|moves?|travels?|passes) from "
    rf"(?:the |a |an )?(?P<origin>{NOUN}) (?:to|into) (?:the |a |an )?(?P<dest>{NOUN})", re.I)
SEND = re.compile(
    rf"(?:the |a |an )?(?P<origin>{NOUN}) (?P<verb>sends?|transmits?|pumps?|delivers?) "
    rf"(?:the |a |an )?(?P<cargo>{NOUN}) (?:to|into) (?:the |a |an )?(?P<dest>{NOUN})", re.I)
BEAT = re.compile(r"(?:the |a |your )?(?:human )?(?P<origin>heart) "
                  r"(?P<verb>pumps? blood|beats|contracts|pulses)\b", re.I)
SYMBOL = re.compile(r"\b(?:heart symbol|heart shape|heart-shaped|heart icon)\b", re.I)
BLOCK = re.compile(r"\b(?:never|not|no|cannot|without|if|might|could|may|would|unless|instead|stops?|and|or|but)\b|n't", re.I)


def understand(text):
    text = " ".join(text.split())
    if not text or re.search(r"[.!]\s|[?;]", text) or BLOCK.search(text):
        return
    statement = text.rstrip(".!")
    for rule in (TRANSFER, SEND):
        match = rule.fullmatch(statement)
        if match and max(map(len,match.groups())) <= 23:
            return dict(kind="transfer", **match.groupdict())
    match = BEAT.match(statement)
    if match and not re.search(r"\b(?:metaphor|like|drum|machine|to|into)\b", statement, re.I):
        return dict(kind="heartbeat", **match.groupdict())
    if SYMBOL.search(statement):
        return dict(kind="symbol", origin="heart", verb=SYMBOL.search(statement)[0])


def object_svg(name, x, tint, assets):
    from .visual_authoring import _inline_subject_icon
    key = name.lower().replace(" ", "-")
    if key == "heart":
        # Stylized silhouette with individually editable vessels and surface branches.
        return f"""<g transform="translate({x} 315) scale(.92)">
        <g stroke-linecap="round" stroke-width="34" fill="none">
        <path stroke="#cc3852" d="M-12 -26 Q-6 -140 57 -89 L76 -54"/>
        <path stroke="#4484be" d="M-56 -34 L-65 -92 M-16 -9 Q-8 -70 72 -66"/></g>
        <path fill="url(#muscle)" d="M-73 -55 C-140 8 -45 103 64 122 C108 131 121 19 76 -34 Q42 -75 5 -45 Q-41 -84 -73 -55"/>
        <path fill="none" stroke="#ffb297" stroke-width="6" stroke-linecap="round" d="M5 -44 Q-10 26 50 100 M7 21 L-34 42 M21 54 L61 28"/>
        </g>"""
    aliases = {"clouds":"cloud", "ocean":"water-wave", "water":"droplet", "tree":"deciduous-tree",
               "browser":"globe", "plant":"seedling", "computer":"monitor"}
    key = aliases.get(key,key)
    available = {v["id"] for v in catalog()["visuals"]}
    asset = "emoji/"+key if "emoji/"+key in available else "tabler/"+key
    uri = _inline_subject_icon(asset, tint)
    if not uri:
        for prefix in ("bootstrap/", "material/", ""):
            asset = prefix + key
            uri = _inline_subject_icon(asset, tint)
            if uri:
                break
    if not uri:
        return ""
    assets.append(asset)
    return f'<image href="{uri}" x="{x-75}" y="240" width="150" height="150"/>'


def plan_scene(source, narration, theme, detail, duration):
    plan = understand(narration)
    evidence = understand(source)
    if not plan or not evidence or plan != evidence:
        return
    dark = theme == "dark"
    bg, ink, accent = ("#101d28","#f9f6ea","#6ae4d2") if dark else ("#fffbf4","#192e3a","#007c75")
    assets, cues, parts = [], [], []
    words = narration.split()
    verb = plan["verb"].split()[0].casefold()
    index = next((i for i,w in enumerate(words) if w.casefold()==verb),0)
    at = duration * index / max(1,len(words))
    def motion(target, action):
        cues.append(dict(ids=[target], action=action, at=at, phrase=plan["verb"]))
    def label(x,y,value):
        size = min(42, 450//max(1,len(value)))
        return f'<text x="{x}" y="{y}" fill="{ink}" font-size="{size}" text-anchor="middle">{escape(value)}</text>'
    if plan["kind"] == "symbol":
        parts.append('<path id="outline" fill="none" stroke="#ec475f" stroke-width="12" d="M640 526 C210 248 526 63 640 217 C754 63 1070 248 640 526Z"/>')
        motion("outline","trace")
    else:
        transfer = plan["kind"] == "transfer"
        for role,x in ([("origin",230),("dest",1050)] if transfer else [("origin",640)]):
            name = plan[role]
            icon = object_svg(name,x,accent,assets)
            if not icon:
                return
            parts.append(f'<g id="{role}">{icon}</g>'+label(x,515,name))
            if name.lower()=="heart" and (not transfer or (role=="origin" and verb.startswith("pump"))):
                motion(role,"contract")
        if transfer:
            parts.append(label(640,240,plan["cargo"]))
            parts.append(f'<path stroke="{accent}" opacity=".55" stroke-width="5" d="M378 315H896"/><path fill="{accent}" d="M886 298L915 315 886 332Z"/>')
            count = 1 if detail=="basic" else 3
            for i in range(count):
                parts.append(f'<circle id="particle{i}" fill="{accent}" cx="383" cy="315" r="11"/>')
                motion(f"particle{i}","transport")
                cues[-1]["phase"] = i/count
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720" font-family="Segoe UI,Arial" font-weight="600">
    <defs><linearGradient id="muscle" x2=".7" y2="1"><stop stop-color="#ff8568"/><stop offset="1" stop-color="#b51042"/></linearGradient></defs>
    {''.join(parts)}</svg>"""
    return dict(html_template=svg, slots=[], frame_stylesheet=f"body{{background:{bg}}}",
                id="offline-"+plan["kind"]), cues, dict(**plan,assets=assets,evidence=source,timing="word_estimate")
