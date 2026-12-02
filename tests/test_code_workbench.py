from aivideo.curriculum import lesson, teaching_plan
from aivideo.teaching_visuals import render_hero_frame
from aivideo.visual_director import choose_lesson_visuals


def test_verified_worked_code_uses_workbench_without_recasting_diagnosis():
    row = lesson("L023")
    plan = teaching_plan(row)
    choose_lesson_visuals(plan, row["brief"], [])
    examples = [s for s in plan.scenes if s.visual.get("type") == "code_workbench"]
    assert len(examples) == 1
    assert examples[0].teaching_role == "worked_example"
    assert "for (const label" in examples[0].visual["panels"][0]
    assert "draft\nreview\ndone" == examples[0].visual["panels"][1]
    assert render_hero_frame(examples[0], .7).size == (1920, 1080)
