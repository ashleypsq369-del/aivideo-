from aivideo.adaptive.profiles import get_profile
from aivideo.adaptive_presentation import (
    apply_setting_narration,
    compile_visual_contract,
    direct_narration,
    validate_presentation,
)
from aivideo.models import Scene, ScenePlan
from aivideo.subject_library import get_subject
from aivideo.teacher.profiles import profile_for


def _scene(title, narration, role="explain", visual=None):
    return Scene("teaching", title, narration=narration, teaching_role=role,
                 visual=visual or {})


def test_routes_and_narration_change_with_evidence_and_setting():
    scene = _scene(
        "HTTP request and response",
        "The browser sends a request to the server. The server returns a response.",
    )
    subject = get_subject("web_frontend")
    visual = compile_visual_contract(
        scene, subject_profile=subject, teacher=profile_for("mapper"),
        learner=get_profile("visual_beginner"),
    )
    result = direct_narration(
        scene, subject_profile=subject, teacher=profile_for("mapper"),
        learner=get_profile("visual_beginner"), visual_contract=visual,
    )
    assert visual.route == "tool_surface"
    assert result.mode == "tool_action_observation"
    assert "HTTP request and response" in result.text
    assert "browser" in result.text.casefold()


def test_text_only_scene_does_not_get_false_diagram_instruction():
    scene = _scene("Definition", "A variable stores a value.")
    subject = get_subject("javascript")
    visual = compile_visual_contract(
        scene, subject_profile=subject, teacher=profile_for("guide"),
        learner=get_profile("auditory_beginner"),
    )
    result = direct_narration(
        scene, subject_profile=subject, teacher=profile_for("guide"),
        learner=get_profile("auditory_beginner"), visual_contract=visual,
    )
    assert visual.route == "text_board"
    assert "highlighted change" not in result.text.casefold()
    assert "diagram" not in result.text.casefold()


def test_sample_text_is_valid_instruction_not_an_unfinished_placeholder():
    scene = _scene("Practice safely", "Use sample text and leave private information out.")
    result = direct_narration(scene)
    assert "placeholder_text_in_source_narration" not in result.warnings
    assert validate_presentation(ScenePlan("Practice safely", [scene]))["passed"]


def test_process_scene_gets_action_and_pause_for_kinesthetic_learner():
    scene = _scene(
        "Run the procedure",
        "First create the file. Then run the command and inspect the output.",
        role="guided_practice",
    )
    subject = get_subject("computer_science")
    visual = compile_visual_contract(
        scene, subject_profile=subject, teacher=profile_for("coach"),
        learner=get_profile("kinesthetic_beginner"),
    )
    result = direct_narration(
        scene, subject_profile=subject, teacher=profile_for("coach"),
        learner=get_profile("kinesthetic_beginner"), visual_contract=visual,
    )
    assert visual.route == "practice"
    assert "pause" in result.text.casefold()
    assert "perform" in result.text.casefold()


def test_validation_rejects_source_native_without_provenance():
    scene = _scene("Custom scene", "Explain the source fact.")
    scene.visual["visual_design_contract"] = {"route": "source_native"}
    report = validate_presentation(ScenePlan("Test", [scene]))
    assert not report["passed"]
    assert any("source_native_route_without_source_design" in error
               for error in report["errors"])


def test_plan_pass_preserves_source_and_syncs_action_cue():
    scene = _scene(
        "Compare two values",
        "The first value is smaller than the second value.",
        visual={"desktop_steps": [{"say": "The first value is smaller than the second value."}],
                "visual_route": "comparison"},
    )
    plan = ScenePlan("Comparison", [scene])
    report = apply_setting_narration(
        plan, teacher=profile_for("coach"),
        learner=get_profile("reading_beginner"),
        subject_profile=get_subject("mathematics"),
    )
    assert report["scene_count"] == 1
    assert "The first value is smaller than the second value." in scene.narration
    assert scene.visual["desktop_steps"][0]["say"]
    assert validate_presentation(plan, subject_profile=get_subject("mathematics"))["passed"]
