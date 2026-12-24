from pathlib import Path

from aivideo.models import Scene, ScenePlan
from aivideo.source_design_bridge import source_catalog, source_scene_for_scene
from aivideo.teaching_treatment import resolve_treatment
from aivideo.visual_authoring import compile_scene_authoring


def test_public_treatments_have_small_stable_contract():
    quick = resolve_treatment("quick_text")
    assert quick.presentation == "text"
    assert quick.visual_detail == "basic"
    assert quick.allow_v41 is False

    animated_basic = resolve_treatment(
        "animated_explainer", visual_detail="basic", theme="light"
    )
    assert animated_basic.presentation == "animated"
    assert animated_basic.allow_v41 is False
    assert animated_basic.theme == "light"


def test_basic_mode_does_not_select_v41(tmp_path, monkeypatch):
    source = tmp_path / "scene_visuals_v41.html"
    source.write_text(
        "<script>const SC=[];SC.push({id:'L001-S04',name:'Browser and server',"
        "apps:[],say:'The browser requests a page from the server.',html:''});</script>",
        encoding="utf-8",
    )
    monkeypatch.setenv("AIVIDEO_V41_SOURCE", str(source))
    source_catalog.cache_clear()
    scene = Scene(
        "teaching", "Browser and server", narration="The browser requests a page."
    )
    assert source_scene_for_scene(
        scene, "L001", visual_detail="basic", allow_v41=False
    ) is None
    source_catalog.cache_clear()


def test_disabled_generated_authoring_leaves_v28_fallback(tmp_path):
    scene = Scene(
        "teaching", "Procedure", bullets=["Open the file", "Run the command"],
        narration="First open the file. Then run the command.",
    )
    result = compile_scene_authoring(
        scene, lesson_id="SOURCE", outdir=tmp_path, allow_generated=False
    )
    assert result.mode == "existing_design"
    assert result.html_path is None
    assert not list(Path(tmp_path).glob("authoring/*.html"))
