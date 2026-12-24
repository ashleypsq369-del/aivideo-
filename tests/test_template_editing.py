import json
from pathlib import Path

import pytest

from aivideo.template_editing import apply_edit_plan, inspect_template


@pytest.fixture
def template():
    return {"id": "test:scene", "player": "test", "html_template":
            '<div class="win" id="window"><h2>{{slot:s0000}}</h2>'
            '<p id="detail">{{slot:s0001}}</p><svg aria-label="old plant"><path d="M0 0L4 4"/></svg></div>',
            "slots": [{"id": "s0000", "kind": "text"}, {"id": "s0001", "kind": "text"}]}


def plan_for(template):
    manifest = inspect_template(template)
    return {"template_id": template["id"], "bindings": [
        {"slot": "s0000", "text": "A browser requests a page.", "evidence": "A browser requests a page."},
        {"slot": "s0001", "text": "The server responds.", "evidence": "The server responds."}],
        "artwork": [{"element": manifest["artwork"][0]["key"], "action": "remove"}],
        "cues": [{"element": "e00002", "phrase": "The server responds.", "action": "reveal"}]}


SOURCE = "A browser requests a page. The server responds."


def test_library_fingerprints_use_portable_relative_paths():
    from aivideo.design_template_library import _fingerprints

    fingerprints = _fingerprints()
    assert fingerprints
    assert all(":\\" not in key for key in fingerprints)
    assert any(key.endswith("visual_library/custom_designs/scene_visuals_v118.html")
               for key in fingerprints)
    assert all(len(value["sha256"]) == 64 for value in fingerprints.values())


def test_edit_preserves_layout_without_mutating_library(template):
    original = json.dumps(template)
    adapted, values, cues, report = apply_edit_plan(template, plan_for(template),
        source=SOURCE, narration=SOURCE, duration=8)
    assert json.dumps(template) == original
    assert 'class="win"' in adapted["html_template"]
    assert "old plant" not in adapted["html_template"]
    assert values["s0001"] == "The server responds."
    assert cues[0]["at"] == 5
    assert report["artwork_decisions"] == 1


@pytest.mark.parametrize("defect", ["invented", "missing_artwork", "missing_slot", "bad_cue"])
def test_rejects_incomplete_or_ungrounded_edits(template, defect):
    plan = plan_for(template)
    if defect == "invented":
        plan["bindings"][0]["text"] = "The moon is green."
    elif defect == "missing_artwork":
        plan["artwork"] = []
    elif defect == "missing_slot":
        plan["bindings"].pop()
    else:
        plan["cues"][0]["phrase"] = "Something unrelated."
    with pytest.raises(ValueError):
        apply_edit_plan(template, plan, source=SOURCE, narration=SOURCE, duration=8)


def test_browser_capture_runtime_and_sentence_captions(template, tmp_path, monkeypatch):
    from aivideo import design_template_library as library
    from playwright.sync_api import sync_playwright
    monkeypatch.setattr(library, "load_library", lambda *_: {"player_runtimes": {}})
    adapted, values, cues, _ = apply_edit_plan(template, plan_for(template),
        source=SOURCE, narration=SOURCE, duration=8)
    html = library.render_template_document(adapted, values, duration=8,
        captions=[{"at": 0, "text": "A browser requests a page."},
                  {"at": 5, "text": "The server responds."}], focus_schedule=cues)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.add_init_script("window.__AIVIDEO_CAPTURE__ = true")
        target = tmp_path / "scene.html"
        target.write_text(html, encoding="utf-8")
        page.goto(target.as_uri())
        assert page.evaluate("window.engine.getState().playing") is False
        assert page.locator("#engine-caption").inner_text() == "A browser requests a page."
        page.evaluate("engine.seek(6)")
        assert page.locator("#engine-caption").inner_text() == "The server responds."
        assert page.locator("#detail").is_visible()
        page.evaluate("engine.seek(0)")
        assert not page.locator("#detail").is_visible()
        page.evaluate("engine.play(16); engine.pause(); engine.seek(11)")
        assert page.locator("#engine-caption").inner_text() == "The server responds."
        browser.close()


def test_production_compiler_consumes_edit_plan(template, tmp_path, monkeypatch):
    from aivideo import design_template_library as library
    from aivideo.models import Scene
    from aivideo.visual_authoring import compile_scene_authoring
    monkeypatch.setattr(library, "get_template", lambda *_: template)
    monkeypatch.setattr(library, "load_library", lambda *_: {"player_runtimes": {}})
    scene = Scene("teaching", "Browser", narration=SOURCE, source_excerpt=SOURCE,
                  visual={"template_edit_plan": plan_for(template)})
    result = compile_scene_authoring(scene, lesson_id="SOURCE", scene_number=1, outdir=tmp_path)
    assert result.mode == "generated_html"
    assert result.route == "editable_template"
    assert "old plant" not in Path(result.html_path).read_text(encoding="utf-8")
    assert scene.visual["authoring_contract"]["template_adaptation"]["fallback"] is False
