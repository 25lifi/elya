// find elements that stick out of the phone viewport (cause sideways scroll)
const {chromium, devices} = require('playwright');
(async () => { const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await (await b.newContext({...devices['iPhone 13'], deviceScaleFactor: 1})).newPage();
  await p.goto(`http://127.0.0.1:8813/demos/${process.argv[2]}/`); await p.waitForTimeout(3500);
  console.log(await p.evaluate(() => { const w = innerWidth, out = []; document.querySelectorAll('.dom *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width && (r.right > w + 2 || r.left < -2)) { let a = e, clipped = false; while ((a = a.parentElement) && a !== document.body) { const o = getComputedStyle(a).overflowX; if (o !== 'visible') { clipped = true; break; } } if (!clipped) out.push(e.tagName + '.' + String(e.className.baseVal ?? e.className).slice(0, 40) + ' ' + Math.round(r.left) + '..' + Math.round(r.right)); } }); return {w, sw: document.documentElement.scrollWidth, out: out.slice(0, 12)}; }));
  await b.close(); })();
