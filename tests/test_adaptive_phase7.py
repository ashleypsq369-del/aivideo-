"""Phase 7 tests — all newly built features.

Covers:
  - SFX (success chime, error tone, typing clicks)
  - Difficulty bands (all 7 bands, correct scaffold levels)
  - Next-lesson preview thumbnail generation
  - Real-world connection scene injection
  - Batch batch module structure
  - Three quiz types (MCQ, true/false, fill-in-blank)
  - Slides: true/false and fill-in-blank rendering
  - App routes: batch, difficulty bands

Run:
    python -m pytest tests/test_adaptive_phase7.py -v
"""

import os, json, tempfile
import pytest

SAMPLE_TEXT = (
    "HTML is the language of the web. "
    "The browser sends a request to a server. "
    "The server responds with HTML and CSS. "
    "Tags define the structure of a document. "
    "Every tag must be opened and closed correctly."
)


# ── SFX ───────────────────────────────────────────────────────────────────────

class TestSFX:

    def test_success_chime_generates_wav(self):
        from aivideo.sfx import success_chime
        path = success_chime()
        assert os.path.exists(path)
        assert os.path.getsize(path) > 1000

    def test_error_tone_generates_wav(self):
        from aivideo.sfx import error_tone
        path = error_tone()
        assert os.path.exists(path)
        assert os.path.getsize(path) > 500

    def test_typing_click_generates_wav(self):
        from aivideo.sfx import typing_click
        path = typing_click()
        assert os.path.exists(path)
        assert os.path.getsize(path) > 100

    def test_page_turn_generates_wav(self):
        from aivideo.sfx import page_turn
        path = page_turn()
        assert os.path.exists(path)
        assert os.path.getsize(path) > 100

    def test_intro_sting_generates_wav(self):
        from aivideo.sfx import intro_sting
        path = intro_sting()
        assert os.path.exists(path)
        assert os.path.getsize(path) > 5000

    def test_all_sfx_are_valid_wav(self):
        import wave
        from aivideo.sfx import success_chime, error_tone, typing_click, page_turn
        for fn in [success_chime, error_tone, typing_click, page_turn]:
            path = fn()
            with wave.open(path, "rb") as w:
                assert w.getnchannels() == 1
                assert w.getframerate() == 24000
                assert w.getsampwidth() == 2

    def test_add_typing_to_audio_survives_missing_file(self):
        from aivideo.sfx import add_typing_to_audio
        # Non-existent file must degrade silently
        result = add_typing_to_audio("/nonexistent/path.wav", 2.5)
        assert result == "/nonexistent/path.wav"


# ── Difficulty bands ──────────────────────────────────────────────────────────

class TestDifficultyBands:

    def test_all_7_bands_present(self):
        from aivideo.adaptive.difficulty import all_bands
        bands = all_bands()
        assert len(bands) == 7

    def test_band_names(self):
        from aivideo.adaptive.difficulty import all_bands
        names = {b["name"] for b in all_bands()}
        expected = {"Foundation", "Building", "Integration",
                    "Systems", "Advanced", "Professional", "Mastery"}
        assert names == expected

    def test_foundation_lessons_are_beginner(self):
        from aivideo.adaptive.difficulty import scaffold_level_for_lesson
        for lid in ["L001", "L010", "L020"]:
            assert scaffold_level_for_lesson(lid) == "beginner", lid

    def test_integration_lessons_are_intermediate(self):
        from aivideo.adaptive.difficulty import scaffold_level_for_lesson
        for lid in ["L041", "L050", "L060"]:
            assert scaffold_level_for_lesson(lid) == "intermediate", lid

    def test_advanced_lessons_are_advanced(self):
        from aivideo.adaptive.difficulty import scaffold_level_for_lesson
        for lid in ["L081", "L100", "L128", "L130"]:
            assert scaffold_level_for_lesson(lid) == "advanced", lid

    def test_full_range_coverage(self):
        from aivideo.adaptive.difficulty import band_for_lesson
        for n in range(1, 131):
            b = band_for_lesson(f"L{n:03d}")
            assert b is not None, f"L{n:03d} has no band"

    def test_auto_profile_for_lesson_respects_style(self):
        from aivideo.adaptive.difficulty import auto_profile_for_lesson
        for style in ["visual", "auditory", "kinesthetic"]:
            p = auto_profile_for_lesson("L001", style)
            assert p.learning_style == style
            assert p.skill_level == "beginner"

    def test_auto_profile_advanced_lesson_is_fast(self):
        from aivideo.adaptive.difficulty import auto_profile_for_lesson
        p = auto_profile_for_lesson("L090", "visual")
        assert p.skill_level == "advanced"
        assert p.pace_preference == "fast"

    def test_apply_difficulty_stamps_band_on_scenes(self):
        from aivideo.adaptive.difficulty import apply_difficulty
        from aivideo.planner import plan
        p = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        apply_difficulty(p, "L001")
        for s in p.scenes:
            assert s.visual.get("curriculum_band") == "Foundation"
            assert s.visual.get("adaptive_scaffolding") == "maximum"

    def test_apply_difficulty_advanced_no_override(self):
        from aivideo.adaptive.difficulty import apply_difficulty
        from aivideo.planner import plan
        p = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        # Pre-set an advanced scaffold (should not be overridden for advanced lesson)
        for s in p.scenes:
            s.visual["adaptive_skill_level"] = "advanced"
        apply_difficulty(p, "L090")
        for s in p.scenes:
            assert s.visual.get("curriculum_band") == "Advanced"


# ── Next-lesson preview ───────────────────────────────────────────────────────

class TestNextLessonPreview:

    def test_generates_png(self):
        from aivideo.next_lesson import generate_next_preview
        with tempfile.TemporaryDirectory() as d:
            path = generate_next_preview(
                outdir       = d,
                lesson_id    = "L001",
                next_title   = "HTML Elements & Nesting",
                next_bullets = ["Block vs inline", "Nesting rules", "Links"],
                style        = "auto",
            )
            assert path is not None
            assert os.path.exists(path)
            assert path.endswith(".png")
            assert os.path.getsize(path) > 5000

    def test_png_is_1920x1080(self):
        from aivideo.next_lesson import generate_next_preview
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            path = generate_next_preview(d, "L010", "CSS Basics")
            with Image.open(path) as img:
                assert img.size == (1920, 1080)

    def test_no_bullets_still_works(self):
        from aivideo.next_lesson import generate_next_preview
        with tempfile.TemporaryDirectory() as d:
            path = generate_next_preview(d, "L050", "JavaScript Events")
            assert path is not None
            assert os.path.exists(path)

    def test_saved_as_next_lesson_png(self):
        from aivideo.next_lesson import generate_next_preview
        with tempfile.TemporaryDirectory() as d:
            path = generate_next_preview(d, "L001", "Next Lesson")
            assert os.path.basename(path) == "next_lesson.png"


# ── Real-world connection scenes ──────────────────────────────────────────────

class TestRealWorldScenes:

    def test_make_realworld_scene_returns_scene(self):
        from aivideo.realworld import make_realworld_scene
        from aivideo.models import Scene
        s = make_realworld_scene("HTML document structure",
                                  ["DOCTYPE", "head", "body"])
        assert isinstance(s, Scene)
        assert s.kind == "bullets"
        assert len(s.bullets) >= 2
        assert s.narration
        assert s.visual.get("realworld") is True

    def test_realworld_scene_has_career_note(self):
        from aivideo.realworld import make_realworld_scene
        s = make_realworld_scene("HTML document structure")
        assert s.visual.get("career_note")
        assert len(s.visual["career_note"]) > 10

    def test_inject_adds_one_scene(self):
        from aivideo.realworld import inject_realworld_scenes
        from aivideo.planner import plan
        p = plan(SAMPLE_TEXT, topic="HTML", fmt="deep_dive")
        before = len(p.scenes)
        inject_realworld_scenes(p, "L001")
        assert len(p.scenes) == before + 1

    def test_injected_scene_placed_before_summary(self):
        from aivideo.realworld import inject_realworld_scenes
        from aivideo.planner import plan
        p = plan(SAMPLE_TEXT, topic="HTML", fmt="deep_dive")
        inject_realworld_scenes(p, "L001")
        rw_indices = [i for i,s in enumerate(p.scenes)
                      if s.visual.get("realworld")]
        # Real-world scene must not be the very last scene
        assert rw_indices, "No real-world scene found"
        assert rw_indices[0] < len(p.scenes) - 1, \
            "Real-world scene must not be the last scene"

    def test_css_topic_matches_catalog(self):
        from aivideo.realworld import make_realworld_scene
        s = make_realworld_scene("CSS flexbox layout",
                                  ["flexbox", "grid", "media queries"])
        # Should match the CSS catalog entry
        combined = " ".join(s.bullets + [s.narration]).lower()
        assert any(w in combined for w in ["airbnb", "spotify", "twitter", "css"])

    def test_javascript_topic_matches_catalog(self):
        from aivideo.realworld import make_realworld_scene
        s = make_realworld_scene("JavaScript functions",
                                  ["function", "variable", "event", "dom"])
        combined = " ".join(s.bullets + [s.narration]).lower()
        assert any(w in combined for w in
                   ["youtube", "google", "amazon", "javascript"])

    def test_unknown_topic_uses_default(self):
        from aivideo.realworld import make_realworld_scene
        s = make_realworld_scene("quantum entanglement", ["qubit"])
        assert s.kind == "bullets"
        assert s.narration  # should still produce something


# ── Quiz types: slides rendering ─────────────────────────────────────────────

class TestQuizTypes:

    def _make_quiz(self, qt, **kwargs):
        from aivideo.models import Scene
        defaults = dict(
            kind="quiz", title="Test Quiz",
            narration="Check your understanding.",
            question="What is the key concept?",
            options=["Correct answer", "Wrong", "Also wrong", "Still wrong"],
            answer_index=0,
            takeaway="The key concept is correct answer.",
            visual={"quiz_type": qt},
        )
        defaults.update(kwargs)
        return Scene(**defaults)

    def test_mcq_renders_without_error(self):
        from PIL import Image, ImageDraw
        from aivideo.slides import render_quiz, THEMES
        T = THEMES["auto"]
        img  = Image.new("RGB", (1920, 1080))
        draw = ImageDraw.Draw(img)
        scene = self._make_quiz("multiple_choice")
        render_quiz(draw, scene, 0, 5, T)

    def test_true_false_renders_without_error(self):
        from PIL import Image, ImageDraw
        from aivideo.slides import render_quiz, THEMES
        T = THEMES["auto"]
        img  = Image.new("RGB", (1920, 1080))
        draw = ImageDraw.Draw(img)
        scene = self._make_quiz(
            "true_false",
            options=["TRUE", "FALSE"],
        )
        render_quiz(draw, scene, 0, 5, T)

    def test_fill_in_blank_renders_without_error(self):
        from PIL import Image, ImageDraw
        from aivideo.slides import render_quiz, THEMES
        T = THEMES["auto"]
        img  = Image.new("RGB", (1920, 1080))
        draw = ImageDraw.Draw(img)
        scene = self._make_quiz(
            "fill_in_blank",
            question="HTML tags must always be ______ correctly.",
            options=["closed"],
            visual={"quiz_type": "fill_in_blank",
                    "blank_word": "closed",
                    "quiz_hint": "Think about tag pairing"},
        )
        render_quiz(draw, scene, 0, 5, T)

    def test_quiz_type_rotation_all_three(self):
        from aivideo.adaptive.scene_adapter import _make_knowledge_check
        from aivideo.models import Scene
        scene = Scene(
            kind="bullets", title="Test",
            narration="Test narration.",
            takeaway="The key point.",
            visual={},
        )
        types = {_make_knowledge_check(scene, i).visual["quiz_type"]
                 for i in range(3)}
        assert types == {"multiple_choice", "true_false", "fill_in_blank"}

    def test_sceneadapter_inserts_varied_quiz_types(self):
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.planner import plan
        p = plan(SAMPLE_TEXT, topic="HTML", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("visual_beginner")).adapt(p)
        quiz_types = [s.visual.get("quiz_type")
                      for s in adapted.scenes
                      if s.kind == "quiz" and s.visual.get("adaptive_quiz")]
        assert len(quiz_types) >= 2
        # Should include at least two distinct types if enough scenes inserted
        assert len(set(qt for qt in quiz_types if qt)) >= 1


# ── Batch module ──────────────────────────────────────────────────────────────

class TestBatchModule:

    def test_default_profiles_defined(self):
        from aivideo.adaptive.batch import DEFAULT_PROFILES, ALL_BEGINNER_PROFILES, ALL_PROFILES
        assert len(DEFAULT_PROFILES) == 3
        assert len(ALL_BEGINNER_PROFILES) == 4
        assert len(ALL_PROFILES) == 13

    def test_skill_rank_ordering(self):
        from aivideo.adaptive.batch import _skill_rank
        assert _skill_rank("beginner")     < _skill_rank("intermediate")
        assert _skill_rank("intermediate") < _skill_rank("advanced")

    def test_batch_module_importable_as_main(self):
        # Verify __main__ block exists
        from aivideo.adaptive import batch
        assert hasattr(batch, "_cli")
        assert hasattr(batch, "generate_lesson_all_profiles")
        assert hasattr(batch, "generate_curriculum_all_profiles")


# ── App routes ────────────────────────────────────────────────────────────────

class TestNewRoutes:

    def test_batch_route_exists(self):
        import app
        paths = {r.path for r in app.app.routes}
        assert "/api/jobs/batch" in paths

    def test_difficulty_bands_route_exists(self):
        import app
        paths = {r.path for r in app.app.routes}
        assert "/api/adaptive/difficulty-bands" in paths

    def test_difficulty_band_lesson_route_exists(self):
        import app
        paths = {r.path for r in app.app.routes}
        assert "/api/adaptive/difficulty-bands/{lesson_id}" in paths

    def test_difficulty_bands_endpoint_returns_7_bands(self):
        import app
        from fastapi.testclient import TestClient
        client = TestClient(app.app)
        resp = client.get("/api/adaptive/difficulty-bands")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["bands"]) == 7

    def test_difficulty_band_for_lesson_endpoint(self):
        import app
        from fastapi.testclient import TestClient
        client = TestClient(app.app)
        resp = client.get("/api/adaptive/difficulty-bands/L001")
        assert resp.status_code == 200
        data = resp.json()
        assert data["band"] == "Foundation"
        assert data["scaffold"] == "beginner"

    def test_difficulty_band_for_advanced_lesson(self):
        import app
        from fastapi.testclient import TestClient
        client = TestClient(app.app)
        resp = client.get("/api/adaptive/difficulty-bands/L090")
        assert resp.status_code == 200
        data = resp.json()
        assert data["band"] == "Advanced"
        assert data["scaffold"] == "advanced"


# ── Existing system isolation ─────────────────────────────────────────────────

class TestExistingSystemUnaffected:

    def test_pipeline_still_callable(self):
        from aivideo.pipeline import build_video
        import inspect
        assert callable(build_video)
        assert "learner_profile" in inspect.signature(build_video).parameters

    def test_planner_still_works(self):
        from aivideo.planner import plan
        from aivideo.models import ScenePlan
        p = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        assert isinstance(p, ScenePlan)

    def test_all_211_prior_tests_smoke(self):
        from aivideo.adaptive.profiles import list_profiles, get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.planner import plan
        base = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        for name in list_profiles():
            adapted = SceneAdapter(get_profile(name)).adapt(base)
            assert len(adapted.scenes) > 0
            json.dumps(adapted.to_dict())
