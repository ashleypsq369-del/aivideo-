import json

from PIL import Image, ImageDraw

from scripts.evaluate_design_review import evaluate


def test_design_review_evaluator_checks_assets_routes_and_modes(tmp_path):
    root = tmp_path / "review"
    frames = root / "runs" / "case" / "frames"
    html_dir = root / "runs" / "case" / "authoring"
    frames.mkdir(parents=True)
    html_dir.mkdir(parents=True)
    examples = []
    for index in range(10):
        title = f"Scene {index}"
        route = ["diagram", "timeline", "process_flow", "comparison", "tool_surface", "equation"][index % 6]
        html_path = html_dir / f"scene-{index}.html"
        html_path.write_text(f'<div id="target-{index}">Content {index}</div>', encoding="utf-8")
        image_path = frames / f"scene-{index}.png"
        image = Image.new("RGB", (320, 180), "#f1f0eb")
        ImageDraw.Draw(image).rectangle((25, 25, 295, 155), fill="#267cb3")
        image.save(image_path)
        examples.append({
            "title": title, "route": route, "stable_ids": 1,
            "reference_mode": "library_guided" if index == 0 else "engine_only",
            "html_path": str(html_path), "screenshot": f"runs/case/frames/{image_path.name}",
            "errors": [], "warnings": [],
        })
    report = root / "review_report.json"
    report.write_text(json.dumps({"examples": examples}), encoding="utf-8")
    result = evaluate(report)
    assert result["passed"] is True


def test_design_review_evaluator_rejects_blank_frame_and_missing_html(tmp_path):
    root = tmp_path / "review"
    frames = root / "runs" / "case" / "frames"
    frames.mkdir(parents=True)
    Image.new("RGB", (320, 180), "white").save(frames / "blank.png")
    examples = [{
        "title": f"Scene {index}", "route": f"route-{index}", "stable_ids": 1,
        "reference_mode": "library_guided" if index == 0 else "engine_only",
        "html_path": str(root / "missing.html"), "screenshot": "runs/case/frames/blank.png",
        "errors": [], "warnings": [],
    } for index in range(10)]
    report = root / "review_report.json"
    report.write_text(json.dumps({"examples": examples}), encoding="utf-8")
    result = evaluate(report)
    assert result["passed"] is False
    assert any("rendered_frame_looks_blank" in error for error in result["errors"])
    assert any("missing_or_unsafe_html_file" in error for error in result["errors"])

