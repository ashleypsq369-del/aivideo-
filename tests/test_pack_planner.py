"""Regression tests for source-driven desktop planning."""
import pytest

from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson
from aivideo.models import Scene
from aivideo.responsive_padding import responsive_padding_plan
from aivideo.scene_validator import validate_lesson


@pytest.mark.parametrize("concept,kind", [
    ("CSS cascade","cas"), ("DOM","dl"), ("file paths","pt"), ("Git staging","gt"),
    ("box model","bm"), ("border-box","bs"), ("flex-wrap","fw"), ("script loading","sl"),
    ("color contrast","ct"), ("semantic landmarks","lm"), ("design tokens","tk"),
    ("HTTP requests","net")])
def test_native_concept(concept,kind):
    scene = Scene("teaching",concept,narration="Look at the example.",teaching_role="explain")
    step = pack_lesson(scene,desktop_steps(scene))["scenes"][0]["s"][0]
    assert step["win"] == "wb"
    assert step["bd"][0][0] == kind


def test_breakpoint_from_uploaded_css():
    css = ".article { padding: 2rem; } @media (min-width: 40rem) { .article { padding: 4rem; } }"
    pack = {"lesson_id":"test","title":"Adaptive page","deliverable":"Build your page.",
            "teaching_script":{"part_c_demo":{"code":css}}}
    plan = responsive_padding_plan(pack)
    steps = [step for scene in plan.scenes for step in desktop_steps(scene)]
    assert all(step["css"].startswith(css) for step in steps if step["op"]=="viewport")
    assert {639,640} <= {step["width"] for step in steps if step["op"]=="viewport"}
    assert any('class="article"' in step.get("markup","") for step in steps)
    assert all(pack_lesson(s,desktop_steps(s)) for s in plan.scenes)


def test_preview_uses_saved_state():
    scene = Scene("teaching","Save and reload")
    steps = [dict(op="type",text="<title>First</title>"), dict(op="save"),
             dict(op="edit",old="First",text="Second"),dict(op="predict"),
             dict(op="save"),dict(op="reload")]
    data=pack_lesson(scene,[dict(s,say="Watch.") for s in steps])
    assert [s["s"][0]["br"]["ti"] for s in data["scenes"] if "br" in s["s"][0]] == ["First","Second"]


def test_unknown_diagram_is_rejected():
    with pytest.raises(ValueError,match="diagram"):
        validate_lesson({"k":"Test","title":"Test","scenes":[{"n":"Test","s":[{"win":"wb","say":"Look.","bd":[["typo"]]}]}]})
