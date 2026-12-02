from aivideo.captions import phrase_cues, script_word_timings
from aivideo.planner import plan
from aivideo.teaching_visuals import render_teaching_frame


WATER = ("The water cycle repeats. Water evaporates and condenses into clouds. "
         "Rain reaches the ground and rivers carry water back to the ocean.")


def test_water_landscape_uses_a_complete_source_cycle():
    story = plan(WATER, "Water cycle", independent=True)
    scene = story.scenes[1]
    assert scene.visual["type"] == "water_landscape"
    assert len(scene.visual["beat_phrases"]) == 4
    assert render_teaching_frame(scene, .1).tobytes() != render_teaching_frame(scene, .8).tobytes()
    incomplete = plan("The water cycle starts when water evaporates.", "Water cycle")
    assert all(scene.visual.get("type") != "water_landscape" for scene in incomplete.scenes)


def test_before_after_preserves_the_documented_states():
    story = plan("Before: A plain paragraph.\nAfter: The paragraph has more spacing.", "Spacing")
    scene = story.scenes[1]
    assert scene.visual["type"] == "before_after"
    assert scene.visual["labels"] == ["A plain paragraph.", "The paragraph has more spacing."]
    assert render_teaching_frame(scene, .35).tobytes() != render_teaching_frame(scene, .7).tobytes()


def test_speech_cues_follow_spoken_times_and_preserve_script():
    words = [
        {"word": "Now", "start": .2, "end": .3},
        {"word": "water", "start": 1.2, "end": 1.5},
        {"word": "falls", "start": 1.5, "end": 1.9},
    ]
    assert phrase_cues(["water falls"], words, 3) == [1.2 / 3]
    assert phrase_cues(["water rises"], words, 3) == []
    assert script_word_timings("Now, water falls.", words)[0]["word"] == "Now,"
    assert script_word_timings("Water falls.", words) == []
