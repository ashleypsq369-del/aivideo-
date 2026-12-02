from PIL import ImageChops

from aivideo.composition import (draw_audio_trace, draw_collage, draw_table, extract_tables,
                                 icon_mask, icon_names, select_icon, table_narration, table_scene_specs)


def test_markdown_table_composes_chart_only_for_comparable_source_values():
    prose, tables = extract_tables("Measure the water.\n| Item | Amount |\n|---|---|\n| Jar | 80 mL |\n| Cup | 30 mL |\n")
    assert prose == "Measure the water."
    spec, = table_scene_specs(tables)
    assert spec["rows"] == [["Jar", "80 mL"], ["Cup", "30 mL"]]
    assert spec["chart"]["values"] == [80, 30]
    assert spec["chart"]["unit"] == "mL"
    assert "longest bar. It belongs to Jar, at 80 mL" in table_narration(spec)
    assert ImageChops.difference(draw_table("Water collected", spec, .1),
                                 draw_table("Water collected", spec, 1)).getbbox()
    mixed, = table_scene_specs([(["Item", "Reading"], [["A", "5 mL"], ["B", "3 cm"]])])
    assert "chart" not in mixed


def test_local_icon_collage_and_audio_trace_change_visual_frames():
    assert len(icon_names()) >= 1500
    icon = select_icon("Rainwater and water collected")
    assert icon == "droplets"
    mask = icon_mask(icon)
    assert mask.getextrema() == (0, 255)
    left, top, right, bottom = mask.getbbox()
    assert min(left, top, mask.width - right, mask.height - bottom) >= 3
    spec = {"labels": ["Water", "Growing plants"], "assets": [icon, "sprout"]}
    first, last = draw_collage("Collect water", spec, .1), draw_collage("Collect water", spec, 1)
    assert ImageChops.difference(first, last).getbbox()
    copy = last.copy()
    draw_audio_trace(last, [.25, 1.0], 1)
    assert ImageChops.difference(copy, last).getbbox()
