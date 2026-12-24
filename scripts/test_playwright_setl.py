"""Test whether lesson_studio.html loads correctly in Playwright and setL is defined."""
import subprocess, json, sys, os, tempfile
from pathlib import Path

sys.path.insert(0, ".")
from aivideo.desktop_stage import _browser

template = Path("lesson_studio.html").resolve().as_uri()
print(f"Testing URL: {template}")
print(f"File exists: {Path('lesson_studio.html').exists()}")

# Write a minimal test script
test_js = r"""
const {chromium} = require('playwright-core');
(async () => {
  const browser = await chromium.launch({executablePath: process.argv[2], headless: true});
  const page = await browser.newPage();
  await page.route(/^https?:/, r => r.abort());
  await page.goto(process.argv[3]);
  
  // Check if setL is defined
  const result = await page.evaluate(() => {
    try {
      return {
        hasSetL: typeof setL !== 'undefined',
        hasRun: typeof run !== 'undefined',
        hasL: typeof L !== 'undefined',
        hasMk: typeof mk !== 'undefined',
        hasS6: typeof S6 !== 'undefined',
        error: null
      };
    } catch(e) {
      return {hasSetL: false, error: e.message};
    }
  });
  console.log(JSON.stringify(result));
  await browser.close();
})().catch(e => { console.error('FAIL:', e.message); process.exit(1); });
"""

tmpfile = os.path.join(tempfile.gettempdir(), "test_setl.cjs")
with open(tmpfile, "w") as f:
    f.write(test_js)

browser_path = _browser()
result = subprocess.run(
    ["node", tmpfile, str(browser_path), template],
    capture_output=True, text=True, timeout=30
)

print("stdout:", result.stdout.strip())
print("stderr:", result.stderr.strip()[:300] if result.stderr else "")
print("RC:", result.returncode)
