from PIL import ImageChops

from aivideo.grouped_process import grouped_lesson
from aivideo.teaching_visuals import render_teaching_frame
from aivideo.visual_director import preview_visuals


SOURCE = """Compiler design translates source code into a lower-level form.

Front-End (Analysis)
• Lexical Analysis: Groups characters into tokens.
• Syntax Analysis (Parsing): Builds a parse tree.
• Semantic Analysis: Checks language rules.
• Intermediate Code Generation: Produces a machine-independent IR.

Back-End (Synthesis)
• Code Optimization: Improves the IR without changing behavior.
• Target Code Generation: Produces target instructions.
"""


def test_compiler_notes_use_the_two_source_phases_and_reveal_their_stages():
    plan = grouped_lesson(SOURCE, None, "deep_dive", "default")
    overview = plan.scenes[1]
    assert [len(group["stages"]) for group in overview.visual["groups"]] == [4, 2]
    assert plan.scenes[2].visual["beat_phrases"][-1] == "Intermediate Code Generation"
    assert grouped_lesson("# Compiler Design\n\n" + SOURCE, None, "deep_dive", "default")
    assert ImageChops.difference(render_teaching_frame(overview, .1),
                                 render_teaching_frame(overview, 1)).getbbox()
    preview = preview_visuals(" ".join(SOURCE.split()))
    assert preview["choices"][1]["visual_type"] == "grouped_pipeline"


def test_unordered_comparison_sections_are_not_connected_as_pipeline():
    source = """Pros
- Speed: The preview loads quickly.
- Layout: The controls are easy to find.
Cons
- Size: The export is large.
- Time: Narration takes a while.
"""
    assert grouped_lesson(source, "Compare trade-offs", "deep_dive", "default") is None


def test_unfamiliar_stages_teach_and_draw_the_change_using_the_supplied_terms():
    source = """A document follows two phases.
Collection
- Sorting: Reads incoming forms and groups them into bundles (small, large).
- Inspection: Checks each bundle against a checklist to produce a report.
Distribution
- Shipping: Maps each report to a destination, handling route selection.
- Filing: Translates paper receipts into digital records.
"""
    plan = grouped_lesson(source, "Document routing", "deep_dive", "default")
    assert plan.scenes[2].visual["groups"][0]["stages"][0]["roles"] == [
        ("Input", "incoming forms"), ("Groups", "bundles")]
    assert "small, large" in plan.scenes[2].narration
    assert "handling route selection" not in plan.scenes[3].narration
    assert "involves route selection" in plan.scenes[3].narration
    for scene in plan.scenes[2:4]:
        assert scene.visual["assets"]
        assert ImageChops.difference(render_teaching_frame(scene, .05), render_teaching_frame(scene, .8)).getbbox()
