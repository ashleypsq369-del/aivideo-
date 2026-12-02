import pytest
from pydantic import ValidationError

from aivideo.design.lesson_designer import Audience, LessonSpec, handoff, teaching_report
from aivideo.models import Scene, ScenePlan


def test_spec_recreates_rendered_scenes_and_validates_evidence(tmp_path):
    text = "Liquid water evaporates when the sun heats it."
    plan = ScenePlan("Water movement", [
        Scene("title", "Water movement", narration="Where did the water go? By the end you can explain evaporation."),
        Scene("teaching", "Evaporation", narration=text, source_excerpt=text,
              visual={"type": "illustration", "labels": ["Liquid water", "Water vapour"],
                      "beat_phrases": ["sun heats it"]}),
    ])
    result = handoff(plan, {"facts": [{"id": "f1", "text": text, "source_ref": "s1"},
                                    {"id": "invented", "text": "Water vanishes", "source_ref": "s1"}]},
                     [{"id": "s1", "text": text}], Audience(who="Year 8"), tmp_path / "lesson_spec.json")
    rebuilt = result.to_scene_plan()
    assert rebuilt.to_dict() == result.to_scene_plan().to_dict()
    assert rebuilt.scenes[1].chunk_id == "c2"
    assert rebuilt.scenes[1].source_refs == ["s1"]
    assert result.chunks[1].facts_used == ["f1"]
    assert result.chunks[1].beats[0].at_phrase == "sun heats it"
    rebuilt.scenes[1].visual["generator"] = "runtime"
    assert "generator" not in result.chunks[1].visual
    report = teaching_report(result, [{"chunk_id": "c1", "start": 0, "duration": 5},
                                      {"chunk_id": "c2", "start": 5, "duration": 5}])
    assert {check["check"]: check["pass"] for check in report["checks"]} == {
        "objective_stated_early": True, "narration_differs_from_display": True,
        "source_evidence_linked": True, "transfer_question": False,
        "recall_frequency": True, "relatable_context": False,
    }
    payload = result.model_dump()
    payload["chunks"][1]["source_refs"] = ["unknown"]
    with pytest.raises(ValidationError, match="Unknown evidence reference"):
        LessonSpec.model_validate(payload)
