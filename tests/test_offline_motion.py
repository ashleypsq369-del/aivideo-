import pytest
from aivideo.offline_motion import plan_scene, understand

@pytest.mark.parametrize("text", [
    "The heart does not pump blood.", "Does the heart beat?",
    "The heart beats. This is false.", "A heart of gold.",
    "Water might move from the ocean to the clouds.",
])
def test_avoid_unjustified_motion(text):
    assert not understand(text)

def test_direction_and_source():
    text = "Water moves from the ocean to the clouds."
    reverse = "Water moves from the clouds to the ocean."
    assert plan_scene(text, reverse, "dark", "basic", 5) is None
    for detail, count in [("basic",1),("detailed",3)]:
        fragment, cues, report = plan_scene(text, text, "light", detail, 5)
        assert len(cues) == count and report["origin"] == "ocean"
        assert len(report["assets"]) == 2

def test_beat_seek():
    from playwright.sync_api import sync_playwright
    from aivideo.design_template_library import render_template_document
    text = "The heart pumps blood."
    fragment, cues, report = plan_scene(text, text, "dark", "detailed", 4)
    html = render_template_document(fragment, {}, focus_schedule=cues, duration=4)
    with sync_playwright() as pw:
        page = pw.chromium.launch().new_page()
        page.set_content(html)
        values = page.evaluate("""[0,2.275,2.8,0].map(t=>{
            engine.seek(t);return document.getElementById('origin').getBoundingClientRect().width
        })""")
        assert values[1] < values[2] and values[0] == values[-1]
