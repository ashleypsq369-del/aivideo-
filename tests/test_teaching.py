import numpy as np
import pytest

from aivideo.models import Scene
from aivideo.teaching import VISUAL_COUNTS, teaching_plan, validate_visual
from aivideo.teaching_visuals import render_teaching_frame


def test_local_director_draws_different_art_and_keeps_units_consistent(monkeypatch):
    from aivideo.local_visuals import direct_visuals, generate_cover
    from aivideo.models import ScenePlan

    monkeypatch.delenv("AIVIDEO_LOCAL_IMAGE_MODEL", raising=False)
    web = direct_visuals(ScenePlan("Responsive CSS", [
        Scene("bullets", "Viewport tests", ["Phone: 390 px", "Tablet: 768 px"]),
        Scene("bullets", "Different measurements", ["Width: 390 px", "Duration: 8 seconds"]),
    ]), "A browser tests layouts at different viewport sizes.")
    water = direct_visuals(ScenePlan("The water cycle", [Scene("title", "The water cycle")]),
                           "Sunlight warms surface water.")
    cover, backend = generate_cover(web.scenes[0].visual)
    other, _ = generate_cover(water.scenes[0].visual)
    assert backend == "procedural"
    assert cover.size == other.size == (1920, 1080)
    assert cover.tobytes() != other.tobytes()
    assert web.scenes[1].visual["type"] == "bar_chart"
    assert web.scenes[2].visual.get("type") != "bar_chart"


def test_local_director_animates_trends_ratios_and_layer_order():
    from PIL import ImageChops
    from aivideo.local_visuals import direct_visuals
    from aivideo.models import ScenePlan

    plan = ScenePlan("An example dataset", [
        Scene("title", "An example dataset"),
        Scene("bullets", "Measurements over time", ["2020: 5 cm", "2022: 8 cm", "2026: 9 cm"]),
        Scene("bullets", "Survey response", narration="8 out of 10 students finished the lesson."),
        Scene("bullets", "The stack", narration="Layers top to bottom: surface, insulation, base."),
        Scene("bullets", "Delivery", narration="3D route: factory, warehouse, store."),
    ])
    direct_visuals(plan, "Sample observations.")
    assert [scene.visual["type"] for scene in plan.scenes[1:]] == [
        "line_chart", "pictograph", "exploded_stack", "isometric_route",
    ]
    assert plan.scenes[1].visual["years"] == [2020, 2022, 2026]
    assert plan.scenes[2].visual["filled"] == 8
    assert plan.scenes[3].visual["labels"] == ["surface", "insulation", "base"]
    for scene in plan.scenes[1:]:
        early = render_teaching_frame(scene, .1)
        late = render_teaching_frame(scene, 1)
        assert early.size == late.size == (1920, 1080)
        assert ImageChops.difference(early, late).getbbox()


def test_local_maps_and_depth_layers_are_rendered_from_local_assets(tmp_path, monkeypatch):
    from PIL import ImageChops
    from aivideo.country_maps import map_targets
    from aivideo.local_visuals import cover_spec, illustration_frame, load_illustration, save_illustration

    assert map_targets("Map: Iceland, Ghana.") == ["Iceland", "Ghana"]
    assert not map_targets("Map: Iceland, Atlantis.")
    scene = Scene("teaching", "Locate Iceland and Ghana",
                  visual={"type": "country_map", "countries": ["Iceland", "Ghana"]})
    assert ImageChops.difference(render_teaching_frame(scene, .1), render_teaching_frame(scene, .8)).getbbox()

    monkeypatch.delenv("AIVIDEO_LOCAL_IMAGE_MODEL", raising=False)
    spec = cover_spec("Water cycle", "Water evaporates.")
    path = tmp_path / "cover.png"
    save_illustration(spec, path)
    assert spec["motion"] == "layered_parallax"
    art, *layers = load_illustration(path, layered=True)
    assert len(layers) == 2
    assert layers[-1].getchannel("A").getextrema() == (0, 255)
    with_speech = illustration_frame(art, "Water cycle", .8, layers=layers, speech=1)
    quiet = illustration_frame(art, "Water cycle", .8, layers=layers, speech=0)
    assert ImageChops.difference(with_speech, quiet).getbbox()


@pytest.mark.parametrize("kind", list(VISUAL_COUNTS))
def test_reusable_visuals_change_with_the_lesson(kind):
    count = VISUAL_COUNTS[kind][0]
    values = ["An early event", "A later event", "Return path"]
    if kind == "bar_chart":
        values = ["Group A | 5", "Group B | 10"]
    spec = {"type": kind, "labels": values[:count]}
    validate_visual(spec)
    scene = Scene("teaching", "A short explanation", visual=spec)
    early = np.asarray(render_teaching_frame(scene, 0))
    late = np.asarray(render_teaching_frame(scene, 1))
    assert early.shape == late.shape == (1080, 1920, 3)
    assert np.any(early != late)


def test_offline_planner_selects_visuals_for_unrelated_lessons():
    history = teaching_plan("1969: Humans land on the Moon.\n1957: Sputnik orbits Earth.",
                            "Early spaceflight", "default")
    assert history.scenes[1].visual["type"] == "timeline"
    assert history.scenes[1].visual["labels"][0].startswith("1957")
    process = teaching_plan("Process\n- Read: Load a spreadsheet from disk.\n"
                            "- Filter: Keep rows that match the rule.",
                            "Spreadsheet filters", "default")
    assert process.scenes[1].visual["labels"] == ["Read", "Filter"]
    assert process.scenes[-1].visual["type"] == "recall"


def test_search_uses_only_the_entered_query(monkeypatch):
    from aivideo import research

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"results": [
                {"title": "Primary source", "url": "https://example.org/paper", "content": "Evidence"},
                {"title": "Unsafe link", "url": "javascript:alert(1)", "content": "drop"},
            ]}

    def post(url, **kwargs):
        assert url == "https://api.tavily.com/search"
        assert kwargs["json"]["query"] == "Solar eclipse geometry"
        return FakeResponse()

    monkeypatch.setenv("TAVILY_API_KEY", "test-key")
    monkeypatch.setattr(research.httpx, "post", post)
    assert [ref["title"] for ref in research.search_topic("Solar eclipse geometry")] == ["Primary source"]


def test_model_teaching_plan_keeps_valid_research_citations(monkeypatch):
    import json
    import sys
    from types import SimpleNamespace

    from aivideo.planner import plan_with_claude

    reference = {"title": "Example paper", "url": "https://example.org/paper",
                 "note": "A comparison of two methods."}
    payload = {"topic": "Filtering", "scenes": [{
        "kind": "teaching", "title": "Compare two methods",
        "narration": "One method keeps every row. The other keeps matching rows.",
        "visual": {"type": "comparison", "labels": ["Every row", "Matching rows"]},
        "citations": [1],
    }]}

    def create(**kwargs):
        assert "Optional research snippets" in kwargs["messages"][0]["content"]
        return SimpleNamespace(content=[SimpleNamespace(text=json.dumps(payload))])

    monkeypatch.setitem(sys.modules, "anthropic", SimpleNamespace(
        Anthropic=lambda: SimpleNamespace(messages=SimpleNamespace(create=create))))
    plan = plan_with_claude("Filtering keeps matching rows.", references=[reference])
    assert plan.scenes[0].visual["type"] == "comparison"
    assert plan.scenes[0].citations == [reference]


def test_independent_planner_uses_loopback_and_never_claude(monkeypatch):
    import json
    import httpx

    from aivideo import planner

    payload = {"topic": "Sorting", "scenes": [{
        "kind": "teaching", "title": "Sorting a list",
        "narration": "Look at two neighboring values before deciding their order.",
        "visual": {"type": "sequence", "labels": ["Compare", "Place in order"]},
    }]}

    def post(self, url, **kwargs):
        assert url == "http://127.0.0.1:11434/api/chat"
        assert kwargs["json"]["model"] == "local-test"
        assert "Lesson content" in kwargs["json"]["messages"][-1]["content"]
        return httpx.Response(200, request=httpx.Request("POST", url),
                              json={"message": {"content": json.dumps(payload)}})

    def cloud(*args, **kwargs):
        pytest.fail("Independent planning invoked Claude")

    monkeypatch.setenv("AIVIDEO_LOCAL_MODEL", "local-test")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(httpx.Client, "post", post)
    monkeypatch.setattr(planner, "plan_with_claude", cloud)
    plan = planner.plan("Lesson content", use_claude=True, independent=True)
    assert plan.scenes[0].visual["type"] == "sequence"



def test_cpu_plan_checks_source_and_contains_teaching_arc():
    import json
    from aivideo.local_teaching import decode

    source = "A lever pivots around a fixed point. A longer handle can reduce the force needed."
    scenes = [
        ("hook", "Open a stuck lid", "Why is a long handle useful when you need to turn a tight lid?",
         "illustration", ["Handle", "Fixed point"], ["machine", "circle"], ""),
        ("explain", "Find the pivot", "The fixed point is the pivot, and the lever turns around it.",
         "cause_effect", ["Fixed point", "Turning lever"], [], "A lever pivots around a fixed point."),
        ("practice", "Choose your handle", "Which handle should you try first? A longer one can require less force.",
         "recall", ["Which handle helps?", "Longer handle"], [], ""),
        ("recap", "Connect length and force", "Remember the pivot, and look at how far your hand is from it.",
         "cause_effect", ["Longer handle", "Less force"], [], "A longer handle can reduce the force needed."),
    ]
    keys = ("role", "title", "narration", "visual", "labels", "icons", "evidence")
    payload = {"topic": "Levers", "scenes": [dict(zip(keys, values)) for values in scenes]}
    plan = decode(json.dumps(payload), source, "deep_dive", "short", "")
    assert plan.scenes[0].visual["icons"] == ["machine", "circle"]
    assert plan.scenes[2].teaching_role == "practice"
    payload["scenes"][1]["evidence"] = "A lever pivots around the Moon."
    with pytest.raises(ValueError, match="exact source quote"):
        decode(json.dumps(payload), source, "deep_dive", "short", "")

