// Cut a designed card (an HTML page) into layers for the 3D stage: the whole card, the card without its parts, and each part
// alone on a transparent background, with where each part sits on the card (CSS px from the card's centre).
// node tools/snap_parts.js <url> <out dir> <dpr> <part ids, comma separated>
// The page must have #card, parts with class "p" and those ids, and the classes body.solo (one part alone, marked .on) and body.base.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [url, out, dpr, ids] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 800, height: 600 }, deviceScaleFactor: +dpr || 2 });
  await p.goto(url, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  const card = p.locator('#card'), box = await card.boundingBox(), meta = { card: [box.width, box.height], dpr: +dpr, parts: {} };
  await card.screenshot({ path: path.join(out, 'card.png'), omitBackground: true });
  await p.evaluate(() => document.body.classList.add('base')); await card.screenshot({ path: path.join(out, 'card-base.png'), omitBackground: true });
  await p.evaluate(() => document.body.classList.remove('base'));
  for (const id of ids.split(',')) {
    const el = p.locator('#' + id), r = await el.boundingBox();
    meta.parts[id] = [r.x + r.width / 2 - (box.x + box.width / 2), r.y + r.height / 2 - (box.y + box.height / 2), r.width, r.height];
    await p.evaluate((id) => { document.body.classList.add('solo'); document.getElementById(id).classList.add('on'); }, id);
    await el.screenshot({ path: path.join(out, 'part-' + id + '.png'), omitBackground: true });
    await p.evaluate((id) => { document.body.classList.remove('solo'); document.getElementById(id).classList.remove('on'); }, id);
  }
  fs.writeFileSync(path.join(out, 'parts.json'), JSON.stringify(meta, null, 1));
  console.log(JSON.stringify(meta));
  await b.close();
})();
