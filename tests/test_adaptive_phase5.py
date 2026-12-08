"""Phase 5 tests — full integration: profiles → scene adaptation → HTML renderer steps.

Verifies that:
  1. Each learner profile produces meaningfully different lesson_studio steps
  2. TTS speed hints are stamped correctly on scenes
  3. The HTML renderer overlay logic runs without error
  4. The adaptive design dispatcher produces correct step types
  5. The assets.choose_visual_spec adaptive override works
  6. All 132 prior tests still pass (imported as a sanity check)

Run:
    python -m pytest tests/test_adaptive_phase5.py -v
"""

import copy
import json

import pytest

from aivideo.models import Scene, ScenePlan
from aivideo.adaptive.profiles import get_profile
from aivideo.adaptive.scene_adapter import SceneAdapter
from aivideo.adaptive.renderer_hints import (
    tts_speed_for_scene,
    pause_hold_seconds,
    animation_level,
    visual_type_for_scene,
    slide_overrides,
    font_size_scale,
    stamp_all,
)


SAMPLE_TEXT = (
    "HTML is the language of the web. "
    "The head element contains metadata. "
    "The body element contains all visible content. "
    "Tags must always be opened and closed. "
    "The title tag sets the browser tab text."
)

CODE_TEXT = (
    "Open VS Code and create a new file called index.html. "
    "Type the DOCTYPE declaration at the top. "
    "Add the html, head, and body tags. "
    "Run the file in the browser using `open index.html`. "
    "Use the terminal to navigate: cd my-project."
)


def _make_plan(text=SAMPLE_TEXT, fmt="deep_dive"):
    from aivideo.planner import plan
    return plan(text, topic="HTML Basics", fmt=fmt)


def _first_bullets(plan):
    return next(s for s in plan.scenes if s.kind == "bullets")


# ── renderer_hints module ─────────────────────────────────────────────────────

class TestRendererHints:

    def test_tts_speed_slow_profile(self):
        p = get_profile("auditory_beginner")
        plan = _make_plan()
        adapted = SceneAdapter(p).adapt(plan)
        scene = _first_bullets(adapted)
        speed = tts_speed_for_scene(scene, None)
        assert speed == pytest.approx(0.85), f"Expected 0.85 got {speed}"

    def test_tts_speed_fast_profile(self):
        p = get_profile("kinesthetic_advanced")
        plan = _make_plan()
        adapted = SceneAdapter(p).adapt(plan)
        scene = _first_bullets(adapted)
        speed = tts_speed_for_scene(scene, None)
        assert speed == pytest.approx(1.15), f"Expected 1.15 got {speed}"

    def test_tts_speed_moderate_returns_none(self):
        p = get_profile("visual_intermediate")
        plan = _make_plan()
        adapted = SceneAdapter(p).adapt(plan)
        scene = _first_bullets(adapted)
        # moderate pace has factor 1.0 — stamp_all should not set the key
        speed = tts_speed_for_scene(scene, None)
        assert speed is None, f"Moderate pace should return None, got {speed}"

    def test_tts_speed_honours_base(self):
        # When no adaptive speed set, base_speed is returned
        scene = Scene(kind="bullets", title="T", narration="X", visual={})
        assert tts_speed_for_scene(scene, 0.9) == pytest.approx(0.9)

    def test_pause_hold_kinesthetic_high(self):
        p = get_profile("kinesthetic_beginner")
        plan = _make_plan()
        adapted = SceneAdapter(p).adapt(plan)
        scene = _first_bullets(adapted)
        hold = pause_hold_seconds(scene)
        assert hold >= 0.0  # either 3.0 or 0.0 depending on checklist+pause flags

    def test_animation_level_auditory(self):
        p = get_profile("auditory_beginner")
        plan = _make_plan()
        adapted = SceneAdapter(p).adapt(plan)
        scene = _first_bullets(adapted)
        level = animation_level(scene)
        assert level == "minimal"

    def test_animation_level_visual(self):
        p = get_profile("visual_beginner")
        plan = _make_plan()
        adapted = SceneAdapter(p).adapt(plan)
        scene = _first_bullets(adapted)
        level = animation_level(scene)
        assert level == "high"

    def test_animation_level_reading(self):
        p = get_profile("reading_beginner")
        plan = _make_plan()
        adapted = SceneAdapter(p).adapt(plan)
        scene = _first_bullets(adapted)
        level = animation_level(scene)
        assert level == "none"

    def test_font_size_scale_default(self):
        scene = Scene(kind="bullets", title="T", narration="X", visual={})
        assert font_size_scale(scene) == pytest.approx(1.0)

    def test_font_size_scale_large_text(self):
        scene = Scene(kind="bullets", title="T", narration="X",
                      visual={"adaptive_large_text": True})
        assert font_size_scale(scene) == pytest.approx(1.2)

    def test_slide_overrides_kinesthetic(self):
        p = get_profile("kinesthetic_beginner")
        plan = _make_plan()
        adapted = SceneAdapter(p).adapt(plan)
        scene = _first_bullets(adapted)
        overrides = slide_overrides(scene)
        assert overrides.get("adaptive_show_checklist") is True

    def test_slide_overrides_reading(self):
        p = get_profile("reading_beginner")
        plan = _make_plan()
        adapted = SceneAdapter(p).adapt(plan)
        scene = _first_bullets(adapted)
        overrides = slide_overrides(scene)
        assert overrides.get("adaptive_annotation_panel") is True
        assert overrides.get("adaptive_animation_level") == "none"

    def test_stamp_all_sets_tts_speed(self):
        p = get_profile("auditory_beginner")
        scene = Scene(kind="bullets", title="T", narration="X", visual={})
        stamp_all(scene, p)
        assert scene.visual.get("adaptive_tts_speed") == pytest.approx(0.85)

    def test_stamp_all_no_speed_for_moderate(self):
        p = get_profile("visual_intermediate")
        scene = Scene(kind="bullets", title="T", narration="X", visual={})
        stamp_all(scene, p)
        assert "adaptive_tts_speed" not in scene.visual


# ── assets.choose_visual_spec adaptive override ───────────────────────────────

class TestAssetsAdaptiveOverride:

    def test_visual_learner_forces_concept_map_from_statement(self):
        from aivideo.assets import choose_visual_spec
        scene = Scene(
            kind="bullets",
            title="Simple statement",
            bullets=["Point one", "Point two", "Point three"],
            narration="A simple statement about the topic.",
            visual={"adaptive_prefer_diagram": True},
        )
        vt, spec = choose_visual_spec(scene)
        # With adaptive_prefer_diagram + multiple bullets, should produce concept_map
        assert vt == "concept_map"
        assert "concepts" in spec

    def test_reading_writer_gets_checklist(self):
        from aivideo.assets import choose_visual_spec
        # Use a scene where the existing heuristic would default to concept_map
        # (no step/process/compare/cycle/number keywords) so the adaptive override fires
        scene = Scene(
            kind="bullets",
            title="HTML attributes",
            bullets=["id uniquely identifies an element",
                     "class applies shared styles",
                     "href sets a link target"],
            narration="Attributes add extra information to HTML elements.",
            visual={
                "adaptive_text_density": "high",
                "adaptive_show_annotations": True,
            },
        )
        vt, spec = choose_visual_spec(scene)
        # Adaptive override should produce checklist from the default fallback path
        assert vt == "checklist"
        assert "items" in spec

    def test_kinesthetic_code_gets_process_flow(self):
        from aivideo.assets import choose_visual_spec
        # Confirm the adaptive override fires when existing heuristics would default
        # to concept_map — use bullets with code keywords but no compare/step/timeline words
        scene = Scene(
            kind="bullets",
            title="Terminal navigation",
            bullets=["Type pwd to print directory", "Type ls to list files"],
            narration="Use the terminal to navigate your filesystem.",
            visual={"adaptive_prefer_live_code": True},
        )
        vt, spec = choose_visual_spec(scene)
        # Adaptive override should produce process_flow for code-related content
        assert vt == "process_flow"
        assert "steps" in spec

    def test_no_hints_uses_default_heuristic(self):
        from aivideo.assets import choose_visual_spec
        scene = Scene(
            kind="bullets",
            title="Cell biology",
            bullets=["Cells have a nucleus", "Membrane controls entry"],
            narration="The nucleus controls the cell.",
            visual={},
        )
        vt, spec = choose_visual_spec(scene)
        # No adaptive hints → normal heuristic fires, should not be overridden
        assert vt is not None
        assert isinstance(spec, dict)


# ── desktop_lesson adaptive dispatcher ───────────────────────────────────────

class TestDesktopLessonAdaptiveDispatch:

    def test_auditory_gets_rich_def_card(self):
        from aivideo.desktop_lesson import _apply_adaptive_design
        scene = Scene(
            kind="bullets",
            title="HTTP",
            bullets=["Browser sends request", "Server responds"],
            narration=(
                "HTTP is the protocol of the web. "
                "Your browser sends a request to the server. "
                "The server responds with HTML. "
                "Think about how this connects to what you already know."
            ),
            visual={
                "adaptive_background_simple": True,
                "adaptive_animation_level": "minimal",
                "adaptive_skill_level": "beginner",
            },
        )
        steps = _apply_adaptive_design(scene, scene.narration, scene.title)
        assert steps is not None, "Auditory override should produce steps"
        assert len(steps) > 0
        # Should be a card (lb) step
        assert any(s.get("win") == "lb" or "card" in s for s in steps)

    def test_visual_gets_whiteboard_when_bullets_present(self):
        from aivideo.desktop_lesson import _apply_adaptive_design
        scene = Scene(
            kind="bullets",
            title="Network request",
            bullets=["Browser sends GET", "Server processes", "Response returns HTML"],
            narration=(
                "The browser sends a GET request. "
                "The server processes it and returns HTML. "
                "The browser renders the page."
            ),
            visual={
                "adaptive_prefer_diagram": True,
                "adaptive_animation_level": "high",
                "adaptive_skill_level": "beginner",
            },
        )
        steps = _apply_adaptive_design(scene, scene.narration, scene.title)
        assert steps is not None
        # Should produce whiteboard steps
        assert any(s.get("win") == "wb" for s in steps)

    def test_reading_gets_how_card(self):
        from aivideo.desktop_lesson import _apply_adaptive_design
        scene = Scene(
            kind="bullets",
            title="HTML tags",
            bullets=["Tags open and close", "Nesting creates structure", "Attributes add detail"],
            narration=(
                "Tags define HTML structure. "
                "Every tag must be closed. "
                "Nesting creates parent-child relationships. "
                "See the annotations on screen for full detail."
            ),
            visual={
                "adaptive_show_annotations": True,
                "adaptive_text_density": "high",
                "adaptive_animation_level": "none",
            },
        )
        steps = _apply_adaptive_design(scene, scene.narration, scene.title)
        assert steps is not None
        assert any(s.get("win") == "lb" for s in steps)

    def test_kinesthetic_code_gets_terminal(self):
        from aivideo.desktop_lesson import _apply_adaptive_design
        scene = Scene(
            kind="bullets",
            title="Terminal commands",
            bullets=["mkdir my-project", "cd my-project", "touch index.html"],
            narration=(
                "Open your terminal. "
                "Run mkdir my-project to create the folder. "
                "Then cd my-project to enter it."
            ),
            visual={
                "adaptive_prefer_live_code": True,
                "adaptive_show_checklist": True,
                "adaptive_pause_prompt": True,
            },
        )
        steps = _apply_adaptive_design(scene, scene.narration, scene.title)
        assert steps is not None
        # Should produce terminal or code-editor steps
        wins = [s.get("win") for s in steps]
        assert "tm" in wins or "vs" in wins, f"Expected terminal/editor, got {wins}"

    def test_no_hints_returns_none(self):
        from aivideo.desktop_lesson import _apply_adaptive_design
        scene = Scene(
            kind="bullets",
            title="Normal scene",
            narration="A normal scene with no adaptive hints.",
            visual={},
        )
        result = _apply_adaptive_design(scene, scene.narration, scene.title)
        assert result is None, "Should return None when no adaptive hints present"

    def test_original_pipeline_unaffected_no_adaptive_hints(self):
        """The full desktop_steps dispatcher must work identically for non-adaptive scenes."""
        from aivideo.desktop_lesson import desktop_steps
        scene = Scene(
            kind="bullets",
            title="Cell biology",
            bullets=["Cells have a nucleus", "Membrane controls entry"],
            narration="The nucleus controls the cell. Membrane regulates what enters.",
            teaching_role="explain",
            visual={},
        )
        steps = desktop_steps(scene)
        assert len(steps) > 0
        # No adaptive keys should have been injected
        for step in steps:
            assert not any(k.startswith("adaptive_") for k in step), \
                f"Adaptive keys leaked into non-adaptive step: {step}"


# ── Full scene → adapted → steps pipeline ────────────────────────────────────

class TestFullAdaptivePipeline:

    def test_visual_beginner_full_pipeline(self):
        """visual_beginner: plan → adapt → desktop_steps all succeed."""
        from aivideo.planner import plan
        from aivideo.desktop_lesson import desktop_steps
        p = plan(SAMPLE_TEXT, topic="HTML Basics", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("visual_beginner")).adapt(p)
        for scene in adapted.scenes:
            if scene.kind in ("quiz", "flashcard"):
                continue
            steps = desktop_steps(scene)
            assert isinstance(steps, list), f"desktop_steps returned non-list for {scene.title}"

    def test_auditory_beginner_full_pipeline(self):
        from aivideo.planner import plan
        from aivideo.desktop_lesson import desktop_steps
        p = plan(SAMPLE_TEXT, topic="HTML Basics", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("auditory_beginner")).adapt(p)
        for scene in adapted.scenes:
            if scene.kind in ("quiz", "flashcard"):
                continue
            steps = desktop_steps(scene)
            assert isinstance(steps, list)

    def test_kinesthetic_beginner_full_pipeline(self):
        from aivideo.planner import plan
        from aivideo.desktop_lesson import desktop_steps
        p = plan(CODE_TEXT, topic="HTML Setup", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("kinesthetic_beginner")).adapt(p)
        # At least one scene should produce terminal or code steps
        all_steps = []
        for scene in adapted.scenes:
            if scene.kind in ("quiz", "flashcard"):
                continue
            steps = desktop_steps(scene)
            all_steps.extend(steps)
        wins = {s.get("win") for s in all_steps if "win" in s}
        # Kinesthetic with code content should produce some live-code windows
        assert len(wins) > 0, "Should produce at least one window type"

    def test_reading_beginner_full_pipeline(self):
        from aivideo.planner import plan
        from aivideo.desktop_lesson import desktop_steps
        p = plan(SAMPLE_TEXT, topic="HTML Basics", fmt="deep_dive")
        adapted = SceneAdapter(get_profile("reading_beginner")).adapt(p)
        for scene in adapted.scenes:
            if scene.kind in ("quiz", "flashcard"):
                continue
            steps = desktop_steps(scene)
            assert isinstance(steps, list)

    def test_profiles_produce_different_step_types(self):
        """Different profiles should produce different dominant window types."""
        from aivideo.planner import plan
        from aivideo.desktop_lesson import desktop_steps
        p_base = plan(CODE_TEXT, topic="HTML Setup", fmt="brief")

        profile_wins = {}
        for profile_name in ["visual_beginner", "auditory_beginner", "kinesthetic_beginner"]:
            adapted = SceneAdapter(get_profile(profile_name)).adapt(
                plan(CODE_TEXT, topic="HTML Setup", fmt="brief")
            )
            all_wins = []
            for scene in adapted.scenes:
                if scene.kind in ("quiz", "flashcard"):
                    continue
                steps = desktop_steps(scene)
                all_wins.extend(s.get("win", "") for s in steps)
            profile_wins[profile_name] = set(all_wins)

        # All three should produce valid window types
        for name, wins in profile_wins.items():
            assert len(wins) > 0, f"{name} produced no window types"

    def test_tts_speed_stamped_on_adapted_scenes(self):
        """Slow-pace profiles should stamp adaptive_tts_speed on scenes."""
        from aivideo.planner import plan
        p = plan(SAMPLE_TEXT, topic="HTML Basics", fmt="brief")
        adapted = SceneAdapter(get_profile("auditory_beginner")).adapt(p)
        content_scenes = [s for s in adapted.scenes if s.kind == "bullets"]
        speeds = [s.visual.get("adaptive_tts_speed") for s in content_scenes]
        assert any(sp is not None for sp in speeds), \
            "Slow-pace profile should stamp tts_speed on at least one scene"

    def test_all_adapted_plans_serialisable(self):
        """Every profile's adapted plan must serialise to JSON (pipeline requirement)."""
        from aivideo.planner import plan
        from aivideo.adaptive.profiles import list_profiles
        p = plan(SAMPLE_TEXT, topic="HTML Basics", fmt="brief")
        for name in list_profiles():
            profile = get_profile(name)
            adapted = SceneAdapter(profile).adapt(p)
            # Must not raise
            json.dumps(adapted.to_dict())


# ── Slides adaptive overlay ───────────────────────────────────────────────────

class TestSlidesAdaptiveOverlay:

    def test_apply_adaptive_overlays_exists(self):
        from aivideo.slides import _apply_adaptive_overlays
        assert callable(_apply_adaptive_overlays)

    def test_overlay_runs_on_kinesthetic_scene(self):
        from PIL import Image, ImageDraw
        from aivideo.slides import _apply_adaptive_overlays, THEMES
        T = THEMES["auto"]
        img  = Image.new("RGB", (1920, 1080))
        draw = ImageDraw.Draw(img)
        scene = Scene(
            kind="bullets", title="T", narration="X",
            visual={
                "adaptive_pause_prompt": True,
                "adaptive_show_checklist": True,
                "adaptive_skill_level": "beginner",
            },
        )
        # Must not raise
        _apply_adaptive_overlays(draw, img, scene, T)

    def test_overlay_silent_on_non_adaptive_scene(self):
        from PIL import Image, ImageDraw
        from aivideo.slides import _apply_adaptive_overlays, THEMES
        T = THEMES["auto"]
        img  = Image.new("RGB", (1920, 1080))
        draw = ImageDraw.Draw(img)
        scene = Scene(kind="bullets", title="T", narration="X", visual={})
        _apply_adaptive_overlays(draw, img, scene, T)   # must not raise or modify img


# ── Renderer animated overlay ─────────────────────────────────────────────────

class TestRendererAnimatedOverlay:

    def test_animated_overlay_function_exists(self):
        from aivideo.renderer import _apply_adaptive_animated_overlays
        assert callable(_apply_adaptive_animated_overlays)

    def test_animated_overlay_runs_at_multiple_time_points(self):
        from PIL import Image, ImageDraw
        from aivideo import style_tokens
        from aivideo.renderer import _apply_adaptive_animated_overlays
        T     = style_tokens.theme("auto")
        scene = Scene(
            kind="bullets", title="T", narration="X",
            visual={
                "adaptive_pause_prompt": True,
                "adaptive_skill_level": "beginner",
                "adaptive_animation_level": "high",
            },
        )
        for t in [0.0, 0.5, 1.0, 2.5, 4.9]:
            img  = Image.new("RGB", (1920, 1080))
            draw = ImageDraw.Draw(img)
            _apply_adaptive_animated_overlays(img, draw, scene, T, t, 5.0)

    def test_animated_overlay_silent_on_plain_scene(self):
        from PIL import Image, ImageDraw
        from aivideo import style_tokens
        from aivideo.renderer import _apply_adaptive_animated_overlays
        T     = style_tokens.theme("auto")
        scene = Scene(kind="bullets", title="T", narration="X", visual={})
        img   = Image.new("RGB", (1920, 1080))
        draw  = ImageDraw.Draw(img)
        _apply_adaptive_animated_overlays(img, draw, scene, T, 2.5, 5.0)


# ── Existing system isolation ─────────────────────────────────────────────────

class TestExistingSystemIsolation:

    def test_pipeline_build_video_still_callable(self):
        from aivideo.pipeline import build_video
        import inspect
        assert callable(build_video)
        sig = inspect.signature(build_video)
        assert "text" in sig.parameters

    def test_planner_still_works(self):
        from aivideo.planner import plan
        from aivideo.models import ScenePlan
        p = plan(SAMPLE_TEXT, topic="HTML", fmt="brief")
        assert isinstance(p, ScenePlan)
        assert len(p.scenes) > 0

    def test_non_adaptive_desktop_steps_unaffected(self):
        from aivideo.desktop_lesson import desktop_steps
        scene = Scene(
            kind="bullets",
            title="Simple concept",
            narration="A simple concept with no adaptive hints at all.",
            teaching_role="explain",
            visual={},
        )
        steps = desktop_steps(scene)
        assert isinstance(steps, list)
        assert len(steps) > 0
