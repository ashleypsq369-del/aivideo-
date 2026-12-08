const fs = require('fs');
const path = require('path');

function driver() {
  try { return require('playwright-core'); } catch (e) {
    const root = path.join(process.env.LOCALAPPDATA || '', 'ms-playwright-go');
    const versions = fs.readdirSync(root).sort((a,b)=>b.localeCompare(a,undefined,{numeric:true}));
    return require(path.join(root, versions[0], 'package'));
  }
}

async function capture() {
  const pw = driver();
  // Find chromium executable
  const root = path.join(process.env.LOCALAPPDATA || '', 'ms-playwright-go');
  const versions = fs.readdirSync(root).sort((a,b)=>b.localeCompare(a,undefined,{numeric:true}));
  const pkgRoot = path.join(root, versions[0]);
  // Find chromium in the package
  let chromiumPath = '';
  const chromiumDir = path.join(pkgRoot, 'chromium-linux') || path.join(pkgRoot, 'chromium-win64') || path.join(pkgRoot);
  // Use executablePath from playwright
  const browser = await pw.chromium.launch({channel: undefined});
  const page = await browser.newPage({viewport:{width:1280,height:720}});
  const htmlPath = path.resolve('preview_gp.html');
  await page.goto('file:///' + htmlPath.replace(/\\/g,'/'));
  await page.waitForTimeout(3000);
  await page.screenshot({path:'preview_screenshot.png', fullPage:false});
  await browser.close();
  console.log('Screenshot saved to preview_screenshot.png');
}

capture().catch(e=>{console.error(e);process.exit(1)});
