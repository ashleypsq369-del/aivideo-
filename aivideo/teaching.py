"""Source-aware teaching sequences for mechanisms and labeled processes."""
import re

from .models import Scene, ScenePlan

CASSAVA_REFERENCE = {
    "title": "KNUST Agricultural and Biosystems Engineering",
    "url": "https://agriceng.knust.edu.gh/researchcollaboration/tek-mech-cassava-harvester",
    "note": "Research on the TEK mechanical harvester and its digging blade.",
}


VISUAL_COUNTS = {
    "sequence": (2, 5), "timeline": (2, 5), "cycle": (3, 5),
    "comparison": (2, 2), "mapping": (2, 2), "recall": (2, 2),
    "worked_example": (2, 5), "cause_effect": (2, 4), "illustration": (2, 3), "bar_chart": (2, 5),
    "before_after": (2, 2),
}


def validate_visual(spec):
    if not isinstance(spec, dict) or set(spec) != {"type", "labels"}:
        raise ValueError("A diagram requires a supported type and labels.")
    bounds = VISUAL_COUNTS.get(spec["type"])
    labels = spec["labels"]
    if (bounds is None or not isinstance(labels, list) or not bounds[0] <= len(labels) <= bounds[1]
            or any(not isinstance(label, str) or not label.strip() or len(label) > 55 for label in labels)):
        raise ValueError("Diagram labels must be short and match the visual type.")


def teaching_plan(text, topic, length, focus=""):
    source = text.casefold()
    if (re.search(r"\bcassava harvest(?:er|ing)\b", source)
            and all(word in source for word in ("blade", "soil", "lift", "root"))
            and (not topic or "cassava" in topic.casefold())
            and not focus):
        return cassava_plan(length, "separat" in source or "shake" in source)

    if focus:
        return None

    states = dict(re.findall(r"(?im)^\s*(before|after)\s*:\s*(.{8,55})\s*$", text))
    states = {name.casefold(): value.strip() for name, value in states.items()}
    if set(states) == {"before", "after"}:
        title = topic or "Before and after"
        return ScenePlan(title, [
            Scene("title", title, narration="Watch what changes.", teaching_role="hook"),
            Scene("teaching", "Trace the change", narration=f"Before. {states['before'].rstrip('.')}. "
                  f"After. {states['after'].rstrip('.')}.", visual={"type": "before_after",
                  "labels": [states["before"], states["after"]], "beat_phrases": ["Before", "After"]},
                  teaching_role="explain"),
        ], length=length)

    dated = re.findall(r"(?m)^\s*(?:[-*]\s*)?((?:1[0-9]|20)[0-9]{2})\s*[:.-]\s*(.+)$", text)
    if 2 <= len(dated) <= 5 and all(2 <= len(event.split()) <= 30 for _, event in dated):
        dated.sort(key=lambda entry: int(entry[0]))
        title = topic or "How events unfolded"
        return ScenePlan(title, [
            Scene("title", title, narration="Start by looking at what changed over time."),
            Scene("teaching", "Follow the timeline",
                  narration=" ".join(f"In {year}, {event.rstrip('.') }." for year, event in dated),
                  visual={"type": "timeline",
                          "labels": [f"{year} | {event}" if len(event) <= 42 else year for year, event in dated],
                          "weights": [len(event.split()) + 2 for _, event in dated]}),
            Scene("teaching", "Reconstruct the order",
                  narration=f"Which year came first in this account? The first date shown was {dated[0][0]}.",
                  visual={"type": "recall", "labels": ["First year?", dated[0][0]]}),
        ], length=length)

    steps = []
    for line in re.split(r"\n|\u2022", text):
        match = re.match(r"\s*(?:[-*]|\d+[.)])\s*", line)
        item = line[match.end():] if match else line.strip()
        label, separator, detail = item.partition(":")
        if separator and 1 <= len(label.split()) <= 5 and 4 <= len(detail.split()) <= 42:
            steps.append((label.strip(), detail.strip()))
    if not 2 <= len(steps) <= 5 or not re.search(
            r"\b(?:steps|process|procedure|how it works|stages)\b", source):
        return causal_plan(text, topic, length)
    name = topic or "How the process works"
    return ScenePlan(name, [
        Scene("title", name, narration=f"Let's trace {name.lower()} one step at a time."),
        Scene("teaching", "Follow the sequence", narration=" ".join(
            f"{label}. {detail.rstrip('.') }." for label, detail in steps),
            visual={"type": "sequence", "labels": [label for label, _ in steps],
                    "weights": [len((label + " " + detail).split()) for label, detail in steps]}),
        Scene("teaching", "Recall the order",
              narration=f"What happens after {steps[0][0].lower()}? Think it through. "
                        f"The next step is {steps[1][0].lower()}.",
              visual={"type": "recall", "labels": [steps[0][0], steps[1][0]]}),
    ], length=length)


def causal_plan(text, topic, length):
    """Teach short prose that states a cause and effect explicitly."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    if len(sentences) > 2:
        return None
    for sentence in sentences:
        effect, separator, cause = sentence.rstrip(".!?").partition(" because ")
        if separator and all(2 <= len(clause.split()) <= 10 and len(clause) <= 55
                             for clause in (cause, effect)):
            break
    else:
        return None
    name = topic or "What causes this change?"
    labels = [cause[0].upper() + cause[1:], effect]
    return ScenePlan(name, [
        Scene("teaching", name, narration="Start with the change we want to explain. " + effect + ".",
              visual={"type": "comparison", "labels": ["What changes?", effect]}, teaching_role="hook"),
        Scene("teaching", "Connect the cause and effect",
              narration=" ".join(sentences),
              visual={"type": "cause_effect", "labels": labels},
              source_excerpt=sentence, teaching_role="explain"),
        Scene("teaching", "Retrieve the cause",
              narration=f"What explains this change? {labels[0]}.",
              visual={"type": "recall", "labels": ["What explains the change?", labels[0]]},
              teaching_role="practice"),
    ], length=length)


def cassava_plan(length, separates):
    scenes = [
        Scene("teaching", "How a cassava harvester works",
              narration="Cassava roots grow below the soil. So how can a machine lift the cluster without cutting through it?",
              visual={"type": "cassava", "phase": "roots"}),
        Scene("teaching", "Loosen the soil first",
              narration="Watch the blade approach from below. It passes under the root zone and loosens the soil around the cluster.",
              visual={"type": "cassava", "phase": "loosen"}, citations=[CASSAVA_REFERENCE]),
        Scene("teaching", "Lift the root cluster",
              narration="Once the soil is loose, the lifting mechanism raises the cluster toward the surface.",
              visual={"type": "cassava", "phase": "lift"}),
    ]
    if separates:
        scenes.append(Scene("teaching", "Separate the soil",
            narration="Some machines use a chain or conveyor to lift the roots and shake off loose soil.",
            visual={"type": "cassava", "phase": "separate"}))
    scenes.extend([
        Scene("teaching", "Think of a spatula",
              narration="Imagine sliding a spatula under a piece of cake before lifting it. The shared idea is to support what you are lifting from underneath. Soil, unlike a plate, surrounds the roots.",
              visual={"type": "analogy", "labels": ["Spatula under cake", "Blade below roots"]}),
        Scene("teaching", "Where should the blade go?",
              narration="Picture the roots still in the ground. Which blade position leaves the cluster clear? The lower blade passes beneath the roots.",
              visual={"type": "cassava", "phase": "recall"}),
    ])
    return ScenePlan("Cassava harvesting", scenes, length=length)
