// Phone capture for edits that point at real elements: full page with fixed bars hidden, each fixed bar shot on its own,
// and the boxes (CSS px at 390 wide) of the elements we highlight. usage: node capture3.js DEMO 'sel1' 'sel2' ...
const {chromium} = require('playwright'); const fs = require('fs');
const [demo, ...sels] = process.argv.slice(2);
const FREEZE = '.kit-fab{display:none!important}*,*::before,*::after{animation-delay:0s!important;animation-duration:0s!important;transition:none!important;scroll-behavior:auto!important}';
(async () => {
  const b = await chromium.launch(); const dir = `cap/${demo}`; fs.mkdirSync(dir, {recursive: true});
  const p = await b.newPage({viewport: {width: 390, height: 844}, deviceScaleFactor: 2.6, isMobile: true, hasTouch: true});
  await p.goto(`http://127.0.0.1:8812/site/demos/${demo}/`, {waitUntil: 'networkidle'}); await p.addStyleTag({content: FREEZE});
  const H = await p.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < H; y += 300) { await p.evaluate((y) => scrollTo(0, y), y); await p.waitForTimeout(50); }
  await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(400);
  const fixed = await p.evaluate(() => [...document.querySelectorAll('body *')].filter((e) => { const s = getComputedStyle(e); const r = e.getBoundingClientRect(); return (s.position === 'fixed' || s.position === 'sticky') && r.height > 20 && r.bottom > 0 && r.top < innerHeight && s.visibility !== 'hidden' && +s.opacity > 0.05 && s.display !== 'none'; })
    .map((e, i) => { e.dataset.fx = i; const r = e.getBoundingClientRect(); return {i, pos: getComputedStyle(e).position, x: r.x, y: r.y, w: r.width, h: r.height}; }));
  const meta = {width: 390, fixed: [], boxes: {}};
  for (const f of fixed) { const file = `p-fixed-${f.i}.png`; await p.screenshot({path: `${dir}/${file}`, clip: {x: f.x, y: Math.max(0, f.y), width: f.w, height: f.h}}); meta.fixed.push({...f, file}); }
  for (const s of sels) meta.boxes[s] = await p.evaluate((s) => [...document.querySelectorAll(s)].slice(0, 6).map((e) => { const r = e.getBoundingClientRect(); return {x: Math.round(r.x), y: Math.round(r.y + scrollY), w: Math.round(r.width), h: Math.round(r.height), t: (e.innerText || e.alt || '').slice(0, 30)}; }), s);
  await p.addStyleTag({content: fixed.filter((f) => f.pos === 'fixed').map((f) => `[data-fx="${f.i}"]`).join(',') + '{visibility:hidden!important}'});
  await p.screenshot({path: `${dir}/p-full.png`, fullPage: true});
  fs.writeFileSync(`${dir}/p-meta.json`, JSON.stringify(meta, null, 1)); console.log(JSON.stringify(meta, null, 1)); await b.close();
})();
