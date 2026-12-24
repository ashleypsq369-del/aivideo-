import json

from scripts.evaluate_jobs import evaluate_job


def test_job_evaluator_fails_missing_quality_evidence(tmp_path):
    (tmp_path / "07_qa_report.json").write_text(json.dumps({"ready": False, "checks": []}))
    report = evaluate_job(tmp_path)
    assert report["passed"] is False
    assert "qa_not_ready" in report["failures"]
    assert "speech_unverified_or_not_confirmed" in report["failures"]


def test_job_evaluator_accepts_media_and_scene_report_at_gates(tmp_path):
    media = {"resolution": [1920, 1080], "fps": 24.0, "integrated_lufs": -18.0,
             "true_peak_dbtp": -1.1, "silence_share": .08, "speech": "confirmed"}
    (tmp_path / "07_qa_report.json").write_text(json.dumps({
        "ready": True, "checks": [], "media": media, "overall_score": 1.0,
    }))
    report = evaluate_job(tmp_path)
    assert report["passed"] is True

