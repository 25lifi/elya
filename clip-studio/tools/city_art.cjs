// The page of the «اسمك يصير مدينة» clip, from brands/elya/art/city/page.html: page.png (2x) and boxes.json (each block's box, css px).
//   node tools/city_art.cjs brands/elya/art/city
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = path.resolve(process.argv[2]); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 450, height: 975 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(dir, 'page.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await (await p.$('#page')).screenshot({ path: path.join(dir, 'page.png') });
  const boxes = await p.evaluate(() => { const o = {}; const r0 = document.querySelector('#page').getBoundingClientRect();
    for (const e of document.querySelectorAll('[data-b]')) { const r = e.getBoundingClientRect(); o[e.dataset.b] = [r.left - r0.left, r.top - r0.top, r.width, r.height]; } return o; });
  fs.writeFileSync(path.join(dir, 'boxes.json'), JSON.stringify({ css: [450, 975], boxes }, null, 1)); await b.close(); console.log(JSON.stringify(boxes));
})();
