"""Capture the live v28 lesson-card styles with fully revealed teaching text."""
from __future__ import annotations

from html import escape
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "aivideo" / "design_stage_v28.html"
OUT = ROOT / "output" / "previews"
IMAGES = OUT / "lesson_card_palette"

CARDS = [
    {
        "id": "definition", "kind": "def", "name": "Definition · royal blue",
        "hex": "#285B9A", "title": "Working directory",
        "rows": [
            "The ==folder== where a terminal command runs.",
            "==pwd== prints its path; ==ls== lists its files and folders.",
        ],
    },
    {
        "id": "abbreviation", "kind": "abbr", "name": "Abbreviation · royal blue",
        "hex": "#285B9A", "title": "DOCTYPE",
        "rows": [
            "DOCTYPE = ==Document Type Declaration==",
            "It appears before html and asks the browser to use standards mode.",
        ],
    },
    {
        "id": "question", "kind": "q", "name": "Question · royal blue",
        "hex": "#285B9A", "title": "Pause and think",
        "rows": [
            "Where does the ==title== element belong?",
            "Answer: ==inside head==. The browser uses it for the tab title; h1 in body is visible on the page.",
        ],
    },
    {
        "id": "guided", "kind": "how", "name": "Guided steps · warm cream",
        "hex": "#F6E9D0", "title": "Build the page one step at a time",
        "rows": [
            "Place <title>Portfolio</title> inside ==head==.",
            "Place <h1>My Portfolio</h1> inside ==body==.",
            "==Reload==. Check the browser tab and the visible heading separately.",
        ],
    },
    {
        "id": "recap", "kind": "sum", "name": "Recap · navy",
        "hex": "#14243A", "title": "What you covered today",
        "rows": [
            "The ==document declaration== selects standards mode.",
            "The ==head== holds metadata; the body holds visible page content.",
            "==Nesting== shows which elements belong inside other elements.",
        ],
    },
    {
        "id": "explanation", "kind": "ex", "name": "Explanation · light sky blue",
        "hex": "#E8F3FA", "title": "An HTML element has a clear structure",
        "rows": [
            "<h1>About</h1> has an ==opening tag==, text content, and a closing tag.",
            "The browser displays About as the page's ==main heading==.",
        ],
    },
]


def contrast_ratio(foreground: str, background: str) -> float:
    """Return WCAG contrast ratio for computed CSS rgb() colors."""
    import re

    def luminance(value: str) -> float:
        channels = [int(part) / 255 for part in re.findall(r"\d+", value)[:3]]
        linear = [channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
                  for channel in channels]
        return sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722)))

    light, dark = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    IMAGES.mkdir(parents=True, exist_ok=True)
    page_errors: list[str] = []
    checks = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        page.goto(BUNDLE.as_uri(), wait_until="load")
        page.wait_for_function("typeof window.setL === 'function' && typeof window.mk === 'function'")

        for card in CARDS:
            page.evaluate(
                """async data => {
                    ++run; paused = true;
                    if (window.speechSynthesis) speechSynthesis.cancel();
                    setL({k:'CARD PREVIEW',title:'Lesson card palette',scenes:[]});
                    const h = mk(run);
                    h.sl = ms => new Promise(resolve => setTimeout(resolve, Math.min(9, Number(ms)||0)));
                    h.pr = async () => {};
                    h.card({k:data.kind,t:data.title,r:data.rows,open:data.kind==='q'});
                    if (data.kind==='q') { await h.show(1); await h.show('all'); }
                    else await h.show('all');
                    await new Promise(resolve => setTimeout(resolve, 450));
                }""",
                card,
            )
            card_state = page.locator("#lp").evaluate(
                """e => ({
                    className:e.className,
                    background:getComputedStyle(e).backgroundColor,
                    titleColor:getComputedStyle(e.querySelector('header')).color,
                    rows:[...e.querySelectorAll('.b')].map(row=>({
                        text:row.innerText.trim(),
                        color:getComputedStyle(row).color,
                        opacity:getComputedStyle(row).opacity,
                        visible:!!(row.offsetWidth||row.offsetHeight),
                        markerRight:row.querySelector('i')?.getBoundingClientRect().right ?? null,
                        textStart:row.getBoundingClientRect().left + parseFloat(getComputedStyle(row).paddingLeft)
                    })),
                    highlight:(() => {const h=e.querySelector('mark')||e.querySelector('.sn.now');const word=h?.querySelector('.tw')||h?.querySelector('.sn')||h;return h ? {
                        background:getComputedStyle(h).backgroundColor,
                        color:getComputedStyle(word).color
                    } : null
                    })()
                })"""
            )
            if len(card_state["rows"]) != len(card["rows"]):
                raise RuntimeError(f"{card['id']}: expected {len(card['rows'])} visible text rows, got {len(card_state['rows'])}")
            if any(not row["visible"] or row["opacity"] != "1" for row in card_state["rows"]):
                raise RuntimeError(f"{card['id']}: a lesson-card row is hidden or dimmed: {card_state}")
            if card["id"] == "guided" and any(
                row["markerRight"] is not None and row["textStart"] <= row["markerRight"] + 8
                for row in card_state["rows"]
            ):
                raise RuntimeError(f"Guided-step number overlaps its text: {card_state}")
            if card_state["highlight"] and card_state["highlight"]["background"] == "rgb(255, 229, 138)":
                raise RuntimeError(f"Bright yellow highlight remains on {card['id']}: {card_state['highlight']}")
            if not card_state["highlight"]:
                raise RuntimeError(f"{card['id']}: preview has no visible spoken-word highlight.")
            ratio = contrast_ratio(card_state["highlight"]["color"], card_state["highlight"]["background"])
            if ratio < 4.5:
                raise RuntimeError(f"{card['id']}: highlight text contrast is only {ratio:.2f}:1.")
            if card["id"] == "question" and "card-abbreviation" in card_state["className"]:
                raise RuntimeError("Question preview unexpectedly has abbreviation styling.")
            page.locator("#lp").screenshot(path=str(IMAGES / f"{card['id']}.png"), animations="disabled")
            checks.append({**card, "render": card_state, "highlight_contrast": ratio})

        browser.close()

    highlight_colors = [item["render"]["highlight"]["background"] for item in checks]
    if len(set(highlight_colors)) != len(highlight_colors):
        raise RuntimeError(f"Card highlights are not unique by role: {dict(zip((c['id'] for c in checks), highlight_colors))}")

    if page_errors:
        raise RuntimeError("Browser errors while rendering lesson cards: " + " | ".join(page_errors))

    cards_html = []
    for card in CARDS:
        cards_html.append(
            '<article class="sample">'
            f'<h2>{escape(card["name"])}</h2><p class="swatch">Background: {escape(card["hex"])}</p>'
            f'<img src="lesson_card_palette/{escape(card["id"])}.png" alt="Fully revealed {escape(card["name"])} lesson card">'
            '</article>'
        )
    gallery = (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Lesson card color preview</title>'
        '<style>body{margin:0;padding:28px;background:#eaf0f4;color:#172536;font:16px/1.5 Segoe UI,Arial,sans-serif}'
        'h1{margin:0 0 6px;font-size:30px} .note{margin:0 0 24px;color:#455768}'
        '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,620px),1fr));gap:22px}'
        '.sample{min-width:0}h2{font-size:18px;margin:0 0 2px}.swatch{font:14px Consolas,monospace;margin:0 0 8px;color:#455768}'
        'img{display:block;width:100%;height:auto;border:1px solid #becbd4;border-radius:8px;box-shadow:0 5px 16px #14243a22}'
        '</style><h1>Lesson card color preview</h1>'
        '<p class="note">Every card below was rendered in the active lesson engine. Text animates in during playback; these frames show the complete revealed state.</p>'
        '<p class="note"><a href="l002_debug_scene_preview.html">Open the real Lesson 2 debugging scene preview, including the editor, browser, Elements evidence, question and answer, and verified fix.</a></p>'
        '<main class="grid">' + ''.join(cards_html) + '</main></html>'
    )
    (OUT / "lesson_card_palette_preview.html").write_text(gallery, encoding="utf-8")
    print(f"Rendered {len(checks)} lesson-card styles to {OUT / 'lesson_card_palette_preview.html'}")
    for card in checks:
        row_opacity = ",".join(row["opacity"] for row in card["render"]["rows"])
        print(f"{card['id']}: {card['render']['background']} | row opacity {row_opacity} | highlight {card['render']['highlight']} | contrast {card['highlight_contrast']:.2f}:1")


if __name__ == "__main__":
    main()
