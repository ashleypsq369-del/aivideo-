"""Load the local teacher profiles and their shared prompt."""
from functools import lru_cache
from pathlib import Path
from typing import get_args

from .personas.schema import TeacherId, TeacherProfile

ROOT = Path(__file__).parent


@lru_cache(maxsize=5)
def profile_for(identifier):
    if identifier not in get_args(TeacherId):
        raise ValueError("Choose a supported teacher.")
    path = ROOT / "personas" / f"{identifier}.json"
    profile = TeacherProfile.model_validate_json(path.read_text(encoding="utf-8"))
    if profile.id != identifier:
        raise ValueError("Teacher profile ID does not match its filename.")
    return profile


@lru_cache(maxsize=5)
def teacher_prompt(identifier):
    teacher = profile_for(identifier)
    prompts = ROOT / "prompts"
    parts = [(prompts / name).read_text(encoding="utf-8")
             for name in ("constitution.md", f"{identifier}.md")]
    parts.append(f"Use {teacher.narration.person} perspective, {teacher.narration.vocabulary} language, "
                 f"and aim for at most {teacher.narration.sentence_max_words} words per sentence. "
                 f"Planning preferences: {teacher.teaching.model_dump_json()}. "
                 f"Prefer these scene types when supported: {teacher.visual.scene_weights}.")
    return "\n\n".join(parts)


def apply_teacher(plan, teacher, *, rewrite_opening, handoff=None):
    if rewrite_opening and plan.scenes:
        opening = plan.scenes[0]
        continuity = ""
        if handoff:
            solid = len(handoff.get("mastered", ()))
            unsure = len(handoff.get("shaky", ()))
            continuity = f"Your last check marked {solid} understood and {unsure} for more practice. "
        opening.narration = f"{continuity}{teacher.opening} {opening.narration or opening.title}"
    return plan
