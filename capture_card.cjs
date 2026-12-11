const fs = require('fs');
const path = require('path');

function driver() {
  try { return require('playwright-core'); }
  catch (e) {
    const root = path.join(process.env.LOCALAPPDATA || '', 'ms-playwright-go');
    const versions = fs.readdirSync(root).sort((a,b)=>b.localeCompare(a,undefined,{numeric:true}));
    return require(path.join(root, versions[0], 'package'));
  }
}

async function capture() {
  const pw = driver();
  const browser = await pw.chromium.launch();
  const page = await browser.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1.5});
  await page.route(/^https?:/, r => r.abort());

  // Keep this standalone preview on the active production renderer too.
  const htmlPath = 'file:///' + path.resolve('aivideo','design_stage_v18.html').replace(/\\/g,'/');
  await page.goto(htmlPath);
  await page.clock.install({time: new Date('2025-01-01T00:00:00Z')});
  await page.clock.pauseAt(new Date('2025-01-01T00:01:00Z'));

  // Build a gp card lesson with the FULL rows (no truncation)
  const lesson = {
    k: "guided_practice",
    title: "Step 4: guided practice",
    scenes: [{
      n: "Step 4",
      s: [{
        win: "lb",
        card: {
          k: "gp",
          t: "Step 4: guided practice",
          r: [
            "Open your terminal and run pwd. The path printed tells you exactly which folder the terminal is working in right now.",
            "Use mkdir to create your own project folder with any name you choose, then use cd to move into it.",
            "Run touch to create index.html, style.css and script.js, then run ls. These three files are the standard set for every website.",
            "Run pwd to confirm your folder path, then ls to confirm all three files exist. That is the complete deliverable.",
            "index.html holds the page content, style.css controls its appearance, and script.js adds interactivity."
          ]
        },
        show: "all",
        say: "Run pwd to confirm your folder path.",
        wps: 2.6,
        w: 8000
      }]
    }]
  };

  await page.evaluate(async (l) => {
    setL(l);
    // Show the lb window directly
    show('lb');
    // Set the card
    const h = mk(1);
    h.card(l.scenes[0].s[0].card);
    // Reveal all rows
    const cb = document.getElementById('cb');
    [...cb.children].forEach(r => r.classList.add('on'));
  }, lesson);

  // Set caption text to match what real video would show
  await page.evaluate(async () => {
    const say = document.getElementById('say');
    if (say) {
      say.innerHTML = '<span class="w now">Run</span> <span class="w">pwd</span> <span class="w">to</span> <span class="w">confirm</span> <span class="w">your</span> <span class="w">folder</span> <span class="w r">path.</span>';
    }
  });

  // Screenshot just the screen element
  const screen = await page.$('#screen');
  await screen.screenshot({path: 'card_preview.png', type: 'png'});
  await browser.close();
  console.log('Saved card_preview.png');
}

capture().catch(e => { console.error(e); process.exit(1); });
