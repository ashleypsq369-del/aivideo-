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


def _manuscript_pack_for_script_quality():
    return {
        "lesson_id": "L001",
        "title": "How the Web Works, VS Code, Files & Terminal",
        "course": "Web Development Foundations",
        "deliverable": "Create a local project folder with index.html, style.css and script.js; confirm the working directory and files from the terminal.",
        "learning_outcomes": [
            "Explain the purpose of browser/server mental model in plain technical language.",
            "Use VS Code interface correctly in a working example.",
        ],
        "teaching_script": {
            "part_a_opening": [],
            "part_b_concepts": [
                {
                    "name": "browser/server mental model",
                    "definition": "A data model defines the entities, fields, constraints and relationships the application must preserve.",
                    "instructor_prompt": "Where can you see browser/server mental model in the project?",
                },
                {
                    "name": "VS Code interface",
                    "definition": "VS Code is a code editor with a file sidebar, tabbed editing panes, and an integrated terminal.",
                    "instructor_prompt": "Where can you see VS Code interface in the project?",
                },
            ],
            "part_c_demo": {
                "language": "bash",
                "code": "mkdir codelaunch-site\ncd codelaunch-site\ntouch index.html style.css script.js\npwd\nls",
                "context": [
                    "Narrate intent before syntax: explain what you are changing.",
                    "The demonstration should stop after each meaningful step.",
                ],
            },
            "part_d_guided": [
                "Implement a smaller parallel version of the demonstrated behaviour using VS Code interface.",
            ],
            "part_e_debug": {
                "scenario": "The page appears to work, but the feature does not behave as expected. Do not allow random edits. Required debugging record:",
                "record_fields": ["Observed symptom", "Expected behaviour"],
            },
            "part_f_check": "Ask the learner to explain the relationship between the browser and the terminal.",
        },
        "common_errors": [],
        "knowledge_check": [
            {
                "question": "What does browser/server mental model mean in the context of this lesson?",
                "answer": "A data model defines the entities, fields, constraints and relationships the application must preserve.",
            },
        ],
        "independent_task": {
            "deliverable": "",
            "conditions": [],
        },
        "review_checklist": [],
        "starter_asset": "L001_starter/",
    }


def test_manuscript_script_is_learner_facing_and_not_truncated():
    plan = build_full_scene_plan(_manuscript_pack_for_script_quality())
    spoken = " ".join(scene.narration for scene in plan.scenes)
    assert len(plan.scenes) == 15  # 1 opening + 2 concepts + 6 demo + 1 guided + 3 debug + 2 recap
    assert "data model defines" not in spoken.casefold()
    assert "narrate intent before syntax" not in spoken.casefold()
    assert "the demonstration should" not in spoken.casefold()
    assert "required debugging record" not in spoken.casefold()
    assert "You should be able to point" not in spoken
    assert all(not scene.narration.rstrip().endswith(("paral", "cha", "decisi"))
               for scene in plan.scenes)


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


def test_specialized_definition_is_not_replaced_by_stale_source_copy():
    plan = build_full_scene_plan(_lesson("L005"))
    scene = next(scene for scene in plan.scenes if scene.title == "simple statements")
    spoken = " ".join(step.get("say", "") for step in desktop_steps(scene))
    assert "A JavaScript statement is an instruction" in spoken
    assert "State is data that changes over time" not in spoken


def test_generated_lesson_reference_hydrates_canonical_authored_scenes():
    plan = build_full_scene_plan(_lesson("L001"))
    assert len(plan.scenes) > 1
    assert all(scene.visual.get("lesson_id") == "L001" for scene in plan.scenes)
    assert any(scene.source_refs for scene in plan.scenes)


def test_l002_keeps_title_objectives_and_deliverable_as_separate_scenes():
    from aivideo.curriculum import lesson

    plan = build_full_scene_plan(lesson("L002")["manuscript_pack"])
    opening = plan.scenes[:3]
    assert [scene.title for scene in opening] == [
        "Page structure, elements, and nesting", "Learning objectives", "What you'll build"
    ]
    assert "Welcome to lesson 2" in opening[0].narration
    assert opening[0].narration.count("Welcome to lesson 2") == 1
    assert opening[0].narration.count("If this is new to you") == 1
    assert "By the end" in opening[1].narration
    assert "For the hands-on part" in opening[2].narration
    assert len(opening[1].visual["objectives_slide"]["objectives"]) >= 3


def test_l002_opening_uses_the_three_general_designs_in_both_visual_details():
    from aivideo.curriculum import lesson
    from aivideo.source_design_bridge import apply_source_designs, enforce_source_beat_scope

    for detail, expected_layer in (
        ("basic", "general_basic_v26"),
        ("detailed", "general_subject_v26"),
    ):
        plan = build_full_scene_plan(lesson("L002")["manuscript_pack"])
        apply_source_designs(plan, "L002", native=True, visual_detail=detail)
        enforce_source_beat_scope(plan)
        opening = plan.scenes[:3]
        assert [scene.visual["source_design"]["scene_id"] for scene in opening] == [
            "L002-S01", "L002-S02", "L002-S03"
        ]
        assert all(scene.visual["source_design"]["player"] == expected_layer
                   for scene in opening)
        assert all(scene.visual.get("source_design_native") for scene in opening)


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


def test_l002_opening_scene_does_not_absorb_objectives_or_deliverable():
    plan = build_full_scene_plan(_lesson("L002"))
    assert [scene.title for scene in plan.scenes[:3]] == [
        "Page structure, elements, and nesting", "Learning objectives", "What you'll build"
    ]
    assert "nested inside another" not in plan.scenes[0].narration
    assert "By the end" not in plan.scenes[0].narration
    assert any("nest" in scene.narration.casefold() for scene in plan.scenes[3:])


def _l002_manuscript_pack():
    """Prefer the real L002 manuscript pack used by lesson renders."""
    job_pack = ROOT / "output" / "jobs" / "859f6a8f1f" / "lesson_pack.json"
    if job_pack.is_file():
        return json.loads(job_pack.read_text(encoding="utf-8-sig"))
    # Minimal fallback with the five concept entries the builder expects.
    return {
        "lesson_id": "L002",
        "title": "HTML Structure, Elements & Nesting",
        "course": "Web Development Foundations",
        "deliverable": "Build a valid single-page HTML document with header, main, sections, headings and paragraphs.",
        "learning_outcomes": ["Explain DOCTYPE", "Use html/head/body", "Nest elements"],
        "teaching_script": {
            "part_a_opening": [],
            "part_b_concepts": [
                {"name": "DOCTYPE", "definition": "DOCTYPE selects standards mode before the page is drawn.", "instructor_prompt": ""},
                {"name": "html/head/body", "definition": "html contains head for the tab and body for the page.", "instructor_prompt": ""},
                {"name": "elements and tags", "definition": "An element has an opening tag, content, and a closing tag.", "instructor_prompt": ""},
                {"name": "semantic hierarchy", "definition": "Heading levels communicate structure, not just size.", "instructor_prompt": ""},
                {"name": "nesting", "definition": "Children belong between a parent's opening and closing tags.", "instructor_prompt": ""},
            ],
            "part_c_demo": {
                "language": "html",
                "code": "<!DOCTYPE html>\n<html><head><title>My Portfolio</title></head><body><header><h1>My Portfolio</h1></header><main><section><h2>About</h2><p>My first website.</p></section></main></body></html>",
                "context": [],
            },
            "part_d_guided": [],
            "part_e_debug": {"scenario": "A heading is outside its section.", "record_fields": ["Observed", "Expected"]},
            "part_f_check": "Explain nesting from the Elements tree.",
        },
        "common_errors": [],
        "knowledge_check": [],
        "independent_task": {"deliverable": "", "conditions": []},
        "review_checklist": [],
        "starter_asset": "L002_starter/",
    }


def test_l002_concept_scenes_have_unique_diagram_cues_and_natural_speech():
    plan = build_full_scene_plan(_l002_manuscript_pack())
    concepts = [scene for scene in plan.scenes if scene.title.startswith("Concept:")]
    assert len(concepts) >= 5

    diagram_lines = []
    for scene in concepts:
        match = re.search(
            r"(Keep the declaration in view|The editor shows head and body|"
            r"The editor highlights the paragraph tags|"
            r"The editor shows the headings in place|"
            r"The editor keeps the section pair in view)[^.]*\.",
            scene.narration,
        )
        assert match, f"{scene.title} is missing its concept-specific diagram cue"
        diagram_lines.append(match.group(0))
    assert len(set(diagram_lines)) == len(diagram_lines)

    spoken = " ".join(scene.narration for scene in plan.scenes)
    assert "index dot HTML" not in spoken
    assert "document dot compatMode" not in spoken
    assert re.search(r"\bh one\b", spoken) is None
    assert re.search(r"\bh two\b", spoken) is None
    assert "This diagram shows the same page as a parent-and-child tree" not in spoken
    assert "index.html" in spoken
    assert "document.compatMode" in spoken
    assert "an h1 heading" in spoken
    assert "an h2 heading" in spoken
    assert "Press Control S to save" in spoken


def test_every_lesson_starts_with_the_branded_intro_card():
    """The first preview must identify the lesson before any concept demo."""
    for path in sorted((ROOT / "curriculum" / "generated_lessons").glob("L*.json")):
        plan = build_full_scene_plan(json.loads(path.read_text(encoding="utf-8")))
        steps = desktop_steps(plan.scenes[0])
        assert steps, f"{path.name}: opening scene has no render steps"
        assert steps[0].get("hero", {}).get("c") == "intro-course", \
            f"{path.name}: opening routed to {steps[0].get('hero', {}).get('c')!r}"


def test_opening_objectives_have_their_own_scene_and_spoken_objective_beats():
    plan = build_full_scene_plan(_lesson())
    scene = next(item for item in plan.scenes if item.title == "Learning objectives")
    steps = desktop_steps(scene)
    assert steps[0].get("hero", {}).get("c") == "intro-today"
    objectives = scene.visual["objectives_slide"]["objectives"]
    assert len(objectives) >= 3
    assert "learning objectives" not in scene.narration.casefold()
    spoken = steps[0]["say"].casefold()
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

