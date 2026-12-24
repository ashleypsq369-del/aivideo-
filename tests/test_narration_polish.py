from types import SimpleNamespace

from aivideo.models import Scene, ScenePlan
from aivideo.narration_polish import polish_plan_narration


def test_natural_opening_keeps_source_script_and_uses_lesson_contract():
    source = "The browser sends a request to the server."
    plan = ScenePlan(
        "L001 · Browser and server",
        [
            Scene("title", "Browser and server", narration=source, teaching_role="hook"),
            Scene("teaching", "The request", narration="The server returns the requested file.",
                  teaching_role="explain"),
        ],
    )
    report = polish_plan_narration(
        plan,
        curriculum={
            "lesson_id": "L001",
            "course": "Web Foundations",
            "title": "Browser and server",
            "objective": "explain the request and response cycle",
            "deliverable": "trace one request from browser to server",
        },
    )

    opening = plan.scenes[0].narration
    assert "Welcome to lesson 1 of Web Foundations." in opening
    assert "In this lesson, we'll focus on Browser and server." in opening
    assert "By the end, you'll be able to explain the request and response cycle." in opening
    assert "For the hands-on part, our deliverable is: trace one request from browser to server." in opening
    assert source in opening
    assert report["facts_preserved"] is True
    assert report["transition_count"] == 1
    assert report["scenes"][0]["source_narration_preserved"] is True


def test_natural_pass_is_idempotent_and_uses_teacher_specific_bridge():
    original = "The example shows the input and the observed result."
    plan = ScenePlan(
        "Debugging",
        [
            Scene("title", "Debugging", narration="Start with the symptom.", teaching_role="hook"),
            Scene("teaching", "Worked example", narration=original, teaching_role="worked_example"),
        ],
    )
    teacher = SimpleNamespace(id="challenger")
    first = polish_plan_narration(plan, teacher=teacher)
    once = [scene.narration for scene in plan.scenes]
    second = polish_plan_narration(plan, teacher=teacher)

    assert "Before we look at the result, make a quick prediction." in plan.scenes[1].narration
    assert original in plan.scenes[1].narration
    assert once == [scene.narration for scene in plan.scenes]
    assert first["transition_count"] == 1
    assert second["transition_count"] == 0
    assert second["opening_added"] == []


def test_existing_manuscript_framing_is_not_duplicated():
    plan = ScenePlan(
        "Lesson",
        [
            Scene(
                "title",
                "Lesson",
                narration=(
                    "Welcome to lesson 2 of Web Foundations. In this lesson, we'll focus on HTML. "
                    "By the end, you'll be able to explain nesting."
                ),
                teaching_role="hook",
            ),
            Scene("title", "What you'll build", narration="For the hands-on part, our deliverable is: build a page.",
                  teaching_role="orientation"),
        ],
    )
    report = polish_plan_narration(
        plan,
        curriculum={
            "lesson_id": "L002",
            "course": "Web Foundations",
            "title": "HTML",
            "objective": "explain nesting",
            "deliverable": "build a page",
        },
    )

    assert report["opening_added"] == []
    assert plan.scenes[0].narration.count("Welcome to lesson 2") == 1
    assert plan.scenes[0].narration.count("By the end") == 1
    assert plan.scenes[1].narration.count("deliverable") == 1


def test_multiple_source_outcomes_are_named_without_inventing_new_ones():
    plan = ScenePlan(
        "Web accessibility",
        [Scene("title", "Web accessibility", narration="Accessible pages help more people use the web.",
               teaching_role="hook")],
    )
    report = polish_plan_narration(
        plan,
        curriculum={
            "title": "Web accessibility",
            "learning_outcomes": [
                "Explain keyboard navigation",
                "Use meaningful labels",
                "Test the page with a screen reader",
            ],
        },
    )

    text = plan.scenes[0].narration
    assert "We have 3 main objectives." in text
    assert "Explain keyboard navigation" in text
    assert "Use meaningful labels" in text
    assert "Test the page with a screen reader" in text
    assert report["objectives_used"] == [
        "Explain keyboard navigation",
        "Use meaningful labels",
        "Test the page with a screen reader",
    ]
