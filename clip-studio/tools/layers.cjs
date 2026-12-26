// A real page's first screen split into the layers it is built from (background, photo, words, buttons, top bar), each a PNG
// with a transparent ground, plus a short scroll of the same page as a screen sequence: the material for the "exploded site" shot.
//   node tools/layers.cjs <url> <out-dir> <screen-dir>   (390x844 css; layers at dpr 3, the screen at dpr 2, 30 fps)
//   then: python3 tools/layers_crop.py <out-dir>   (the main button's label alone, for the gold button)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [url, out, scr] = process.argv.slice(2);
const L = {           // which parts each layer keeps visible (everything else hidden, the page ground transparent)
  bg:     { css: 'body *{visibility:hidden!important}', opaque: true },
  photo:  { css: '*{visibility:hidden!important} .hero,.hero img{visibility:visible!important} .hero .t,.hero .t *{visibility:hidden!important}' },
  words:  { css: '*{visibility:hidden!important} .hero .t span,.hero .t h1,.hero .t p,.hero .t h1 *,.hero .t p *{visibility:visible!important}' },
  button: { css: '*{visibility:hidden!important} .hero .row a.btn:not(.l){visibility:visible!important}' },
  ghost:  { css: '*{visibility:hidden!important} .hero .row a.btn.l{visibility:visible!important}' },
  label:  { css: '*{visibility:hidden!important} .hero .row a.btn:not(.l){visibility:visible!important;background:transparent!important;box-shadow:none!important;border-color:transparent!important}' },
  chrome: { css: '*{visibility:hidden!important} .kit-ribbon,.kit-ribbon *,header.top,header.top *,.kit-fab,.kit-fab *{visibility:visible!important}' },
  full:   { css: '', opaque: true },
};
(async () => {
  const b = await chromium.launch(); fs.mkdirSync(out, { recursive: true }); fs.mkdirSync(scr, { recursive: true }); const boxes = {};
  for (const [name, l] of Object.entries(L)) {
    const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3 });
    await p.goto(url, { waitUntil: 'networkidle' }); await p.waitForTimeout(1800);
    await p.addStyleTag({ content: (l.opaque ? '' : 'html,body{background:transparent!important}') + l.css + ' *{animation:none!important;transition:none!important}' });
    await p.waitForTimeout(200); await p.screenshot({ path: path.join(out, name + '.png'), omitBackground: !l.opaque });
    if (name === 'full') for (const [k, s] of [['button', '.hero .row a.btn:not(.l)'], ['ghost', '.hero .row a.btn.l'], ['photo', '.hero img'], ['header', 'header.top']]) {
      boxes[k] = await p.$eval(s, e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height, getComputedStyle(e).borderRadius]; }); }
    await p.close();
  }
  fs.writeFileSync(path.join(out, 'boxes.json'), JSON.stringify({ css: [390, 844], dpr: 3, boxes }, null, 1));
  // the screen: the same page, still for a moment, then a slow scroll down through the collections and a pause
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  await p.goto(url, { waitUntil: 'networkidle' }); await p.waitForTimeout(1800);
  const fps = 30, n = 150, ease = u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
  for (let i = 0; i < n; i++) {
    const t = i / fps, y = 760 * ease(Math.max(0, Math.min(1, (t - 0.8) / 2.6)));
    await p.evaluate(y => window.scrollTo(0, y), y); await p.waitForTimeout(i ? 25 : 300);
    await p.screenshot({ path: path.join(scr, `f${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 86 });
  }
  fs.writeFileSync(path.join(scr, 'meta.json'), JSON.stringify({ fps, n, w: 780, h: 1688, src: url }));
  await b.close(); console.log(JSON.stringify(boxes));
})();
