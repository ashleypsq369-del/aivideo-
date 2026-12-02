"""Deterministic release gate for the teacher pilot."""


def review_lesson(teacher, plan, qa, teaching_checks, timeline=None, audience=None):
    from datetime import datetime, timezone
    from aivideo.qa.persona_checks import persona_checks
    from .loop import review_dates
    questions = [
        {
            "chunk_id": scene.chunk_id,
            "prompt": scene.question,
            "options": scene.options,
            "correct": scene.answer_index,
            "explanation": scene.takeaway,
        }
        for scene in plan.scenes
        if scene.kind == "quiz" and scene.question and scene.takeaway
        and len(scene.options) >= 2 and 0 <= scene.answer_index < len(scene.options)
    ]
    recall = [
        {"chunk_id": scene.chunk_id, "prompt": labels[0], "explanation": labels[1], "options": []}
        for scene in plan.scenes
        if scene.visual.get("type") == "recall" and len(labels := scene.visual.get("labels", [])) == 2
    ]
    reasons = []
    if not qa.get("ready"):
        reasons.append("Lesson quality checks require review.")
    if not questions and not recall:
        reasons.append("The lesson has no retrieval question with feedback.")
    deadline = audience.deadline if audience and teacher.id == "coach" else None
    return {
        "teacher": teacher.id,
        "objective": next((scene.narration for scene in plan.scenes
                           if scene.teaching_role == "hook"), plan.topic),
        "approved_for_delivery": not reasons,
        "reasons": reasons,
        "checks": teaching_checks.get("checks", []),
        "persona_checks": persona_checks(teacher, plan, timeline) if timeline else [],
        "questions": questions or recall,
        "success_criterion": .8,
        "review_days": list(teacher.review.schedule_days),
        "review_dates": review_dates(teacher, datetime.now(timezone.utc).date(), deadline),
        "deadline_fitted": deadline is not None,
    }
