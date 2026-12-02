from PIL import ImageChops

from aivideo.metric_lesson import metric_lesson
from aivideo.models import Scene, ScenePlan
from aivideo.qa.text_checks import copied_narration, repeated_teaching
from aivideo.teaching_visuals import render_teaching_frame
from aivideo.visual_director import preview_visuals


SOURCE = "Kilo is shorthand for a kilogram (1,000 grams) and a metric prefix meaning one thousand."


def test_metric_plan_binds_local_assets_and_animates_a_conversion():
    plan = metric_lesson(SOURCE, None, "deep_dive", "default")
    assert not copied_narration(plan, SOURCE)
    assert not repeated_teaching(plan)
    preview = preview_visuals(SOURCE)
    assert [scene["assets"] for scene in preview["choices"]] == [
        ["scale", "ruler"], ["scale"], ["ruler"], ["scale"], ["ruler"],
    ]
    for scene in plan.scenes[1:4]:
        assert ImageChops.difference(render_teaching_frame(scene, .15),
                                     render_teaching_frame(scene, 1)).getbbox()
    assert metric_lesson(SOURCE, "Kilo", "deep_dive", "default", "computing") is None


def test_repetition_guard_detects_duplicate_narration_and_label_boxes():
    narration = "This sentence contains enough words to show that a full explanation was repeated."
    spec = {"type": "sequence", "labels": ["One", "Two"]}
    plan = ScenePlan("Repetition", [Scene("teaching", title, narration=narration, visual=spec)
                                   for title in ("First", "Second")])
    errors = repeated_teaching(plan)
    assert len(errors) == 2
    assert all("Scene 2" in error for error in errors)
