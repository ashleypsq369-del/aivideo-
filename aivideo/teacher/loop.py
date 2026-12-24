"""Teacher selection and the minimal learner state needed to continue."""
from datetime import date, timedelta


def recommend(level=None, goal=None):
    if level == "beginner":
        return "guide", "You are starting out, so small steps will help."
    if level == "intermediate":
        return "mapper", "You know parts of this, so we can connect the ideas and fill gaps."
    if level == "advanced":
        return "challenger", "You already know the basics, so we can start with problems."
    if goal == "deadline":
        return "coach", "You have a goal and limited time, so we can focus and test."
    return "mapper", "We can connect the new idea to what you already know."


def review_dates(teacher, start, deadline=None):
    offsets = teacher.review.schedule_days
    if teacher.id == "coach" and deadline is not None:
        available = max(0, (deadline - start).days)
        offsets = sorted({max(1, round(day * available / offsets[-1])) for day in offsets}) if available else []
    return [(start + timedelta(days=day)).isoformat() for day in offsets]


def next_step(teacher, *, missed=0, fast_correct=0, pace=None, known=False, skipped_story=False,
              days_until_deadline=None):
    rules = teacher.interaction.adaptive
    if pace == "too_fast":
        return {"action": "slow_down", "speed": .85, "pause_scale": max(1.3, teacher.voice.pause_scale)}
    if known and "known_node" in rules:
        return {"action": rules["known_node"]}
    if skipped_story and "skips_story" in rules:
        return {"action": rules["skips_story"]}
    if days_until_deadline is not None and days_until_deadline <= 3 and "deadline_near" in rules:
        return {"action": rules["deadline_near"]}
    if missed >= 2:
        return {"action": rules.get("wrong_twice", rules.get("repeated_miss", "review_concept"))}
    if fast_correct >= 3 and "fast_correct_run" in rules:
        return {"action": rules["fast_correct_run"]}
    return {"action": "continue"}
