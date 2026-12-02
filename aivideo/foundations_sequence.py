"""Learner-facing sequencing and checkpoints for the first three lessons."""
from .models import Scene

TOPICS = {
    "L001": {
        "outline": ["Browser and server","Editor and folder","Terminal commands","Verify the page"],
        "hook": "This page is open in the browser. What files and folders have to exist on this computer to make it work?",
        "question": "After you enter the site folder, which two commands tell you where you are and what files are there?",
        "answer": "Use P W D to print the full folder path. Use L S to list the entries inside it.",
        "check": "The terminal path matches Explorer. All three files are listed, and index.html opens in the browser.",
        "review": ["What does the file address tell you?","Which command prints the full path?","What does ls list?","How can you verify the correct page opened?"],
    },
    "L002": {
        "outline": ["DOCTYPE and document structure","Tags and nesting","Inspect and repair","Build a page"],
        "hook": "These two lines look like titles, but the page has no heading elements. What information is missing?",
        "question": "If you add a second paragraph before the closing section tag, where will it appear in the Elements tree?",
        "answer": "It will sit beside the first paragraph. Both belong to the same section, so they are siblings.",
        "check": "The page has a header and a main area. Each section has its own heading and paragraph.",
        "review": ["What does DOCTYPE change?","Where does the tab title belong?","How does a tag differ from an element?","How can you verify the parent of a heading?"],
    },
    "L003": {
        "outline": ["Link and image attributes","Resolve file paths","Test navigation","Repair and verify"],
        "hook": "From the About page, compare a folder-relative link with a link starting at the site root. Which would still work if you moved the whole project into a subfolder on a web server?",
        "question": "From about slash index dot HTML, what address reaches team dot jay peg in the top-level images folder?",
        "answer": "Use two dots and a slash, then images slash team dot jay peg. The two dots move up to the project folder.",
        "check": "Both local links work, the external link reaches the intended domain, and the image has useful alt text.",
        "review": ["What is the difference between href and src?","Where does a relative path start?","Which address moves up one folder?","What should useful alt text convey?"],
    },
}


def revise_foundations(row, scenes):
    key = row["lesson_id"]
    data = TOPICS[key]
    hook = scenes[0]
    hook.narration = row["deliverable"] + " " + data["hook"]
    outline = Scene("teaching","What you will learn",
                    narration="Here is the route through this video: "+", then ".join(data["outline"]) +
                              ". Use the exercise workbook for the longer hands-on part of the lesson.",
                    source_excerpt=row["deliverable"], teaching_role="orientation",
                    visual={"type":"sequence","labels":data["outline"]})
    concepts = [s for s in scenes if s.teaching_role=="explain"]
    for scene in concepts:
        if key == "L003" and scene.title == "Follow the address on click":
            scene.visual.update(type="browser_navigation",preserve_visual=True,
                                guide_phrases=["Start from the home page","click About","Click Home"],
                                layers=["browser illustration","address bar and links","animated link guide"])
        if key == "L002" and scene.title == "Match source to the visible page":
            scene.visual.update(type="browser_title_demo",preserve_visual=True,
                                guide_phrases=["Portfolio tab","Changing that element","Change the h two"],
                                layers=["browser illustration","tab and heading text","animated focus"])
        if scene.title in ("Open the right folder in VS Code","Match the editor to the terminal","Create the project files"):
            scene.visual["tool_workflow"] = "editor" if scene.title.startswith("Open") else "terminal"
            scene.visual["preserve_visual"] = True
        if scene.title == "Match source to the visible page":
            scene.narration = scene.narration.replace(
                "Show the Portfolio tab and the Projects heading in the same browser window.",
                "The Portfolio tab and the Projects heading are visible in the same browser window.",1)
            scene.visual["preserve_visual"] = True
        if scene.title == "Find a missing stylesheet request":
            scene.visual["tool_workflow"] = "network"
            scene.visual["preserve_visual"] = True
            scene.narration = scene.narration.replace(
                "For a local server running from the project directory, open the page, open browser DevTools Network, and reload.",
                "Open the saved HTML file, then open the browser's developer tools. Select Network, which lists the files the browser tries to load, and reload.")
    if key == "L002":
        concepts = [s for s in concepts if s.title not in ("Verify the repaired tree","Check nesting in the Elements tree")]
        diagnosis = next(s for s in scenes if s.teaching_role=="misconception")
        diagnosis.narration += (" The page can look similar even after the heading moves. "
                                "Verify the change in the tree: main contains section, and section contains both the heading and paragraph. "
                                "That difference in the markup is what gives the Projects group a name.")
        for scene in concepts:
            if scene.title == "DOCTYPE and the document tree":
                scene.visual["document_tree"] = True
            scene.visual["preserve_visual"] = True
    if key == "L003":
        concepts = [s for s in concepts if s.title not in ("Locate the failed image request","Build and test a new example")]
        concepts.append(Scene("teaching","Where each path starts",teaching_role="explain",
            source_excerpt="relative paths",
            narration="Start at the current page and compare three relative paths. Use contact dot HTML for a file beside this page. Put a folder name first to enter that folder, as in about slash index dot HTML. Use two dots and a slash to move up one folder. A leading slash on a web server starts at the site root instead. This is why a root-relative address can point outside your project when it is published in a subfolder. Test the address from the page that actually contains it.",
            visual={"type":"comparison","labels":["contact.html · same folder","about/index.html · enter a folder","../index.html · go up"]}))
        concepts.append(Scene("teaching","Build the navigation menu",teaching_role="explain",
            source_excerpt=row["deliverable"],
            narration="A nav element groups the main navigation links. Put the About link in the home page menu. In the nested page use two dots and a slash to return to the home page. Then add a link to an external site and check its domain after opening it. Test each link from the page that contains it. The starting folder for the menu on the home page differs from the starting folder for the same menu on About.",
            visual={"type":"demo","panels":['<nav>\n  <a href="../index.html">Home</a>\n  <a href="index.html">About</a>\n</nav>',"About page menu\nHome returns to the project root."],
                    "panel_headings":["HTML on the About page","Navigation result"]}))
    practice = Scene("teaching","Predict, then check",narration=data["question"]+" "+data["answer"],
                     teaching_role="guided_practice",source_excerpt=row["deliverable"],
                     visual={"type":"recall","labels":[data["question"],data["answer"]]})
    check = Scene("teaching","Quick knowledge check",narration="Try these four questions in your own words. "
                    +" ".join(data["review"])+" Check your answers in the workbook after making an attempt.",
                    teaching_role="knowledge_check",source_excerpt=row["deliverable"],
                    visual={"type":"sequence","labels":data["review"]})
    recap = next(s for s in scenes if s.teaching_role=="recap")
    recap.narration = row["deliverable"]+" Here is what success looks like. "+data["check"] + (
        " Explain which of your checks separated the cause of the problem from its symptom. "
        "If someone else opened your project, what would you show them first to prove that it works?")
    recap.visual = {"type":"demo","panels":[row["deliverable"],data["check"]],
                    "panel_headings":["Independent task","Evidence of success"]}
    import textwrap
    recap.visual["panels"][0] = "\n".join(textwrap.wrap(row["deliverable"],39))
    orientation = [s for s in scenes if s.teaching_role=="orientation"] if key=="L002" else []
    worked = [s for s in scenes if s.teaching_role=="worked_example"]
    faults = [s for s in scenes if s.teaching_role=="misconception"]
    if key=="L001":
        fault = next(s for s in concepts if s.visual.get("tool_workflow")=="network")
        fault.teaching_role = "misconception"
        concepts.remove(fault)
        faults = [fault]
    return [hook,*orientation,outline,*concepts,*worked,practice,*faults,check,recap]
