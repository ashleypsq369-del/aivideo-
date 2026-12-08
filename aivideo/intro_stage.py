"""Hero intro slide generators for lesson openings.

Provides 5 animated full-screen intro templates:
- intro-course: Branded lesson opener with metadata
- intro-words: Big impact words (1-5 key concepts)
- intro-picture: Visual journey with icon flow
- intro-today: Learning objectives list
- intro-predict: Pre-quiz prediction prompt
"""
from html import escape


def _escape(text):
    """Escape HTML but preserve formatting."""
    return escape(str(text)) if text else ""


def _words_animated(text, start_index=0):
    """Split text into individually animated words."""
    if not text:
        return ""
    words = str(text).split()
    return " ".join([
        f'<span class="hw" style="--i:{start_index + i}">{_escape(word)}</span>'
        for i, word in enumerate(words)
    ])


def _chip(text, index):
    """Create gold chip/badge element."""
    if not text:
        return ""
    return f'<span class="chip hw" style="--i:{index}">{_escape(text)}</span>'


def intro_course(brand, code, title, course_name, when, narration=None, w=2600):
    """Generate branded course opener intro slide.
    
    Args:
        brand: Organization name (e.g., "MAYOBA CODELAUNCH")
        code: Lesson code (e.g., "L001")
        title: Lesson title (e.g., "How the Web Works, VS Code, Files & Terminal")
        course_name: Course name (e.g., "Web Development Foundations")
        when: Timing info (e.g., "Week 1 Â· Day 1")
        narration: Optional custom narration (auto-generated if None)
    
    Returns:
        dict: Step with hero intro slide
    """
    title_words = str(title).split()
    title_start = 3
    course_index = title_start + len(title_words) + 1
    when_index = course_index + 2
    
    html = f'''<div class="brand hw" style="--i:0">{_escape(brand)}</div>
{_chip(code, 2)}
<h1>{_words_animated(title, title_start)}</h1>
<i></i>
<p class="hw" style="--i:{course_index}">{_escape(course_name)}</p>
{_chip(when, when_index)}'''
    
    if narration is None:
        narration = f"Welcome to {brand}. This is {code}: {title}."
    
    return {
        "hero": {
            "c": "intro-course",
            "h": html
        },
        "say": narration,
        "w": w
    }


def intro_words(words_list, footer, narration=None, w=2600):
    """Generate big impact words intro slide.
    
    Args:
        words_list: List of 1-5 key words/phrases (e.g., ["Browser.", "Server.", "Files."])
        footer: Closing line (e.g., "Four ideas. One lesson.")
        narration: Optional custom narration (auto-generated if None)
    
    Returns:
        dict: Step with hero intro slide
    """
    # Limit to 5 words
    words = words_list[:5] if isinstance(words_list, list) else str(words_list).split('\n')[:5]
    
    words_html = []
    for i, word in enumerate(words):
        words_html.append(f'<h2 class="hw" style="--i:{i * 4}">{_escape(word)}</h2>')
    
    footer_index = len(words) * 4
    
    html = f'''{"".join(words_html)}
<p class="hw" style="--i:{footer_index}">{_escape(footer)}</p>'''
    
    if narration is None:
        count = len(words)
        word_name = "idea" if count == 1 else "ideas"
        narration = f"{count} {word_name} make up today's lesson."
    
    return {
        "hero": {
            "c": "intro-words",
            "h": html
        },
        "say": narration,
        "w": w
    }


def intro_picture(title, symbols, footer, narration=None, w=2600):
    """Generate visual journey intro slide with icon flow.
    
    Args:
        title: Headline (e.g., "What happens when you open a website?")
        symbols: List of icon names (e.g., ["laptop", "globe", "server"])
                Available: laptop, desktop, phone, browser, server, database, cloud, 
                          globe, router, dns, folder, file, code, image, user, team,
                          lock, key, email, search, gear, bug, terminal, package
        footer: Closing line (e.g., "Let's follow the journey.")
        narration: Optional custom narration (auto-generated if None)
    
    Returns:
        dict: Step with hero intro slide
    """
    # Build animated title
    title_html = _words_animated(title, 0)
    
    # Build icon row with arrows (limit to 5 icons)
    icons = symbols[:5] if isinstance(symbols, list) else str(symbols).split('\n')[:5]
    icons_html = []
    
    for i, icon in enumerate(icons):
        if i > 0:
            # Arrow between icons
            icons_html.append(f'<b class="hw" style="--i:{7 + i * 2}">&rarr;</b>')
        
        # Icon SVG (references symbol library in HTML)
        icon_key = _escape(icon.strip().lower())
        icons_html.append(
            f'<svg class="hw" style="--i:{8 + i * 2};width:150px;height:150px" '
            f'viewBox="0 0 100 100"><use href="#sym-{icon_key}"/></svg>'
        )
    
    html = f'''<h1>{title_html}</h1>
<div class="row">{"".join(icons_html)}</div>
<p class="hw" style="--i:18">{_escape(footer)}</p>'''
    
    if narration is None:
        narration = f"What really happens when you {title.lower()}?"
    
    return {
        "hero": {
            "c": "intro-picture",
            "h": html
        },
        "say": narration,
        "w": w
    }


def intro_today(heading, objectives, narration=None, w=2600):
    """Generate learning objectives intro slide."""
    # Build animated heading
    heading_html = _words_animated(heading, 0)
    heading_words = str(heading).split()

    # The lesson planner paginates the objectives in groups of four.
    objs = objectives[:4] if isinstance(objectives, list) else str(objectives).split('\n')[:4]

    items_html = []
    base_index = len(heading_words) + 2
    for i, obj in enumerate(objs):
        obj_text = _escape(str(obj))

        items_html.append(
            f'<li class="hw" style="--i:{base_index + i * 4}">'
            f'<em>{i + 1}</em><span>{obj_text}</span></li>'
        )

    html = f'<h1>{heading_html}</h1>\n<ol>{"".join(items_html)}</ol>'

    if narration is None:
        narration = "Here is what you will be able to do by the end."

    return {
        "hero": {"c": "intro-today", "h": html},
        "say": narration,
        "w": w
    }


def intro_predict(tag, question, instruction, narration=None, w=2600):
    """Generate prediction prompt intro slide.
    
    Args:
        tag: Small label (e.g., "PREDICT FIRST", "THINK FIRST")
        question: The prediction question
        instruction: Instruction line (e.g., "Say your answer out loud before we run it.")
        narration: Optional custom narration (auto-generated if None)
    
    Returns:
        dict: Step with hero intro slide
    """
    # Build animated question
    question_words = str(question).split()
    question_html = _words_animated(question, 2)
    
    instruction_index = len(question_words) + 4
    
    html = f'''{_chip(tag, 0)}
<h1>{question_html}</h1>
<p class="hw" style="--i:{instruction_index}">{_escape(instruction)}</p>'''
    
    if narration is None:
        narration = "Before we run anything, make a prediction."
    
    return {
        "hero": {
            "c": "intro-predict",
            "h": html
        },
        "say": narration,
        "w": w
    }


def auto_select_intro(lesson_metadata):
    """Auto-select appropriate intro type based on lesson metadata.
    
    Args:
        lesson_metadata: dict with lesson info
            - type: "course_opener", "concept", "quiz", "practice"
            - has_objectives: bool
            - has_key_words: bool
            - has_visual_flow: bool
    
    Returns:
        str: Suggested intro type ("intro-course", "intro-words", etc.)
    """
    lesson_type = lesson_metadata.get("type", "")
    
    if lesson_type == "course_opener" or lesson_metadata.get("is_first_lesson"):
        return "intro-course"
    
    if lesson_metadata.get("has_objectives") and len(lesson_metadata.get("objectives", [])) > 0:
        return "intro-today"
    
    if lesson_metadata.get("has_visual_flow") or lesson_metadata.get("symbols"):
        return "intro-picture"
    
    if lesson_metadata.get("has_key_words") and len(lesson_metadata.get("key_words", [])) <= 5:
        return "intro-words"
    
    if lesson_type == "quiz" or lesson_metadata.get("has_prediction"):
        return "intro-predict"
    
    # Default: course opener
    return "intro-course"


# Example usage for L001
L001_INTRO_SCENES = [
    # Scene 1: Course opener
    intro_course(
        brand="MAYOBA CODELAUNCH",
        code="L001",
        title="How the Web Works, VS Code, Files & Terminal",
        course_name="Web Development Foundations",
        when="Week 1 Â· Day 1"
    ),
    
    # Scene 2: Learning objectives
    intro_today(
        heading="By the end of today you can",
        objectives=[
            "Explain what a browser asks for and what a server sends back",
            "Find your files and terminal inside VS Code",
            "Create a project folder with three files",
            "Use pwd and ls to prove where your files are"
        ]
    ),
    
    # Scene 3: Key concepts
    intro_words(
        words_list=["Browser.", "Server.", "Files.", "Terminal."],
        footer="Four ideas. One lesson."
    )
]

