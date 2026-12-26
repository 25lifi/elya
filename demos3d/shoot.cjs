// Real-browser check of a demo: node shoot.js <name> <out-prefix> [desktop|mobile] [fractions...]
// Scrolls like a visitor (wheel steps), takes screenshots, prints console errors and a rough frame time.
const {chromium, devices} = require('playwright');
(async () => {
  const [name, out, mode = 'desktop', ...fr] = process.argv.slice(2);
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl']});
  const ctx = await b.newContext(mode === 'mobile' ? {...devices['iPhone 13'], deviceScaleFactor: 1} : {viewport: {width: 1440, height: 860}, deviceScaleFactor: 1});
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', (e) => errs.push('PAGEERROR ' + e.message.slice(0, 300)));
  p.on('console', (m) => { if (m.type() === 'error') errs.push('console ' + m.text().slice(0, 300)); });
  await p.goto(`http://127.0.0.1:8813/demos/${name}/`, {waitUntil: 'load'});
  await p.waitForFunction(() => document.documentElement.classList.contains('ready'), null, {timeout: 20000}).catch(() => errs.push('never became ready'));
  await p.waitForTimeout(2600);
  const fracs = fr.length ? fr : [0, 0.2, 0.4, 0.6, 0.8, 1];
  for (let i = 0; i < fracs.length; i++) {
    await p.evaluate((f) => { let y; const m = String(f).match(/^(#[\w-]+)@([\d.]+)$/);   // "#id@0.4" = 40% through that section (pin spacer included)
      if (m) { const e = document.querySelector(m[1]), sp = e.closest('.pin-spacer') || e, r = sp.getBoundingClientRect(); y = scrollY + r.top + (r.height - innerHeight) * +m[2]; }
      else y = (document.documentElement.scrollHeight - innerHeight) * +f;
      window.scrollTo(0, y); }, fracs[i]);
    await p.waitForTimeout(1700);
    await p.screenshot({path: `${out}-${mode}-${i}.png`});
  }
  const h = await p.evaluate(() => document.documentElement.scrollHeight);
  console.log(name, mode, 'height', h, errs.length ? '\n' + [...new Set(errs)].join('\n') : 'no errors');
  await b.close();
})();
