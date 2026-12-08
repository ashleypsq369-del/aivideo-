"""Helper to add intro slides to lessons.

This module provides utilities to prepend professional intro slides
to existing lessons without modifying the core lesson generation logic.
"""
from .intro_stage import (
    intro_course, intro_words, intro_picture, 
    intro_today, intro_predict
)


def ensure_video_intro(plan, *, title=None, question=None):
    """Keep authored openings and introduce plans that start directly with work."""
    from .models import Scene
    from .desktop_lesson import _steps_title

    first = next((s for s in plan.scenes if s.kind not in ("quiz", "flashcard")), None)
    if first is None:
        return plan
    steps = first.visual.get("desktop_steps") or []
    if steps and (steps[0].get("hero") or {}).get("c", "").startswith("intro-"):
        return plan
    if first.kind == "title" and not steps and not first.visual.get("actions"):
        first.visual["desktop_steps"] = _steps_title(first)
        return plan
    heading = title or plan.topic or first.title
    narration = question or heading
    slide = (dict(type="intro-predict", tag=heading, question=question,
                  instruction="Make a prediction.", narration=narration)
             if question else dict(type="intro-course", brand="", code="",
                                   title=heading, course="", when="", narration=narration))
    opener = Scene("title", heading, narration=narration, teaching_role="hook",
                   visual={"intro_slide": slide})
    opener.visual["desktop_steps"] = _steps_title(opener)
    plan.scenes.insert(plan.scenes.index(first), opener)
    return plan


def manuscript_opening(plan, pack):
    """Open with the lesson identity, its authored hook, and spoken objectives."""
    from .models import Scene
    ensure_video_intro(plan, title=pack.get("title"))
    if not plan.scenes:
        return plan
    first = plan.scenes[0]
    steps = first.visual.get("desktop_steps") or []
    kind = (steps[0].get("hero") or {}).get("c") if steps else None
    opening = []
    title = pack.get("title") or plan.topic
    import re
    lesson_id = pack.get("lesson_id", "")
    number = re.fullmatch(r"L(\d+)", lesson_id)
    course = pack.get("course", "").strip()
    course = course.title() if course.isupper() else course
    if number and course.casefold() in {"mayoba codelaunch", "codelaunch"}:
        from .curriculum import library
        courses, lessons, _ = library()
        match = lessons.get(lesson_id, {})
        if match.get("title") == title:
            course = courses[match["course_id"]]["title"].split(":")[0]
    greeting = f"Welcome to lesson {int(number[1])}" if number else "Welcome"
    greeting += f" of {course}" if course and number else (f" to {course}" if course else "")
    topic = title.replace(" & ", " and ")
    greeting += f". In this lesson, we'll explore {topic}."
    card = intro_course(course or "CodeLaunch", lesson_id, title, "", "", greeting)
    opening.append(Scene("title", title, narration=greeting, teaching_role="hook",
                         visual={"desktop_steps": [card]}))

    prefix = "Complete and explain the lesson deliverable:"
    outcomes = [item.strip().rstrip(".") for item in pack.get("learning_outcomes", []) if item.strip()]
    objectives = [item for item in outcomes if not item.startswith(prefix)]
    project = next((row[len(prefix):].strip() for row in outcomes if row.startswith(prefix)),
                   pack.get("deliverable", "").strip().rstrip("."))
    if kind not in ("intro-course", "intro-today"):
        opening.append(first)

    def as_phrase(text):
        # Lowercase the opening verb, preserving technical names and initialisms.
        return re.sub(r"^[A-Z](?=[a-z])", lambda match: match[0].lower(), text)

    count = len(objectives)
    for start in range(0, count, 4):
        beats = []
        rows = objectives[start:start + 4]
        for index, row in enumerate(rows):
            position = start + index
            phrase = as_phrase(row)
            phrase = re.sub(r"^explain the purpose of (.+) in plain technical language$",
                            r"explain \1 in your own words", phrase)
            phrase = re.sub(r"^use (.+) correctly in a working example$", r"try \1 in a working example", phrase)
            phrase = re.sub(r"^connect (.+) to (.+) within the lesson project$",
                            r"see how \1 and \2 fit together in the project", phrase)
            phrase = phrase.replace("explain browser/server mental model", "explain how a browser and server work together").replace("browser/server mental model", "the browser and server").replace("try VS Code interface", "use the Visual Studio Code interface")
            phrase = phrase.replace("diagnose one deliberately introduced defect using evidence instead of random trial and error",
                                    "track down a fault and use what you observe to check your fix")
            if position == 0:
                total = ("one", "two", "three", "four", "five")[count-1] if count <= 5 else str(count)
                lead = f"We have {total} main learning objective{'s' if count != 1 else ''} for this lesson. "
                speech = lead + ("Our first objective is to " if count > 1 else "Our objective is to ") + phrase + "."
            elif position == count - 1:
                speech = "Finally, you'll " + phrase + "."
            elif position == 1:
                speech = "Next, you'll " + phrase + "."
            else:
                speech = "Then we'll " + phrase + "."
            beats.append(intro_today("Learning objectives", rows[:index+1], speech))
        opening.append(Scene("title", "Learning objectives", teaching_role="orientation",
                             narration=" ".join(step["say"] for step in beats),
                             source_refs=["Learning outcomes"], visual={"desktop_steps": beats}))
    if project:
        speech = "By the end, you'll have one project to show for your work. You'll " + as_phrase(project).replace("; ", ". Then you'll ") + "."
        step = intro_today("What you'll build", [project], speech)
        step["hero"]["c"] += " project-brief"
        opening.append(Scene("title", "What you'll build", narration=speech,
                             teaching_role="orientation", source_refs=["Lesson deliverable"],
                             visual={"desktop_steps": [step]}))
    # A single-scene preview must play the objectives as well as the title.
    if objectives or project:
        opener = opening[0]
        opener.visual["desktop_steps"] = [
            step for scene in opening for step in scene.visual["desktop_steps"]]
        opener.narration = " ".join(scene.narration for scene in opening)
        opener.source_refs = list(dict.fromkeys(ref for scene in opening for ref in scene.source_refs))
        opening = [opener]
    plan.scenes[:1] = opening
    return plan


def add_scene_transitions(plan):
    """Introduce each teaching beat in speech without inserting a separate title clip."""
    import re
    from .desktop_lesson import desktop_steps

    previous = None
    concept_index = 0
    for scene in plan.scenes:
        if scene.kind in ("quiz", "flashcard"):
            continue
        visual = scene.visual
        if previous is None or visual.get("spoken_transition"):
            previous = scene
            continue
        role = scene.teaching_role
        title = scene.title.strip()
        old = scene.narration or title
        prior = previous.teaching_role
        if role == "explain":
            term = (visual.get("concept_name") or title).removeprefix("Concept: ").strip()
            last = (previous.visual.get("concept_name") or previous.title).removeprefix("Concept: ").strip()
            if prior == "explain" and concept_index % 3 == 1 and len(last.split()) <= 7:
                hook = f"We've looked at {last}. Now let's turn to {term}."
            elif prior == "explain":
                hook = (f"Next, let's unpack {term}." if concept_index % 3 == 2
                        else f"That brings us to {term}.")
            else:
                hook = f"Let's start with {term}." if previous.kind == "title" else f"Now let's look at {term}."
            concept_index += 1
        elif role == "knowledge_check":
            hook = "Before we move on, try this from memory."
        elif title.lower().startswith("independent"):
            hook = "Now put the pieces together on your own."
        elif title == "Recap":
            hook = "Before you try it yourself, let's bring the main ideas together."
        elif title.startswith("Debugging:"):
            stage = title.partition(":")[2].strip()
            hook = {"show the failure": "Now let's see what happens when something goes wrong.",
                    "inspect evidence": "We've seen the symptom. Let's look for its cause.",
                    "fix and verify": "Now let's make the correction and check the result."}.get(stage,
                    "Let's investigate what went wrong.")
        elif title.startswith("Command:"):
            command = title.partition(":")[2].strip().split()[0]
            hook = f"Let's try {command} in the terminal." if prior != role else f"The next command is {command}."
        elif role == "guided_practice":
            number = re.match(r"Step (\d+)", title)
            hook = ("Now it's your turn to try it." if prior != role else
                    f"Let's move to step {number[1]}." if number else "Let's take the next step together.")
        elif role == "orientation":
            hook = "Before we build, think back to what you already know."
        elif role == "worked_example" and prior == "explain":
            hook = "Let's see how that works in the example."
        elif len(title.split()) <= 12 and ":" not in title and not title.endswith("?"):
            # Read action titles as actions; preserve acronym and identifier casing.
            action = re.match(r"^(Give|Start|Test|Separate|Read|Edit|Predict|Find|Repair|Record|Build|Open|Compare|Check|Create|Run|Inspect|Save|Add)\b", title)
            hook = ("Next, let's " + title[0].lower() + title[1:] + "." if action
                    else f"Let's turn to {title.rstrip('.')}.")
        else:
            hook = "Try this prediction before we go on." if title.endswith("?") else "Let's look at the next example."

        # Leave demo selection based on the lesson content. Attach the bridge to
        # the same first spoken action used by the clock and the caption track.
        # If the hook already names the concept, skip its stand-alone label in speech.
        def without_label(text):
            if role != "explain":
                return text
            return re.sub(r"^" + re.escape(term) + r"\s*[:.]\s+", "", text, count=1, flags=re.I)
        old = without_label(old)
        workshop = visual.get("html_workshop") and visual.get("actions") and "desktop_steps" not in visual
        if workshop:
            first, *rest = visual["actions"]
            visual["actions"] = [(hook + " " + first[0], *first[1:]), *rest]
        else:
            steps = list(desktop_steps(scene))
            if steps:
                index = next((i for i, step in enumerate(steps) if step.get("say")), 0)
                steps[index] = dict(steps[index], say=(hook + " " + without_label(steps[index].get("say") or "")).strip())
                visual["desktop_steps"] = steps
        scene.narration = hook + " " + old
        visual["spoken_transition"] = hook
        previous = scene
    # Use the same phase script for voice synthesis, subtitles and capture.
    for scene in plan.scenes:
        steps = scene.visual.get("desktop_steps") or []
        if any(step.get("scriptNote") and (step.get("svg") or "menuPhase" in step) for step in steps):
            scene.narration = " ".join(step["say"] for step in steps if step.get("say"))
    return plan


def add_intro_to_lesson(lesson_data, intro_config):
    """Add intro slide(s) to the beginning of a lesson.
    
    Args:
        lesson_data: Existing lesson dict with scenes
        intro_config: dict or list of intro configurations
            Single intro: {"type": "intro-course", "brand": "...", ...}
            Multiple intros: [{"type": "intro-course", ...}, {"type": "intro-today", ...}]
    
    Returns:
        dict: Lesson with intro scenes prepended
    """
    if not intro_config:
        return lesson_data
    
    # Normalize to list
    configs = intro_config if isinstance(intro_config, list) else [intro_config]
    
    # Generate intro scenes
    intro_scenes = []
    for config in configs:
        intro_type = config.get("type", "intro-course")
        
        if intro_type == "intro-course":
            step = intro_course(
                brand=config.get("brand", "CodeLaunch"),
                code=config.get("code", "L001"),
                title=config.get("title", "Lesson Title"),
                course_name=config.get("course", "Course Name"),
                when=config.get("when", "Day 1"),
                narration=config.get("narration")
            )
            intro_scenes.append({"n": "Course Introduction", "s": [step]})
            
        elif intro_type == "intro-words":
            step = intro_words(
                words_list=config.get("words", []),
                footer=config.get("footer", ""),
                narration=config.get("narration")
            )
            intro_scenes.append({"n": "Key Concepts", "s": [step]})
            
        elif intro_type == "intro-picture":
            step = intro_picture(
                title=config.get("title", ""),
                symbols=config.get("symbols", []),
                footer=config.get("footer", ""),
                narration=config.get("narration")
            )
            intro_scenes.append({"n": "Visual Overview", "s": [step]})
            
        elif intro_type == "intro-today":
            step = intro_today(
                heading=config.get("heading", "Today you will"),
                objectives=config.get("objectives", []),
                narration=config.get("narration")
            )
            intro_scenes.append({"n": "Learning Objectives", "s": [step]})
            
        elif intro_type == "intro-predict":
            step = intro_predict(
                tag=config.get("tag", "PREDICT FIRST"),
                question=config.get("question", ""),
                instruction=config.get("instruction", ""),
                narration=config.get("narration")
            )
            intro_scenes.append({"n": "Prediction Challenge", "s": [step]})
    
    # Prepend intro scenes to existing lesson
    lesson_copy = lesson_data.copy()
    lesson_copy["scenes"] = intro_scenes + lesson_data.get("scenes", [])
    
    return lesson_copy


def create_l001_intro_config():
    """Create intro configuration for L001.
    
    Returns:
        list: Intro configurations for L001 (3 intro slides)
    """
    return [
        # Intro 1: Course opener
        {
            "type": "intro-course",
            "brand": "MAYOBA CODELAUNCH",
            "code": "L001",
            "title": "How the Web Works, VS Code, Files & Terminal",
            "course": "Web Development Foundations",
            "when": "Week 1 · Day 1",
            "narration": "Welcome to MAYOBA CodeLaunch. This is lesson one: how the web works, VS Code, files and the terminal."
        },
        
        # Intro 2: Learning objectives
        {
            "type": "intro-today",
            "heading": "By the end of today you can",
            "objectives": [
                "Explain what a browser asks for and what a server sends back",
                "Find your files and terminal inside VS Code",
                "Create a project folder with three files",
                "Use pwd and ls to prove where your files are"
            ],
            "narration": "By the end you will be able to do four things."
        },
        
        # Intro 3: Key concepts
        {
            "type": "intro-words",
            "words": ["Browser.", "Server.", "Files.", "Terminal."],
            "footer": "Four ideas. One lesson.",
            "narration": "Four ideas make up today's lesson."
        }
    ]


def create_standard_course_intro(lesson_number, title, course_name="Web Development", week=1):
    """Create standard course intro for any lesson.
    
    Args:
        lesson_number: int (e.g., 1 for L001)
        title: str (lesson title)
        course_name: str (default: "Web Development")
        week: int (default: 1)
    
    Returns:
        dict: Intro configuration
    """
    code = f"L{lesson_number:03d}"  # Format as L001, L002, etc.
    
    return {
        "type": "intro-course",
        "brand": "MAYOBA CODELAUNCH",
        "code": code,
        "title": title,
        "course": f"{course_name} Foundations",
        "when": f"Week {week} · Day {lesson_number}",
        "narration": f"Welcome to MAYOBA CodeLaunch. This is lesson {lesson_number}: {title.lower()}."
    }


def create_concept_intro(concepts, footer=None):
    """Create intro slide for key concepts.
    
    Args:
        concepts: list of 2-5 key words/phrases
        footer: Optional footer text (auto-generated if None)
    
    Returns:
        dict: Intro configuration
    """
    if footer is None:
        count = len(concepts)
        word = "idea" if count == 1 else "ideas"
        footer = f"{count} {word}. One lesson."
    
    return {
        "type": "intro-words",
        "words": concepts,
        "footer": footer
    }


def create_objectives_intro(objectives, heading="By the end of today you can"):
    """Create intro slide for learning objectives.
    
    Args:
        objectives: list of 2-5 learning objectives
        heading: Optional custom heading
    
    Returns:
        dict: Intro configuration
    """
    return {
        "type": "intro-today",
        "heading": heading,
        "objectives": objectives
    }


def create_prediction_intro(question, tag="PREDICT FIRST", instruction=None):
    """Create prediction prompt intro slide.
    
    Args:
        question: The prediction question
        tag: Badge text (default: "PREDICT FIRST")
        instruction: Optional instruction (auto-generated if None)
    
    Returns:
        dict: Intro configuration
    """
    if instruction is None:
        instruction = "Say your answer out loud before we run it."
    
    return {
        "type": "intro-predict",
        "tag": tag,
        "question": question,
        "instruction": instruction
    }


def create_visual_journey_intro(title, journey_steps, footer=None):
    """Create visual journey intro with icon flow.
    
    Args:
        title: Question/statement headline
        journey_steps: list of icon names (laptop, server, browser, etc.)
        footer: Optional footer text
    
    Returns:
        dict: Intro configuration
    """
    if footer is None:
        footer = "Let's follow the journey."
    
    return {
        "type": "intro-picture",
        "title": title,
        "symbols": journey_steps,
        "footer": footer
    }


# Example: Complete L001 with intro slides
def build_l001_with_intros(base_lesson):
    """Add full intro sequence to L001.
    
    Args:
        base_lesson: L001 lesson dict without intros
    
    Returns:
        dict: L001 with 3 intro slides prepended
    """
    intros = create_l001_intro_config()
    return add_intro_to_lesson(base_lesson, intros)


# Example: Generic lesson with standard intro
def build_lesson_with_standard_intro(base_lesson, lesson_num, title, objectives=None):
    """Add standard intro to any lesson.
    
    Args:
        base_lesson: Lesson dict without intro
        lesson_num: Lesson number (1-999)
        title: Lesson title
        objectives: Optional list of learning objectives
    
    Returns:
        dict: Lesson with intro slide(s)
    """
    intros = [create_standard_course_intro(lesson_num, title)]
    
    if objectives:
        intros.append(create_objectives_intro(objectives))
    
    return add_intro_to_lesson(base_lesson, intros)
