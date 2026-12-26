// Shoot a clip on the Élya film stage (studio3/stage, built from demos3d/stage), one frame at a time.
// usage: node stage_film.js clips/c01.json [--frames=0,45,90] [--scale=0.5]
//   --frames  only these frame numbers (quick look at the framing), written to cap/stage/<name>-test
//   --scale   smaller picture for a fast preview
const {chromium} = require('playwright'); const fs = require('fs'), path = require('path');
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const ROOT = process.env.ROOT || 'http://127.0.0.1:8812';
const arg = (k) => (process.argv.find((a) => a.startsWith(`--${k}=`)) || '').slice(k.length + 3);
const only = arg('frames').split(',').filter(Boolean).map(Number), scale = +(arg('scale') || 1);
const {name, w = 1080, h = 1920, fps = 30, dur} = spec;
const out = path.join(__dirname, 'cap/stage', name + (only.length ? '-test' : '')); fs.mkdirSync(out, {recursive: true});
(async () => {
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl']});
  const p = await b.newPage({viewport: {width: Math.round(w * scale), height: Math.round(h * scale)}, deviceScaleFactor: 1});
  const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300))); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text().slice(0, 300)); });
  await p.goto(ROOT + '/studio3/stage/index.html'); await p.waitForFunction('window.ready === 1');
  if (process.env.TWICE) await p.evaluate(() => { window.__twice = 1; });
  await p.evaluate((s) => window.__load(s), spec);
  const N = Math.round(dur * fps), list = only.length ? only : [...Array(N).keys()], t0 = Date.now();
  for (const i of list) {
    await p.evaluate((i) => window.__render(i), i);
    await p.screenshot({path: path.join(out, 'f' + String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 93});
    if (!only.length && i % 30 === 0) console.log(name, 'frame', i, '/', N, Math.round((Date.now() - t0) / 1000) + 's');
  }
  console.log(name, 'done', list.length, 'frames', errs.length ? '\n' + [...new Set(errs)].join('\n') : 'no errors');
  await b.close();
})();
