"""Exercise the actual browser renderer, responsive breakpoint and final hold."""
from aivideo.desktop_stage import pack_capture
from aivideo.models import Scene
from aivideo.browser_recorder import _capture_template


def test_capture_cannot_select_a_legacy_renderer():
    active = _capture_template()
    assert active.name == "design_stage_v28.html"
    assert _capture_template("lesson_studio.html") == active
    assert _capture_template("lesson_template_studio_old.html") == active


def test_preview_reflow_and_narration_stop():
    scene = Scene("teaching", "Test the breakpoint")
    css = ".layout{padding:1rem}@media(min-width:48rem){.layout{padding:3rem}}"
    steps = [dict(op="viewport", say="Observe the change.", width=w, css=css,
                  markup='<main class="layout">Project notes</main>') for w in (767,768)]
    with pack_capture(scene,steps,["Observe","the","change"]) as capture:
        for i in range(len(steps)):
            images = [capture.frame([i,t,0,2000]) for t in range(0,2001,100)]
            assert images[0] != images[-1]
            assert capture.frame([i,2000,0,2000]) == images[-1]
    measured = scene.visual["rendered_beats"]
    assert [(b["viewport"],b["padding"]) for b in measured] == [(767,"16px"),(768,"48px")]
    assert all(b["window"]=="br" and not b["overflow"] for b in measured)
