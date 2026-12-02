from fastapi.testclient import TestClient

from app import app
from aivideo.visual_director import preview_visuals

TABLE = """Compare collected water.
| Container | Water |
|---|---|
| Jar | 120 mL |
| Cup | 80 mL |
"""


def test_preview_matches_source_structures_and_explains_choices():
    preview = preview_visuals(TABLE, "Collected water")
    chart, = [item for item in preview["choices"] if item["visual_type"] == "data_table"]
    assert "Animated bar chart" in chart["components"]
    assert "same unit" in chart["reason"]
    mixed = preview_visuals(TABLE.replace("80 mL", "80 cm"), "Collected water")
    assert next(item for item in mixed["choices"] if item["visual_type"] == "data_table")["visual"] == "Animated table"

    for source, expected in [
        ("Cycle: Plan, Do, Review.", "cycle"),
        ("Before: Notes in separate files. After: One shared outline.", "before_after"),
        ("Map: Iceland, Ghana.", "country_map"),
    ]:
        assert expected in {item["visual_type"] for item in preview_visuals(source, "Example")["choices"]}


def test_subject_preview_uses_a_credited_local_image_without_inventing_scenes():
    subject = TestClient(app).post("/api/visual-plan", json={"topic": "Apollo 8 Earthrise"}).json()
    assert subject["provisional"]
    assert len(subject["choices"]) == 1
    assert any("William Anders" in name for name in subject["choices"][0]["components"])
    assert any(item["visual"] == "Animated timeline" for item in subject["suggested_formats"])
    assert subject["local_library"]["icons"] >= 1500

def test_console_trace_requires_matching_source_and_result():
    from aivideo.javascript_workshop import select_console_trace
    from aivideo.models import Scene

    for variable, result, expected in (
        ("seats", "11", "console_trace"),
        ("other", "11", "demo"),
        ("seats", "12", "demo"),
    ):
        code = f"const seats = 3 + 8;\nconsole.log({variable});"
        scene = Scene("teaching", "Seats", visual={"type": "demo", "panels": [code, result]})
        select_console_trace(scene)
        assert scene.visual["type"] == expected
