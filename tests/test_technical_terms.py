from aivideo.models import Scene, ScenePlan
from aivideo.technical_terms import (
    expand_acronyms,
    expand_command_terms,
    materialize_term_cards,
)


def test_first_acronym_use_is_expanded_once_per_lesson():
    plan = ScenePlan(
        "L001",
        [
            Scene(
                "teaching",
                "HTML and CSS",
                narration="HTML gives the page structure, and CSS controls its appearance.",
                teaching_role="explain",
            ),
            Scene(
                "teaching",
                "Use the terms",
                narration="Now use HTML and CSS together.",
                teaching_role="worked_example",
            ),
        ],
    )

    expand_acronyms(plan)

    first = plan.scenes[0].narration
    assert "HTML" in first and "HyperText Markup Language" in first
    assert "CSS" in first and "Cascading Style Sheets" in first
    assert plan.scenes[1].narration == "Now use HTML and CSS together."
    assert plan.scenes[0].visual["acronym_cards"][0]["term"] == "HTML"


def test_existing_full_term_is_not_duplicated():
    plan = ScenePlan(
        "L002",
        [
            Scene(
                "teaching",
                "DOM",
                narration="The Document Object Model (DOM) represents the page as a tree.",
                teaching_role="explain",
            )
        ],
    )

    expand_acronyms(plan)

    assert plan.scenes[0].narration.count("Document Object Model") == 1


def test_terminal_commands_are_explained_before_the_authored_command():
    plan = ScenePlan(
        "L001",
        [
            Scene(
                "teaching",
                "Terminal",
                narration="Run cd codelaunch-site, then use ls to inspect the files.",
                teaching_role="worked_example",
            )
        ],
    )

    expand_command_terms(plan)

    spoken = plan.scenes[0].narration
    assert "cd stands for change directory" in spoken
    assert "ls stands for list directory contents" in spoken
    assert "Run cd codelaunch-site" in spoken
    assert "command_cards" in plan.scenes[0].visual


def test_term_introduction_is_inserted_before_existing_desktop_action():
    plan = ScenePlan(
        "L001",
        [
            Scene(
                "teaching",
                "Run the command",
                narration="Run cd my-project, then use ls to inspect the files.",
                teaching_role="worked_example",
                visual={"desktop_steps": [{
                    "op": "terminal",
                    "command": "cd my-project",
                    "say": "Run cd my-project.",
                }]},
            )
        ],
    )

    expand_command_terms(plan)
    materialize_term_cards(plan)

    steps = plan.scenes[0].visual["desktop_steps"]
    assert steps[0]["op"] == "board"
    assert steps[0]["term_intro"] is True
    assert "change directory" in steps[0]["say"]
    assert steps[-1]["op"] == "terminal"
