from pathlib import Path

from aivideo.adaptive.profiles import get_profile
from aivideo.models import Scene
from aivideo.subject_library import get_subject
from aivideo.visual_authoring import (
    compile_scene_authoring,
    registered_lesson_authoring_violations,
    stable_element_id,
    stable_scene_id,
)


def test_authoring_emits_stable_ids_and_timeline_targets(tmp_path):
    scene = Scene(
        "teaching",
        "Procedure",
        bullets=["Open the file", "Run the command"],
        narration="First open the file. Then run the command.",
        teaching_role="explain",
    )
    result = compile_scene_authoring(
        scene,
        lesson_id="SOURCE",
        scene_number=1,
        outdir=tmp_path,
        subject_profile=get_subject("computer_science"),
        learner=get_profile("visual_beginner"),
    )
    assert result.mode == "generated_html"
    assert result.route == "process_flow"
    assert result.html_path
    assert all(operation["target"] in result.stable_ids
               for item in result.timeline
               for operation in item["operations"])
    html = Path(result.html_path).read_text(encoding="utf-8")
    assert "window.engine" in html
    assert "data-source-fact" in html
    assert result.scene_id == stable_scene_id("SOURCE", 1, "Procedure")
    assert result.stable_ids[0] == stable_element_id(
        result.scene_id, "step", "0:Open the file"
    )


def test_authoring_downgrades_graph_without_values(tmp_path):
    scene = Scene(
        "teaching",
        "Graph the relationship",
        narration="A graph shows the relationship between the variables.",
        teaching_role="explain",
    )
    result = compile_scene_authoring(
        scene, lesson_id="SOURCE", scene_number=2, outdir=tmp_path,
        subject_profile=get_subject("mathematics"),
    )
    assert result.mode == "generated_html"
    assert result.route == "text_board"
    assert any("graph_route" in warning for warning in result.warnings)


def test_source_design_is_not_replaced_by_generated_markup(tmp_path):
    scene = Scene(
        "teaching",
        "Supplied scene",
        narration="The supplied player shows this fact.",
        visual={
            "source_design": {
                "scene_id": "L001-S01",
                "player": "v41",
                "source_path": "scene_visuals_v41.html",
            },
            "presentation_contract": {"source_layer": "v41"},
        },
    )
    result = compile_scene_authoring(
        scene, lesson_id="L001", scene_number=1, outdir=tmp_path,
        subject_profile=get_subject("web_frontend"),
    )
    assert result.mode == "source_native"
    assert result.html_path is None
    assert "generated_html_scene" not in scene.visual


def test_detailed_unauthored_lesson_adapts_a_v118_design_archetype(tmp_path):
    scene = Scene(
        "teaching",
        "Photosynthesis converts light into stored chemical energy",
        narration=("During photosynthesis, chlorophyll captures light. The plant uses "
                   "carbon dioxide and water to produce glucose and oxygen."),
        source_excerpt="Light and water help a plant convert carbon dioxide into glucose and oxygen.",
        teaching_role="explain",
        visual={
            "auto_design_id": "subject_canvas",
            "adaptive_authoring_eligible": False,
            "teaching_format": "animated_explainer",
            "visual_detail": "detailed",
            "theme": "light",
            "presentation_contract": {
                "teaching_format": "animated_explainer",
                "visual_detail": "detailed",
                "allow_v41": True,
                "theme": "light",
            },
        },
    )

    result = compile_scene_authoring(
        scene, lesson_id="L086", scene_number=4, outdir=tmp_path,
        subject_profile=get_subject("biology"),
        presentation_contract=scene.visual["presentation_contract"],
        allow_generated=True,
    )

    design = scene.visual["design_skill_contract"]["design"]
    assert design["mode"] == "archetype_reference"
    assert design["player"] == "v68"  # internal compatibility key for v118
    assert result.mode == "generated_html"
    assert result.html_path
    assert Path(result.html_path).is_file()


def test_registered_lesson_guard_rejects_only_generic_generated_html():
    report = {"scenes": [
        {"scene_id": "lesson-001", "mode": "source_native", "route": "source_native"},
        {"scene_id": "lesson-002", "mode": "existing_design", "route": "diagram"},
        {"scene_id": "lesson-003", "mode": "generated_html", "route": "editable_template"},
        {"scene_id": "lesson-004", "mode": "generated_html", "route": "process_flow"},
    ]}

    assert registered_lesson_authoring_violations(report) == [
        "lesson-004: generic generated HTML is not allowed for a registered lesson"
    ]
