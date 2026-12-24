from aivideo.lesson_closing import add_lesson_closing, next_lesson_details
from aivideo.models import Scene, ScenePlan
from aivideo.technical_terms import expand_acronyms, materialize_term_cards


def test_closing_adds_separate_summary_and_next_lesson_scenes():
    plan = ScenePlan("Web foundations", [
        Scene("title", "Opening", narration="Welcome."),
        Scene(
            "summary",
            "Independent task — attempt before solution",
            narration="Now it's your turn to try: create the project folder.",
            teaching_role="recap",
            takeaway="You can trace a request from browser to server.",
            visual={"type": "demo"},
        ),
    ])

    result = add_lesson_closing(plan, {
        "lesson_id": "L001",
        "course_id": "CL01",
        "concepts": ["the browser/server mental model", "folders and files"],
    })

    assert result["added"]
    assert result["scenes_added"] == ["What you covered today", "Coming up next"]
    assert len(plan.scenes) == 4

    task = plan.scenes[1]
    summary = plan.scenes[2]
    preview = plan.scenes[3]

    assert "I'll see you in the next lesson" not in task.narration
    assert "DOCTYPE" not in task.narration
    assert "HTML Structure" not in task.narration

    assert summary.visual["closing_kind"] == "summary"
    assert summary.visual["template_id"] == "lv-recap"
    assert "Today we brought together" in summary.narration
    assert "explain" in summary.narration
    assert "In the next lesson" not in summary.narration

    assert preview.visual["closing_kind"] == "next_lesson"
    assert preview.visual["template_id"] == "lv-intro"
    assert "In the next lesson" in preview.narration
    assert "HTML Structure, Elements & Nesting" in preview.narration
    assert "I'll see you in the next lesson" in preview.narration
    assert summary.visual["template_id"] != preview.visual["template_id"]


def test_closing_is_not_duplicated():
    plan = ScenePlan("Topic", [Scene(
        "summary", "Summary", narration="I'll see you in the next lesson."
    )])
    result = add_lesson_closing(plan)
    assert not result["added"]
    assert plan.scenes[0].narration.count("next lesson") == 1


def test_next_lesson_preview_does_not_materialize_acronym_cards():
    plan = ScenePlan("Web foundations", [
        Scene(
            "summary",
            "Independent task — attempt before solution",
            narration="Now it's your turn to try the project.",
            teaching_role="recap",
            visual={"type": "demo"},
        ),
    ])
    add_lesson_closing(plan, {
        "lesson_id": "L001",
        "course_id": "CL01",
        "concepts": ["browser/server mental model"],
    })
    expand_acronyms(plan)
    materialize_term_cards(plan)

    preview = plan.scenes[-1]
    assert preview.visual.get("closing_kind") == "next_lesson"
    assert preview.visual.get("acronym_cards") in ([], None)
    steps = preview.visual.get("desktop_steps") or []
    assert not any(isinstance(step, dict) and step.get("term_intro") for step in steps)


def test_next_lesson_details_handles_end_of_course():
    title, bullets = next_lesson_details({"lesson_id": "L153", "course_id": "CL10"})
    assert title == ""
    assert bullets == []
