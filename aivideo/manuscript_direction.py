"""Connect manuscript teaching sections to their corresponding video scenes.

Per-lesson scene modifications are registered in LESSON_DIRECTIONS rather than
hard-coded as if/elif blocks in apply_manuscript_direction.  To add a new
lesson's specific manuscript handling, add an entry to LESSON_DIRECTIONS.
"""

PARTS = {
    "hook": "Part A - Opening and retrieval",
    "orientation": "Part A - Opening and retrieval",
    "explain": "Part B - Core concepts",
    "worked_example": "Part C - Instructor demonstration",
    "guided_practice": "Part D - Guided practice",
    "misconception": "Part E - Debugging lab",
    "knowledge_check": "Part F - Check for understanding",
    "recap": "Independent learner task",
}


def script_parts(context):
    lines = context["sections"].get("Detailed teaching script", [])
    parts = {}
    current = None
    for line in lines:
        if line.startswith("Part "):
            current = line
            parts[current] = []
        elif current:
            parts[current].append(line)
    return parts


# ── lesson-specific manuscript directions ────────────────────────────────────
# Each callable has signature (row, scenes, parts, source) and mutates scenes.

def _direction_L001(row, scenes, parts, source):
    from .models import Scene

    demo_heading = PARTS["worked_example"]
    commands = next((line.splitlines() for line in parts.get(demo_heading, [])
                     if line.startswith("mkdir ") and "\n" in line), [])
    if commands == ["mkdir codelaunch-site", "cd codelaunch-site",
                    "touch index.html style.css script.js", "pwd", "ls"]:
        index = next(i for i, scene in enumerate(scenes) if scene.teaching_role == "worked_example")
        steps = [
            ("Create the project directory", commands[0], "codelaunch-site/",
             "We need one folder to keep these website files together. `mkdir` is short for make directory. Enter `mkdir codelaunch-site`, then press Enter. Bash returns quietly to the prompt; that means the folder was created."),
            ("Enter the project directory", commands[1], "Working folder: codelaunch-site",
             "The folder exists. New files belong inside it, so let's move the terminal there. `cd` stands for change directory. Enter `cd codelaunch-site` and press Enter. In a moment, we'll check the path."),
            ("Create the three website files", commands[2], "index.html\nstyle.css\nscript.js",
             "We need a page, a stylesheet, and a script. In Bash, `touch` creates a new, empty file when that name doesn't exist; it leaves existing file contents alone. Enter `touch index.html style.css script.js` and press Enter. The prompt returns without a message; that's normal. We'll check the filenames next."),
            ("Verify the location", commands[3], "Path ends with /codelaunch-site",
             "Before checking the file list, let's confirm where the terminal is. Run `pwd`, which stands for print working directory. As the path appears, check its final folder name. It should be codelaunch-site; the earlier folders depend on where you saved the project."),
            ("Verify the contents", commands[4], "index.html\nscript.js\nstyle.css",
             "The files are in place; now let's confirm the terminal can see them."),
        ]
        scenes[index:index+1] = [
            Scene("teaching", title, narration=speech, teaching_role="worked_example",
                  source_excerpt=command, source_refs=[source+"#"+demo_heading],
                  visual={"type":"demo","panels":[command, result],
                          "panel_headings":["Bash command","Expected project state"],
                          "manuscript_section":demo_heading})
            for title, command, result, speech in steps
        ]
    check = next((s for s in scenes if s.teaching_role == "knowledge_check"), None)
    if check:
        check.title = "Trace the requested file"
        check.narration = ("Imagine your server serves files from the current project folder. "
                           "Your browser requests index dot HTML. Use P W D to identify the folder, "
                           "then L S to find the file. If you started the server in the wrong folder, "
                           "what evidence would explain a missing page? Compare the requested path "
                           "with the files listed in that folder before changing your code.")
        check.visual = {"type": "sequence", "labels": ["Browser requests index.html",
                        "pwd identifies the folder", "ls checks for index.html"],
                        "manuscript_section": PARTS["knowledge_check"]}
    orientation = next((scene for scene in scenes if scene.teaching_role == "orientation"), None)
    if orientation:
        orientation.title = "Build a working website project"
        orientation.narration = (
            "We will build one project folder with index dot HTML, style dot CSS, and script dot JS. "
            "The editor shows the files we change. The terminal checks our working folder and lists its contents. "
            "The browser opens the saved HTML page. Before we begin, predict which file the browser will read "
            "and how you will check that the terminal is in the right folder."
        )
        orientation.visual = {
            "type": "foundation_workspace",
            "guide_phrases": ["project folder", "The terminal checks", "The browser opens"],
            "layers": ["project file tree", "terminal path and file list", "browser page result"],
            "manuscript_section": "Part A - Opening and retrieval",
        }


LESSON_DIRECTIONS = {
    "L001": _direction_L001,
}


# ── public API ────────────────────────────────────────────────────────────────

def apply_manuscript_direction(row, scenes):
    context = row.get("manuscript")
    if not context:
        return scenes
    parts = script_parts(context)
    source = context["file"]
    for scene in scenes:
        section = PARTS.get(scene.teaching_role)
        if section:
            passage = parts.get(section) if section.startswith("Part ") else context["sections"].get(section)
            if passage:
                scene.source_refs.append(source + "#" + section)
                scene.visual.setdefault("manuscript_section", section)
    # Dispatch to the registered lesson-specific direction, if any.
    direction = LESSON_DIRECTIONS.get(row["lesson_id"])
    if direction and not row.get("edited"):
        direction(row, scenes, parts, source)
    return scenes
