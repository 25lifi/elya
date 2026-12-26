// Capture real pages of a demo site (phone + desktop) as tall screenshots, plus element boxes for cursor targets.
const {chromium} = require('playwright');
const [demo, out] = process.argv.slice(2);
const base = 'http://127.0.0.1:8811/demos/' + demo + '/';
const routes = {home: '', menu: '#/menu', pizza: '#/menu/pizza', reserve: '#/reserve'};
const FREEZE = '.kit-fab{display:none!important}*,*::before,*::after{animation-delay:0s!important;animation-duration:0s!important;transition:none!important;scroll-behavior:auto!important}';
(async () => {
  const b = await chromium.launch(); const meta = {};
  for (const [dev, vp, dpr] of [['phone', {width: 390, height: 844}, 2.6], ['desk', {width: 1440, height: 900}, 1]]) {
    const p = await b.newPage({viewport: vp, deviceScaleFactor: dpr, isMobile: dev === 'phone', hasTouch: dev === 'phone'});
    for (const [name, h] of Object.entries(routes)) {
      if (dev === 'desk' && name !== 'home' && name !== 'menu') continue;
      await p.goto(base + h, {waitUntil: 'networkidle'}); await p.addStyleTag({content: FREEZE});
      // walk down the page so scroll-triggered reveals fire, then back to top
      const H = await p.evaluate(() => document.documentElement.scrollHeight);
      for (let y = 0; y < H; y += 300) { await p.evaluate((y) => scrollTo(0, y), y); await p.waitForTimeout(60); }
      await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(400);
      await p.screenshot({path: `${out}/${dev}-${name}.png`, fullPage: true});
      meta[`${dev}-${name}`] = await p.evaluate(() => {
        const box = (sel) => { const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); return [r.x, r.y + scrollY, r.width, r.height]; };
        const btns = [...document.querySelectorAll('a,button')].filter((e) => e.offsetParent).slice(0, 40).map((e) => { const r = e.getBoundingClientRect(); return [e.textContent.trim().slice(0, 30), Math.round(r.x), Math.round(r.y + scrollY), Math.round(r.width), Math.round(r.height)]; });
        return {w: innerWidth, h: document.documentElement.scrollHeight, btns};
      });
    }
    await p.close();
  }
  require('fs').writeFileSync(out + '/meta.json', JSON.stringify(meta, null, 1)); await b.close();
})();
