// The pictures of the «محل ما يقفل» clip, from brands/elya/art/street/page.html: each element on its own transparent sheet (2x).
//   node tools/street_art.cjs brands/elya/art/street
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dir = path.resolve(process.argv[2]); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 1000 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(dir, 'page.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  for (const id of ['sign', 'nb1', 'nb2', 'nb3', 'nb4', 'closed', 'open', 'page', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'door'])
    await (await p.$('#' + id)).screenshot({ path: path.join(dir, id + '.png'), omitBackground: true });
  await b.close(); console.log('ok');
})();
