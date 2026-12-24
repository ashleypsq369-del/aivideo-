"""Evaluate completed Studio job folders against versioned delivery gates.

Usage: python scripts/evaluate_jobs.py output/jobs/<job-folder> [more folders]
Use --allow-degraded for a diagnostic report that exits successfully even when
the job does not meet delivery gates.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GATES = json.loads((ROOT / "eval" / "quality_gates.json").read_text(encoding="utf-8"))


def _load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None


def evaluate_job(folder: Path) -> dict:
    failures: list[str] = []
    warnings: list[str] = []
    qa_path = folder / "07_qa_report.json"
    qa = _load(qa_path)
    if not isinstance(qa, dict):
        failures.append("missing_or_invalid_07_qa_report.json")
        qa = {}
    if qa.get("ready") is not True:
        failures.append("qa_not_ready")
    checks = qa.get("checks") if isinstance(qa.get("checks"), list) else []
    failed_checks = [str(row.get("check", "unnamed")) for row in checks
                     if isinstance(row, dict) and row.get("pass") is False]
    failures.extend(f"qa_check_failed:{name}" for name in failed_checks)
    media = qa.get("media") if isinstance(qa.get("media"), dict) else {}
    limits = GATES["media"]
    width, height = media.get("resolution", [None, None]) if isinstance(media.get("resolution"), list) else (None, None)
    if width is None or height is None or width < limits["min_width"] or height < limits["min_height"]:
        failures.append("resolution_below_or_missing_gate")
    if media.get("fps") is None or media["fps"] < limits["min_fps"]:
        failures.append("fps_below_or_missing_gate")
    lufs = media.get("integrated_lufs")
    if lufs is None or not limits["integrated_lufs"][0] <= lufs <= limits["integrated_lufs"][1]:
        failures.append("integrated_loudness_outside_gate")
    peak = media.get("true_peak_dbtp")
    if peak is None or peak > limits["true_peak_dbtp_max"]:
        failures.append("true_peak_above_or_missing_gate")
    silence = media.get("silence_share")
    if silence is None or not limits["silence_share"][0] <= silence <= limits["silence_share"][1]:
        failures.append("silence_share_outside_or_missing_gate")
    if media.get("speech") != limits["speech"]:
        failures.append("speech_unverified_or_not_confirmed")

    authoring_path = folder / "visual_authoring_report.json"
    authoring = _load(authoring_path)
    if authoring_path.exists() and not isinstance(authoring, dict):
        failures.append("invalid_visual_authoring_report")
    if isinstance(authoring, dict):
        errors = authoring.get("errors") if isinstance(authoring.get("errors"), list) else []
        if len(errors) > GATES["authoring"]["errors_allowed"]:
            failures.extend(f"authoring_error:{error}" for error in errors)
        for scene in authoring.get("scenes", []) if isinstance(authoring.get("scenes"), list) else []:
            if not isinstance(scene, dict):
                failures.append("invalid_authoring_scene_record")
                continue
            if GATES["authoring"]["stable_ids_required"] and scene.get("mode") == "generated_html":
                if not scene.get("stable_ids"):
                    failures.append(f"scene_missing_stable_ids:{scene.get('scene_id', '?')}")
                html_path = scene.get("html_path")
                if GATES["authoring"]["html_required_when_report_present"] and (
                    not html_path or not Path(html_path).is_file()
                ):
                    failures.append(f"scene_html_missing:{scene.get('scene_id', '?')}")
    else:
        warnings.append("no_visual_authoring_report_available")

    return {
        "folder": str(folder.resolve()), "passed": not failures,
        "failures": sorted(set(failures)), "warnings": warnings,
        "qa_score": qa.get("overall_score"),
        "media": {key: media.get(key) for key in (
            "resolution", "fps", "integrated_lufs", "true_peak_dbtp", "silence_share", "speech"
        )},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jobs", nargs="+", type=Path)
    parser.add_argument("--allow-degraded", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    results = [evaluate_job(path) for path in args.jobs]
    report = {"schema_version": 1, "gates": GATES, "passed": all(row["passed"] for row in results), "jobs": results}
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    return 0 if report["passed"] or args.allow_degraded else 1


if __name__ == "__main__":
    raise SystemExit(main())
