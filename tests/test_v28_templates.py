from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson
from aivideo.models import Scene
from aivideo.v28_designs import (
    LIBRARY,
    TEMPLATE_IDS,
    suggest_template,
    template_data_for_scene,
)


def test_v28_manifest_contains_the_complete_library():
    assert LIBRARY["count"] == 198
    assert len(TEMPLATE_IDS) == 198


def test_explicit_v28_template_keeps_full_teaching_text_editable():
    narration = "This is a long teaching explanation. " * 80
    scene = Scene(
        "teaching",
        "A concept page",
        narration=narration,
        teaching_role="explain",
        visual={"template_id": "lv-concept"},
    )

    steps = desktop_steps(scene)
    assert steps[0]["tpl"] == "lv-concept"
    lesson = pack_lesson(scene, steps)
    beat = lesson["scenes"][0]
    assert beat["tpl"] == "lv-concept"
    assert beat["data"]["say"] == narration
    assert "<p>" in beat["data"]["html"]


def test_template_data_honours_explicit_overrides():
    scene = Scene(
        "teaching",
        "Title from the scene",
        narration="Explain this carefully.",
        visual={
            "template_id": "lv-concept",
            "template_data": {"title": "Editable title", "html": "<p>Keep this.</p>"},
        },
    )
    data = template_data_for_scene(scene, "lv-concept")
    assert data["title"] == "Editable title"
    assert data["html"] == "<p>Keep this.</p>"
    assert data["say"] == scene.narration


def test_template_suggestion_is_a_registered_v28_id():
    scene = Scene("teaching", "CSS grid layout", narration="Use grid tracks and gap.", teaching_role="explain")
    assert suggest_template(scene) in TEMPLATE_IDS


def test_automatic_vscode_scene_uses_v28_callouts_without_repeating_text():
    scene = Scene(
        "teaching",
        "VS Code interface",
        narration=(
            "VS Code is a code editor with a file sidebar, tabbed editing panes, "
            "and an integrated terminal. The Explorer lists the files in your project."
        ),
        teaching_role="explain",
    )

    steps = desktop_steps(scene)

    assert steps[0]["tpl"] == "design-vscode"
    assert steps[0]["data"]["heading"] == ""
    parts = steps[0]["data"]["parts"]
    assert parts
    assert all(row.count(" | ") == 2 for row in parts)
    assert len({row.rsplit(" | ", 1)[-1] for row in parts}) == len(parts)


def test_automatic_rich_scene_routes_use_v28_templates():
    cases = [
        ("browser-server", "The browser sends a request to the server, and the server returns a response."),
        ("design-paths", "A relative path moves from the current folder to another file."),
        ("design-split", "On the left you see the page, but on the right you see what really happens."),
        ("design-countdown", "Pause and try this yourself: create the folder, then make the file."),
    ]
    for template_id, narration in cases:
        scene = Scene(
            "teaching",
            template_id,
            narration=narration,
            teaching_role="explain",
            visual={"design_lock": template_id},
        )
        steps = desktop_steps(scene)
        assert steps[0]["tpl"] == template_id
        assert steps[0]["data"].get("heading") == ""
