"""Verify the named v22 design registry and browser runtime."""

from __future__ import annotations

import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
MODULE_ROOT = ROOT / "aivideo" / "designs_v22"
BUNDLE = ROOT / "aivideo" / "design_stage_modular.html"


def main() -> None:
    registry = json.loads((MODULE_ROOT / "registry.json").read_text(encoding="utf-8"))
    library = json.loads((MODULE_ROOT / "studio_library.json").read_text(encoding="utf-8"))
    designs = registry["designs"]
    templates = list((MODULE_ROOT / "templates").glob("*.html"))
    styles = list((MODULE_ROOT / "styles").glob("*.css"))
    bundle = BUNDLE.read_text(encoding="utf-8")

    assert len(designs) == 64, len(designs)
    assert library["count"] == 186, library["count"]
    assert len(library["templates"]) == library["count"]
    assert len(templates) == len(designs), (len(templates), len(designs))
    assert len(styles) == len(designs), (len(styles), len(designs))
    assert not re.search(r"\bdz(?=[A-Za-z_-])|\bDZ\b", bundle)
    assert not any(re.search(r"\bdz(?=[A-Za-z_-])|\bDZ\b", p.read_text(encoding="utf-8"))
                   for p in [*templates, *styles])

    errors: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(BUNDLE.as_uri())
        page.wait_for_function("typeof window.setL === 'function'")
        count = page.evaluate("Object.keys(window.DesignRuntime.map).length")
        library_count = page.evaluate("TPL_LIST.length")
        assert count == 64, count
        assert library_count == library["count"], (library_count, library["count"])
        for design in designs:
            design_id = design["id"]
            page.evaluate("([id]) => { DesignRuntime.mount(id, {}); DesignRuntime.beat(0); }", [design_id])
            mounted = page.locator(f'#design-stage [data-design="{design_id}"]').count()
            if mounted != 1:
                print("mount diagnostic", design_id, page.evaluate("id => ({html: $('design-stage').innerHTML.slice(0, 300), hidden: $('design-stage').hidden, mapped: !!DesignRuntime.map[id]})", design_id))
            assert mounted == 1, design_id
        browser.close()

    assert not errors, errors
    print(json.dumps({
        "designs": len(designs),
        "templates": len(templates),
        "styles": len(styles),
        "runtime_registry": count,
        "studio_library": library_count,
        "bundle": str(BUNDLE),
        "status": "ok",
    }, indent=2))


if __name__ == "__main__":
    main()
