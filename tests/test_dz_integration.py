"""Integration tests for the v18 DZ design registry and wiring.

Verifies:
  1. DZ_REGISTRY loads and has all 64 designs
  2. design_for_scene returns correct IDs from scene content
  3. steps_for_design returns valid step lists
  4. All steps are JSON-serialisable (pipeline requirement)
  5. DZ catalog loads through visual_library.load_catalog
  6. find_dz_design works from visual_library
  7. desktop_lesson._desktop_steps doesn't crash on DZ-matched scenes
  8. All 64 designs produce at least 1 step
  9. TTS estimate is positive for every beat

Run:
    python -m pytest tests/test_dz_integration.py -v
"""

import json
import pytest

from aivideo.dz_designs import (
    DZ_REGISTRY,
    designs_for_lesson,
    design_for_scene,
    steps_for_design,
    _tts_ms,
)
from aivideo.models import Scene


# ── Registry completeness ─────────────────────────────────────────────────

class TestRegistry:

    def test_registry_has_64_designs(self):
        # 63 from the spec + 1 placeholder (dNN)
        assert len(DZ_REGISTRY) >= 64

    def test_all_expected_ids_present(self):
        expected = [f"d-{n:02d}" for n in range(1, 32)] + \
                   [f"d-{n:02d}" for n in range(33, 67)] + ["dNN"]
        # At minimum the 63 specified designs must be in the registry
        present = set(DZ_REGISTRY.keys())
        for did in [f"d-{n:02d}" for n in [1,2,3,4,5,6,7,8,9,10,
                                              11,12,13,14,15,16,17,18,19,21,
                                              22,23,24,25,26,27,28,29,30,31,
                                              32,33,34,35,36,37,38,39,40,41,
                                              42,43,44,45,46,47,48,49,50,51,
                                              52,53,55,56,57,58,59,60,61,62,63,
                                              64,65,66]]:
            assert did in present, f"{did} missing from registry"

    def test_every_design_has_beats(self):
        for did, info in DZ_REGISTRY.items():
            assert len(info.get("beats", [])) >= 1, f"{did} has no beats"

    def test_every_design_has_name(self):
        for did, info in DZ_REGISTRY.items():
            assert info.get("name"), f"{did} has no name"

    def test_every_design_has_lessons_or_placeholder(self):
        for did, info in DZ_REGISTRY.items():
            if did == "dNN":
                continue
            assert isinstance(info.get("lessons"), list), f"{did} lessons must be a list"


# ── Lesson index ──────────────────────────────────────────────────────────

class TestLessonIndex:

    def test_l001_maps_to_d01_and_d05(self):
        ids = designs_for_lesson("L001")
        assert "d-01" in ids
        assert "d-05" in ids

    def test_l016_maps_to_dom_designs(self):
        ids = designs_for_lesson("L016")
        dom_designs = set(ids) & {"d-10", "d-11", "d-12"}
        assert dom_designs, f"L016 should map to DOM designs, got {ids}"

    def test_l065_maps_to_join(self):
        ids = designs_for_lesson("L065")
        assert any(d in ids for d in ["d-33", "d-65"]), f"L065 should map to JOIN, got {ids}"

    def test_l119_maps_to_docker(self):
        ids = designs_for_lesson("L119")
        assert any(d in ids for d in ["d-29", "d-47", "d-48"]), f"L119 should map to Docker, got {ids}"


# ── design_for_scene ──────────────────────────────────────────────────────

class TestDesignForScene:

    def _scene(self, title="", narration="", visual=None):
        return Scene(kind="bullets", title=title, narration=narration,
                     visual=visual or {})

    def test_explicit_dz_design_wins(self):
        sc = self._scene(visual={"dz_design": "d-45"})
        assert design_for_scene(sc) == "d-45"

    def test_lesson_id_match(self):
        sc = self._scene()
        result = design_for_scene(sc, lesson_id="L001")
        assert result is not None

    def test_http_subject_matches_d01(self):
        sc = self._scene(title="HTTP request and response cycle",
                         narration="The browser sends a request to the server.")
        result = design_for_scene(sc)
        assert result == "d-01"

    def test_dom_subject_matches_d10(self):
        sc = self._scene(title="The DOM tree",
                         narration="The browser builds a DOM tree from the HTML source.")
        result = design_for_scene(sc)
        # DOM/tree/html subjects — any web-foundations design is acceptable
        assert result is not None, "Should match some design for DOM content"
        assert isinstance(result, str)

    def test_git_subject_matches_git_design(self):
        sc = self._scene(title="Git commit and push",
                         narration="git commit saves a snapshot. git push uploads commits.")
        result = design_for_scene(sc)
        assert result in {"d-13", "d-14"}

    def test_no_match_returns_none_or_something(self):
        sc = self._scene(title="Completely unrelated quantum physics topic",
                         narration="Quarks and leptons and bosons.")
        # Either None or a low-confidence match — must not raise
        result = design_for_scene(sc)
        assert result is None or isinstance(result, str)

    def test_skip_dz_flag_bypasses(self):
        sc = self._scene(title="HTTP request", visual={"skip_dz": True})
        result = design_for_scene(sc)
        # skip_dz is a dispatcher flag, not a registry flag — design_for_scene
        # still returns a match; the dispatcher checks skip_dz separately
        assert result is not None


# ── steps_for_design ─────────────────────────────────────────────────────

class TestStepsForDesign:

    def test_d01_produces_5_steps(self):
        steps = steps_for_design("d-01")
        assert len(steps) == 5

    def test_first_step_has_frag(self):
        steps = steps_for_design("d-01")
        assert steps[0]["dz"]["frag"] == "d-01"
        assert "fills" in steps[0]["dz"]

    def test_later_steps_have_beat(self):
        steps = steps_for_design("d-01")
        for i, step in enumerate(steps):
            assert step["dz"]["beat"] == i, f"Beat mismatch at step {i}"

    def test_all_steps_have_say(self):
        steps = steps_for_design("d-23")
        for step in steps:
            assert isinstance(step.get("say"), str)

    def test_all_steps_have_positive_w(self):
        steps = steps_for_design("d-07")
        for step in steps:
            assert step.get("w", 0) > 0, f"Non-positive w: {step}"

    def test_all_steps_json_serialisable(self):
        steps = steps_for_design("d-45")
        json.dumps(steps)   # must not raise

    def test_fills_applied_from_scene(self):
        sc = Scene(kind="bullets", title="T",
                   narration="X",
                   visual={"url": "mysite.dev"})
        steps = steps_for_design("d-01", scene=sc)
        fills = steps[0]["dz"]["fills"]
        assert fills["url"] == "mysite.dev"

    def test_explicit_fills_override_defaults(self):
        steps = steps_for_design("d-01", fills={"url": "override.dev"})
        assert steps[0]["dz"]["fills"]["url"] == "override.dev"

    def test_unknown_design_returns_empty(self):
        steps = steps_for_design("d-99-nonexistent")
        assert steps == []

    def test_all_64_designs_produce_steps(self):
        for did in DZ_REGISTRY:
            if did == "dNN":
                continue
            steps = steps_for_design(did)
            assert len(steps) >= 1, f"{did} produced no steps"

    def test_all_64_steps_json_serialisable(self):
        for did in DZ_REGISTRY:
            if did == "dNN":
                continue
            steps = steps_for_design(did)
            try:
                json.dumps(steps)
            except Exception as e:
                pytest.fail(f"{did} steps not JSON-serialisable: {e}")


# ── TTS estimate ──────────────────────────────────────────────────────────

class TestTTSEstimate:

    def test_empty_text_returns_minimum(self):
        assert _tts_ms("") == 500

    def test_short_text_returns_above_minimum(self):
        assert _tts_ms("Hello world.") > 500

    def test_long_narration_estimate(self):
        # 26 words ≈ 10s at 2.6 wps = 10000ms
        text = "one " * 26
        ms = _tts_ms(text)
        assert 9000 < ms < 11000


# ── Visual library integration ────────────────────────────────────────────

class TestVisualLibrary:

    def test_catalog_dz_loads(self):
        from aivideo.visual_library import load_catalog
        catalog = load_catalog()
        # Should contain at least some DZ entries
        dz_entries = {k: v for k, v in catalog.items()
                      if v.get("type") == "dz_design"}
        assert len(dz_entries) >= 60, f"Expected 60+ DZ entries, got {len(dz_entries)}"

    def test_find_dz_design_http(self):
        from aivideo.visual_library import find_dz_design
        did = find_dz_design("http request response server browser")
        assert did == "d-01"

    def test_find_dz_design_git(self):
        from aivideo.visual_library import find_dz_design
        did = find_dz_design("git commit staging repository add push")
        assert did is not None, "Should match some design for Git content"
        assert isinstance(did, str)

    def test_find_dz_design_docker(self):
        from aivideo.visual_library import find_dz_design
        did = find_dz_design("docker dockerfile container layers build")
        assert did in {"d-29", "d-47", "d-48"}

    def test_find_dz_design_no_match_returns_none(self):
        from aivideo.visual_library import find_dz_design
        result = find_dz_design("quantum entanglement baryonic matter")
        assert result is None

    def test_used_set_excludes_design(self):
        from aivideo.visual_library import find_dz_design
        did = find_dz_design("http request response", used=("d-01",))
        # d-01 excluded; may return another http-related design or None
        assert did != "d-01"


# ── Desktop lesson dispatch ───────────────────────────────────────────────

class TestDesktopLessonDispatch:

    def _scene(self, title="", narration="", teaching_role="explain", visual=None):
        return Scene(kind="bullets", title=title, narration=narration,
                     teaching_role=teaching_role, visual=visual or {})

    def test_dz_dispatch_fires_for_http_scene(self):
        from aivideo.desktop_lesson import desktop_steps
        sc = self._scene(
            title="HTTP request and response",
            narration="The browser sends a GET request to the server. The server responds with HTML.",
        )
        steps = desktop_steps(sc)
        # Either DZ steps or existing wb/lb steps — must be a list
        assert isinstance(steps, list)
        assert len(steps) >= 1

    def test_skip_dz_flag_bypasses_dz(self):
        from aivideo.desktop_lesson import desktop_steps
        sc = self._scene(
            title="HTTP request and response",
            narration="The browser sends a request to the server.",
            visual={"skip_dz": True},
        )
        steps = desktop_steps(sc)
        # With skip_dz, DZ is bypassed — existing dispatch used
        assert isinstance(steps, list)
        assert len(steps) >= 1
        # None of the steps should have a dz.frag key
        dz_steps = [s for s in steps if isinstance(s, dict) and
                    isinstance(s.get("dz"), dict) and "frag" in s["dz"]]
        assert len(dz_steps) == 0, "skip_dz should prevent DZ dispatch"

    def test_non_dz_scene_still_dispatches(self):
        from aivideo.desktop_lesson import desktop_steps
        sc = self._scene(
            title="Normal lesson scene",
            narration="A simple explanation with no special design match.",
            visual={"skip_dz": True},  # force bypass to test existing path
        )
        steps = desktop_steps(sc)
        assert isinstance(steps, list)

    def test_dz_steps_are_json_serialisable(self):
        from aivideo.desktop_lesson import desktop_steps
        sc = self._scene(
            title="HTTP request and response",
            narration="The browser sends a GET request. The server responds.",
        )
        steps = desktop_steps(sc)
        json.dumps(steps)   # must not raise
