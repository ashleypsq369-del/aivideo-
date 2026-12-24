from fastapi.testclient import TestClient

import app
from aivideo.adaptive.learner_state import LearnerStateStore


def test_learner_state_records_mastery_and_recommends_scaffolding(tmp_path):
    store = LearnerStateStore(tmp_path)
    state = store.record(
        "learner-test",
        lesson_id="L001",
        profile_preset="visual_beginner",
        profile={
            "learning_style": "visual",
            "skill_level": "beginner",
            "pace_preference": "moderate",
        },
        responses=[{"chunk_id": "water-cycle", "correct": False}],
        correct=0,
        total=1,
    )
    assert state["attempts"] == 1
    assert state["mastery"]["water-cycle"]["score"] == 0
    assert state["recommendation"]["recommended_profile"]["pace_preference"] == "slow"
    assert state["recommendation"]["recommended_preset"] is None


def test_adaptive_feedback_api_persists_state_and_rejects_unknown_preset(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "learner_state_store", LearnerStateStore(tmp_path))
    client = TestClient(app.app)
    response = client.post(
        "/api/adaptive/feedback",
        json={
            "learner_id": "api-learner",
            "lesson_id": "L002",
            "profile_preset": "visual_beginner",
            "responses": [{"chunk_id": "c1", "correct": True}],
            "correct": 1,
            "total": 1,
        },
    )
    assert response.status_code == 200
    assert response.json()["attempts"] == 1
    assert client.get("/api/adaptive/learners/api-learner").json()["last_result"]["score"] == 1
    assert client.post(
        "/api/adaptive/feedback",
        json={"learner_id": "api-learner", "profile_preset": "not-a-profile"},
    ).status_code == 400
