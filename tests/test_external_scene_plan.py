import io
import json
import zipfile
from pathlib import Path

import pytest

from aivideo import external_scene_plan as exchange
from aivideo import design_template_library as library


@pytest.fixture
def package(tmp_path, monkeypatch):
    monkeypatch.setattr(exchange, "STORE", tmp_path)
    template = {"id": "test:browser", "player": "test", "name": "Browser",
                "html_template": '<div id="browser"><h1>{{slot:s0000}}</h1></div>',
                "slots": [{"id": "s0000", "kind": "text", "source_length": 60}]}
    monkeypatch.setattr(library, "list_templates", lambda: [template])
    monkeypatch.setattr(library, "load_library", lambda *_: {"player_runtimes": {}})
    identifier, data = exchange.export_package("A browser requests a page. A server responds.",
                                               [template["id"]], exchange.Settings())
    return identifier, data


def valid_plan(identifier):
    return {"version": 1, "package_id": identifier, "title": "Browser lesson", "scenes": [{
        "title": "Request", "narration": "A browser requests a page.",
        "evidence": ["A browser requests a page."], "edit": {
            "template_id": "test:browser", "bindings": [{"slot": "s0000", "text": "browser",
                "evidence": "A browser requests a page."}],
            "cues": [{"element": "e00001", "phrase": "browser"}]}}]}


def test_export_import_roundtrip_uses_snapshot(package, monkeypatch):
    identifier, data = package
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        assert {"prompt.txt", "source.txt", "plan.schema.json", "templates/1.json", "assets.json"} <= set(archive.namelist())
        assert json.loads(archive.read("package.json"))["package_id"] == identifier
    monkeypatch.setattr(library, "list_templates", lambda: [])
    result = exchange.import_plan(valid_plan(identifier))
    assert len(result["scenes"]) == 1
    assert (exchange.STORE / identifier / result["review_id"] / "scene-001.html").is_file()


def test_review_flags_changed_numbers_and_negation(package):
    raw = valid_plan(package[0])
    raw["scenes"][0]["narration"] = "The browser does not request 42 pages."
    raw["scenes"][0]["edit"]["cues"] = []
    result = exchange.import_plan(raw)
    warnings = result["scenes"][0]["source_warnings"]
    assert any("42" in warning for warning in warnings)
    assert any("Negation" in warning for warning in warnings)


@pytest.mark.parametrize("change", ["evidence", "template", "extra", "source", "both"])
def test_rejects_invalid_plan(package, change):
    raw = valid_plan(package[0])
    if change == "evidence": raw["scenes"][0]["evidence"] = ["Invented claim"]
    if change == "template": raw["scenes"][0]["edit"]["template_id"] = "unknown:scene"
    if change == "extra": raw["scenes"][0]["edit"]["script"] = "alert(1)"
    if change == "source": raw["source"] = "Modified source"
    if change == "both": raw["scenes"][0]["drawing"] = [{"id": "a", "kind": "rect", "x": 1, "y": 1, "evidence": "browser"}]
    with pytest.raises(ValueError): exchange.validate_plan(raw)


def test_drawing_and_video_render_with_real_capture(package, tmp_path, monkeypatch):
    monkeypatch.setenv("AIVIDEO_ENV", "test")
    raw = valid_plan(package[0])
    raw["scenes"][0].pop("edit")
    raw["scenes"][0]["drawing"] = [{"id": "browser", "kind": "text", "x": 60, "y": 50,
        "width": 300, "height": 60, "text": "browser", "evidence": "A browser requests a page.", "cue": "browser"}]
    exchange.validate_plan(raw)
    result = exchange.render_video(raw, str(tmp_path / "job"), engine="mock")
    assert result["total_seconds"] > 0
    assert (tmp_path / "job/lesson.mp4").stat().st_size > 0
    assert (tmp_path / "job/poster.png").stat().st_size > 0
    assert result["plan"]["scenes"][0]["narration"] == raw["scenes"][0]["narration"]
    first_mtime = (tmp_path / "job/clips/c_00.mp4").stat().st_mtime_ns
    exchange.render_video(raw, str(tmp_path / "job"), engine="mock")
    assert (tmp_path / "job/clips/c_00.mp4").stat().st_mtime_ns == first_mtime

def test_motion_overlay_and_seek(package):
    from playwright.sync_api import sync_playwright
    raw = valid_plan(package[0])
    scene = raw["scenes"][0]
    scene["edit"]["components"] = [dict(element="e00001", dx=25, color="#116622")]
    scene["edit"]["cues"][0]["action"] = "fade"
    scene["overlay"] = True
    scene["drawing"] = [dict(id="route", kind="polyline", points=[[300,200],[150,200],[150,100]],
        x=300,y=200, evidence="requests a page", cue="requests", animation="trace")]
    plan, snapshot = exchange.validate_plan(raw)
    with sync_playwright() as pw:
        page = pw.chromium.launch().new_page()
        page.set_content(exchange.scene_document(plan.scenes[0], snapshot, 10))
        page.evaluate("engine.seek(0)")
        assert page.locator("h1").is_hidden()
        page.evaluate("engine.seek(2.25)")
        assert 0 < float(page.locator("h1").evaluate("e=>getComputedStyle(e).opacity")) < 1
        page.evaluate("engine.seek(4.25)")
        assert page.locator("#draw-route").evaluate("e=>parseFloat(e.style.strokeDashoffset)") > 0
        page.evaluate("engine.seek(9)")
        assert page.locator("h1").evaluate("e=>e.style.translate") == "25px"
        assert page.locator("#draw-route").is_visible()
        page.evaluate("engine.seek(0)")
        assert page.locator("#draw-route").is_hidden()
    scene["edit"]["components"][0]["remove"] = True
    with pytest.raises(ValueError):
        exchange.validate_plan(raw)
