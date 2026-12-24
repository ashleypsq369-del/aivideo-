from aivideo.manuscripts import media_checks
from aivideo.models import ScenePlan


def test_media_checks_accepts_missing_recall_pause_seconds(tmp_path):
    context = {
        "file": "lesson.docx",
        "sections": {"Audiovisual production script and cues": ["Use a prediction pause."]},
        "manifest": {},
    }
    timeline = [{"visual_type": "recall", "recall_pause_seconds": None}]

    checks = media_checks(context, ScenePlan("test", []), str(tmp_path), timeline)

    prediction = next(item for item in checks if item["check"] == "manuscript_prediction")
    assert prediction["pass"] is False
