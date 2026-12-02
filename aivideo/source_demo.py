"""Bind a source's code and stated output to an editable local demonstration template."""
import json
import re
from pathlib import Path
from zipfile import ZipFile

from .models import Scene
from .visual_library import ROOT


FENCED_PAIR = re.compile(
    r"^```(?P<language>[\w+#.-]+)[ \t]*\n(?P<input>[\s\S]*?)\n```[ \t]*\n"
    r"\s*(?:Expected output|Output|Result):?[ \t]*\n\s*```(?:text|plaintext|console)?[ \t]*\n"
    r"(?P<output>[\s\S]*?)\n```[ \t]*$", re.I | re.M)
COMMAND_PAIR = re.compile(
    r"^(?:Command|Terminal):[ \t]*(?P<input>[^\n]+)\n(?:Output|Result):[ \t]*(?P<output>[^\n]+)$",
    re.I | re.M)


def demo_template(name):
    filename = Path("templates") / (name + ".json")
    editable = ROOT / filename
    pack = ROOT / "studio-visual-pack.zip"
    if editable.is_file():
        template = json.loads(editable.read_text(encoding="utf-8"))
    elif pack.is_file():
        with ZipFile(pack) as archive:
            template = json.loads(archive.read(filename.as_posix()))
    else:
        return None
    visual = template["visual"]
    if visual["type"] != "demo" or len(visual["panels"]) != 2:
        raise ValueError(f"{filename} needs a two-panel demo visual.")
    return visual


def add_source_demo(plan, source):
    if plan.format != "deep_dive" or plan.focus:
        return
    text = source.replace("\r\n", "\n")
    pair = FENCED_PAIR.search(text) or COMMAND_PAIR.search(text)
    if not pair:
        return
    panels = [pair["input"].strip("\n"), pair["output"].strip("\n")]
    if any(not p.strip() or "```" in p or len(p.splitlines()) > 8
           or max(map(len, p.splitlines())) > 62 for p in panels):
        return
    language = pair.groupdict().get("language") or "terminal"
    terminal = language.lower() in {"terminal", "sh", "bash", "shell", "powershell", "cmd", "console"}
    name = "terminal" if terminal else "code-editor"
    visual = demo_template(name)
    if visual is None:
        return
    headings = visual.get("panel_headings") or (["Command", "Output"] if terminal else [language, "Output"])
    if not isinstance(headings, list) or len(headings) != 2 or not all(
            isinstance(h, str) and 0 < len(h) <= 22 for h in headings):
        raise ValueError(f"Invalid panel headings in {name} template.")
    spec = {**visual, "panels": panels, "panel_headings": headings, "template": name,
            "beat_phrases": ["Look at the output"]}
    subject = "command" if terminal else f"{language} example"
    lines = len(panels[1].splitlines())
    output_lines = panels[1].splitlines()
    shared = next(((i, line.strip()) for i, line in enumerate(output_lines)
                   if 1 < len(line.strip()) <= 35 and any(
                       q + line.strip() + q in panels[0] for q in ("'", '"'))), None)
    if shared:
        result_line, value = shared
        input_line = next(i for i, line in enumerate(panels[0].splitlines())
                          if any(q + value + q in line for q in ("'", '"')))
        spec["highlight_lines"] = [input_line, result_line]
        voice = (f'Find the quoted text {value} in the {subject}. '
                 f'Look at the output. Line {result_line + 1} contains that text without the quotes.')
    else:
        observation = (f"The result spans {lines} lines. Follow them in order."
                       if lines > 1 else "Use the single result line to check your prediction.")
        voice = f"Follow the {subject} on the left. Look at the output on the right. {observation}"
    demo = Scene("teaching", f"Trace the {subject}", narration=voice, visual=spec,
                 source_excerpt=panels[0], teaching_role="worked_example")
    for i, scene in enumerate(plan.scenes):
        if scene.visual.get("template") == name and scene.visual.get("panels") == panels:
            return
        if scene.visual.get("type") == "demo" and panels[0] in scene.visual.get("panels", []):
            scene.visual = spec
            scene.source_excerpt = panels[0]
            if shared:
                scene.narration = voice
            else:
                scene.visual.pop("beat_phrases")
            return
    if plan.length != "short":
        pos = next((i for i, scene in enumerate(plan.scenes) if scene.teaching_role in ("practice", "recap")
                    or scene.kind in ("summary", "quiz", "flashcard")), len(plan.scenes))
        plan.scenes.insert(pos, demo)
