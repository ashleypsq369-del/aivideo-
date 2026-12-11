const path = require('path');
function driver() {
  try { return require('playwright-core'); }
  catch (e) {
    const root = path.join(process.env.LOCALAPPDATA || '', 'ms-playwright-go');
    const v = require('fs').readdirSync(root).sort((a,b)=>b.localeCompare(a,undefined,{numeric:true}));
    return require(path.join(root, v[0], 'package'));
  }
}
async function run() {
  const pw = driver();
  const br = await pw.chromium.launch();
  const pg = await br.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1.5});
  await pg.route(/^https?:/,r=>r.abort());
  // Use the same v18 runtime as production capture.  The legacy root
  // template no longer exports the runtime API reliably.
  await pg.goto('file:///'+path.resolve('aivideo','design_stage_v18.html').replace(/\\/g,'/'));
  await pg.waitForTimeout(500);
  const sc = await pg.$('#screen');

  // ── Terminal scene ──
  await pg.evaluate(()=>{
    show('tm');
    var h=mk(++run);
    h.tm('bash');
    tl=[
      '<div><span style="color:#8AE234">learner@lab:~/codelaunch-site$</span> touch index.html style.css script.js</div>',
      '<div><span style="color:#8AE234">learner@lab:~/codelaunch-site$</span> pwd</div>',
      '<div>/home/learner/codelaunch-site</div>',
      '<div><span style="color:#8AE234">learner@lab:~/codelaunch-site$</span> ls</div>',
      '<div>index.html  script.js  style.css</div>',
      '<div><span style="color:#8AE234">learner@lab:~/codelaunch-site$</span> <span class="caret"></span></div>',
    ];
    trender();
    document.getElementById('say').innerHTML='<span class="w r">Run</span> <span class="w now">ls</span> <span class="w">to</span> <span class="w">see</span> <span class="w">the</span> <span class="w">three</span> <span class="w r">files.</span>';
  });
  await pg.waitForTimeout(400);
  await sc.screenshot({path:'preview_terminal.png'});

  // ── Card (gp) scene ──
  await pg.evaluate(()=>{
    show('lb');
    var h=mk(++run);
    h.card({k:'gp',t:'Step 4: guided practice',r:[
      'Open your terminal and run pwd. The path printed tells you exactly which folder the terminal is working in right now.',
      'Use mkdir to create your own project folder with any name you choose, then use cd to move into it.',
      'Run touch to create index.html, style.css and script.js, then run ls. These three files are the standard set for every website.',
      'Run pwd to confirm your folder path, then ls to confirm all three files exist. That is the complete deliverable.',
      'index.html holds the page content, style.css controls its appearance, and script.js adds interactivity.'
    ]});
    [...document.getElementById('cb').children].forEach(r=>r.classList.add('on'));
    document.getElementById('say').innerHTML='<span class="w r">Run</span> <span class="w now">pwd</span> <span class="w">to</span> <span class="w">confirm</span> <span class="w">your</span> <span class="w r">folder.</span>';
  });
  await pg.waitForTimeout(400);
  await sc.screenshot({path:'preview_card.png'});

  await br.close();
  console.log('Done: preview_terminal.png  preview_card.png');
}
run().catch(e=>{console.error(e);process.exit(1);});
