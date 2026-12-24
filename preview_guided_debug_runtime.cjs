const fs = require('node:fs');
const path = require('node:path');

function driver() {
  try { return require('playwright-core'); }
  catch (error) {
    const root = path.join(process.env.LOCALAPPDATA || '', 'ms-playwright-go');
    const versions = fs.readdirSync(root).sort((a, b) => b.localeCompare(a, undefined, {numeric: true}));
    return require(path.join(root, versions[0], 'package'));
  }
}

async function main() {
  const lesson = JSON.parse(fs.readFileSync('output/preview_guided_debug_lesson.json', 'utf8'));
  const pw = driver();
  const browser = await pw.chromium.launch();
  const page = await browser.newPage({viewport: {width: 1280, height: 720}, deviceScaleFactor: 1});
  await page.route(/^https?:/, route => route.abort());
  const template = 'file:///' + path.resolve('aivideo', 'design_stage_v28.html').replace(/\\/g, '/');
  await page.goto(template, {waitUntil: 'load'});
  await page.waitForFunction(() => typeof window.setL === 'function');
  await page.evaluate(l => setL(l), lesson);
  await page.waitForFunction(() => window.L && window.L.scenes.length > 0);
  const dir = 'output/preview_guided_debug';
  fs.mkdirSync(dir, {recursive: true});
  for (let i = 0; i < lesson.scenes.length; i++) {
    // Start the scene but do not wait for its complete narration.  We want a
    // visual checkpoint while the layout is on screen, not a full video run.
    await page.evaluate(index => { play(index); return true; }, i);
    await page.waitForTimeout(1800);
    await page.locator('#screen').screenshot({path: path.join(dir, `scene-${String(i + 1).padStart(2, '0')}.png`)});
  }
  await browser.close();
  console.log(`Rendered ${lesson.scenes.length} checkpoint frames to ${dir}`);
}

main().catch(error => { console.error(error); process.exit(1); });
