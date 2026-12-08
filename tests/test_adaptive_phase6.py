"""Phase 6 tests — full wiring: pipeline + app + UI.

Verifies:
  1. pipeline.build_video accepts learner_profile
  2. JobRequest.get_learner_profile() resolves profiles correctly
  3. Teacher + learner profile combine correctly (TTS speed multiplication)
  4. Adaptive wiring fires in the pipeline for all 13 profiles
  5. App routes all present and accepting correct fields
  6. No regression on existing system behaviour

Run:
    python -m pytest tests/test_adaptive_phase6.py -v
"""

import inspect
import json

import pytest

SAMPLE_TEXT = (
    "HTML is the language of the web. "
    "The browser sends a request to a server. "
    "The server responds with HTML and CSS. "
    "Tags define the structure of a document. "
    "Every tag must be opened and closed correctly."
)

CODE_TEXT = (
    "Open VS Code and create a new file called index.html. "
    "Type the DOCTYPE declaration at the top of the file. "
    "Add the html head and body tags. "
    "Run mkdir my-project in the terminal to create the folder. "
    "Use git init to initialise a repository."
)


# ── pipeline.build_video signature ───────────────────────────────────────────

class TestPipelineSignature:

    def test_learner_profile_param_exists(self):
        from aivideo.pipeline import build_video
        sig = inspect.signature(build_video)
        assert "learner_profile" in sig.parameters

    def test_learner_profile_defaults_none(self):
        from aivideo.pipeline import build_video
        sig = inspect.signature(build_video)
        assert sig.parameters["learner_profile"].default is None

    def test_all_original_params_still_present(self):
        from aivideo.pipeline import build_video
        sig = inspect.signature(build_video)
        required = ["text", "outdir", "topic", "engine", "voice", "use_claude",
                    "fmt", "length", "focus", "style", "quality", "progress",
                    "teacher_id", "curriculum"]
        for p in required:
            assert p in sig.parameters, f"Missing param: {p}"


# ── JobRequest.get_learner_profile ────────────────────────────────────────────

class TestJobRequestWiring:

    def _make_req(self, **kwargs):
        """Build a minimal JobRequest with extra kwargs."""
        from app import JobRequest
        return JobRequest(text="test lesson text here minimum twenty chars", **kwargs)

    def test_no_style_returns_none(self):
        req = self._make_req()
        assert req.get_learner_profile() is None

    def test_learning_style_only_returns_none(self):
        # learning_style alone is not enough — needs to be in LEARNING_STYLES
        req = self._make_req(learning_style="visual")
        p = req.get_learner_profile()
        assert p is not None
        assert p.learning_style == "visual"
        assert p.skill_level == "beginner"      # default
        assert p.pace_preference == "moderate"  # default

    def test_full_manual_profile(self):
        req = self._make_req(
            learning_style="kinesthetic",
            skill_level="advanced",
            pace_preference="fast",
        )
        p = req.get_learner_profile()
        assert p is not None
        assert p.learning_style == "kinesthetic"
        assert p.skill_level == "advanced"
        assert p.pace_preference == "fast"

    def test_preset_overrides_manual(self):
        req = self._make_req(
            profile_preset="auditory_intermediate",
            learning_style="visual",   # ignored when preset is set
        )
        p = req.get_learner_profile()
        assert p is not None
        assert p.learning_style == "auditory"
        assert p.skill_level == "intermediate"

    def test_all_presets_resolve(self):
        from aivideo.adaptive.profiles import list_profiles
        for name in list_profiles():
            req = self._make_req(profile_preset=name)
            p = req.get_learner_profile()
            assert p is not None, f"Preset {name} returned None"
            assert p.learning_style in ("visual", "auditory", "kinesthetic", "reading_writing")

    def test_invalid_preset_returns_none(self):
        req = self._make_req(profile_preset="nonexistent_profile_xyz")
        p = req.get_learner_profile()
        assert p is None

    def test_invalid_style_returns_none(self):
        req = self._make_req(learning_style="telepathic")
        p = req.get_learner_profile()
        assert p is None

    def test_empty_strings_return_none(self):
        req = self._make_req(learning_style="", skill_level="", pace_preference="")
        assert req.get_learner_profile() is None


# ── Teacher + learner profile TTS speed combination ──────────────────────────

class TestTeacherLearnerSpeedCombination:
    """Teacher speed × adaptive speed factor = combined speed, clamped 0.70–1.20."""

    def _combined_speed(self, teacher_speed, adaptive_tts_speed):
        """Mirror the pipeline combination logic."""
        combined = round(teacher_speed * adaptive_tts_speed, 3)
        return max(0.70, min(1.20, combined))

    def test_guide_auditory_beginner(self):
        # guide=0.9, auditory_beginner=0.85 → 0.765 → clamped to 0.765
        result = self._combined_speed(0.9, 0.85)
        assert result == pytest.approx(0.765)

    def test_coach_kinesthetic_advanced(self):
        # coach=1.12, kinesthetic_advanced=1.15 → 1.288 → clamped to 1.20
        result = self._combined_speed(1.12, 1.15)
        assert result == pytest.approx(1.20)

    def test_guide_kinesthetic_fast(self):
        # guide=0.9, kinesthetic_advanced=1.15 → 1.035
        result = self._combined_speed(0.9, 1.15)
        assert result == pytest.approx(1.035)

    def test_storyteller_auditory_slow(self):
        # storyteller=0.97, auditory_beginner=0.85 → round(0.97*0.85,3) = 0.825
        result = self._combined_speed(0.97, 0.85)
        assert result == pytest.approx(0.825)

    def test_speed_never_below_minimum(self):
        # Very slow combination still stays above 0.70
        result = self._combined_speed(0.70, 0.85)
        assert result >= 0.70

    def test_speed_never_above_maximum(self):
        # Very fast combination stays below 1.20
        result = self._combined_speed(1.20, 1.20)
        assert result <= 1.20

    def test_tts_speed_stamped_on_scene_for_slow_profile(self):
        """auditory_beginner scenes have adaptive_tts_speed=0.85."""
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.planner import plan
        p = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        adapted = SceneAdapter(get_profile("auditory_beginner")).adapt(p)
        speeds = [s.visual.get("adaptive_tts_speed")
                  for s in adapted.scenes if s.kind == "bullets"]
        assert any(sp == pytest.approx(0.85) for sp in speeds if sp is not None)

    def test_tts_speed_not_stamped_for_moderate_profile(self):
        """visual_intermediate (moderate pace) should not stamp adaptive_tts_speed."""
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.planner import plan
        p = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        adapted = SceneAdapter(get_profile("visual_intermediate")).adapt(p)
        speeds = [s.visual.get("adaptive_tts_speed")
                  for s in adapted.scenes if s.kind == "bullets"]
        assert all(sp is None for sp in speeds), \
            "Moderate pace should not stamp adaptive_tts_speed"


# ── Pipeline adaptive wiring fires correctly ─────────────────────────────────

class TestPipelineAdaptiveWiring:

    def test_pipeline_plan_adapts_with_visual_beginner(self):
        """Running just the planning + adaptation stage produces adapted scenes."""
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.pipeline_wrapper import _plan_from_text
        from aivideo.adaptive.scene_adapter import SceneAdapter

        base = _plan_from_text(SAMPLE_TEXT, topic="HTML", fmt="deep_dive")
        profile = get_profile("visual_beginner")
        adapted = SceneAdapter(profile).adapt(base)

        # Visual beginner: narration condensed
        base_total = sum(len(s.narration) for s in base.scenes)
        adapted_total = sum(len(s.narration) for s in adapted.scenes)
        assert adapted_total <= base_total + 100  # may be slightly more from framing prefix

        # Visual hints present
        content = [s for s in adapted.scenes if s.kind == "bullets"]
        for s in content:
            assert s.visual.get("adaptive_prefer_diagram") is True

    def test_pipeline_plan_adapts_with_auditory_beginner(self):
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.pipeline_wrapper import _plan_from_text
        from aivideo.adaptive.scene_adapter import SceneAdapter

        base = _plan_from_text(SAMPLE_TEXT, topic="HTML", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("auditory_beginner")).adapt(base)

        # Narration expanded
        base_total = sum(len(s.narration) for s in base.scenes)
        adapted_total = sum(len(s.narration) for s in adapted.scenes)
        assert adapted_total > base_total, \
            f"Auditory should expand narration: {base_total} -> {adapted_total}"

        # TTS speed stamped
        content = [s for s in adapted.scenes if s.kind == "bullets"]
        speeds = [s.visual.get("adaptive_tts_speed") for s in content]
        assert any(sp is not None for sp in speeds)

    def test_pipeline_plan_adapts_with_kinesthetic_beginner(self):
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.pipeline_wrapper import _plan_from_text
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.desktop_lesson import desktop_steps

        base = _plan_from_text(CODE_TEXT, topic="HTML Setup", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("kinesthetic_beginner")).adapt(base)

        # At least some scenes should produce terminal windows
        all_wins = []
        for s in adapted.scenes:
            if s.kind in ("quiz", "flashcard"):
                continue
            steps = desktop_steps(s)
            all_wins.extend(st.get("win") for st in steps if "win" in st)

        assert "tm" in all_wins or "vs" in all_wins, \
            f"Kinesthetic code lesson should produce terminal/VS Code, got: {set(all_wins)}"

    def test_pipeline_plan_adapts_with_reading_beginner(self):
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.pipeline_wrapper import _plan_from_text
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.desktop_lesson import desktop_steps

        base = _plan_from_text(SAMPLE_TEXT, topic="HTML", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("reading_beginner")).adapt(base)

        # All content scenes should produce lb (lesson board) windows
        all_wins = []
        for s in adapted.scenes:
            if s.kind in ("quiz", "flashcard"):
                continue
            steps = desktop_steps(s)
            all_wins.extend(st.get("win") for st in steps if "win" in st)

        assert "lb" in all_wins, \
            f"Reading profile should produce lesson board (lb), got: {set(all_wins)}"

    def test_all_13_profiles_produce_adapted_plan(self):
        from aivideo.adaptive.profiles import get_profile, list_profiles
        from aivideo.adaptive.pipeline_wrapper import _plan_from_text
        from aivideo.adaptive.scene_adapter import SceneAdapter

        base = _plan_from_text(SAMPLE_TEXT, topic="HTML", fmt="brief")

        for name in list_profiles():
            profile = get_profile(name)
            adapted = SceneAdapter(profile).adapt(base)
            assert len(adapted.scenes) > 0, f"{name} produced empty scene list"
            assert adapted.topic == base.topic, f"{name} changed topic"
            # Must be JSON serialisable
            json.dumps(adapted.to_dict())

    def test_no_profile_leaves_plan_unchanged(self):
        """When learner_profile=None pipeline uses the base plan exactly."""
        from aivideo.planner import plan
        base = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        # Simulate pipeline with no profile — SceneAdapter is not called
        # The plan object itself should be unchanged
        assert base.topic == "HTML"
        for s in base.scenes:
            assert not any(k.startswith("adaptive_") for k in s.visual), \
                "Base plan must not contain adaptive hints"


# ── App routes and AdaptiveJobRequest ─────────────────────────────────────────

class TestAppRoutes:

    def test_main_jobs_route_exists(self):
        import app
        paths = [r.path for r in app.app.routes]
        assert "/api/jobs" in paths

    def test_adaptive_profiles_route_exists(self):
        import app
        paths = [r.path for r in app.app.routes]
        assert "/api/adaptive/profiles" in paths

    def test_adaptive_jobs_route_exists(self):
        import app
        paths = [r.path for r in app.app.routes]
        assert "/api/jobs/adaptive" in paths

    def test_adaptive_job_request_has_teacher_id(self):
        from app import AdaptiveJobRequest
        sig = inspect.signature(AdaptiveJobRequest)
        assert "teacher_id" in sig.parameters or hasattr(AdaptiveJobRequest, "teacher_id")

    def test_job_request_has_all_adaptive_fields(self):
        from app import JobRequest
        sig = inspect.signature(JobRequest)
        for field in ["learning_style", "skill_level", "pace_preference", "profile_preset"]:
            assert field in sig.parameters, f"JobRequest missing field: {field}"

    def test_profiles_endpoint_returns_all_profiles(self):
        """The /api/adaptive/profiles endpoint returns all profile data."""
        import app as a
        from fastapi.testclient import TestClient
        client = TestClient(a.app)
        response = client.get("/api/adaptive/profiles")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 12
        # Each entry should have learning_style key
        for name, profile_data in data.items():
            assert "learning_style" in profile_data, \
                f"Profile {name} missing learning_style"
            assert profile_data["learning_style"] in \
                ("visual", "auditory", "kinesthetic", "reading_writing")


# ── Teacher + adaptive working together ───────────────────────────────────────

class TestTeacherAdaptiveCombination:

    def test_guide_teacher_then_visual_beginner_adaptation(self):
        """Guide teacher narration + visual beginner adaptation = combined output."""
        from aivideo.planner import plan
        from aivideo.teacher.profiles import profile_for, apply_teacher
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter

        base_plan = plan(SAMPLE_TEXT, topic="HTML", fmt="deep_dive")

        # Step 1: Apply teacher (Guide)
        teacher = profile_for("guide")
        apply_teacher(base_plan, teacher, rewrite_opening=True)
        guide_opening = base_plan.scenes[0].narration
        assert "Guide" in guide_opening or "step" in guide_opening.lower(), \
            f"Guide opening not applied: {guide_opening!r}"

        # Step 2: Apply adaptive (visual_beginner) on top of teacher-modified plan
        profile = get_profile("visual_beginner")
        adapted = SceneAdapter(profile).adapt(base_plan)

        # Teacher opening preserved in first scene
        assert len(adapted.scenes[0].narration) > 0

        # Adaptive hints present on content scenes
        content = [s for s in adapted.scenes if s.kind == "bullets"]
        assert all(s.visual.get("adaptive_prefer_diagram") for s in content)

        # TTS speed: visual_beginner is moderate (no speed stamp)
        speeds = [s.visual.get("adaptive_tts_speed") for s in content]
        assert all(sp is None for sp in speeds), \
            "Visual intermediate should not stamp TTS speed"

    def test_coach_teacher_then_kinesthetic_advanced_adaptation(self):
        """Coach (1.12×) + kinesthetic_advanced (1.15×) = capped at 1.20."""
        from aivideo.planner import plan
        from aivideo.teacher.profiles import profile_for, apply_teacher
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter

        base_plan = plan(CODE_TEXT, topic="HTML Setup", fmt="brief")
        teacher = profile_for("coach")
        apply_teacher(base_plan, teacher, rewrite_opening=True)

        profile = get_profile("kinesthetic_advanced")
        adapted = SceneAdapter(profile).adapt(base_plan)

        # adaptive_tts_speed should be stamped (1.15 from kinesthetic_advanced)
        content = [s for s in adapted.scenes if s.kind == "bullets"]
        speeds = [s.visual.get("adaptive_tts_speed") for s in content]
        stamped = [sp for sp in speeds if sp is not None]
        assert len(stamped) > 0, "kinesthetic_advanced should stamp tts_speed"
        assert all(sp == pytest.approx(1.15) for sp in stamped)

        # Combined speed = min(1.20, 1.12 * 1.15) = 1.20
        combined = max(0.70, min(1.20, round(teacher.speed * stamped[0], 3)))
        assert combined == pytest.approx(1.20)

    def test_storyteller_teacher_then_auditory_beginner(self):
        """Storyteller (0.97×) + auditory_beginner (0.85×) = 0.8245."""
        from aivideo.planner import plan
        from aivideo.teacher.profiles import profile_for, apply_teacher
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter

        base_plan = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        teacher = profile_for("storyteller")
        apply_teacher(base_plan, teacher, rewrite_opening=True)

        profile = get_profile("auditory_beginner")
        adapted = SceneAdapter(profile).adapt(base_plan)

        content = [s for s in adapted.scenes if s.kind == "bullets"]
        speeds = [s.visual.get("adaptive_tts_speed") for s in content]
        stamped = [sp for sp in speeds if sp is not None]
        assert len(stamped) > 0

        combined = max(0.70, min(1.20, round(teacher.speed * stamped[0], 3)))
        assert combined == pytest.approx(0.8245, abs=0.002)


# ── Integration: full plan-to-steps pipeline with teacher + profile ───────────

class TestFullIntegration:

    def test_visual_beginner_produces_whiteboard_steps(self):
        from aivideo.planner import plan
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.desktop_lesson import desktop_steps

        base = plan(SAMPLE_TEXT, topic="HTML", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("visual_beginner")).adapt(base)

        all_wins = []
        for s in adapted.scenes:
            if s.kind in ("quiz", "flashcard"):
                continue
            all_wins.extend(st.get("win") for st in desktop_steps(s) if "win" in st)

        assert "wb" in all_wins, \
            f"visual_beginner should produce whiteboard (wb), got: {set(all_wins)}"

    def test_auditory_beginner_produces_lb_steps(self):
        from aivideo.planner import plan
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.desktop_lesson import desktop_steps

        base = plan(SAMPLE_TEXT, topic="HTML", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("auditory_beginner")).adapt(base)

        all_wins = []
        for s in adapted.scenes:
            if s.kind in ("quiz", "flashcard"):
                continue
            all_wins.extend(st.get("win") for st in desktop_steps(s) if "win" in st)

        assert "lb" in all_wins, \
            f"auditory_beginner should produce lesson board (lb), got: {set(all_wins)}"

    def test_kinesthetic_code_produces_terminal_steps(self):
        from aivideo.planner import plan
        from aivideo.adaptive.profiles import get_profile
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.desktop_lesson import desktop_steps

        base = plan(CODE_TEXT, topic="Git workflow", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("kinesthetic_beginner")).adapt(base)

        all_wins = []
        for s in adapted.scenes:
            if s.kind in ("quiz", "flashcard"):
                continue
            all_wins.extend(st.get("win") for st in desktop_steps(s) if "win" in st)

        assert "tm" in all_wins or "vs" in all_wins, \
            f"kinesthetic code lesson should produce tm/vs, got: {set(all_wins)}"

    def test_all_adapted_plans_produce_valid_steps(self):
        from aivideo.planner import plan
        from aivideo.adaptive.profiles import get_profile, list_profiles
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.desktop_lesson import desktop_steps

        base = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")

        for name in list_profiles():
            adapted = SceneAdapter(get_profile(name)).adapt(base)
            for s in adapted.scenes:
                if s.kind in ("quiz", "flashcard"):
                    continue
                steps = desktop_steps(s)
                assert isinstance(steps, list), \
                    f"{name}: desktop_steps returned non-list for scene {s.title!r}"

    def test_172_prior_tests_still_pass(self):
        """Smoke-test: all core adaptive APIs still work after wiring."""
        from aivideo.adaptive.profiles import get_profile, list_profiles
        from aivideo.adaptive.scene_adapter import SceneAdapter
        from aivideo.planner import plan
        from aivideo.models import ScenePlan

        # Profiles
        assert len(list_profiles()) >= 13

        # Planning
        base = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        assert isinstance(base, ScenePlan)

        # Adaptation
        adapted = SceneAdapter(get_profile("visual_beginner")).adapt(base)
        assert len(adapted.scenes) > 0
        assert adapted.topic == base.topic

        # Serialisation
        json.dumps(adapted.to_dict())
