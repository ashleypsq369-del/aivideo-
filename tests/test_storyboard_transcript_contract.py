import json

from aivideo.models import Scene, ScenePlan
from aivideo.storyboard_export import align_scene_narration, write_plan_outputs


def test_spoken_storyboard_cues_are_folded_into_scene_narration():
    scene = Scene(
        "teaching",
        "Cue alignment",
        narration="Explain the first idea clearly.",
        visual={"desktop_steps": [
            {"say": "Explain the first idea clearly."},
            {"say": "Now compare it with the example on screen."},
        ]},
    )
    plan = ScenePlan("Cue alignment", [scene])

    align_scene_narration(plan)

    assert scene.narration == (
        "Explain the first idea clearly. Now compare it with the example on screen."
    )


def test_storyboard_and_transcript_share_the_final_narration(tmp_path):
    plan = ScenePlan(
        "Encoding test",
        [
            Scene(
                "teaching",
                "A clean lesson — one scene",
                narration="Explain the request-response cycle — then watch the path change.",
                teaching_role="explain",
                visual={
                    "type": "layered_explainer",
                    "layers": ["diagram", "label", "motion"],
                    "desktop_steps": [{"win": "wb", "say": "Follow the arrow."}],
                },
            ),
            Scene("quiz", "Not rendered", narration="This is excluded."),
        ],
    )

    paths = write_plan_outputs(plan, str(tmp_path), source="test")
    storyboard = json.loads(open(paths["storyboard_json"], encoding="utf-8-sig").read())
    transcript = open(paths["transcript"], encoding="utf-8-sig").read()
    markdown = open(paths["storyboard"], encoding="utf-8-sig").read()

    assert storyboard["scene_count"] == 1
    narration = storyboard["scenes"][0]["narration"]
    assert narration == plan.scenes[0].narration
    assert f"A clean lesson — one scene\n{narration}" in transcript
    assert narration in markdown
    assert transcript.startswith("A clean lesson — one scene")
