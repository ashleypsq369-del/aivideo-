"""Audit and inventory the complete v28 browser teaching library.

The HTML file is the source of truth.  This script opens it in Chromium,
enumerates the public ``TPL_LIST`` after all runtime registrations have run,
and calls every template with its editable defaults.  It writes an engine-
facing manifest only when the browser audit has no template or page errors.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "aivideo" / "design_stage_v28.html"
MANIFEST_DIR = ROOT / "aivideo" / "designs_v28"


def _source_from_args() -> Path:
    values = [arg for arg in sys.argv[1:] if not arg.startswith("--")]
    return Path(values[0] if values else DEFAULT_SOURCE).resolve()


def audit(source: Path) -> dict:
    errors: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(source.as_uri(), wait_until="load")
        page.wait_for_function("typeof window.TPL_LIST !== 'undefined'")
        result = page.evaluate(
            """() => {
              const short = value => {
                try { return JSON.stringify(value).slice(0, 400); }
                catch (_) { return String(value); }
              };
              const fields = t => (t.f || []).map(f => ({
                key: f[0], label: f[1], type: f[2], default: f[3]
              }));
              const templates = TPL_LIST.map((t, index) => ({
                order: index + 1,
                id: t.id,
                name: t.name,
                group: t.group,
                fields: fields(t),
                has_design_runtime: !!(window.DZ && DZ.map && DZ.map[t.id]),
                has_video_runtime: !!(window.MAP && MAP[t.id])
              }));
              const checks = [];
              for (const t of TPL_LIST) {
                const check = {id: t.id, steps: 0, dz_mounts: 0, error: null};
                try {
                  if (typeof t.make !== 'function') {
                    throw new Error('template has no make() function');
                  }
                  const made = t.make(defaults(t));
                  if (!Array.isArray(made) || !made.length) {
                    throw new Error('make(defaults) returned no steps: ' + short(made));
                  }
                  check.steps = made.length;
                  for (const step of made) {
                    const dz = step && step.dz;
                    if (dz && dz.frag) {
                      DZ.mount(dz.frag, dz.fills || {});
                      DZ.beat(Number.isFinite(dz.beat) ? dz.beat : 0);
                      check.dz_mounts += 1;
                    }
                    const hero = step && step.hero;
                    if (hero && hero.frag) {
                      DZ.mount(hero.frag, hero.fills || {});
                      DZ.beat(Number.isFinite(hero.beat) ? hero.beat : 0);
                      check.dz_mounts += 1;
                    }
                  }
                } catch (error) {
                  check.error = String(error && error.stack || error);
                }
                checks.push(check);
              }
              return {
                count: TPL_LIST.length,
                templates,
                checks,
                dz_count: window.DZ && DZ.map ? Object.keys(DZ.map).length : 0,
                video_runtime_count: window.MAP ? Object.keys(MAP).length : 0
              };
            }"""
        )
        browser.close()

    result["page_errors"] = errors
    result["template_errors"] = [
        check for check in result["checks"] if check.get("error")
    ]
    result["status"] = "ok" if not errors and not result["template_errors"] else "failed"
    return result


def write_manifest(result: dict, source: Path) -> None:
    if result["status"] != "ok":
        raise SystemExit("Refusing to write a v28 manifest until the browser audit passes")
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "version": 1,
        "source": str(source),
        "runtime": "design_stage_v28.html",
        "count": result["count"],
        "design_runtime_count": result["dz_count"],
        "video_runtime_count": result["video_runtime_count"],
        "groups": dict(Counter(item["group"] for item in result["templates"])),
        "templates": result["templates"],
    }
    (MANIFEST_DIR / "studio_library.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    lines = [
        "# v28 teaching template library",
        "",
        f"The active Studio runtime contains **{manifest['count']}** selectable templates.",
        "",
        "Every record is editable through the v28 Studio fields and is available to the lesson renderer by its `id`.",
        "The runtime remains one browser bundle so its shared animation helpers stay consistent; the manifest is the engine-facing catalogue.",
        "",
        "| # | ID | Name | Group | Runtime |",
        "|---:|---|---|---|---|",
    ]
    for item in result["templates"]:
        name = item["name"].replace("|", "\\|")
        group = item["group"].replace("|", "\\|")
        runtime = []
        if item["has_design_runtime"]:
            runtime.append("design")
        if item["has_video_runtime"]:
            runtime.append("video")
        lines.append(
            f"| {item['order']} | `{item['id']}` | {name} | {group} | {', '.join(runtime) or 'standard'} |"
        )
    (MANIFEST_DIR / "STUDIO_LIBRARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    source = _source_from_args()
    result = audit(source)
    if "--write-manifest" in sys.argv:
        write_manifest(result, source)
    summary = {
        "source": str(source),
        "count": result["count"],
        "groups": dict(Counter(item["group"] for item in result["templates"])),
        "design_runtime_count": result["dz_count"],
        "video_runtime_count": result["video_runtime_count"],
        "page_errors": result["page_errors"],
        "template_errors": result["template_errors"],
        "status": result["status"],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if result["status"] != "ok":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
