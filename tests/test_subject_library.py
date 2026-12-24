from fastapi.testclient import TestClient

import app
from aivideo.assets import choose_visual_spec
from aivideo.models import Scene, ScenePlan
from aivideo.subject_library import apply_subject_profile, detect_subject, get_subject


def test_subject_detection_prefers_specific_evidence_over_generic_words():
    profile, evidence = detect_subject("Differentiate the function and plot its derivative.")
    assert profile.id == "mathematics"
    assert "differentiate" in evidence["evidence"]

    profile, _ = detect_subject("Run pytest on the Python virtual environment.")
    assert profile.id in {"python", "software_testing"}

    assert detect_subject("HTTP requests and servers", "L001 · How the Web Works")[0].id == "web_frontend"
    assert detect_subject("HTML examples", "L021 · Variables, Types & Expressions")[0].id == "javascript"


def test_subject_profile_attaches_visual_contract_to_each_scene():
    plan = ScenePlan("A lesson", [
        Scene(kind="bullets", title="A concept", narration="Explain the concept."),
    ])
    profile = get_subject("mathematics")
    apply_subject_profile(plan, profile)
    visual = plan.scenes[0].visual
    assert visual["subject_id"] == "mathematics"
    assert visual["subject_icon_family"] == "math"
    assert visual["subject_visual_intent"]["visual_grammar"]
    assert visual["subject_icon"]


def test_subject_visual_grammar_reaches_normal_asset_chooser():
    profile, _ = detect_subject("Solve this algebra equation step by step.")
    scene = Scene(
        kind="bullets",
        title="Solve an equation",
        bullets=["Move the constant", "Divide by the coefficient"],
    )
    apply_subject_profile(ScenePlan("Algebra", [scene]), profile)
    visual_type, _spec = choose_visual_spec(scene)
    assert visual_type == "process_flow"


def test_subject_catalog_and_detection_api():
    client = TestClient(app.app)
    catalog = client.get("/api/subjects")
    assert catalog.status_code == 200
    assert len(catalog.json()["subjects"]) >= 40
    detected = client.post(
        "/api/subjects/detect",
        json={"text": "SELECT name FROM users WHERE id = 1"},
    )
    assert detected.status_code == 200
    assert detected.json()["subject"]["id"] == "databases_sql"
    assert client.post(
        "/api/subjects/detect", json={"subject_id": "not-a-subject"}
    ).status_code == 400
