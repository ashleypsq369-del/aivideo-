"""Select native pack actions from the evidence carried by each planned scene."""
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
        # Bring the answer into the teaching flow directly. The question and
        # timed pause are reserved for a separate assessment, not lesson video.
        return [dict(op="board", say=str(answer), heading="Key idea", values=[str(answer)])]
    from .narrated_visuals import narrated_visuals
    described = narrated_visuals(speech)
    if described:
        return described
    if visual.get("type") == "demo" and visual.get("panel_headings",[])[:1] == ["Console"] and panels:
        return [dict(op="devtools",say=speech,tab="Console",lines=str(panels[0]).splitlines())]
    return []
