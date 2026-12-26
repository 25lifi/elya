// real demo sites as pictures for 3D screens: sq = square first screens (cube faces), ph = long phone pages (scrolled inside the 3D phone), dt = long desktop pages (laptop).
// Prices, sticky bars and the floating button are hidden (never a price in a clip); the "example design" ribbon stays.
const { chromium } = require('playwright');
(async () => {
  const [mode, ...ids] = process.argv.slice(2); const b = await chromium.launch(); const sq = mode === 'sq', dt = mode === 'dt';
  await Promise.all(ids.map(async id => {
    const c = await b.newContext({ viewport: sq ? { width: 700, height: 700 } : dt ? { width: 1280, height: 800 } : { width: 390, height: 844 }, deviceScaleFactor: sq || dt ? 2 : 3, isMobile: !sq && !dt, hasTouch: !sq && !dt, reducedMotion: 'reduce' });
    const p = await c.newPage(); await p.goto(`http://127.0.0.1:8814/site/demos/${id}/`, { waitUntil: 'load', timeout: 40000 }).catch(e => console.log(id, e.message)); await p.waitForTimeout(2000);
    if (id === 'flowers') await p.addStyleTag({ content: '.petal~*,h1,h1~*:not(.petal){position:relative;z-index:1}' });      // the pink petal lay over the last letter of the headline
    if (!sq) { const h = await p.evaluate(() => document.documentElement.scrollHeight); for (let y = 0; y < Math.min(h, 4500); y += 600) { await p.evaluate(y => scrollTo(0, y), y); await p.waitForTimeout(120); } await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(400); }
    await p.evaluate(() => {
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); const hit = []; while (w.nextNode()) if (/ر\.س|ريال|﷼|SAR/.test(w.currentNode.data)) hit.push(w.currentNode.parentElement); hit.forEach(e => e.style.visibility = 'hidden');
      for (const e of document.querySelectorAll('body *')) { const s = getComputedStyle(e); if (s.position === 'fixed' && !/نموذج تصميم/.test(e.textContent)) e.style.display = 'none'; else if (s.position === 'sticky') { e.style.position = 'relative'; e.style.top = e.style.bottom = 'auto'; } }
    });
    const H = sq ? 700 : Math.min(3400, await p.evaluate(() => document.documentElement.scrollHeight));
    await p.screenshot({ path: `${__dirname}/art/${mode}/${id}.png`, fullPage: !sq, clip: { x: 0, y: 0, width: sq ? 700 : dt ? 1280 : 390, height: H } }); console.log(id, H); await c.close();
  })); await b.close();
})();
