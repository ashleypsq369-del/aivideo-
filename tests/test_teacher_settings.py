from datetime import date
from typing import get_args

from fastapi.testclient import TestClient
import pytest
from pydantic import ValidationError

from aivideo.models import Scene, ScenePlan
from aivideo.teaching_visuals import render_teaching_frame
from aivideo.teacher.loop import next_step, recommend, review_dates
from aivideo.teacher.personas.schema import TeacherId, TeacherProfile
from aivideo.teacher.profiles import profile_for, teacher_prompt
from aivideo.teacher.review import review_lesson
from app import app


@pytest.mark.parametrize("identifier", get_args(TeacherId))
def test_profiles_and_shared_prompt(identifier):
    profile = profile_for(identifier)
    assert profile.id == identifier
    prompt = teacher_prompt(identifier)
    assert profile.display_name.casefold() in prompt.casefold()
    assert "Never shame" in prompt
    invalid = profile.model_dump()
    invalid["visual"]["tokens"]["text"] = invalid["visual"]["tokens"]["background"]
    with pytest.raises(ValidationError, match="4.5:1"):
        TeacherProfile.model_validate(invalid)


def test_teacher_scenarios_and_deadline():
    assert next_step(profile_for("guide"), missed=2)["action"] == "insert_small_steps_review"
    assert next_step(profile_for("challenger"), fast_correct=3)["action"] == "offer_skip_or_extension"
    assert next_step(profile_for("guide"), pace="too_fast")["speed"] == .85
    assert next_step(profile_for("mapper"), known=True)["action"] == "skip"
    assert next_step(profile_for("storyteller"), skipped_story=True)["action"] == "shorter_story_facts_first"
    coach = profile_for("coach")
    assert next_step(coach, days_until_deadline=3)["action"] == "core_only"
    assert review_dates(coach, date(2026, 11, 26), date(2026, 11, 29)) == [
        "2026-11-27", "2026-11-28", "2026-11-29"
    ]
    assert recommend("advanced", "deadline")[0] == "challenger"


def test_recall_comes_through_and_failed_quality_blocks_delivery():
    scene = Scene("teaching", "Check", visual={"type": "recall", "labels": ["What changes?", "The state."]})
    plan = ScenePlan("Change", [scene])
    guide = profile_for("guide")
    assert review_lesson(guide, plan, {"ready": True}, {})["questions"][0]["options"] == []
    assert not review_lesson(guide, plan, {"ready": False}, {})["approved_for_delivery"]


def test_explicit_style_changes_the_drawing_and_invalid_style_fails_fast():
    scene = Scene("teaching", "Run an example", visual={"type": "demo", "panels": ["2 + 3", "5"]})
    assert render_teaching_frame(scene, 1, "whiteboard").getpixel((0, 0)) == (251, 250, 244)
    assert render_teaching_frame(scene, 1, "kawaii").getpixel((0, 0)) == (255, 240, 245)
    client = TestClient(app)
    assert client.post("/api/jobs", json={"text": "Enough words for a lesson.", "style": "wrong"}).status_code == 400
    assert len(client.get("/api/teachers?goal=deadline").json()["teachers"]) == 5


def test_job_worker_forwards_video_settings(monkeypatch):
    import app as studio

    seen = {}

    def build(text, outdir, topic, engine, voice, use_claude, **options):
        seen.update(topic=topic, engine=engine, voice=voice, **options)
        return {"qa": {"ready": True}}

    monkeypatch.setattr(studio, "build_video", build)
    monkeypatch.setattr(studio, "update_job", lambda *args, **options: None)
    monkeypatch.setattr(studio, "get_job", lambda *args: {"state": "running"})
    request = studio.JobRequest.model_validate({
        "text": "A lesson with enough words.", "topic": "Topic", "voice": "bf_emma",
        "format": "critique", "length": "long", "focus": "mechanism", "style": "whiteboard",
        "quality": "cinematic", "reduced_motion": True, "low_bandwidth": True,
        "include_music": False, "include_captions": False, "narration_speed": 1.15,
        "teacher_id": "challenger", "planner_mode": "local",
        "audience": {"level": "advanced", "deadline": "2026-11-29", "context": ["familiar equations"]},
    })
    studio._render_job("a1b2c3d4e5", request)
    assert {key: seen[key] for key in ("voice", "fmt", "length", "focus", "style", "quality",
                                      "reduced_motion", "low_bandwidth", "include_music",
                                      "include_captions", "narration_speed", "teacher_id",
                                      "planner_mode")} == {
        "voice": "bf_emma", "fmt": "critique", "length": "long", "focus": "mechanism",
        "style": "whiteboard", "quality": "cinematic", "reduced_motion": True,
        "low_bandwidth": True, "include_music": False, "include_captions": False,
        "narration_speed": 1.15, "teacher_id": "challenger", "planner_mode": "local",
    }
    assert seen["audience"]["deadline"] == "2026-11-29"
    assert seen["audience"]["context"] == ["familiar equations"]
