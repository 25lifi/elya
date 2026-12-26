// Capture home pages of several demos: phone full page + desktop first screen.
const {chromium} = require('playwright');
const demos = process.argv.slice(2);
const FREEZE = '.kit-fab{display:none!important}*,*::before,*::after{animation-delay:0s!important;animation-duration:0s!important;transition:none!important;scroll-behavior:auto!important}';
(async () => {
  const b = await chromium.launch();
  for (const d of demos) {
    require('fs').mkdirSync(`cap/${d}`, {recursive: true});
    for (const [dev, vp, dpr] of [['phone', {width: 390, height: 844}, 2.6], ['desk', {width: 1440, height: 900}, 1]]) {
      const p = await b.newPage({viewport: vp, deviceScaleFactor: dpr, isMobile: dev === 'phone', hasTouch: dev === 'phone'});
      await p.goto(`http://127.0.0.1:8812/site/demos/${d}/`, {waitUntil: 'networkidle'}); await p.addStyleTag({content: FREEZE});
      const H = await p.evaluate(() => document.documentElement.scrollHeight);
      for (let y = 0; y < H; y += 300) { await p.evaluate((y) => scrollTo(0, y), y); await p.waitForTimeout(50); }
      await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(400);
      await p.screenshot({path: `cap/${d}/${dev}-home.png`, fullPage: true});
      await p.close();
    }
    console.log('captured', d);
  }
  await b.close();
})();
