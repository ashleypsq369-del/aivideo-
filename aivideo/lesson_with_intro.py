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
    # Keep the opener orienting. Prediction prompts belong in the relevant
    # teaching scene, after the learner has enough context to answer.
    narration = heading
    slide = dict(type="intro-course", brand="", code="",
                 title=heading, course="", when="", narration=narration)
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
        course_id = match.get("course_id")
        if course_id in courses:
            course = courses[course_id]["title"].split(":")[0]
    greeting = f"Welcome to lesson {int(number[1])}" if number else "Welcome"
    greeting += f" of {course}" if course and number else (f" to {course}" if course else "")
    # Keep the title scene short, but give the general title design enough
    # narration beats to cover its welcome and reassurance reveals. Objectives
    # and the deliverable are authored as their own following scenes.
    greeting += ". Let's get started. If this is new to you, that's fine. We'll name each part, see it clearly, and take one small step at a time."
    card = intro_course(course or "CodeLaunch", lesson_id, title, "", "", greeting)
    opening.append(Scene("title", title, narration=greeting, teaching_role="hook",
                         visual={"desktop_steps": [card], "source_scene_number": 1,
                                 "reusable_scene": True}))

    prefix = "Complete and explain the lesson deliverable:"
    outcomes = [item.strip().rstrip(".") for item in pack.get("learning_outcomes", []) if item.strip()]
    objectives = [item for item in outcomes if not item.startswith(prefix)]
    project = next((row[len(prefix):].strip() for row in outcomes if row.startswith(prefix)),
                   pack.get("deliverable", "").strip().rstrip("."))
    def as_phrase(text):
        # Lowercase the opening verb, preserving technical names and initialisms.
        return re.sub(r"^[A-Z](?=[a-z])", lambda match: match[0].lower(), text)

    def objective_phrase(text):
        """Make objective language speakable before introducing lesson terms."""
        phrase = as_phrase(text)
        phrase = re.sub(r"^explain the purpose of (.+) in plain technical language$",
                        r"explain \1 in your own words", phrase, flags=re.I)
        phrase = re.sub(r"^use (.+) correctly in a working example$",
                        r"use \1 in a working example", phrase, flags=re.I)
        phrase = re.sub(r"^connect (.+) to (.+) within the lesson project$",
                        r"connect \1 with \2 in the project", phrase, flags=re.I)
        # Do not introduce shell abbreviations before they are taught. Describe
        # the learner-visible result in the opening, then name each command in
        # its demonstration scene.
        if re.search(r"\bpwd\b", phrase, re.I) and re.search(r"\bls\b", phrase, re.I):
            phrase = ("use the terminal to confirm which project folder is open "
                      "and list the files inside it")
        phrase = re.sub(r"\buse\s+check\b", "check", phrase, flags=re.I)
        phrase = re.sub(r"browser/server mental model", "how a browser and server work together",
                        phrase, flags=re.I)
        phrase = re.sub(r"\bVS Code\b", "Visual Studio Code", phrase, flags=re.I)
        phrase = re.sub(r"\buse Visual Studio Code interface\b",
                        "use the Visual Studio Code interface", phrase, flags=re.I)
        if re.search(r"\bdiagnos\w*\b|\bdebug\w*\b", phrase, re.I) and "evidence" in phrase.casefold():
            phrase = re.sub(r"\binstead of random trial and error\b", "", phrase, flags=re.I).strip()
            phrase = re.sub(r"\s+", " ", phrase)
        return phrase.rstrip(" .")

    def objective_display(text):
        phrase = objective_phrase(text)
        # Keep the visible objective aligned with the spoken wording. The
        # narration already expands VS Code and shell commands safely.
        return phrase[:1].upper() + phrase[1:]

    count = len(objectives)
    for start in range(0, count, 4):
        rows = objectives[start:start + 4]
        phrases = [objective_phrase(item) for item in rows]
        phrases = [
            "trace a fault in the example, use evidence to find its cause, and check the repair"
            if phrase == "diagnose one deliberately introduced defect using evidence instead of random trial and error"
            else phrase
            for phrase in phrases
        ]
        groups = [phrases[index:index + 2] for index in range(0, len(phrases), 2)]
        lead = "By the end, you'll be able to " if start == 0 else "You'll also be able to "
        speech = lead + " and ".join(groups[0]).rstrip(" .") + "."
        if len(groups) > 1:
            speech += " You'll also be able to " + " and ".join(groups[1]).rstrip(" .") + "."
        beat = intro_today(
            "Learning objectives",
            [objective_display(item) for item in rows],
            speech,
        )
        beats = [beat]
        opening.append(Scene("title", "Learning objectives", teaching_role="orientation",
                             narration=speech,
                             source_refs=["Learning outcomes"],
                             visual={"desktop_steps": beats, "source_scene_number": 2,
                                     "reusable_scene": True}))
    if project:
        speech = "For the hands-on part, we'll " + as_phrase(project).replace("; ", ". Then we'll ") + "."
        step = intro_today("What you'll build", [project], speech)
        step["hero"]["c"] += " project-brief"
        opening.append(Scene("title", "What you'll build", narration=speech,
                             teaching_role="orientation", source_refs=["Lesson deliverable"],
                             visual={"desktop_steps": [step], "source_scene_number": 3,
                                     "reusable_scene": True}))
    # Keep the reusable opening jobs as separate scenes. The general libraries
    # have distinct authored designs for the welcome/title, learning
    # objectives, and practical deliverable. Combining them used to put every
    # sentence and all three visual jobs into one long scene, which could not
    # stay synchronized with a single design's reveal sequence.
    if opening:
        opening[0].visual["_authored_scene"] = True
    objective_scenes = [scene for scene in opening
                        if scene.title == "Learning objectives"]
    if objective_scenes:
        objective_visual = objective_scenes[0].visual
        objective_visual["_authored_scene"] = True
        objective_visual["objectives_slide"] = {
            "objectives": [objective_display(item) for item in objectives],
            "deliverable": project,
        }
    for scene in opening:
        if scene.title == "What you'll build":
            scene.visual["_authored_scene"] = True
    # Some lesson builders already create the same reusable opening before
    # this shared pass runs. Replace that entire leading block, otherwise the
    # old title/objectives/deliverable remain after the new ones and duplicate
    # narration plays over scenes whose cues have already finished.
    existing_opening_count = 0
    for existing in plan.scenes:
        existing_title = str(getattr(existing, "title", "") or "").casefold()
        if (getattr(existing, "teaching_role", "") == "hook"
                or existing_title in {"learning objectives", "what you'll build"}):
            existing_opening_count += 1
            continue
        break
    plan.scenes[:existing_opening_count] = opening
    return plan


def add_scene_transitions(plan):
    """Keep authored narration; do not prepend stock scene introductions.

    Scene headings already orient the learner visually. The previous automatic
    bridges repeated generic phrases between scenes and diluted the authored
    teaching voice.
    """
    import re

    for scene in plan.scenes:
        if scene.kind in ("quiz", "flashcard") or scene.teaching_role != "explain":
            continue
        visual = scene.visual or {}
        title = str(visual.get("concept_name") or scene.title or "")
        title = title.removeprefix("Concept: ").strip()
        if title:
            scene.narration = re.sub(
                r"^(?:Let's take a look at|Let's look at|Now let's look at)\s+"
                + re.escape(title) + r"[.!?]\s*",
                "", scene.narration or "", count=1, flags=re.I,
            ).strip()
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
