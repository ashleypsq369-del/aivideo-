"""Align teaching speech to Studio actions before synthesis and caption timing."""
import re
from html import unescape


def sentences(text):
    value = (text or "").strip()
    if not value:
        return []
    # Sentence starts can be lowercase when they are commands, code names, or
    # filenames ("ls lists…", "index.html contains…"). The old uppercase-only
    # lookahead let repeated narration survive in those cases. Protect common
    # written abbreviations, then split at sentence punctuation consistently.
    protected = {}
    for match in re.finditer(r"\b(?:e\.g|i\.e|mr|mrs|ms|dr|prof|vs|etc)\.", value, re.I):
        token = match.group(0)
        marker = f"__SENTENCE_ABBR_{len(protected)}__"
        protected[marker] = token
        value = value.replace(token, marker, 1)
    result = re.split(r"(?<=[.!?])\s+", value)
    for index, sentence in enumerate(result):
        for marker, token in protected.items():
            sentence = sentence.replace(marker, token)
        result[index] = sentence
    return result


def key(text):
    # Preserve operators, case and numbers in code examples.
    text = " ".join(unescape(text).split()).rstrip(".!?")
    return re.sub(r"^(The|This|That|An|A)\b", lambda m: m[0].lower(), text).casefold()


def diagram_explanation(diagram):
    kind = diagram[0] if diagram else None
    if kind == "ar" and len(diagram) >= 5:
        values, index = diagram[3:5]
        if isinstance(values, list) and isinstance(index, int) and 0 <= index < len(values):
            return f"Count from zero. At index {index}, the highlighted item has the value {values[index]}."
    if kind == "bc" and len(diagram) > 3:
        pairs = diagram[3]
        if isinstance(pairs, list) and len(pairs) > 1 and all(
            isinstance(p, (tuple, list)) and len(p) == 2 and isinstance(p[1], (int, float)) for p in pairs
        ):
            low, high = min(pairs, key=lambda p:p[1]), max(pairs, key=lambda p:p[1])
            if high[1] > low[1] >= 0:
                return f"Compare {high[0]} with {low[0]}. The longer bar represents {high[1]}, compared with {low[1]} for the shorter one."
    if kind == "tr" and len(diagram) > 3 and isinstance(diagram[3], dict):
        root = diagram[3]
        children = [c["n"] for c in root.get("c", []) if isinstance(c, dict) and c.get("n")]
        if root.get("n") and children:
            return f"Follow the first branch from {root['n']} to {children[0]}. The branch shows which node is the parent."
    if kind == "gd" and len(diagram) > 3 and isinstance(diagram[3], int):
        return f"Read across the first row. After {diagram[3]} items, the next item starts a new row in the same grid."
    # These board primitives draw fixed examples in lesson_studio.html.
    return {
        "cas": "Two color rules are crossed out. Here the selector with the ID wins, so the heading appears red.",
        "pt": "Start in the folder containing the About page. Go up to the site folder, then into images to reach the photo.",
        "dl": "Read from left to right. The browser turns the heading tag into a node, then displays its text on the page.",
        "sl": "Compare the first and last timelines. The first script interrupts parsing. With defer, the browser can finish parsing before the script runs.",
        "fw": "Watch item four. Three items fit across, so the fourth starts the next line.",
        "gt": "Follow one edit. Staging selects the change for the next commit. Committing records that snapshot in the repository.",
        "ct": "Both samples use a white background. The darker lettering is easier to distinguish because it has more contrast.",
        "lm": "Locate main and aside. The main region holds the page's central content, while the aside holds related material.",
    }.get(kind, "")


def prepare_teaching_speech(scene):
    if scene.kind in {"quiz","flashcard"}:
        return
    from .desktop_lesson import desktop_steps
    seen = set()
    topic = scene.title.removeprefix("Concept: ").strip()
    # Planners sometimes prefix an already complete sentence with the card label.
    heading = re.compile(r"^" + re.escape(topic) + r"\s*:\s+", re.I)
    doubled = re.compile(r"^" + re.escape(topic) + r"\s+means\s+(?=(?:the\s+)?"
                         + re.escape(topic) + r"\b)", re.I)
    def fresh(text):
        parts = []
        for line in sentences(text):
            line = doubled.sub("", heading.sub("", line))
            identity = key(line)
            if not identity or identity in seen or (scene.kind != "title" and identity.casefold() == topic.casefold()):
                continue
            parts.append(line)
            seen.add(identity)
        return " ".join(parts)

    if scene.visual.get("html_workshop") and not scene.visual.get("desktop_steps"):
        actions = [(fresh(line), *state) for line, *state in scene.visual.get("actions", [])]
        if actions and any(a[0] for a in actions):
            scene.visual["actions"] = actions
            scene.narration = " ".join(a[0] for a in actions if a[0])
        return
    steps = [dict(step) for step in desktop_steps(scene)]
    if not steps:
        return
    ordered = []
    for index, step in enumerate(steps):
        card = step.get("card") or {}
        ordered.append(step)
        if card.get("k") != "def":
            continue
        figure = (card.get("figure") or scene.visual.get("card_figures", {}).get(card.get("t"))
                  or scene.visual.get("concept_figure"))
        if not figure:
            continue
        step["card"] = {k:v for k,v in card.items() if k != "figure"}
        if index+1 < len(steps) and (steps[index+1].get("card") or {}).get("figure") == figure:
            continue
        branches = figure.get("branches") or []
        if branches:
            label, example = branches[0]
            cue = f"Take {label} first. Here the example is {example}."
        else:
            lines = figure.get("lines") or []
            assignment = re.match(r"\s*(?:(?:const|let|var)\s+)?(\w+)\s*=\s*(-?\d+(?:\.\d+)?)\s*;?\s*$",
                                  str(lines[0]) if lines else "")
            cue = (f"Look at {assignment[1]} here. It starts with the value {assignment[2]}."
                   if assignment else "Let's look at that in context. Follow the example from the top.")
        ordered.append({"win":"lb","card":{"k":"ex","t":card["t"],"r":[card["t"]],"figure":figure},
                        "show":"all","say":cue})
    steps = ordered
    # Topic-only plans can begin with a definition card and no demonstration.
    # Give those cards the same concrete examples available to manuscript plans.
    if scene.teaching_role == "explain" and any(
        (s.get("card") or {}).get("k") == "def" for s in steps
    ) and not any((s.get("card") or {}).get("figure") or s.get("code") or
                  s.get("bd") or s.get("br") or s.get("svg") for s in steps):
        from .manuscript_examples import worked_phases
        from html import escape
        for label, lines, explanation in worked_phases(topic, scene.visual.get("language") or ""):
            steps.append({"win":"lb", "card":{"k":"ex", "t":escape(topic),
                          "r":[escape(explanation)], "figure":{"file":label,"lines":lines}},
                          "show":"all", "say":explanation})
    original = scene.narration
    introduced_example = False
    for step in steps:
        speech = fresh(step.get("say", ""))
        card = step.get("card") or {}
        figure = card.get("figure") or {}
        is_example = bool(figure or step.get("op") == "type" or step.get("code"))
        if is_example and not introduced_example and scene.teaching_role == "explain":
            introduced_example = True
            lead = {
                "Form preview": "Let's try filling this in.",
                "Function call": "Let's call the function and follow what happens.",
                "Loop": "Let's walk through one run together.",
                "SQL": "Let's try that with a query.",
            }.get(figure.get("file"), "")
            if lead and not speech.startswith(("Let's", "Look at ", "Take ", "Try ", "Follow ")):
                speech = lead + " " + speech
        diagrams = step.get("bd") or ([step["diagram"]] if step.get("diagram") else [])
        for diagram in diagrams:
            detail = fresh(diagram_explanation(diagram))
            speech = " ".join(filter(None, (speech, detail)))
        if step.get("op") == "template":
            fields = step.get("fields") or {}
            items = fields.get("items")
            if step.get("template") in {"cycle", "flowchart"} and isinstance(items, list) and len(items) >= 2:
                relation = (f"Trace the arrow from {items[-1]} back to {items[0]}. That return starts the next cycle."
                            if step["template"] == "cycle" else
                            f"Start at {items[0]}. The first arrow takes you to {items[1]}.")
                speech = " ".join(filter(None, (speech, fresh(relation))))
        step["say"] = speech
    # Some designs illustrate only part of the source. Keep unvoiced source
    # sentences, ignoring repeats of a complete sentence within an action.
    rest = fresh(original)
    if rest:
        steps[-1]["say"] = " ".join(filter(None, (steps[-1]["say"], rest)))
    spoken = " ".join(s["say"] for s in steps if s["say"])
    if spoken:
        scene.visual["desktop_steps"] = steps
        scene.narration = spoken
