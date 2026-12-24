"""Inspect the complete v22 Studio template library in a real browser."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright


SOURCE = Path(r"C:\Users\User\Downloads\ai_studio_designs_v22.html")
ROOT = Path(__file__).resolve().parents[1]
MODULE_ROOT = ROOT / "aivideo" / "designs_v22"


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        errors: list[str] = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(source.as_uri())
        page.wait_for_function("typeof window.TPL_LIST !== 'undefined'")
        result = page.evaluate(
            """() => ({
                count: TPL_LIST.length,
                groups: [...new Set(TPL_LIST.map(t => t.group))],
                templates: TPL_LIST.map((t, index) => ({
                    order: index + 1,
                    id: t.id,
                    name: t.name,
                    group: t.group,
                    fields: (t.f || []).map(f => ({key: f[0], label: f[1], type: f[2], default: f[3]}))
                }))
            })"""
        )
        browser.close()
    result["page_errors"] = errors
    if "--write-manifest" in sys.argv:
        registry_path = MODULE_ROOT / "registry.json"
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        fixed = {item["id"]: item for item in registry.get("designs", [])}
        for item in result["templates"]:
            design = fixed.get(item["id"])
            item["kind"] = "fixed-html-scene" if design else "runtime-generator"
            item["runtime_bundle"] = "design_stage_modular.html"
            item["runtime_lookup"] = f'TPL_MAP["{item["id"]}"]'
            if design:
                item["html_file"] = design["template_file"]
                item["style_file"] = design["style_file"]
                item["legacy_id"] = design["legacy_id"]
            else:
                item["html_file"] = None
                item["style_file"] = "shared-design.css"
        manifest = {
            "version": 1,
            "source": str(SOURCE),
            "runtime_source": str(source),
            "runtime": "design_stage_modular.html",
            "count": result["count"],
            "fixed_html_scene_count": len(fixed),
            "runtime_generator_count": result["count"] - len(fixed),
            "groups": dict(Counter(item["group"] for item in result["templates"])),
            "templates": result["templates"],
        }
        MODULE_ROOT.mkdir(parents=True, exist_ok=True)
        (MODULE_ROOT / "studio_library.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        lines = [
            "# Complete v22 Studio template library",
            "",
            f"The Studio contains **{manifest['count']}** selectable templates.",
            "",
            f"- **{manifest['fixed_html_scene_count']} fixed HTML scenes** are separate files in `templates/`, with matching CSS in `styles/`.",
            f"- **{manifest['runtime_generator_count']} runtime generators** are defined in the shared browser runtime `design_stage_modular.html`; they are not standalone `<template>` elements in the source.",
            "- `studio_library.json` is the engine-facing inventory. Use each record's `id` with `TPL_MAP[id]`.",
            "",
            "| # | ID | Name | Group | Kind | HTML file |",
            "|---:|---|---|---|---|---|",
        ]
        for item in result["templates"]:
            html_file = item["html_file"] or "shared runtime"
            display_name = item["name"].replace("|", "\\|")
            display_group = item["group"].replace("|", "\\|")
            lines.append(
                f"| {item['order']} | `{item['id']}` | {display_name} | {display_group} | {item['kind']} | `{html_file}` |"
            )
        (MODULE_ROOT / "STUDIO_LIBRARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if "--summary" in sys.argv:
        result = {
            "count": result["count"],
            "groups": dict(Counter(item["group"] for item in result["templates"])),
            "first": result["templates"][:3],
            "last": result["templates"][-3:],
            "page_errors": result["page_errors"],
        }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
