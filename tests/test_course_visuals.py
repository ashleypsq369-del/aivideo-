from io import BytesIO
from zipfile import ZipFile

from aivideo.course import read_course
from aivideo.local_visuals import direct_visuals, generate_cover
from aivideo.models import Scene, ScenePlan
from aivideo.teaching_visuals import render_teaching_frame
from aivideo.visual_library import find_picture, load_catalog


def test_course_keeps_the_full_briefs():
    document = BytesIO()
    with ZipFile(document, "w") as archive:
        archive.writestr("word/document.xml", """
          <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
            <w:body>
              <w:p><w:r><w:t>Course overview</w:t></w:r></w:p>
              <w:p><w:r><w:t>Lesson 1: How the Web Works</w:t></w:r></w:p>
              <w:p><w:r><w:t>Teach HTTP requests.</w:t></w:r></w:p>
              <w:p><w:r><w:t>Show a terminal demonstration.</w:t></w:r></w:p>
              <w:p><w:r><w:t>Lesson 2: HTML Structure</w:t></w:r></w:p>
              <w:p><w:r><w:t>Explain the document tree.</w:t></w:r></w:p>
            </w:body>
          </w:document>
        """)
    lessons = read_course(document.getvalue())
    assert [entry[:2] for entry in lessons] == [(1, "How the Web Works"), (2, "HTML Structure")]
    assert lessons[0][2].splitlines()[1:] == ["Teach HTTP requests.", "Show a terminal demonstration."]
    assert "terminal" not in lessons[1][2]


def test_topic_specific_diagrams_and_covers_are_distinct(monkeypatch):
    monkeypatch.delenv("AIVIDEO_LOCAL_IMAGE_MODEL", raising=False)
    covers = []
    for topic, concept in (
        ("How the Web Works", "network"), ("HTML Structure", "tree"),
        ("Links and File Paths", "paths"), ("CSS Foundations", "cascade"),
        ("First JavaScript", "script"),
    ):
        plan = direct_visuals(ScenePlan(topic, [
            Scene("title", topic),
            Scene("teaching", "See it in action", teaching_role="explain", visual={"type": "sequence"}),
        ]), topic)
        scene = plan.scenes[1]
        assert scene.visual["concept"] == concept
        assert render_teaching_frame(scene, .05).tobytes() != render_teaching_frame(scene, 1).tobytes()
        covers.append(generate_cover(plan.scenes[0].visual)[0].resize((192, 108)).tobytes())
    assert len(set(covers)) == 5


def test_photo_catalog_requires_subject_match_and_avoids_repetition():
    catalog = load_catalog()
    asset = find_picture(catalog, "Planet Earth photographed during Apollo 17")
    assert asset["id"] == "apollo17-blue-marble"
    assert find_picture(catalog, "Planet Earth", used={asset["id"]}) is None
    assert find_picture(catalog, "Fractions and denominators") is None
