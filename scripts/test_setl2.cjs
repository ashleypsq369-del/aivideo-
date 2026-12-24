// Test whether lesson_studio.html loads setL correctly in Playwright
const root = process.env.LOCALAPPDATA + '\\ms-playwright-go';
const fs = require('node:fs');
const versions = fs.readdirSync(root).sort((a,b)=>b.localeCompare(a,undefined,{numeric:true}));
const pw = require(root + '\\' + versions[0] + '\\package');

(async () => {
  const browser = await pw.chromium.launch({executablePath: process.argv[2], headless: true});
  try {
    const page = await browser.newPage({viewport:{width:1280,height:720}});
    await page.route(/^https?:/, r => r.abort());
    
    // Listen for page errors
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('console', m => { if (m.type()==='error') errors.push('console.error: '+m.text()); });
    
    await page.goto(process.argv[3]);
    await page.waitForLoadState('load');
    
    // Small wait for JS to execute
    await new Promise(r => setTimeout(r, 500));
    
    const result = await page.evaluate(() => ({
      hasSetL: typeof setL !== 'undefined',
      hasRun:  typeof run  !== 'undefined',
      hasMk:   typeof mk   !== 'undefined',
      hasS6:   typeof S6   !== 'undefined',
      setLType: typeof setL,
    }));
    
    console.log('Page check:', JSON.stringify(result));
    if (errors.length) {
      console.log('Page errors:', errors.slice(0,5).join(' | '));
    } else {
      console.log('No page errors.');
    }
  } finally {
    await browser.close();
  }
})().catch(e => { console.error('FAIL:', e.message); process.exit(1); });
