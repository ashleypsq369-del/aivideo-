"""Regression checks for manuscript-first, learner-facing video scripts."""
import json
import re
from pathlib import Path

from aivideo.manuscript_scene_builder import build_full_scene_plan
from aivideo.adaptive.scene_adapter import SceneAdapter
from aivideo.adaptive.profiles import LearnerProfile
from aivideo.desktop_lesson import desktop_steps
from aivideo.desktop_stage import pack_lesson


ROOT = Path(__file__).resolve().parents[1]


def _lesson(lesson_id="L001"):
    return json.loads((ROOT / "curriculum" / "generated_lessons" / f"{lesson_id}.json")
                      .read_text(encoding="utf-8"))


def test_l001_keeps_authored_concepts_and_debug_example():
    plan = build_full_scene_plan(_lesson())
    titles = [s.title for s in plan.scenes]
    assert "Direct file or HTTP request?" in titles
    assert "Open the right folder in VS Code" in titles
    debug = next(s for s in plan.scenes if s.title == "Find a missing stylesheet request")
    assert "Network" in debug.narration
    assert "styles dot CSS" in debug.narration
    assert "successful request" in debug.narration


def test_authored_scripts_do_not_contain_production_meta_or_cutoff_fragments():
    fragment = re.compile(r"\b(?:re|beh|req|readi|every f)\.$", re.I)
    meta = re.compile(r"watch how|the demonstration should|suggested instructor|reference demonstration",
                      re.I)
    for path in sorted((ROOT / "curriculum" / "generated_lessons").glob("L*.json")):
        plan = build_full_scene_plan(json.loads(path.read_text(encoding="utf-8")))
        assert plan.scenes
        for scene in plan.scenes:
            assert scene.visual.get("_authored_scene"), f"{path.name}: {scene.title}"
            assert not fragment.search(scene.narration), f"{path.name}: {scene.title}"
            assert not meta.search(scene.narration), f"{path.name}: {scene.title}"


def test_adaptive_profiles_preserve_authored_voice():
    base = build_full_scene_plan(_lesson())
    authored = {scene.title: scene.narration for scene in base.scenes}
    for style in ("visual", "auditory", "kinesthetic", "reading_writing"):
        adapted = SceneAdapter(LearnerProfile(learning_style=style,
                                               skill_level="beginner")).adapt(base)
        for scene in adapted.scenes:
            assert scene.narration == authored[scene.title]


def test_renderer_beats_cover_the_full_authored_voice():
    for path in sorted((ROOT / "curriculum" / "generated_lessons").glob("L*.json")):
        plan = build_full_scene_plan(json.loads(path.read_text(encoding="utf-8")))
        for scene in plan.scenes:
            if not scene.visual.get("_authored_scene") or scene.kind == "title" \
                    or scene.visual.get("html_workshop"):
                continue
            spoken = " ".join(step.get("say", "") for step in
                              scene.visual.get("desktop_steps", []))
            for sentence in re.split(r"(?<=[.!?])\s+", scene.narration.strip()):
                if sentence:
                    assert sentence[:42].casefold() in spoken.casefold(), \
                        f"{path.name}: dropped beat in {scene.title!r}"


def test_all_authored_scenes_pass_native_pack_validation():
    """Every manuscript scene must serialize with an accepted card/window type."""
    for path in sorted((ROOT / "curriculum" / "generated_lessons").glob("L*.json")):
        plan = build_full_scene_plan(json.loads(path.read_text(encoding="utf-8")))
        for scene in plan.scenes:
            pack_lesson(scene, desktop_steps(scene), with_intro=False)


def test_polished_s6_payloads_are_materialized_as_editable_cards():
    plan = build_full_scene_plan(_lesson())
    recap = next(scene for scene in plan.scenes if scene.teaching_role == "recap")
    packed = pack_lesson(recap, desktop_steps(recap), with_intro=False)
    actions = [action for beat in packed["scenes"] for action in beat["s"]]
    assert actions
    assert all(not any(key in action for key in ("gp", "dbg", "kc", "recap", "how", "mis"))
               for action in actions)
    cards = [action["card"] for action in actions if action.get("card")]
    assert cards and all(card.get("s6_style") for card in cards)
    assert any("index.html" in row for card in cards for row in card["r"])


def test_catalogue_does_not_route_crud_resource_demo_to_sql_grid():
    plan = build_full_scene_plan(_lesson("L068"))
    scene = next(scene for scene in plan.scenes
                 if scene.title == "Worked example: resource design")
    steps = desktop_steps(scene)
    assert not any(step.get("dz", {}).get("frag") == "d-25" for step in steps)


def test_l002_has_one_combined_opening_hook():
    plan = build_full_scene_plan(_lesson("L002"))
    openings = [scene for scene in plan.scenes[:2] if scene.kind == "title"]
    assert len(openings) <= 1
    assert "nested inside another" in plan.scenes[0].narration


def test_every_lesson_starts_with_the_branded_intro_card():
    """The first preview must identify the lesson before any concept demo."""
    for path in sorted((ROOT / "curriculum" / "generated_lessons").glob("L*.json")):
        plan = build_full_scene_plan(json.loads(path.read_text(encoding="utf-8")))
        steps = desktop_steps(plan.scenes[0])
        assert steps, f"{path.name}: opening scene has no render steps"
        assert steps[0].get("hero", {}).get("c") == "intro-course", \
            f"{path.name}: opening routed to {steps[0].get('hero', {}).get('c')!r}"


def test_opening_includes_a_second_objective_hero_without_saying_the_heading():
    plan = build_full_scene_plan(_lesson())
    steps = desktop_steps(plan.scenes[0])
    assert steps[1].get("hero", {}).get("c") == "intro-today"
    objectives = plan.scenes[0].visual["objectives_slide"]["objectives"]
    assert len(objectives) >= 3
    assert "learning objectives" not in plan.scenes[0].narration.casefold()
    spoken = steps[1]["say"].casefold()
    assert all(objective.rstrip(".").casefold() in spoken for objective in objectives)


def test_l001_authored_tools_are_not_collapsed_to_folder_tree_template():
    plan = build_full_scene_plan(_lesson())
    by_title = {scene.title: desktop_steps(scene) for scene in plan.scenes}
    assert any(step.get("hero", {}).get("c") == "dz des-vscode"
               for step in by_title["Open the right folder in VS Code"])
    for title in ("Match the editor to the terminal", "Create the project files",
                  "Check location and contents", "Verify a fresh project",
                  "Worked example: pwd and ls"):
        assert any(step.get("win") == "tm" for step in by_title[title]), title


def test_short_deployment_demo_explains_the_observable_check():
    plan = build_full_scene_plan(_lesson("L100"))
    scene = next(scene for scene in plan.scenes
                 if scene.title == "Worked example: deployment checks")
    assert "Build-time values are fixed" in scene.narration
    assert "smoke-test response" in scene.narration

