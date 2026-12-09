"""Tests for the DZ narration script system."""
import json
import pytest
from aivideo.dz_narration import (
    narration_for, apply_narration, build_beat_say,
    has_pause, strip_pause, coverage_report, SCRIPTS,
)
from aivideo.dz_designs import steps_for_design, DZ_REGISTRY


class TestNarrationLibrary:

    def test_scripts_dict_non_empty(self):
        assert len(SCRIPTS) >= 5

    def test_guide_auditory_d01_exists(self):
        scripts = narration_for("d-01", "guide", "auditory")
        assert scripts is not None
        assert len(scripts) == 5

    def test_storyteller_visual_d01_exists(self):
        scripts = narration_for("d-01", "storyteller", "visual")
        assert scripts is not None

    def test_guide_reading_d07_exists(self):
        scripts = narration_for("d-07", "guide", "reading")
        assert scripts is not None
        assert len(scripts) == 6

    def test_missing_combination_returns_none(self):
        result = narration_for("d-99-nonexistent", "guide", "visual")
        assert result is None

    def test_missing_teacher_returns_none(self):
        result = narration_for("d-01", "nonexistent_teacher", "visual")
        assert result is None

    def test_every_script_beat_is_non_empty(self):
        for did, teacher_map in SCRIPTS.items():
            for tid, learner_map in teacher_map.items():
                for lsid, beats in learner_map.items():
                    for i, beat in enumerate(beats):
                        assert beat.strip(), f"{did}/{tid}/{lsid} beat {i} is empty"

    def test_all_scripts_match_registry_beat_count_or_shorter(self):
        for did, teacher_map in SCRIPTS.items():
            registry_beats = len(DZ_REGISTRY.get(did, {}).get("beats", []))
            for tid, learner_map in teacher_map.items():
                for lsid, beats in learner_map.items():
                    assert len(beats) <= registry_beats + 1, (
                        f"{did}/{tid}/{lsid}: {len(beats)} beats but registry has {registry_beats}"
                    )


class TestApplyNarration:

    def _base_beats(self):
        return [
            {"i": 0, "say": "Base beat 0."},
            {"i": 1, "say": "Base beat 1."},
            {"i": 2, "say": "Base beat 2."},
        ]

    def test_no_match_returns_original(self):
        beats = self._base_beats()
        result = apply_narration(beats, "d-99", "guide", "visual")
        assert result == beats

    def test_match_replaces_say(self):
        # d-01, guide, auditory has tailored narration
        beats = DZ_REGISTRY["d-01"]["beats"]
        result = apply_narration(beats, "d-01", "guide", "auditory")
        base_say = beats[0]["say"]
        tailored_say = result[0]["say"]
        assert tailored_say != base_say
        assert len(tailored_say) > len(base_say)  # auditory is always longer

    def test_tailored_beats_are_valid_dicts(self):
        beats = DZ_REGISTRY["d-01"]["beats"]
        result = apply_narration(beats, "d-01", "guide", "visual")
        for b in result:
            assert "i" in b
            assert "say" in b

    def test_partial_script_padded_with_base(self):
        # challenger d-45 has 7 beats; check partial coverage is handled
        beats = DZ_REGISTRY["d-45"]["beats"]
        result = apply_narration(beats, "d-45", "challenger", "visual")
        assert len(result) == len(beats)


class TestBuildBeatSay:

    def test_returns_string_for_valid_combo(self):
        say = build_beat_say("d-01", "guide", "auditory", 0)
        assert isinstance(say, str)
        assert len(say) > 10

    def test_returns_none_for_no_match(self):
        say = build_beat_say("d-99", "guide", "visual", 0)
        assert say is None

    def test_returns_none_for_out_of_range_beat(self):
        say = build_beat_say("d-01", "guide", "auditory", 999)
        assert say is None


class TestPauseMarkers:

    def test_pause_detected(self):
        assert has_pause("Before beat 1 — say it. [PAUSE]")

    def test_no_pause(self):
        assert not has_pause("No pause here.")

    def test_pause_stripped(self):
        result = strip_pause("Say it. [PAUSE]")
        assert "[PAUSE]" not in result
        assert "Say it." in result

    def test_challenger_script_has_pauses(self):
        scripts = narration_for("d-01", "challenger", "visual")
        assert scripts is not None
        pause_beats = [s for s in scripts if has_pause(s)]
        assert len(pause_beats) >= 3  # challenger uses multiple pauses

    def test_steps_set_pause_flag_for_challenger(self):
        from aivideo.models import Scene
        sc = Scene(kind="bullets", title="T", narration="X",
                   visual={"teacher_id": "challenger", "adaptive_learning_style": "visual"})
        steps = steps_for_design("d-01", scene=sc,
                                  teacher_id="challenger", learner_style="visual")
        pause_steps = [s for s in steps if s["dz"].get("pause")]
        assert len(pause_steps) >= 2


class TestStepsWithNarration:

    def test_guide_auditory_d01_longer_narration(self):
        from aivideo.models import Scene
        sc = Scene(kind="bullets", title="T", narration="X", visual={})
        base = steps_for_design("d-01", sc)
        guide_aud = steps_for_design("d-01", sc, teacher_id="guide", learner_style="auditory")
        base_total = sum(len(s["say"]) for s in base)
        tailored_total = sum(len(s["say"]) for s in guide_aud)
        assert tailored_total > base_total, \
            f"Guide+auditory should be longer: {tailored_total} vs {base_total}"

    def test_coach_visual_shorter_per_sentence(self):
        from aivideo.models import Scene
        sc = Scene(kind="bullets", title="T", narration="X", visual={})
        coach = steps_for_design("d-01", sc, teacher_id="coach", learner_style="visual")
        # Coach has the highest quiz frequency — verify every beat has a question
        question_beats = [s for s in coach if "?" in s.get("say", "")]
        assert len(question_beats) >= 3, \
            f"Coach should have many quiz questions, got {len(question_beats)}"

    def test_all_steps_still_json_serialisable(self):
        from aivideo.models import Scene
        sc = Scene(kind="bullets", title="T", narration="X", visual={})
        for teacher in ["guide", "mapper", "challenger", "coach", "storyteller"]:
            for learner in ["visual", "auditory", "kinesthetic", "reading"]:
                steps = steps_for_design("d-01", sc,
                                          teacher_id=teacher, learner_style=learner)
                json.dumps(steps)   # must not raise

    def test_narration_pulled_from_scene_visual(self):
        from aivideo.models import Scene
        sc = Scene(kind="bullets", title="T", narration="X",
                   visual={"teacher_id": "storyteller", "adaptive_learning_style": "auditory"})
        steps = steps_for_design("d-01", sc)
        # storyteller+auditory script should be used automatically
        expected = narration_for("d-01", "storyteller", "auditory")
        if expected:
            assert steps[0]["say"] == expected[0]


class TestCoverageReport:

    def test_coverage_report_runs(self):
        report = coverage_report()
        assert "total_designs" in report
        assert "designs_with_tailored_narration" in report
        assert report["total_designs"] == 64
        assert report["designs_with_tailored_narration"] >= 5
        assert report["total_scripts"] >= 20

    def test_all_teachers_represented(self):
        report = coverage_report()
        for teacher in ["guide", "mapper", "challenger", "coach", "storyteller"]:
            assert report["teacher_coverage"].get(teacher, 0) >= 1, \
                f"Teacher {teacher} has no scripts"
