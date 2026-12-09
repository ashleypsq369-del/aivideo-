from PIL import Image, ImageChops

from PIL import Image, ImageChops
from aivideo import beat_visuals, video
from aivideo.course_diagrams import draw_css_box_model
from aivideo.manuscript_scene_builder import _build_concept_scenes
from aivideo.models import Scene
from aivideo.visual_renderers import auto_visual


def test_motion_renders_multiple_times_within_a_spoken_beat(monkeypatch):
    monkeypatch.setattr(video, "audio_seconds", lambda _: 10)
    scene = Scene(kind="teaching", title="Test", narration="Here is the opening. The second sentence lasts much longer.")
    timings = [{"word": word, "start": start} for word, start in zip(
        scene.narration.split(), [0, .3, .6, .9, 2, 3, 4, 5, 6, 7, 8]
    )]
    calls = []

    def render(beat, scene, progress, style):
        calls.append((beat.index, progress))
        return Image.new("RGB", (16, 16))

    def encode(frame, audio, out, **options):
        for timestamp in (.1, 1, 2.1, 5, 9):
            frame(timestamp)
        return 10

    monkeypatch.setattr(beat_visuals, "render_beat", render)
    monkeypatch.setattr(video, "encode_motion", encode)
    assert beat_visuals.render_beat_clip(scene, "speech.wav", "lesson.mp4", word_timings=timings) == 10
    assert [index for index, _ in calls] == [0, 0, 1, 1, 1]
    assert calls[0][1] < calls[1][1]
    assert calls[2][1] < calls[3][1] < calls[4][1]
    assert scene.visual["motion_timing"] == "speech"


def test_box_model_uses_a_measured_visual_and_worked_narration():
    pack = {"teaching_script": {"part_b_concepts": [
        {"name": "CSS Box Model", "definition": "The box model describes the layers of an element."}
    ]}}
    scene, = _build_concept_scenes(pack)
    assert scene.visual["box_model_demo"]
    assert "three hundred forty-four pixels" in scene.narration
    assert "two hundred fifty-six pixels" in scene.narration
    assert auto_visual("CSS Box Model", "", ".box { width: 300px; }", "css") == "box_model"
    assert ImageChops.difference(draw_css_box_model(.60), draw_css_box_model(.85)).getbbox()
