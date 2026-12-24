"""Check generated design-review scenes for route breadth and render artifacts.

Usage: python scripts/evaluate_design_review.py output/previews/design_playground/runs/final_engine_expanded/review_report.json
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from PIL import Image, ImageStat


ROOT = Path(__file__).resolve().parents[1]
GATES = json.loads((ROOT / "eval" / "design_quality_gates.json").read_text(encoding="utf-8"))


def _contained(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except (OSError, ValueError):
        return False


def _frame_is_blank(path: Path) -> bool:
    with Image.open(path) as source:
        image = source.convert("RGB")
        image.thumbnail((64, 36))
        stats = ImageStat.Stat(image)
        spread = sum(stats.stddev) / 3
        mean = sum(stats.mean) / 3
        return spread < 8 or mean > 248


def evaluate(report_path: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        payload = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"passed": False, "errors": [f"invalid_review_report:{error}"], "examples": []}
    examples = payload.get("examples") if isinstance(payload, dict) else None
    if not isinstance(examples, list):
        return {"passed": False, "errors": ["review_report_examples_missing"], "examples": []}
    if len(examples) < GATES["minimum_examples"]:
        errors.append(f"too_few_examples:{len(examples)}")
    routes: set[str] = set()
    modes: set[str] = set()
    results = []
    report_root = report_path.resolve().parent
    allowed_root = ROOT.resolve() if _contained(report_root, ROOT) else report_root
    standard_assets_root = ROOT / "output" / "previews" / "design_playground"
    for row in examples:
        if not isinstance(row, dict):
            errors.append("invalid_example_record")
            continue
        title = str(row.get("title") or "unnamed")
        route = str(row.get("route") or "")
        mode = str(row.get("reference_mode") or "")
        routes.add(route)
        modes.add(mode)
        row_errors = [str(error) for error in row.get("errors", [])]
        row_warnings = [str(warning) for warning in row.get("warnings", [])]
        if int(row.get("stable_ids") or 0) < GATES["minimum_stable_ids_per_scene"]:
            row_errors.append("missing_stable_ids")
        html_path = Path(str(row.get("html_path") or ""))
        if not html_path.is_file() or not _contained(html_path, allowed_root):
            row_errors.append("missing_or_unsafe_html_file")
        else:
            markup = html_path.read_text(encoding="utf-8", errors="replace")
            html_ids = re.findall(r"\bid=['\"]([^'\"]+)['\"]", markup)
            if len(html_ids) < int(row.get("stable_ids") or 0):
                row_errors.append("stable_id_count_exceeds_markup_ids")
        frame_value = str(row.get("screenshot") or "")
        frame_candidates = [report_root / frame_value, standard_assets_root / frame_value]
        frame_path = next((candidate for candidate in frame_candidates
                           if candidate.is_file() and _contained(candidate, allowed_root)),
                          frame_candidates[0])
        if GATES["require_rendered_frame"] and (not frame_path.is_file() or not _contained(frame_path, allowed_root)):
            row_errors.append("missing_or_unsafe_rendered_frame")
        elif frame_path.is_file() and GATES["reject_blank_frame"]:
            try:
                if _frame_is_blank(frame_path):
                    row_errors.append("rendered_frame_looks_blank")
            except OSError as error:
                row_errors.append(f"unreadable_rendered_frame:{error}")
        if row_errors:
            errors.extend(f"{title}:{item}" for item in row_errors)
        if row_warnings:
            warnings.extend(f"{title}:{item}" for item in row_warnings)
        results.append({"title": title, "route": route, "reference_mode": mode,
                        "passed": not row_errors, "errors": row_errors, "warnings": row_warnings})
    if len(routes) < GATES["minimum_distinct_routes"]:
        errors.append(f"too_few_distinct_routes:{len(routes)}")
    if GATES["require_engine_only_and_library_guided"] and not {"engine_only", "library_guided"}.issubset(modes):
        errors.append("review_does_not_cover_engine_and_library_guided_modes")
    return {"schema_version": 1, "passed": not errors, "distinct_routes": sorted(routes),
            "errors": errors, "warnings": warnings, "examples": results}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review_report", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = evaluate(args.review_report)
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    print(rendered)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
