"""Select native pack actions from the evidence carried by each planned scene."""
import re
from html import escape


# These built-in illustrations teach the named concept with the pack's worked example.
_DIAGRAMS = (
    (r"box.sizing|border.box", ["bs", 40, 90]),
    (r"box model", ["bm", 195, 24, ["Margin", "Border", "Padding", "Content"]]),
    (r"browser.server|client.server|request.response cycle", ["bs_model", 40, 90]),  # NEW: Browser-server diagram
    (r"specificity|css cascade", ["cas", 40, 90]),
    (r"flex.wrap", ["fw", 120, 100]),
    (r"relative paths?|file paths?", ["pt", 40, 50]),
    (r"document object model|\bDOM\b", ["dl", 40, 120]),
    (r"script loading|defer attribute", ["sl", 40, 60]),
    (r"semantic landmarks?|landmark regions", ["lm", 40, 60]),
    (r"contrast ratio|colou?r contrast", ["ct", 40, 90]),
    (r"design tokens?", ["tk", 60, 50]),
    (r"staging area|git staging", ["gt", 50, 180]),
    (r"http requests?|request.response", ["net", 180, ["Browser", "Server", "Response"], "#1F5FBF"]),
)
_TOOLS = ((r"lighthouse", "lh"), (r"tab order|screen reader", "tab"),
          (r"html validat|w3c validat", "val"), (r"dns lookup|dns record", "dns"))
_EXTENSIONS = {"python":"py","javascript":"js","typescript":"ts","html":"html","css":"css",
               "sql":"sql","json":"json","java":"java","bash":"sh","powershell":"ps1"}


def source_actions(scene):
    visual = scene.visual
    speech = scene.narration or scene.title
    panels = visual.get("panels") or []
    if scene.title.startswith("Command: "):
        command = scene.title.removeprefix("Command: ")
        return [dict(op="terminal",say=speech,command=command,
                     shell="ps" if "powershell" in str(visual.get("panel_headings")).lower() else "bash")]
    if visual.get("intent") == "code_or_commands" and visual.get("code"):
        lang = visual.get("language","").lower()
        return [dict(op="type",say=speech,text=visual["code"],file="example."+_EXTENSIONS.get(lang,"txt"))]
    if visual.get("type") == "recall" and len(visual.get("labels",[])) >= 2:
        question, answer = visual["labels"][:2]
        return [dict(op="question", say=str(question), heading=str(question)),
                dict(op="board", say=str(answer), heading="Check your answer", values=[str(answer)])]
    concept = visual.get("concept_name") or scene.title
    from .narrated_visuals import narrated_visuals
    described = narrated_visuals(speech)
    if described:
        return described
    if scene.teaching_role in ("explain","worked_example","misconception"):
        for pattern, diagram in _DIAGRAMS:
            if re.search(pattern,concept,re.I):
                return [dict(op="diagram",say=speech,heading=concept,diagram=diagram)]
        for pattern, tool in _TOOLS:
            if re.search(pattern,concept,re.I):
                return [dict(op="tool",say=speech,tool=tool)]
    if visual.get("intent") == "sequence":
        labels = visual.get("labels") or []
        if 2 <= len(labels) <= 4 and all(isinstance(v,str) and len(v)<=16 for v in labels):
            return [dict(op="diagram",say=speech,heading=scene.title,
                         diagram=["f",180,[escape(v) for v in labels],"#1F5FBF"])]
    if visual.get("type") == "demo" and visual.get("panel_headings",[])[:1] == ["Console"] and panels:
        return [dict(op="devtools",say=speech,tab="Console",lines=str(panels[0]).splitlines())]
    return []
