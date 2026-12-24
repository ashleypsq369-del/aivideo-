import threading
import time

import pytest

from fastapi.testclient import TestClient

import app as studio
from aivideo import db


def test_render_controls_and_file_removal(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "_DB_PATH", str(tmp_path/"jobs.db"))
    monkeypatch.setattr(studio, "JOBS_DIR", str(tmp_path/"renders"))
    db.init_db()
    job = "abcd012345"
    db.create_job(job, state="queued")
    client = TestClient(studio.app)
    def control(action):
        return client.post(f"/api/jobs/{job}/control/{action}")
    assert control("pause").json()["state"] == "paused"
    entered = threading.Event()
    advance = threading.Event()
    def render(key, req):
        entered.set()
        advance.wait(4)
        studio._checkpoint(key)
    monkeypatch.setattr(studio, "_render_job", render)
    worker = threading.Thread(target=studio._run, args=(job,None),daemon=True)
    worker.start()
    assert not entered.wait(.1)
    assert control("resume").is_success
    assert entered.wait(3)
    assert control("delete").status_code == 409
    assert control("pause").json()["state"] == "pausing"
    advance.set()
    for _ in range(100):
        if db.get_job(job)["state"]=="paused": break
        time.sleep(.02)
    assert db.get_job(job)["state"]=="paused"
    next_job = "abcdef1234"
    db.create_job(next_job, state="queued")
    next_started = threading.Event()
    def render_next(key, req):
        if key == next_job:
            next_started.set()
        else:
            studio._checkpoint(key)
    monkeypatch.setattr(studio, "_render_job", render_next)
    next_worker = threading.Thread(target=studio._run, args=(next_job,None),daemon=True)
    next_worker.start()
    assert next_started.wait(3), "A paused render should release the queue slot"
    next_worker.join(3)
    assert control("stop").is_success
    worker.join(3)
    assert db.get_job(job)["state"] == "cancelled"
    folder=tmp_path/"renders"/job
    folder.mkdir(parents=True)
    (folder/"test.txt").write_text("test")
    assert control("delete").is_success
    assert not folder.exists() and db.get_job(job) is None


def test_runtime_budget_stops_at_checkpoint_with_clear_error(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "_DB_PATH", str(tmp_path / "budget.db"))
    db.init_db()
    job = "9876543210"
    db.create_job(job, state="running")
    monkeypatch.setenv("AIVIDEO_JOB_TIMEOUT_SECONDS", "1")
    monkeypatch.setenv("AIVIDEO_JOB_MEMORY_MB", "0")
    studio._job_runtime_started[job] = time.monotonic() - 2
    try:
        with pytest.raises(studio.ResourceLimitExceeded, match="runtime limit"):
            studio._checkpoint(job)
    finally:
        studio._job_runtime_started.pop(job, None)
