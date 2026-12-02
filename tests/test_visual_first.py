from PIL import ImageChops

from aivideo.local_visuals import direct_visuals
from aivideo.models import Scene, ScenePlan
from aivideo.teaching_visuals import render_teaching_frame


def test_ordinary_prose_and_recap_get_animated_visuals(monkeypatch):
    monkeypatch.delenv("AIVIDEO_LOCAL_IMAGE_MODEL", raising=False)
    source = "Meeting notes document decisions and give a team a way to follow up."
    plan = ScenePlan("Meeting notes", [
        Scene("title", "Meeting notes"),
        Scene("bullets", "Working as a team", [source], narration=source),
        Scene("summary", "Recap", ["Review the decisions after the meeting."], narration=source),
    ])
    direct_visuals(plan, source)
    for scene in plan.scenes[1:]:
        assert scene.kind == "teaching"
        assert len(scene.visual["labels"][0].split()) <= 4
        assert scene.narration == source
        assert ImageChops.difference(render_teaching_frame(scene, .01),
                                     render_teaching_frame(scene, .8)).getbbox()
    assert plan.scenes[-1].teaching_role == "recap"


def test_pronoun_lead_uses_the_referenced_concept_as_label():
    source = "These are story motifs, and interpretations vary."
    plan = ScenePlan("Folklore", [
        Scene("title", "Folklore"),
        Scene("bullets", "These", [source], narration=source),
    ])
    direct_visuals(plan, source)
    assert plan.scenes[1].title == "story motifs"
    assert plan.scenes[1].visual["labels"] == ["story motifs", "interpretations vary"]
