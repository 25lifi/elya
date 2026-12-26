const {chromium, devices} = require('playwright');
(async () => { const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await (await b.newContext({...devices['iPhone 13'], deviceScaleFactor: 1})).newPage();
  await p.goto(`http://127.0.0.1:8813/demos/${process.argv[2]}/`); await p.waitForTimeout(3000);
  console.log(JSON.stringify(await p.evaluate(async (sel) => { const e = document.querySelector(sel), par = e.parentElement; const r0 = par.getBoundingClientRect(); window.scrollTo(0, scrollY + r0.top + (r0.height - innerHeight) * 0.5); await new Promise((r) => setTimeout(r, 900));
    const cs = getComputedStyle(e), r = e.getBoundingClientRect(), pr = par.getBoundingClientRect(); const chain = []; let a = e; while ((a = a.parentElement)) { const c = getComputedStyle(a); if (c.overflowX !== 'visible' || c.overflowY !== 'visible' || c.transform !== 'none' || c.contain !== 'none') chain.push(a.tagName + '.' + a.className + ' ox=' + c.overflowX + ' oy=' + c.overflowY + ' tf=' + c.transform.slice(0, 20)); }
    return {pos: cs.position, top: cs.top, h: r.height, rectTop: r.top, parTop: pr.top, parH: pr.height, vh: innerHeight, chain}; }, process.argv[3])));
  await b.close(); })();
