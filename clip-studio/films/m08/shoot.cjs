// «أوضح؟»: the pages (from the demo sites, served at :8814 from the repository), the letter board and the logo as pictures → OUT folder. node films/m08/shoot.cjs OUT
const { chromium } = require('playwright'), path = require('path');
const LET = [['م'], ['و', 'ق'], ['ع', 'ك'], ['م', 'ش', 'و', 'ش']], SZ = [286, 224, 172, 124], TOP = [40, 420, 744, 1000];
(async () => { const o = process.argv[2], only = process.argv[3], b = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist'] });
  for (const id of only === 'chart' ? [] : ['burger', 'salon', 'build', 'travel']) {
    const c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, reducedMotion: 'reduce' }), p = await c.newPage(); await p.goto(`http://127.0.0.1:8814/site/demos/${id}/`, { waitUntil: 'load' }); await p.waitForTimeout(id === 'burger' ? 9000 : 1800);
    await p.evaluate(() => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), hit = []; while (w.nextNode()) if (/ر\.س|ريال|﷼|SAR/.test(w.currentNode.data)) hit.push(w.currentNode.parentElement); hit.forEach(e => e.style.visibility = 'hidden');
      for (const e of document.querySelectorAll('body *')) { const s = getComputedStyle(e); if (s.position === 'fixed' && !/نموذج تصميم/.test(e.textContent)) e.style.display = 'none'; } });
    await p.screenshot({ path: path.join(o, id + '.png'), clip: { x: 0, y: 0, width: 390, height: 800 } }); await c.close(); }
  const p = await b.newPage({ viewport: { width: 1000, height: 1240 } });
  await p.setContent(`<style>*{margin:0}body{background:transparent;font-family:Alexandria}#b{position:absolute;inset:0;border-radius:34px;background:radial-gradient(120% 90% at 50% 42%,#fffdf6 0,#fff4dc 55%,#f0dcb4 100%);color:#14100c}
    .r{position:absolute;left:0;right:0;display:flex;direction:rtl;justify-content:center;font-weight:800;line-height:1.16}.l{position:absolute;height:5px;left:120px;right:120px;border-radius:3px}</style><div id=b>${LET.map((r, i) => `<div class=r style="top:${TOP[i]}px;font-size:${SZ[i]}px;gap:${[0, 120, 130, 92][i]}px">${r.map(x => `<span>${x}</span>`).join('')}</div>`).join('')}
    <div class=l style="top:728px;background:#17a673"></div><div class=l style="top:982px;background:#e2413a"></div></div>`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300); await p.screenshot({ path: path.join(o, 'chart.png'), omitBackground: true });
  await p.setViewportSize({ width: 1000, height: 420 }); await p.goto('file://' + __dirname + '/img/logo.svg'); const svg = await p.evaluate(() => document.documentElement.outerHTML); await p.goto('about:blank'); await p.setContent(`<style>*{margin:0}svg{position:absolute;left:100px;top:0;width:800px;height:420px}</style>${svg}`); await p.screenshot({ path: path.join(o, 'logo.png'), omitBackground: true });
  await b.close(); })();
