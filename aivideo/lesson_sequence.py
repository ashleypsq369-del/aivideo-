"""Compile a reviewed manuscript into the six stages of an interactive lesson."""

from .manuscript_direction import script_parts

STAGES = (
    ("Opening and retrieval practice", "Part A - Opening and retrieval", "hook", "orientation"),
    ("Concept explanation", "Part B - Core concepts", "explain"),
    ("Instructor demonstration", "Part C - Instructor demonstration", "worked_example"),
    ("Guided practice", "Part D - Guided practice", "guided_practice"),
    ("Debugging lab", "Part E - Debugging lab", "misconception"),
    ("Independent task and review", "Independent learner task", "knowledge_check", "recap"),
)


def compile_lesson(row, plan):
    context = row.get("manuscript")
    if not context:
        return []
    from .manuscripts import lesson_contract

    contract = lesson_contract(context)
    definitions = {name: (heading, roles) for name, heading, *roles in STAGES}
    parts = script_parts(context)
    output = []
    for item in contract["segments"]:
        name = item["Segment"]
        if name not in definitions:
            raise ValueError(f"Unmapped manuscript segment: {name}")
        heading, roles = definitions[name]
        instruction = parts.get(heading, []) if heading.startswith("Part ") else context["sections"].get(heading, [])
        scenes = [scene for scene in plan.scenes if scene.teaching_role in roles]
        if "knowledge_check" in roles:
            instruction = [*parts.get("Part F - Check for understanding", []), *instruction]
        output.append({
            "name": name,
            "suggested_time": item.get("Suggested time", "time not specified"),
            "evidence": item.get("Evidence", ""),
            "source": context["file"] + "#" + heading,
            "instructions": instruction,
            "video_scenes": [{"title": scene.title, "narration": scene.narration,
                              "visual_type": scene.visual.get("type"),
                              "source_refs": scene.source_refs} for scene in scenes],
            "activity": name in ("Guided practice", "Debugging lab", "Independent task and review"),
        })
    return output
