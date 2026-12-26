// The pictures of the «الخيط الذهبي» clip, from brands/elya/art/thread/page.html: the whole page, the page without its pieces
// (what shows behind them once they land), each piece on its own transparent sheet, and boxes.json (where each piece sits on the page, css px).
//   node tools/thread_art.cjs brands/elya/art/thread
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
(async () => {
  const dir = path.resolve(process.argv[2]); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 450, height: 975 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(dir, 'page.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  const box = async s => p.$eval(s, e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; });
  const page = await p.$('#page'); const pb = await box('#page'); const rel = r => [r[0] - pb[0], r[1] - pb[1], r[2], r[3]];
  const B = { css: [pb[2], pb[3]], boxes: { hero: rel(await box('#hero')), menu: rel(await box('#menu')), map: rel(await box('#map .map')), hours: rel(await box('#hours')), button: rel(await box('#cta .btn')) } };
  await p.addStyleTag({ content: '#bubble, #card { display: none }' }); await page.screenshot({ path: path.join(dir, 'page.png') });
  await p.addStyleTag({ content: '#bubble, #card { display: block }' });
  // the pieces cut from the page, each exactly as it sits there
  for (const [n, s] of [['hero', '#hero'], ['menu', '#menu'], ['hours', '#hours'], ['button', '#cta .btn']]) await (await p.$(s)).screenshot({ path: path.join(dir, `piece-${n}.png`), omitBackground: true });
  // the page with its pieces taken out (dark wells where they go)
  const q = await b.newPage({ viewport: { width: 450, height: 975 }, deviceScaleFactor: 2 });      // a fresh load, so nothing has scrolled
  await q.goto('file://' + path.join(dir, 'page.html')); await q.evaluate(() => document.fonts.ready);
  await q.addStyleTag({ content: '#hero > *, #menu > *, #hours > *, #cta .btn > * { visibility: hidden } #hero { background: #120c08 } #cta .btn { background: #120c08; color: transparent } #bubble, #card { display: none }' });
  await q.waitForTimeout(200); await (await q.$('#page')).screenshot({ path: path.join(dir, 'page-empty.png') });
  // the loose pieces that are not cut from the page: the chat message and the business card (drawn alone, so nothing clips them)
  await p.addStyleTag({ content: '#page { display: none } body { padding: 10px }' });
  await (await p.$('#bubble')).screenshot({ path: path.join(dir, 'piece-bubble.png'), omitBackground: true });
  await (await p.$('#card')).screenshot({ path: path.join(dir, 'piece-card.png'), omitBackground: true });
  B.loose = { bubble: await box('#bubble'), card: await box('#card') };
  fs.writeFileSync(path.join(dir, 'boxes.json'), JSON.stringify(B, null, 1)); console.log(JSON.stringify(B.boxes)); await b.close();
})();
