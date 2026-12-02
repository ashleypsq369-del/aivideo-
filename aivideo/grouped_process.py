"""Read ordered phase headings and labelled stages from lesson notes."""
import re

from .models import Scene, ScenePlan
from .process_stages import stage_view
from .composition import select_icon

BULLET = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+([^:\n]{2,65}):\s+(.+?)\s*$")
HEADING = re.compile(r"^\s*(?:#{1,6}\s+)?([A-Za-z][\w ()&–-]{2,48})\s*:?\s*$")


def grouped_sections(source):
    """Treat explicit sections with labelled bullets as phases, without guessing order."""
    source = re.sub(r"\s*([A-Z][\w-]{2,20} \([A-Z][^()\n]{1,25}\))\s*(?=•)",
                    r"\n\1\n", source)
    source = re.sub(r"\s*•\s+", "\n• ", source)
    introduction, groups = [], []
    active = None
    for raw in source.splitlines():
        line = raw.strip().rstrip("\\").rstrip()
        if not line:
            continue
        stage = BULLET.fullmatch(line)
        if stage:
            if active is None:
                return [], []
            active["stages"].append({"label": stage[1].strip(), "detail": stage[2].rstrip(".")})
            continue
        heading = HEADING.fullmatch(line)
        if heading:
            active = {"name": heading[1], "stages": []}
            groups.append(active)
        elif any(group["stages"] for group in groups):
            return [], []
        else:
            groups.clear()
            active = None
            introduction.append(line)
    # A short title can precede the introductory paragraphs or the first phase.
    groups = [group for group in groups if group["stages"]]
    phase_words = " ".join([*introduction, *(group["name"] for group in groups)])
    if not re.search(r"\b(?:process|pipeline|phases?|stages?|steps?|front[- ]end|back[- ]end)\b",
                     phase_words, re.I):
        return [], []
    if (not 2 <= len(groups) <= 4 or any(not 2 <= len(g["stages"]) <= 6 for g in groups)
            or len({g["name"].casefold() for g in groups}) != len(groups)):
        return [], []
    return introduction, groups


def grouped_lesson(source, topic, fmt, length, focus=""):
    intro, groups = grouped_sections(source)
    if not groups or fmt != "deep_dive" or length != "default" or focus:
        return None
    first = re.split(r"(?<=[.!?])\s+", " ".join(intro), maxsplit=1)[0]
    title = topic or re.split(r"\s+is\s+", first, maxsplit=1, flags=re.I)[0] or "Follow the stages"
    if len(title) > 90:
        title = " ".join(title.split()[:8])
    phases = ", then ".join(g["name"] for g in groups)
    title_voice = f"{first} " if first else ""
    conversion = re.fullmatch(r"(.+?) is the process of (.+?) that (?:translates|converts) (.+?) "
                              r"into (.+?)[—–]such as (.+?)[—–]while (.+?)[.]?", first, re.I)
    if conversion:
        subject, activity, start, result, examples, constraints = conversion.groups()
        title_voice = (f"{subject} involves {activity}. Start with {start}. "
                       f"The result is {result}. Examples include {examples}. "
                       f"The work also involves {constraints}. ")
    title_voice += "By the end, you can name the phases and explain the job of each stage."
    scenes = [
        Scene("title", title, narration=title_voice, teaching_role="hook"),
        Scene("teaching", "Follow the phases", narration=f"Read the diagram from left to right. "
              f"The phases are {phases}. Each column groups the stages that belong to that phase.",
              teaching_role="concrete", visual={"type": "grouped_pipeline", "groups": groups}),
    ]
    for index, group in enumerate(groups):
        stages = group["stages"]
        voices = []
        for stage in stages:
            roles, voice = stage_view(stage)
            if roles and all(len(value) <= 74 for _, value in roles):
                stage["roles"] = roles
                stage["assets"] = [select_icon(value) for _, value in roles]
            voices.append(voice)
        narration = " ".join(voices)
        scenes.append(Scene(
            "teaching", group["name"], narration=narration, teaching_role="explain",
            source_excerpt=f"{stages[0]['label']}: {stages[0]['detail']}",
            visual={"type": "grouped_pipeline", "groups": groups, "phase": index,
                    "assets": list(dict.fromkeys(asset for stage in stages for asset in stage.get("assets", []))),
                    "beat_phrases": [stage["label"] for stage in stages]},
        ))
    recap = "Trace the pipeline using the phases in order. " + ". ".join(
        f"{group['name']}: " + ", ".join(stage["label"] for stage in group["stages"]) for group in groups
    ) + ". Where would you look first if a stage did not produce the expected result?"
    scenes.append(Scene("teaching", "Trace the pipeline again", narration=recap,
                        teaching_role="recap", visual={"type": "grouped_pipeline", "groups": groups}))
    return ScenePlan(title, scenes, format=fmt, length=length, focus=focus)
