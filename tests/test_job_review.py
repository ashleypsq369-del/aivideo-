import pytest

import app
from aivideo import db, ingest
from aivideo.pipeline import build_video
from aivideo import planner


def test_saved_videos_support_seeking_and_suffix_ranges(tmp_path):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from aivideo.media_files import MediaFiles

    (tmp_path / "lesson.mp4").write_bytes(b"0123456789")
    test_app = FastAPI()
    test_app.mount("/files", MediaFiles(directory=tmp_path))
    client = TestClient(test_app)
    for offset, expected in (("4-6", b"456"), ("8-", b"89"), ("-4", b"6789")):
        result = client.get("/files/lesson.mp4", headers={"range": "bytes="+offset})
        assert result.status_code == 206 and result.content == expected
    assert client.get("/files/lesson.mp4", headers={"range": "bytes=20-"}).status_code == 416
    assert client.get("/files/lesson.mp4").content == b"0123456789"


def test_degraded_render_preserves_video_and_exposes_reason(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "_DB_PATH", str(tmp_path / "jobs.db"))
    monkeypatch.setattr(app, "JOBS_DIR", str(tmp_path))
    db.init_db()
    db.create_job("review")
    output = tmp_path / "review"
    output.mkdir()
    (output / "lesson.mp4").touch()

    def build(*args, stage_ready, **kwargs):
        stage_ready("analysis", "degraded", "Analysis unavailable")
        return {"qa": {"ready": False}}

    monkeypatch.setattr(app, "build_video", build)
    app._run("review", app.JobRequest(text="A sufficiently long sample lesson."))
    job = app._job_response("review")
    assert job["state"] == "degraded"
    assert job["status"] == "Needs review"
    assert job["video_url"] == "/files/review/lesson.mp4"
    assert "vtt_url" not in job
    assert job["stages"] == [
        {"stage": "analysis", "status": "degraded", "reason": "Analysis unavailable"}
    ]


def test_strict_render_stops_on_stage_fallback(tmp_path, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("source unavailable")

    monkeypatch.setenv("AIVIDEO_STRICT", "1")
    monkeypatch.setattr(ingest, "ingest_sources", fail)
    events = []
    with pytest.raises(RuntimeError, match="ingest: source unavailable"):
        build_video("A sample lesson.", outdir=str(tmp_path),
                    stage_ready=lambda *stage: events.append(stage))
    assert events == [("ingest", "degraded", "source unavailable")]


def test_explicit_basic_and_local_modes_preserve_the_selected_backend(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("Local planner unavailable")

    monkeypatch.setenv("AIVIDEO_LOCAL_MODEL", "test-model")
    monkeypatch.delenv("AIVIDEO_LOCAL_RUNTIME", raising=False)
    monkeypatch.setattr(planner, "plan_locally", fail)
    source = "The water cycle moves water through the environment."
    assert planner.plan(source, independent=True, mode="basic").scenes
    with pytest.raises(RuntimeError, match="Local planner unavailable"):
        planner.plan(source, independent=True, mode="local")
