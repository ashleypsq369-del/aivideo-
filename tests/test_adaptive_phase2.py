"""Phase 2 tests — scene adapter.

Run:
    python -m pytest tests/test_adaptive_phase2.py -v

All tests must pass before proceeding to Phase 3.
Existing pipeline is re-validated in the last class.
"""

import copy
import json

import pytest

from aivideo.models import Scene, ScenePlan
from aivideo.adaptive.profiles import get_profile, LearnerProfile
from aivideo.adaptive.scene_adapter import (
    SceneAdapter,
    AdaptationReport,
    SceneChange,
    _split_sentences,
    _shorten_bullet,
    _make_knowledge_check,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

SAMPLE_TEXT = (
    "The cell is the basic unit of life. "
    "Cells have a nucleus, cytoplasm, and a membrane. "
    "They reproduce by a process called mitosis. "
    "The nucleus controls all cell activity. "
    "Mitochondria produce energy for the cell."
)


def _make_plan(fmt="deep_dive") -> ScenePlan:
    from aivideo.planner import plan
    return plan(SAMPLE_TEXT, topic="Cell Biology", fmt=fmt)


def _bullet_scene() -> Scene:
    return Scene(
        kind="bullets",
        title="The cell",
        bullets=["The cell is the basic unit of life",
                 "Cells have a nucleus, cytoplasm, and membrane",
                 "They reproduce by division"],
        narration=(
            "The cell is the basic unit of life. "
            "Cells have a nucleus, cytoplasm, and a membrane. "
            "They reproduce by mitosis."
        ),
        icon="science",
        takeaway="Cells are the building blocks of all living things.",
    )


def _title_scene() -> Scene:
    return Scene(
        kind="title",
        title="Cell Biology",
        narration="Let's explore Cell Biology.",
        icon="science",
    )


def _quiz_scene() -> Scene:
    return Scene(
        kind="quiz",
        title="Knowledge Check",
        narration="Test your understanding.",
        question="What is a cell?",
        options=["Basic unit of life", "A type of rock", "A computer chip"],
        answer_index=0,
    )


# ── Import and construction ───────────────────────────────────────────────────

class TestSceneAdapterImport:

    def test_imports_cleanly(self):
        from aivideo.adaptive.scene_adapter import SceneAdapter
        assert SceneAdapter is not None

    def test_constructs_with_profile(self):
        p = get_profile("visual_beginner")
        adapter = SceneAdapter(p)
        assert adapter is not None

    def test_last_report_none_before_first_call(self):
        adapter = SceneAdapter(get_profile("visual_beginner"))
        assert adapter.last_report is None


# ── Original plan never mutated ───────────────────────────────────────────────

class TestOriginalPlanUnmutated:

    def test_adapt_does_not_mutate_original_plan(self):
        plan = _make_plan()
        original_narrations = [s.narration for s in plan.scenes]
        original_visuals    = [dict(s.visual) for s in plan.scenes]

        adapter = SceneAdapter(get_profile("auditory_beginner"))
        adapter.adapt(plan)

        for i, scene in enumerate(plan.scenes):
            assert scene.narration == original_narrations[i], (
                f"Scene {i} narration was mutated"
            )
            assert dict(scene.visual) == original_visuals[i], (
                f"Scene {i} visual was mutated"
            )

    def test_adapt_does_not_mutate_original_scene_bullets(self):
        scene  = _bullet_scene()
        plan   = ScenePlan("test", [scene], format="deep_dive")
        before = copy.deepcopy(scene.bullets)

        adapter = SceneAdapter(get_profile("visual_beginner"))
        adapter.adapt(plan)

        assert scene.bullets == before

    def test_adapt_returns_new_sceneplan_instance(self):
        plan    = _make_plan()
        adapter = SceneAdapter(get_profile("visual_beginner"))
        result  = adapter.adapt(plan)
        assert result is not plan

    def test_adapted_scenes_are_new_instances(self):
        plan    = _make_plan()
        adapter = SceneAdapter(get_profile("visual_beginner"))
        result  = adapter.adapt(plan)
        for orig, adapted in zip(plan.scenes, result.scenes):
            if orig.kind not in {"quiz", "flashcard", "dialogue"}:
                assert adapted is not orig


# ── ScenePlan metadata preserved ─────────────────────────────────────────────

class TestPlanMetadataPreserved:

    def test_topic_preserved(self):
        plan = _make_plan()
        result = SceneAdapter(get_profile("visual_beginner")).adapt(plan)
        assert result.topic == plan.topic

    def test_format_preserved(self):
        plan = _make_plan(fmt="brief")
        result = SceneAdapter(get_profile("auditory_beginner")).adapt(plan)
        assert result.format == "brief"

    def test_length_preserved(self):
        plan = _make_plan()
        result = SceneAdapter(get_profile("kinesthetic_beginner")).adapt(plan)
        assert result.length == plan.length

    def test_language_preserved(self):
        plan = _make_plan()
        result = SceneAdapter(get_profile("reading_beginner")).adapt(plan)
        assert result.language == plan.language


# ── Quiz / flashcard scenes untouched ────────────────────────────────────────

class TestPreservedKinds:

    def test_quiz_narration_unchanged(self):
        quiz  = _quiz_scene()
        plan  = ScenePlan("test", [quiz], format="deep_dive")
        result = SceneAdapter(get_profile("auditory_beginner")).adapt(plan)
        assert result.scenes[0].narration == quiz.narration

    def test_quiz_options_unchanged(self):
        quiz  = _quiz_scene()
        plan  = ScenePlan("test", [quiz], format="deep_dive")
        result = SceneAdapter(get_profile("visual_beginner")).adapt(plan)
        assert result.scenes[0].options == quiz.options

    def test_flashcard_preserved(self):
        fc = Scene(
            kind="flashcard",
            title="Cards",
            narration="Review the cards.",
            flashcards=[{"front": "Q", "back": "A"}],
        )
        plan   = ScenePlan("test", [fc], format="deep_dive")
        result = SceneAdapter(get_profile("kinesthetic_beginner")).adapt(plan)
        assert result.scenes[0].flashcards == fc.flashcards


# ── Visual learner adaptations ────────────────────────────────────────────────

class TestVisualLearnerAdaptations:

    def _adapt(self, scene, profile_name="visual_beginner"):
        plan   = ScenePlan("test", [scene], format="deep_dive")
        result = SceneAdapter(get_profile(profile_name)).adapt(plan)
        return result.scenes[0]

    def test_visual_hints_added(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_prefer_diagram") is True

    def test_animation_level_set(self):
        adapted = self._adapt(_bullet_scene())
        assert "adaptive_animation_level" in adapted.visual

    def test_color_coding_set(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_color_coding") is True

    def test_narration_condensed_for_visual(self):
        # Visual learner narration should be shorter or equal to original
        scene = _bullet_scene()
        adapted = self._adapt(scene)
        assert len(adapted.narration) <= len(scene.narration) + 50  # +50 for framing prefix

    def test_narration_not_empty_after_condensing(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.narration.strip()

    def test_scaffolding_hint_for_beginner(self):
        adapted = self._adapt(_bullet_scene(), "visual_beginner")
        assert adapted.visual.get("adaptive_scaffolding") == "maximum"

    def test_scaffolding_hint_for_advanced(self):
        adapted = self._adapt(_bullet_scene(), "visual_advanced")
        assert adapted.visual.get("adaptive_scaffolding") == "minimal"

    def test_skill_level_hint_present(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_skill_level") == "beginner"


# ── Auditory learner adaptations ─────────────────────────────────────────────

class TestAuditoryLearnerAdaptations:

    def _adapt(self, scene, profile_name="auditory_beginner"):
        plan   = ScenePlan("test", [scene], format="deep_dive")
        result = SceneAdapter(get_profile(profile_name)).adapt(plan)
        return result.scenes[0]

    def test_narration_expanded(self):
        scene   = _bullet_scene()
        adapted = self._adapt(scene)
        assert len(adapted.narration) > len(scene.narration)

    def test_narration_ends_with_question_or_reflection(self):
        adapted = self._adapt(_bullet_scene())
        # Either ends with ? or contains a reflective phrase
        has_q = "?" in adapted.narration
        has_r = "make sense" in adapted.narration or "connect" in adapted.narration
        assert has_q or has_r, f"Auditory narration lacks reflection: {adapted.narration[-80:]!r}"

    def test_animation_level_minimal(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_animation_level") == "minimal"

    def test_background_simple_flag(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_background_simple") is True

    def test_analogies_hint_added_for_beginner(self):
        scene = _bullet_scene()
        scene.narration = "Photosynthesis converts light into energy."
        adapted = self._adapt(scene, "auditory_beginner")
        # analogy bridge should be appended
        assert len(adapted.narration) > len(scene.narration)


# ── Kinesthetic learner adaptations ──────────────────────────────────────────

class TestKinestheticLearnerAdaptations:

    def _adapt(self, scene, profile_name="kinesthetic_beginner"):
        plan   = ScenePlan("test", [scene], format="deep_dive")
        result = SceneAdapter(get_profile(profile_name)).adapt(plan)
        return result.scenes[0]

    def test_action_prompt_prepended(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.narration.startswith("Follow along")

    def test_pause_prompt_in_narration_for_high_frequency(self):
        adapted = self._adapt(_bullet_scene(), "kinesthetic_beginner")
        assert "Pause here" in adapted.narration or "have a go" in adapted.narration

    def test_live_code_hint(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_prefer_live_code") is True

    def test_checklist_hint(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_show_checklist") is True

    def test_pause_prompt_visual_hint(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_pause_prompt") is True

    def test_no_pause_prompt_for_advanced_fast(self):
        adapted = self._adapt(_bullet_scene(), "kinesthetic_advanced")
        assert not adapted.visual.get("adaptive_pause_prompt", False)


# ── Reading/writing learner adaptations ──────────────────────────────────────

class TestReadingWritingAdaptations:

    def _adapt(self, scene, profile_name="reading_beginner"):
        plan   = ScenePlan("test", [scene], format="deep_dive")
        result = SceneAdapter(get_profile(profile_name)).adapt(plan)
        return result.scenes[0]

    def test_annotations_hint(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_show_annotations") is True

    def test_text_density_high(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_text_density") == "high"

    def test_animation_none(self):
        adapted = self._adapt(_bullet_scene())
        assert adapted.visual.get("adaptive_animation_level") == "none"

    def test_annotation_cue_in_narration(self):
        adapted = self._adapt(_bullet_scene())
        assert "annotation" in adapted.narration.lower() or "detail" in adapted.narration.lower()


# ── Bullet adaptation (skill level) ──────────────────────────────────────────

class TestBulletAdaptation:

    def test_long_bullets_shortened_for_beginners(self):
        scene = _bullet_scene()
        long_bullet = "x " * 50   # 100 chars
        scene.bullets = [long_bullet]
        plan   = ScenePlan("test", [scene], format="deep_dive")
        result = SceneAdapter(get_profile("visual_beginner")).adapt(plan)
        assert len(result.scenes[0].bullets[0]) <= 75   # 70 limit + "."

    def test_bullets_unchanged_for_advanced(self):
        scene = _bullet_scene()
        original = list(scene.bullets)
        plan   = ScenePlan("test", [scene], format="deep_dive")
        result = SceneAdapter(get_profile("visual_advanced")).adapt(plan)
        assert result.scenes[0].bullets == original

    def test_empty_bullets_handled(self):
        scene = _bullet_scene()
        scene.bullets = []
        plan   = ScenePlan("test", [scene], format="deep_dive")
        result = SceneAdapter(get_profile("visual_beginner")).adapt(plan)
        assert result.scenes[0].bullets == []


# ── Knowledge-check insertion ─────────────────────────────────────────────────

class TestKnowledgeCheckInsertion:

    def test_quiz_inserted_after_bullets_for_visual_beginner(self):
        # Need > 3 scenes for the insertion logic to trigger
        from aivideo.planner import plan
        p      = plan(SAMPLE_TEXT, topic="Biology", fmt="deep_dive")
        result = SceneAdapter(get_profile("visual_beginner")).adapt(p)

        kinds = [s.kind for s in result.scenes]
        # At least one quiz should have been inserted after a bullets scene
        assert "quiz" in kinds

    def test_no_quiz_inserted_for_advanced(self):
        from aivideo.planner import plan
        p      = plan(SAMPLE_TEXT, topic="Biology", fmt="deep_dive")
        base_quizzes   = sum(1 for s in p.scenes if s.kind == "quiz")
        result = SceneAdapter(get_profile("visual_advanced")).adapt(p)
        result_quizzes = sum(1 for s in result.scenes if s.kind == "quiz")
        assert result_quizzes == base_quizzes   # none added

    def test_inserted_quiz_has_valid_structure(self):
        from aivideo.planner import plan
        p      = plan(SAMPLE_TEXT, topic="Biology", fmt="deep_dive")
        result = SceneAdapter(get_profile("visual_beginner")).adapt(p)

        inserted = [s for s in result.scenes
                    if s.kind == "quiz" and s.visual.get("adaptive_quiz")]
        assert len(inserted) > 0
        for q in inserted:
            assert q.question
            assert len(q.options) >= 1   # MCQ has 4, fill_in_blank has 1, TF has 2
            assert q.answer_index == 0


# ── Adaptation report ─────────────────────────────────────────────────────────

class TestAdaptationReport:

    def test_report_created_after_adapt(self):
        plan    = _make_plan()
        adapter = SceneAdapter(get_profile("auditory_beginner"))
        adapter.adapt(plan)
        assert adapter.last_report is not None

    def test_report_has_correct_learning_style(self):
        plan    = _make_plan()
        adapter = SceneAdapter(get_profile("visual_intermediate"))
        adapter.adapt(plan)
        assert adapter.last_report.learning_style == "visual"

    def test_report_scenes_in_matches_plan(self):
        plan    = _make_plan()
        adapter = SceneAdapter(get_profile("visual_beginner"))
        adapter.adapt(plan)
        assert adapter.last_report.scenes_in == len(plan.scenes)

    def test_report_scenes_out_matches_result(self):
        plan    = _make_plan()
        adapter = SceneAdapter(get_profile("auditory_beginner"))
        result  = adapter.adapt(plan)
        assert adapter.last_report.scenes_out == len(result.scenes)

    def test_report_narration_delta_positive_for_auditory(self):
        plan    = _make_plan()
        adapter = SceneAdapter(get_profile("auditory_beginner"))
        adapter.adapt(plan)
        assert adapter.last_report.narration_delta_chars > 0

    def test_report_summary_is_string(self):
        plan    = _make_plan()
        adapter = SceneAdapter(get_profile("visual_beginner"))
        adapter.adapt(plan)
        summary = adapter.last_report.summary()
        assert isinstance(summary, str)
        assert len(summary) > 0


# ── Helpers ───────────────────────────────────────────────────────────────────

class TestHelpers:

    def test_split_sentences_basic(self):
        sents = _split_sentences("Hello world. How are you? Fine.")
        assert len(sents) == 3

    def test_split_sentences_single(self):
        sents = _split_sentences("Just one sentence")
        assert len(sents) == 1

    def test_split_sentences_empty(self):
        sents = _split_sentences("")
        assert sents == []

    def test_shorten_bullet_short_unchanged(self):
        b = "Short bullet."
        assert _shorten_bullet(b, limit=70) == b

    def test_shorten_bullet_long_trimmed(self):
        b = "A " * 50   # 100 chars
        result = _shorten_bullet(b, limit=70)
        assert len(result) <= 71   # 70 + "."

    def test_make_knowledge_check_valid_scene(self):
        scene  = _bullet_scene()
        kc     = _make_knowledge_check(scene)
        assert kc.kind == "quiz"
        assert kc.question
        assert len(kc.options) >= 1   # MCQ=4, TF=2, fill_in_blank=1
        assert kc.answer_index == 0


# ── Existing system still unaffected ─────────────────────────────────────────

class TestExistingSystemUnaffected:

    def test_pipeline_imports_unchanged(self):
        # pipeline.py now has guarded adaptive wiring (Phase 6).
        # Verify it still loads and build_video accepts learner_profile.
        import aivideo.pipeline as m, inspect
        assert hasattr(m, "build_video")
        assert "learner_profile" in inspect.signature(m.build_video).parameters

    def test_planner_still_produces_valid_plan(self):
        from aivideo.planner import plan
        p = plan(SAMPLE_TEXT, topic="Biology", fmt="deep_dive")
        assert p.topic == "Biology"
        assert len(p.scenes) > 0

    def test_all_phase1_profiles_still_work(self):
        from aivideo.adaptive.profiles import list_profiles, get_profile
        for name in list_profiles():
            profile = get_profile(name)
            assert profile.learning_style in ("visual", "auditory", "kinesthetic", "reading_writing")
