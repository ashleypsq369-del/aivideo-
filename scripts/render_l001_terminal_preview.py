"""Render L001's PowerShell file-creation sequence in the active player."""
from __future__ import annotations

import sys
from html import escape
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from aivideo.desktop_lesson import _shell_commands


OUT = ROOT / "output" / "previews"
IMAGE = OUT / "l001_powershell_terminal.png"
TEMPLATE = ROOT / "aivideo" / "design_stage_v28.html"
CODE = "mkdir codelaunch-site\ncd codelaunch-site\nNew-Item index.html,style.css,script.js\npwd\nls"
NARRATION = (
    "In PowerShell, make the project folder and move into it. New-Item creates the three files. "
    "Now run P W D, a PowerShell alias for Get-Location, to confirm the current path. "
    "Then run L S, an alias for Get-ChildItem, to list the files in this folder."
)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    page_errors: list[str] = []
    commands = _shell_commands(CODE, language="powershell")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        page.goto(TEMPLATE.as_uri(), wait_until="load")
        page.wait_for_function("typeof window.setL === 'function' && typeof window.step === 'function'")
        page.evaluate("setL({k:'L001 TERMINAL PREVIEW',title:'Create and verify the project files',scenes:[]})")
        page.evaluate("""() => {
          ++run; paused = true;
          if (window.speechSynthesis) speechSynthesis.cancel();
          const h = window.__terminalPreviewH = mk(run);
          h.sl = async () => {};
          h.say = async () => {};
        }""")
        page.evaluate("async data => { await step(window.__terminalPreviewH, data); }", {
            "win": "tm", "tm": "ps", "run": commands, "say": NARRATION,
        })
        page.wait_for_timeout(180)
        text = page.locator("#tm").inner_text()
        expected = ["codelaunch-site", "index.html", "style.css", "script.js"]
        missing = [item for item in expected if item not in text]
        if missing:
            raise RuntimeError(f"PowerShell preview is missing created/listed content {missing}; terminal text was: {text}")
        page.locator("#screen").screenshot(path=str(IMAGE), animations="disabled")
        browser.close()
    if page_errors:
        raise RuntimeError("Browser errors in terminal preview: " + " | ".join(page_errors))
    html = (
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>L001 PowerShell terminal preview</title><style>body{margin:0;padding:24px;background:#eaf0f4;color:#172536;font:16px/1.5 Segoe UI,Arial,sans-serif}'
        'img{display:block;width:min(100%,1280px);height:auto;border:1px solid #becbd4;border-radius:8px;box-shadow:0 5px 16px #14243a22}'
        'pre{white-space:pre-wrap;background:#142238;color:#f4f7fa;padding:16px;border-radius:8px;max-width:1200px}</style>'
        '<h1>L001 · PowerShell command preview</h1><p>The same five commands are used for the typed input and the simulated file-system output.</p>'
        f'<pre>{escape(CODE)}</pre><p>{escape(NARRATION)}</p><img src="l001_powershell_terminal.png" alt="PowerShell creates and lists the L001 project files">'
        '</html>'
    )
    (OUT / "l001_terminal_preview.html").write_text(html, encoding="utf-8")
    print(f"Rendered PowerShell command and file listing to {OUT / 'l001_terminal_preview.html'}")


if __name__ == "__main__":
    main()
