from aivideo.models import Scene, ScenePlan
from aivideo.source_design_bridge import (
    apply_source_designs, audit_visual_narration_alignment,
    enforce_source_beat_scope, player_for, source_scene_for_scene, source_scene_url,
    source_catalog,
)


def test_v41_explicit_scene_is_native_only_when_authored(tmp_path, monkeypatch):
    source = tmp_path / "scene_visuals_v41.html"
    source.write_text(
        "<script>const SC=[];SC.push({id:'L001-S01',name:'Title',apps:[],"
        "say:'Welcome to the lesson.',html:''});</script>",
        encoding="utf-8",
    )
    monkeypatch.setenv("AIVIDEO_V41_SOURCE", str(source))
    player_for.cache_clear()
    plan = ScenePlan("L001", [Scene(
        "teaching", "Title", narration="Welcome", visual={"source_scene_id": "L001-S01"}
    )])
    report = apply_source_designs(plan, "L001", native=True)
    assert report["matched"][0]["native"] is True
    assert plan.scenes[0].visual["source_design_native"] is True
    assert source_scene_url(plan.scenes[0]) == str(source.resolve())
    player_for.cache_clear()


def test_registered_v118_replaces_v68_and_maps_full_runtime_coverage():
    import aivideo.source_design_bridge as bridge
    bridge.source_catalog.cache_clear()
    rows = bridge.source_catalog(prefer_runtime=True)
    scenes = rows["v68"]
    assert len(scenes) == 482
    assert {item.lesson_id for item in scenes} == {f"L{i:03d}" for i in range(1, 86)}
    assert bridge.source_scene_for("L085", "L085-S04", prefer_runtime=True).path.endswith(
        "scene_visuals_v118.html")
    source = next(item for item in scenes if item.lesson_id == "L085")
    plan = ScenePlan("L085", [Scene("teaching", source.title, narration=source.narration,
                                     visual={"source_scene_id": source.scene_id})])
    report = bridge.apply_source_designs(plan, "L085", native=True,
                                         prefer_runtime=True, visual_detail="detailed")
    assert report["player"] == "v118"
    assert report["matched"][0]["player"] == "v118"
    assert plan.scenes[0].visual["source_design"]["library_version"] == "v118"


def test_basic_general_routes_any_matching_scene_role():
    import aivideo.source_design_bridge as bridge

    assert bridge._source_players(visual_detail="basic", reusable=False)[0] == "general_basic_v26"
    assert bridge._source_players(visual_detail="basic", reusable=True)[0] == "general_basic_v26"


def test_basic_nonreusable_scene_uses_matching_basic_general_source(monkeypatch, tmp_path):
    import aivideo.source_design_bridge as bridge

    path = str(tmp_path / "general_basic.html")
    row = bridge.SourceScene(
        "L019", "L019-S08", "Run git remote add origin", "Add the remote.",
        "general_basic_v26", path,
    )
    catalog = {
        "v68": (), "v41": (), "general_subject_v26": (),
        "general_basic_v26": (row,), "general_v26.1": (),
    }
    monkeypatch.setattr(bridge, "source_catalog", lambda prefer_runtime=False: catalog)
    monkeypatch.setattr(bridge, "source_element_catalog", lambda source_path: {"ids": [], "classes": []})
    scene = Scene(
        "teaching", "Run git remote add origin", narration="Add the remote.",
        visual={"reusable_scene": False, "source_scene_id": "L019-S08"},
    )
    plan = ScenePlan("L019", [scene])

    report = bridge.apply_source_designs(
        plan, "L019", native=True, visual_detail="basic",
    )

    assert report["matched"][0]["player"] == "general_basic_v26"
    assert scene.visual["source_design"]["scene_id"] == "L019-S08"


def test_explicit_v28_basic_template_beats_general_basic_source(monkeypatch, tmp_path):
    import aivideo.source_design_bridge as bridge

    path = str(tmp_path / "general_basic.html")
    row = bridge.SourceScene(
        "L019", "L019-S16", "Debug the deployment", "Compare the evidence.",
        "general_basic_v26", path,
    )
    catalog = {
        "v68": (), "v41": (), "general_subject_v26": (),
        "general_basic_v26": (row,), "general_v26.1": (),
    }
    monkeypatch.setattr(bridge, "source_catalog", lambda prefer_runtime=False: catalog)
    scene = Scene(
        "teaching", "Debug the deployment", narration="Compare the evidence.",
        visual={"source_scene_id": "L019-S16", "template_id": "lv-dbg"},
    )
    plan = ScenePlan("L019", [scene])

    report = bridge.apply_source_designs(
        plan, "L019", native=True, visual_detail="basic",
    )

    assert report["matched"] == []
    assert report["v28_routes"] == [{
        "scene": 1, "title": "Debug the deployment", "template_id": "lv-dbg",
        "reason": "explicit_basic_v28_template",
    }]
    assert scene.visual["source_layer"] == "v28"


def test_v118_authored_slot_uses_v28_in_basic_and_v118_in_detailed(monkeypatch, tmp_path):
    import aivideo.source_design_bridge as bridge

    general = str(tmp_path / "general_basic.html")
    authored = str(tmp_path / "scene_visuals_v118.html")
    basic_row = bridge.SourceScene(
        "L019", "L019-S05", "push/pull", "Move commits between repositories.",
        "general_basic_v26", general,
    )
    detailed_row = bridge.SourceScene(
        "L019", "L019-S05", "push/pull", "Move commits between repositories.",
        "v68", authored,
    )
    subject_row = bridge.SourceScene(
        "L019", "L019-S08", "Remote setup", "Add the remote.",
        "general_subject_v26", general,
    )
    catalog = {
        "v68": (detailed_row,), "v41": (),
        "general_subject_v26": (subject_row,),
        "general_basic_v26": (basic_row,), "general_v26.1": (),
    }
    monkeypatch.setattr(bridge, "source_catalog", lambda prefer_runtime=False: catalog)
    monkeypatch.setattr(bridge, "source_element_catalog", lambda source_path: {"ids": [], "classes": []})

    basic_scene = Scene(
        "teaching", "push/pull", narration="Move commits between repositories.",
        visual={"source_scene_id": "L019-S05", "reusable_scene": False},
    )
    basic_report = bridge.apply_source_designs(
        ScenePlan("L019", [basic_scene]), "L019", native=True,
        visual_detail="basic",
    )
    assert basic_report["matched"] == []
    assert basic_report["v28_routes"][0]["source_scene_id"] == "L019-S05"

    detailed_scene = Scene(
        "teaching", "push/pull", narration="Move commits between repositories.",
        visual={"source_scene_id": "L019-S05", "reusable_scene": False},
    )
    detailed_report = bridge.apply_source_designs(
        ScenePlan("L019", [detailed_scene]), "L019", native=True,
        visual_detail="detailed",
    )
    assert detailed_report["matched"][0]["player"] == "v118"


def test_detailed_reusable_roles_never_select_lesson_specific_v118():
    import aivideo.source_design_bridge as bridge

    assert bridge._source_players(visual_detail="detailed", reusable=True) == (
        "general_subject_v26", "general_basic_v26", "general_v26.1"
    )


def test_general_source_is_a_suggestion_not_a_silent_replacement(tmp_path, monkeypatch):
    import aivideo.source_design_bridge as bridge

    source = tmp_path / "general_scenes_v26.1.html"
    source.write_text(
        '<script>const DATA=[{"id":"L021-S09","L":21,"title":"Step one",'
        '"say":"Use let and const."}];</script>',
        encoding="utf-8",
    )
    monkeypatch.setenv("AIVIDEO_GENERAL_SOURCE", str(source))
    monkeypatch.setenv("AIVIDEO_V41_SOURCE", str(tmp_path / "no-custom-player.html"))
    monkeypatch.setattr(bridge, "_custom_design_sources", lambda: [])
    source_catalog.cache_clear()
    player_for.cache_clear()
    plan = ScenePlan("L021", [Scene(
        "teaching", "Use let and const", narration="Use let and const.",
        teaching_role="orientation",
        visual={"reusable_scene": True, "visual_route": "source_native",
                "source_design": {"scene_id": "L021-S99", "player": "v68",
                                  "source_path": str(tmp_path / "stale.html")},
                "presentation_contract": {"source_layer": "v68"}},
    )])

    report = apply_source_designs(plan, "L021", native=False)

    assert report["available"] is True
    assert report["suggestions"][0]["scene_id"] == "L021-S09"
    assert "source_design" not in plan.scenes[0].visual
    assert plan.scenes[0].visual["presentation_contract"]["source_layer"] == "v28"
    assert "source_scene_id" not in plan.scenes[0].visual["presentation_contract"]
    assert "visual_route" not in plan.scenes[0].visual
    assert report["fallback"][0]["reason"].startswith("No explicit")
    source_catalog.cache_clear()
    player_for.cache_clear()


def test_native_precedence_uses_general_for_uncovered_slot(tmp_path, monkeypatch):
    import aivideo.source_design_bridge as bridge

    v41 = tmp_path / "scene_visuals_v41.html"
    v41.write_text(
        "<script>const SC=[];SC.push({id:'L001-S01',name:'Opening',apps:[],"
        "say:'Custom opening',html:''});</script>",
        encoding="utf-8",
    )
    general = tmp_path / "general_scenes_v26.1.html"
    general.write_text(
        '<script>const DATA=[{"id":"L001-S02","L":1,"title":"General concept",'
        '"say":"Reusable explanation."}];</script>',
        encoding="utf-8",
    )
    monkeypatch.setenv("AIVIDEO_V41_SOURCE", str(v41))
    monkeypatch.setenv("AIVIDEO_GENERAL_SOURCE", str(general))
    monkeypatch.setattr(bridge, "_custom_design_sources", lambda: [])
    source_catalog.cache_clear()
    player_for.cache_clear()
    plan = ScenePlan("L001", [Scene(
        "teaching", "General concept", narration="Reusable explanation.",
        teaching_role="orientation", visual={"reusable_scene": True},
    )])

    report = apply_source_designs(plan, "L001", native=True)

    assert report["matched"][0]["player"] == "general_v26.1"
    assert plan.scenes[0].visual["source_design"]["scene_id"] == "L001-S02"
    source_catalog.cache_clear()
    player_for.cache_clear()


def test_exact_title_uses_v41_before_general(tmp_path, monkeypatch):
    v41 = tmp_path / "scene_visuals_v41.html"
    v41.write_text(
        "<script>const SC=[];SC.push({id:'L001-S09',name:'Create the project files',apps:[],"
        "say:'Custom scene',html:''});</script>",
        encoding="utf-8",
    )
    general = tmp_path / "general_scenes_v26.1.html"
    general.write_text(
        '<script>const DATA=[{"id":"L001-S09","L":1,"title":"Create the project files",'
        '"say":"Reusable scene"}];</script>',
        encoding="utf-8",
    )
    monkeypatch.setenv("AIVIDEO_V41_SOURCE", str(v41))
    monkeypatch.setenv("AIVIDEO_GENERAL_SOURCE", str(general))
    source_catalog.cache_clear()
    player_for.cache_clear()

    scene = Scene("teaching", "Create the project files", narration="Custom scene")

    resolved = source_scene_for_scene(scene, "L001")

    assert resolved is not None
    assert resolved.scene_id == "L001-S09"
    assert resolved.player == "v41"
    source_catalog.cache_clear()
    player_for.cache_clear()


def test_normalized_title_matches_supplied_browser_server_scene(tmp_path, monkeypatch):
    source = tmp_path / "scene_visuals_v41.html"
    source.write_text(
        "<script>const SC=[];SC.push({id:'L001-S04',name:'Browser and server',"
        "apps:['browser'],say:'The browser requests a page from the server.',html:''});</script>",
        encoding="utf-8",
    )
    monkeypatch.setenv("AIVIDEO_V41_SOURCE", str(source))
    source_catalog.cache_clear()
    player_for.cache_clear()
    scene = Scene(
        "teaching",
        "browser/server mental model",
        narration="The browser requests a page from the server.",
    )

    resolved = source_scene_for_scene(scene, "L001")

    assert resolved is not None
    assert resolved.scene_id == "L001-S04"
    assert resolved.player == "v41"
    source_catalog.cache_clear()
    player_for.cache_clear()


def test_native_title_expansion_matches_one_specific_scene_only(monkeypatch, tmp_path):
    import aivideo.source_design_bridge as bridge
    source = str(tmp_path / "scene_visuals_v118.html")
    row = bridge.SourceScene(
        "L002", "L002-S13", "Same words, different structure",
        "Compare the same words in two different HTML structures.", "v68", source,
    )
    catalog = {
        "v68": (row,), "v41": (), "general_subject_v26": (),
        "general_basic_v26": (), "general_v26.1": (),
    }
    monkeypatch.setattr(bridge, "source_catalog", lambda prefer_runtime=False: catalog)
    scene = Scene("teaching", "Same words, different HTML structure")

    assert bridge.source_scene_for_scene(scene, "L002") is None
    resolved = bridge.source_scene_for_scene(
        scene, "L002", allow_semantic_title=True,
    )
    assert resolved is row


def test_native_complete_library_routes_reworded_scenes_by_position(tmp_path, monkeypatch):
    import aivideo.source_design_bridge as bridge
    from aivideo.source_design_bridge import SourceScene
    v68 = str(tmp_path / "scene_visuals_v68.html")
    general = str(tmp_path / "general_subject_v26.html")
    sources = {
        "v68": tuple(SourceScene("L001", f"L001-S{i:02d}", f"Original {i}",
                                 f"Original narration {i}", "v68", v68)
                     for i in range(1, 5)),
        "general_subject_v26": (
            SourceScene("L001", "L001-S01", "Reusable opening", "Welcome.",
                        "general_subject_v26", general),
            SourceScene("L001", "L001-S03", "Reusable close", "Goodbye.",
                        "general_subject_v26", general),
        ),
        "general_basic_v26": (), "general_v26.1": (), "v41": (),
    }
    monkeypatch.setattr(bridge, "source_catalog", lambda prefer_runtime=False: sources)
    monkeypatch.setattr(bridge, "source_element_catalog", lambda path: {"ids": [], "classes": []})
    player_for.cache_clear()
    plan = ScenePlan("L001", [
        Scene("title", "Reworded welcome", teaching_role="title"),
        Scene("teaching", "Reworded concept", teaching_role="explanation"),
        Scene("summary", "Reworded close", teaching_role="summary"),
        Scene("teaching", "Final concept", teaching_role="explanation"),
    ])

    report = apply_source_designs(plan, "L001", native=True)

    assert [row["scene_id"] for row in report["matched"]] == [
        "L001-S01", "L001-S02", "L001-S03", "L001-S04"
    ]
    assert [row["player"] for row in report["matched"]] == [
        "general_subject_v26", "v68", "general_subject_v26", "v68"
    ]
    assert report["fallback"] == []
    player_for.cache_clear()


def test_native_scene_with_overlong_narration_keeps_source_design_and_scales_timing():
    scene = Scene(
        "teaching", "Explain the page structure",
        narration="The html element contains the head and body. " * 12,
        visual={
            "source_design_native": True,
            "source_design": {
                "scene_id": "L001-S04", "player": "v68",
                "source_narration": "The html element contains the head and body.",
                "source_narration_word_count": 8,
            },
            "presentation_contract": {"source_layer": "v68", "source_scene_id": "L001-S04"},
        },
    )
    plan = ScenePlan("L001", [scene])

    policy = enforce_source_beat_scope(plan)
    audit = audit_visual_narration_alignment(plan)

    assert policy["fallback_count"] == 0
    assert policy["retimed_count"] == 1
    assert policy["retimed"][0]["source_scene_id"] == "L001-S04"
    assert scene.visual["presentation_contract"]["source_layer"] == "v68"
    assert scene.visual["source_design_native"] is True
    assert scene.visual["source_design"]["scene_id"] == "L001-S04"
    from aivideo.adaptive_presentation import validate_presentation
    assert validate_presentation(plan)["passed"]
    assert audit["warning_count"] == 1
    assert audit["scenes"][0]["source_scene_id"] == "L001-S04"


def test_native_scene_with_matching_script_keeps_source_animation():
    speech = "The html element contains the head and body."
    scene = Scene(
        "teaching", "Explain the page structure", narration=speech,
        visual={"source_design_native": True, "source_design": {
            "scene_id": "L001-S04", "player": "v68", "source_narration": speech,
        }},
    )
    plan = ScenePlan("L001", [scene])

    policy = enforce_source_beat_scope(plan)

    assert policy["fallback_count"] == 0
    assert scene.visual["source_design_native"] is True
