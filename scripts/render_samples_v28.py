"""Render a small visual sample of the active v28 design library."""

from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "aivideo" / "design_stage_v28.html"
OUT = ROOT / "render_samples_v28"
SAMPLES = [
    "design-vscode",
    "card-ex",
    "lp-notes",
    "browser",
    "code",
    "d-07",
    "sequence",
]

JS_RENDER = """
async ([templateId, title]) => {
  ++run;
  setL({k: 'SAMPLE', title, scenes: [{tpl: templateId, data: defaults(TPL_LIST.find(t => t.id === templateId))}]});
  const first = L.scenes[0] && L.scenes[0].s && L.scenes[0].s[0];
  if (first && first.win) show(first.win);
  if (first && first.hero) {
    const hero = $('hero');
    hero.innerHTML = first.hero.h;
    hero.className = 'on ' + first.hero.c;
  }
  const h = mk(run);
  h.sl = async () => {};
  for (const beat of L.scenes) {
    for (const action of (beat.s || [])) await step(h, {...action, say: ''});
  }
  await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  return {
    active: [...WIN, 'hero', 'dz', 'lvhost', 'lab'].filter(id => {
      const e = $(id);
      return e && getComputedStyle(e).display !== 'none' && (!e.classList || e.classList.contains('on') || id === 'dz' || id === 'lvhost' || id === 'lab');
    })
  };
}
"""


def main() -> None:
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page.goto(BUNDLE.as_uri(), wait_until="load")
        page.wait_for_function("typeof window.setL === 'function'")
        names = page.evaluate("TPL_LIST.map(t => [t.id, t.name])")
        labels = dict(names)
        missing = [sample for sample in SAMPLES if sample not in labels]
        if missing:
            raise SystemExit(f"Unknown v28 sample template(s): {missing}")
        for template_id in SAMPLES:
            page.evaluate(JS_RENDER, [template_id, labels[template_id]])
            # Let delayed SVG/CSS entrance animations settle so the preview
            # represents the complete layout, not its first animation frame.
            page.wait_for_timeout(3500)
            page.screenshot(path=str(OUT / f"{template_id}.png"), full_page=False)
        browser.close()
    print(f"Wrote {len(SAMPLES)} screenshots to {OUT}")


if __name__ == "__main__":
    main()
