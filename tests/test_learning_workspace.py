from pathlib import Path

from aivideo.learning_workspace import (
    build_learning_workspace,
    normalize_difficulty,
    normalize_learner_mode,
    normalize_teacher_style,
)
from aivideo.models import Scene, ScenePlan


def _plan():
    return ScenePlan(
        "Fractions",
        [
            Scene("title", "Fractions", narration="Welcome to fractions."),
            Scene(
                "bullets",
                "Equivalent fractions",
                bullets=["Multiply the numerator and denominator by the same number."],
                narration="Equivalent fractions name the same amount.",
                takeaway="The value stays the same when both parts use the same multiplier.",
                source_refs=["lesson.md#fractions"],
            ),
            Scene(
                "quiz",
                "Check the idea",
                question="Which operation preserves the value?",
                options=["Multiply both parts by the same number", "Change only the numerator"],
                answer_index=0,
                narration="Choose the operation that preserves the value.",
            ),
        ],
    )


def test_workspace_normalizes_simple_controls():
    assert normalize_learner_mode("kinesthetic_beginner") == "do"
    assert normalize_learner_mode("reading_writing") == "study"
    assert normalize_teacher_style("challenger") == "challenge"
    assert normalize_teacher_style("storyteller") == "guide"
    assert normalize_difficulty("unknown") == "standard"


def test_workspace_writes_shared_editable_artifacts(tmp_path):
    manifest = build_learning_workspace(
        _plan(), tmp_path, learner_mode="study", teacher_style="coach", difficulty="easy",
    )
    root = Path(manifest["directory"])
    expected = {
        "index.html", "learning_plan.json", "study_guide.html", "study_guide.md",
        "flashcards.html", "flashcards.json", "quiz.html", "quiz.json",
        "slides.html", "audio_script.txt", "visual_summary.json", "workspace_manifest.json",
    }
    assert expected.issubset({path.name for path in root.iterdir()})
    assert manifest["learner_mode"] == "study"
    assert manifest["teacher_style"] == "coach"
    assert manifest["scene_count"] == 3
    assert manifest["flashcard_count"] == 2
    assert manifest["quiz_count"] == 2
    assert "lesson.md#fractions" in (root / "learning_plan.json").read_text(encoding="utf-8")
    assert "contenteditable" in (root / "study_guide.html").read_text(encoding="utf-8")


def test_regenerating_workspace_removes_unselected_generated_outputs(tmp_path):
    first = build_learning_workspace(
        _plan(), tmp_path,
        selected_outputs=["study_guide", "flashcards", "quiz", "visual_summary", "slides"],
    )
    root = Path(first["directory"])
    assert {"study_guide.html", "flashcards.html", "quiz.html", "slides.html"}.issubset(
        {path.name for path in root.iterdir()}
    )

    second = build_learning_workspace(_plan(), tmp_path, selected_outputs=["flashcards"])
    files = {path.name for path in root.iterdir()}
    assert {"index.html", "learning_plan.json", "workspace_manifest.json",
            "flashcards.html", "flashcards.json"}.issubset(files)
    assert not files.intersection({
        "study_guide.html", "study_guide.md", "quiz.html", "quiz.json",
        "visual_summary.json", "visual_summary.png", "slides.html",
        "audio_script.txt", "audio_overview.wav", "infographic.png",
    })
    assert {item["kind"] for item in second["outputs"]} == {"flashcards", "flashcards_json"}
