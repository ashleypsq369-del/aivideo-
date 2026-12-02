from PIL import ImageChops

from aivideo.composition import icon_mask, select_icon
from aivideo.conditional_lesson import conditional_lesson
from aivideo.expression_visual import expression_spec
from aivideo.mechanisms import mechanism_lesson, relations
from aivideo.models import Scene, ScenePlan
from aivideo.source_demo import add_source_demo
from aivideo.teaching_visuals import render_teaching_frame
from aivideo.visual_director import preview_visuals


def test_unfamiliar_notes_choose_different_mechanisms_and_load_real_assets():
    source = ("A camera contains a lens and a shutter. A sensor converts light into a signal. "
              "A controller sends the signal to a motherboard.")
    plan = mechanism_lesson(source, "Image capture", "deep_dive", "default", "")
    assert [s.visual["mode"] for s in plan.scenes if s.visual] == ["parts", "conversion", "transfer"]
    for scene in plan.scenes[1:]:
        assert scene.source_excerpt in source
        assert all(icon_mask(asset) is not None for asset in scene.visual["assets"])
        assert ImageChops.difference(render_teaching_frame(scene, .1), render_teaching_frame(scene, .9)).getbbox()
    assert select_icon("motherboard") == "bootstrap/motherboard"
    assert not relations("A camera never sends light to a battery.")
    assert not mechanism_lesson(source + " This fact also matters.", None, "deep_dive", "default", "")


def test_compiler_example_derives_order_from_actual_expression():
    for expr, instructions in (("2 + 3 * 4", ["PUSH 2", "PUSH 3", "PUSH 4", "MUL", "ADD"]),
                               ("(2 + 3) * 4", ["PUSH 2", "PUSH 3", "ADD", "PUSH 4", "MUL"])):
        spec = expression_spec(expr)
        assert spec["instructions"] == instructions
        assert spec["stack_after"][-1] == ([14] if expr.startswith("2") else [20])
        scene = Scene("teaching", "Trace", visual=spec)
        assert ImageChops.difference(render_teaching_frame(scene, .1), render_teaching_frame(scene, 1)).getbbox()
    assert expression_spec("some_function()") is None
    result = preview_visuals("A compiler splits text into tokens. The parser builds a syntax tree.")
    assert any(choice["visual_type"] == "expression_trace" for choice in result["choices"])


def test_conditionals_preserve_direction_and_do_not_drop_unparsed_facts():
    source = ("If the float rises, the valve closes. "
              "The alarm sounds only when the tank is full.")
    plan = conditional_lesson(source, "Tank controls", "deep_dive", "default", "")
    trigger, required = plan.scenes[1:]
    assert trigger.visual["labels"] == ["the float rises", "the valve closes"]
    assert required.visual["labels"] == ["The alarm sounds", "the tank is full"]
    assert required.visual["mode"] == "requires"
    assert len(set(required.visual["assets"])) == 2
    assert "layers" not in required.visual["assets"]
    assert "does not prove" in required.narration
    for scene in (trigger, required):
        assert ImageChops.difference(render_teaching_frame(scene, .1), render_teaching_frame(scene, .8)).getbbox()
    assert conditional_lesson(source + " Inspection is annual.", None, "deep_dive", "default", "") is None


def test_local_template_uses_source_example_and_only_its_stated_output():
    source = 'Printing a string displays its contents.\n```python\nprint("Comet")\n```\nOutput:\n```text\nComet\n```'
    plan = ScenePlan("Strings", [Scene("title", "Strings")])
    add_source_demo(plan, source)
    add_source_demo(plan, source)
    assert len(plan.scenes) == 2
    scene = plan.scenes[1]
    assert scene.visual["template"] == "code-editor"
    assert scene.visual["panels"] == ['print("Comet")', "Comet"]
    assert scene.visual["highlight_lines"] == [0, 0]
    assert "Comet" in scene.narration
    assert ImageChops.difference(render_teaching_frame(scene, .2), render_teaching_frame(scene, .8)).getbbox()
    other = ScenePlan("Shell", [])
    add_source_demo(other, "Command: pwd\nOutput: /work/lesson")
    assert other.scenes[0].visual["template"] == "terminal"
    add_source_demo(other, source.partition("Output:")[0])
    assert len(other.scenes) == 1
