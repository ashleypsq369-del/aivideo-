import numpy as np
import pytest

from aivideo import tts
from tools.analyze_video import tone_fraction


def test_tone_detection():
    seconds = np.arange(64000) / 16000
    tone = np.sin(2 * np.pi * 220 * seconds)
    assert tone_fraction(tone) > 0.30


def test_audio_confirmation_checks_the_words_not_just_the_count():
    from tools.analyze_video import transcript_match

    script = "A reservation holds the drill until pickup."
    assert transcript_match(script, script.lower())["speech"] == "confirmed"
    assert transcript_match(script, "Chocolate frosting belongs on this homemade cake.")["speech"] == "transcript_mismatch"


def test_local_repair_requests_only_rejected_scenes_and_preserves_accepted_context():
    from aivideo.local_teaching import obj, repair_scenes

    names = ["hook", "explanation", "recap"]
    draft = {name: {"title": name, "narration": f"Spoken {name}", "labels": [name]}
             for name in names}
    schema, guidance = repair_scenes(draft, ["Scene 2: repeats earlier scenes."], names,
                                     obj({name: {"type": "object"} for name in names}))
    assert schema["required"] == ["explanation"]
    assert "Spoken hook" in guidance and "Spoken recap" in guidance
    assert "Spoken explanation" not in guidance


def test_off_topic_local_explanation_is_flagged_for_repair():
    from aivideo.models import Scene, ScenePlan
    from aivideo.qa.text_checks import source_drift

    source = "In a tool library, a reservation holds a drill for a borrower until pickup."
    tangent = ("A drill is a tool used for boring holes in wood or metal. "
               "It's essential for many DIY projects and construction tasks.")
    scene = Scene("teaching", "Reservations", narration=tangent)
    plan = ScenePlan("Borrowing", [scene])
    assert source_drift(plan, source)
    scene.narration = "Once you reserve the drill, another borrower cannot take it before your pickup."
    assert not source_drift(plan, source)


def test_mock_requires_test_environment(monkeypatch, tmp_path):
    monkeypatch.delenv("AIVIDEO_ENV", raising=False)
    output = str(tmp_path / "speech.wav")
    with pytest.raises(RuntimeError, match="AIVIDEO_ENV=test"):
        tts.synthesize("A sample lesson.", output, "mock")
    assert not (tmp_path / "speech.wav").exists()
    monkeypatch.setenv("AIVIDEO_ENV", "test")
    tts.synthesize("A sample lesson.", output, "mock")
    assert (tmp_path / "speech.wav").is_file()


def test_speech_failure_surfaces_without_mock(monkeypatch, tmp_path):
    def unavailable(*args, **kwargs):
        raise RuntimeError("missing speech engine")

    for engine in ("edge_tts", "kokoro", "espeak"):
        monkeypatch.setitem(tts.ENGINES, engine, unavailable)
    with pytest.raises(RuntimeError, match="Speech synthesis failed"):
        tts.synthesize("A sample lesson.", str(tmp_path / "speech.wav"), "edge_tts")
    assert not (tmp_path / "speech.wav").exists()

def test_rejects_placeholder_teaching_text():
    from aivideo.models import Scene, ScenePlan
    from aivideo.qa.text_checks import validate_text

    plan = ScenePlan("Water Cycle", [
        Scene("summary", "Summary", ["Moves"]),
        Scene("quiz", "Review", options=["Water", "None of the above"]),
        Scene("flashcard", "Flashcard", flashcards=[{"front": "Water cycle", "back": "evaporates"}]),
    ])
    issues = validate_text(plan, "Water evaporates from oceans.")
    for expected in ("placeholder", "incomplete bullet", "recap",
                     "four distinct", "complete source extract"):
        assert any(expected in issue for issue in issues)


def test_recall_answer_caption_uses_audio_reveal_once(monkeypatch, tmp_path):
    import json
    import wave

    from aivideo.captions import generate_captions

    monkeypatch.setenv("AIVIDEO_ENV", "test")
    narration = "Which handle helps? The longer handle."
    clip = tmp_path / "a_00.wav"
    fraction = tts.synthesize_recall(narration, str(clip), "mock", None)
    with wave.open(str(clip), "rb") as audio:
        reveal = fraction * audio.getnframes() / audio.getframerate()
    generate_captions([{"scene": 0, "start": 13, "narration": narration,
                        "answer_fraction": fraction}], str(tmp_path), str(tmp_path))
    words = json.loads((tmp_path / "words.json").read_text(encoding="utf-8"))
    assert words[3]["start"] == pytest.approx(13 + reveal, abs=0.002)
    srt = (tmp_path / "captions.srt").read_text(encoding="utf-8")
    assert "00:00:13,000" in srt
    assert "00:00:26," not in srt
def test_verbatim_script_is_flagged_but_source_attribution_is_allowed():
    from aivideo.models import Scene, ScenePlan
    from aivideo.qa.text_checks import copied_narration

    source = "A compiler combines nearby characters into tokens that the parser reads as a stream."
    scene = Scene("teaching", "From characters to tokens", narration=source, source_excerpt=source)
    plan = ScenePlan("Compiler design", [scene])
    assert copied_narration(plan, source)
    scene.narration = 'In "x + 3", the plus sign is one token, and each operand is another.'
    assert not copied_narration(plan, source)


def test_cpu_planner_retries_when_model_reads_source(monkeypatch):
    import json
    from contextlib import contextmanager

    from aivideo import local_teaching

    source = "A compiler combines nearby characters into tokens that the parser reads as a stream."
    def entry(voice, visual, labels):
        return {"title": labels[-1], "narration": voice, "visual": visual,
                "labels": labels, "icons": [], "evidence_id": 1}

    repaired = "Notice how a plus sign becomes one item that the parser can work with."
    first = {"topic": "Compiler design",
             "hook": entry("By the end, you can trace a character.", "comparison", ["Input", "Output"]),
             "explanation": entry(source, "illustration", ["Characters", "Tokens"]),
             "practice": entry("What reaches the parser? A stream of tokens.", "recall", ["What arrives?", "Tokens"]),
             "recap": entry("Look at the grouping before you follow the stream.", "sequence", ["Grouping", "Stream"])}
    drafts = [first, {"explanation": {**first["explanation"], "narration": repaired}}]
    requests = []

    class LocalClient:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        @contextmanager
        def stream(self, method, url, *, json):
            requests.append(json["messages"][-1]["content"])
            yield self

        def raise_for_status(self):
            pass

        def iter_lines(self):
            for content in (json.dumps(drafts[len(requests) - 1]), ""):
                yield "data: " + json.dumps({"choices": [{"delta": {"content": content}}]})
            yield "data: [DONE]"

    monkeypatch.setenv("AIVIDEO_LOCAL_MODEL", "test-model")
    monkeypatch.setattr(local_teaching.httpx, "Client", LocalClient)
    plan = local_teaching.plan_with_cpu(source, "Compiler design", "deep_dive", "short", "")
    assert plan.scenes[1].narration == repaired
    assert plan.scenes[0].narration == first["hook"]["narration"]
    assert len(requests) == 2
    assert "original spoken explanation" in requests[1]

def test_local_outline_normalizes_text_lengths_for_regular_lessons():
    import json
    from aivideo.local_teaching import decode_outline, outline

    source = "Kilo means a thousand in a metric unit."
    title = "A very long title for a short section of a lesson"
    response = {"topic": "Kilo"}
    for name, role in outline("short"):
        response[name] = {
            "title": title,
            "narration": ("How much is one kilo? It means a thousand." if role == "practice"
                          else "Think in thousands. " + "Here is another example. " * 30),
            "visual": "recall" if role == "practice" else "comparison",
            "labels": ["How much is one kilo?", "A thousand"],
            "icons": [],
            "evidence_id": 1,
        }
    response["hook"]["narration"] = "Think in thousands."
    response["practice"]["labels"][0] = "Prediction"
    plan = decode_outline(json.dumps(response), source, [source], "deep_dive", "short", "")
    assert plan.scenes[0].narration == "Think in thousands."
    assert next(scene for scene in plan.scenes if scene.teaching_role == "practice").narration == (
        "How much is one kilo? It means a thousand."
    )
    assert all(len(scene.title.split()) <= 9 for scene in plan.scenes)
    assert all(len(scene.narration.split()) <= 72 for scene in plan.scenes)

