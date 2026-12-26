// Film a real Élya site while it runs: the page's clock is held and moved one frame at a time, so the 3D, the scroll
// motion and the CSS animations all land exactly on the frame grid, however slow this machine draws.
// usage: node live.js spec.json      spec: {name, url, w, h, dpr, fps, dur, wait, scroll:[[t,y,ease]], ptr:[[t,x,y]], taps:[[t,x,y]], css}
//   y: px, or "50%" of the scroll range, or "sel:<css>@0.3" (element top at 30% of the screen), or "sel:<css>+900" (that far past it)
//   the pointer is part of the picture: on a desktop page an arrow glides to every tap target and presses it, on a phone page a touch dot
//   shows where the finger lands. taps: [[t, "css" | x, y?, glideSeconds?]]  ptr: [[t, x, y]] resting points (px, or 0..1 of the screen)
//   now: "2026-12-23T17:30:00Z" the page's Date.now starts there (opening hours, countdowns)
//   scheme0: "light"|"dark" at the start; scheme: [[t, "dark"]] the phone's setting flips at t
//   js: [[t, "page code"]] run once at t (e.g. set a date field, whose native picker a screenshot cannot show); type: [[t0, t1, "css", "text"]] typed letter by letter
//   a target written "~css" is pressed for the picture only (no real click: for a button that would leave the page)
//   swipes: [[t0, t1, x, y0, y1]] (0..1 of the screen) draws the finger while the page scrolls.  cursor: false films without any pointer.
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const ROOT = process.env.ROOT || 'http://127.0.0.1:8814';
const {name, url, w = 390, dpr = 2, fps = 30, dur = 6, wait = 600} = spec;
// bar: a phone status bar (clock, signal, battery) of that many px above the page, and the home line below, as on a real phone:
// the page gets the screen minus the bar, and every frame is completed to the full screen after filming
const bar = spec.bar || 0, h = (spec.h || 694) - bar;
const PHONE_UI = (w, H, bar) => `<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><body style="margin:0;background:transparent;width:${w}px;height:${H}px;position:relative;font:600 16px -apple-system,'SF Pro Text',system-ui,sans-serif;color:#fff">
<div style="position:absolute;left:0;top:0;width:${w * 0.29}px;height:${bar}px;display:flex;align-items:center;justify-content:center;padding-top:17px;box-sizing:border-box;letter-spacing:-.2px">9:41</div>
<svg style="position:absolute;right:${w * 0.065}px;top:${bar / 2 + 1.5}px" width="70" height="14" viewBox="0 0 70 14" fill="#fff"><rect x="0" y="9" width="3" height="4" rx=".8"/><rect x="4.6" y="6.6" width="3" height="6.4" rx=".8"/><rect x="9.2" y="3.8" width="3" height="9.2" rx=".8"/><rect x="13.8" y="1" width="3" height="12" rx=".8"/>
<path d="M30 3.2c2.7 0 5.1 1 6.9 2.8l-1.3 1.3a7.9 7.9 0 0 0-11.2 0l-1.3-1.3A9.7 9.7 0 0 1 30 3.2zm0 3.9c1.6 0 3.1.6 4.2 1.7l-1.3 1.3a4.1 4.1 0 0 0-5.8 0l-1.3-1.3A5.9 5.9 0 0 1 30 7.1zm0 3.7c.6 0 1.2.2 1.6.7L30 13.1l-1.6-1.6c.4-.5 1-.7 1.6-.7z"/>
<rect x="43.5" y="1.5" width="22" height="11" rx="3.2" fill="none" stroke="#fff" stroke-opacity=".45"/><rect x="45.2" y="3.2" width="18.6" height="7.6" rx="1.8"/><rect x="66.6" y="5" width="1.6" height="4" rx=".8" fill-opacity=".5"/></svg>
<div style="position:absolute;left:50%;bottom:8px;width:${w * 0.355}px;height:5px;margin-left:${-w * 0.1775}px;border-radius:3px;background:rgba(255,255,255,.82)"></div></body>`;
const out = path.join(__dirname, 'cap/live', name); fs.rmSync(out, {recursive: true, force: true}); fs.mkdirSync(out, {recursive: true});
const E = {lin: (u) => u, inOut: (u) => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, out: (u) => 1 - Math.pow(1 - u, 3), sine: (u) => -(Math.cos(Math.PI * u) - 1) / 2};
const K = (t, keys) => { if (!keys || !keys.length) return null; if (t <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) { const a = keys[i - 1], b = keys[i]; if (t <= b[0]) { const u = E[b[b.length - 1]] ? E[b[b.length - 1]]((t - a[0]) / (b[0] - a[0])) : E.sine((t - a[0]) / (b[0] - a[0])); return a.slice(1).map((v, j) => typeof v === 'number' ? v + (b[j + 1] - v) * u : v); } }
  return keys[keys.length - 1].slice(1); };
const CLOCK = (now) => {      // now: an ISO time the page's clock starts from (spec "now"), else the real time
  const realNow = performance.now.bind(performance), realRAF = window.requestAnimationFrame.bind(window), d0 = (now ? Date.parse(now) : Date.now()) - performance.now();
  let vt = realNow(), id = 0; const q = new Map();
  performance.now = () => vt; Date.now = () => Math.round(d0 + vt);
  const flush = () => { const cbs = [...q.values()]; q.clear(); cbs.forEach((cb) => { try { cb(vt); } catch (e) { console.error(e); } }); };
  window.requestAnimationFrame = (cb) => { q.set(++id, cb); return id; };
  window.cancelAnimationFrame = (i) => q.delete(i);
  const raf = () => new Promise((r) => realRAF(r));
  window.__step = async (ms, y) => {
    if (y != null && Math.abs(y - scrollY) > 0.01) { window.scrollTo(0, y); await raf(); }      // the scroll event reaches the page before its frame
    vt += ms; document.getAnimations().forEach((a) => { try { if (a.playState !== 'paused') a.pause(); a.currentTime = (a.currentTime || 0) + ms; } catch (e) {} });
    flush(); await raf(); await raf();
  };
};
const POINTER = ([desktop, size]) => {
  const el = document.createElement('div'), ring = document.createElement('div');
  el.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;will-change:transform;opacity:0';
  ring.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483646;pointer-events:none;border-radius:50%;opacity:0;border:2px solid rgba(255,255,255,.9);box-shadow:0 0 0 1px rgba(0,0,0,.25)';
  if (desktop) el.innerHTML = `<svg width="${size}" height="${size}" viewBox="0 0 24 24" style="display:block;filter:drop-shadow(0 2px 3px rgba(0,0,0,.45))"><path d="M5 2.2v17.6l4.5-4 2.9 6.6 3-1.3-2.9-6.5h6.1z" fill="#0b0b0d" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg>`;
  else el.style.cssText += `;width:${size}px;height:${size}px;margin:${-size / 2}px 0 0 ${-size / 2}px;border-radius:50%;background:rgba(255,255,255,.34);border:1.5px solid rgba(255,255,255,.75);box-shadow:0 2px 10px rgba(0,0,0,.35)`;
  document.documentElement.append(ring, el);
  // x, y: where the tip (or the finger) is; press 0..1; ring 0..1 (a click ripple growing); a: how visible
  window.__ptr = (x, y, press, r, a) => {
    el.style.opacity = a; const k = 1 - 0.16 * press;
    el.style.transform = desktop ? `translate(${x - size * 5 / 24}px,${y - size * 2.2 / 24}px) scale(${k})` : `translate(${x}px,${y}px) scale(${k})`;
    if (desktop) el.style.transformOrigin = `${size * 5 / 24}px ${size * 2.2 / 24}px`;
    const d = (desktop ? 14 : size) + r * (desktop ? 34 : size * 0.9);
    ring.style.opacity = r > 0 && r < 1 ? (1 - r) * (desktop ? 0.6 : 0.5) : 0; ring.style.width = ring.style.height = d + 'px'; ring.style.transform = `translate(${x - d / 2}px,${y - d / 2}px)`;
  };
};
(async () => {
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const c = await b.newContext({viewport: {width: w, height: h}, deviceScaleFactor: dpr, isMobile: spec.desktop ? false : true, hasTouch: !spec.desktop, ...(spec.locale ? {locale: spec.locale} : {}), ...(spec.scheme0 ? {colorScheme: spec.scheme0} : {})});
  const p = await c.newPage(); await p.addInitScript(CLOCK, spec.now || null); const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  const T0 = Date.now(), dbg = (m) => process.env.DBG && console.log(((Date.now() - T0) / 1000).toFixed(1), m);
  await p.goto(ROOT + url, {waitUntil: 'load'}); dbg('loaded'); await p.waitForTimeout(wait);
  await p.addStyleTag({content: '.elya-tag,.wa-fab,.kit-fab{display:none!important}html{scrollbar-width:none}::-webkit-scrollbar{display:none}' + (spec.css || '')});
  // settle: let the page live a little on the held clock before anything is measured (3D turning on can change section heights)
  for (let i = 0; i < (spec.settle || 0) * fps; i++) { await p.evaluate((ms) => window.__step(ms, null), 1000 / fps); if (i % 10 === 0) await p.waitForTimeout(80); }
  const max = await p.evaluate(() => document.documentElement.scrollHeight - innerHeight); dbg('measured');
  const Y = async (v) => { if (typeof v === 'number') return v; if (/%$/.test(v)) return max * parseFloat(v) / 100;
    const m = /^sel:(.+?)(?:@([\d.]+))?(?:\+(\d+))?$/.exec(v); return (await p.evaluate(([s, f, h]) => { const e = document.querySelector(s), b = e && (e.closest('.pin-spacer') || e); return b ? Math.max(0, b.getBoundingClientRect().top + scrollY - h * f) : 0; }, [m[1], +(m[2] || 0), h])) + +(m[3] || 0); };
  const scroll = []; for (const k of spec.scroll || []) scroll.push([k[0], Math.min(max, await Y(k[1])), k[2]]);
  const kids = () => p.frames().filter((f) => f !== p.mainFrame());
  const step = async (ms, y) => { await p.evaluate(([ms, y]) => window.__step(ms, y), [ms, y]); for (const f of kids()) await f.evaluate((ms) => window.__step && window.__step(ms, null), ms).catch(() => 0); };
  const y0 = scroll.length ? scroll[0][1] : null;
  if (spec.inner) {      // a page that runs another live site inside it (the showroom): step until that site is up, then let both settle
    let up = false;
    for (let i = 0; i < 900 && !up; i++) { await step(1000 / fps, y0); if (i % 5 === 4) { await p.waitForTimeout(120);
      up = await p.evaluate(() => [...document.querySelectorAll('iframe')].some((f) => { try { return f.contentDocument.documentElement.classList.contains('ready'); } catch (e) { return false; } })); } }
    for (let i = 0; i < spec.inner * fps; i++) { await step(1000 / fps, y0); if (i % 10 === 0) await p.waitForTimeout(60); }
    dbg('inner site ' + (up ? 'ready' : 'NOT ready'));
  }
  // warm-up: the page lives `pre` seconds on the held clock before filming starts (entrances play, or get skipped)
  const pre = Math.round((spec.pre ?? 2) * fps); for (let i = 0; i < pre; i++) await step(1000 / fps, scroll.length ? scroll[0][1] : null);
  dbg('warm');
  const N = Math.round(dur * fps), desk = !!spec.desktop, show = spec.cursor !== false, px = (v, full) => (Math.abs(v) <= 1 ? v * full : v);
  const taps = (spec.taps || []).map((t) => ({t: t[0], fake: typeof t[1] === 'string' && t[1][0] === '~', sel: typeof t[1] === 'string' ? t[1].replace(/^~/, '') : null, x: t[1], y: t[2], mv: (typeof t[1] === 'string' ? t[2] : t[3]) || (desk ? 0.5 : 0.26), click: true, done: false}));
  const stops = [...taps, ...(spec.ptr || []).map((q) => ({t: q[0], x: px(q[1], w), y: px(q[2], h), mv: q[3] || 0.7, click: false, done: false}))].sort((a, b) => a.t - b.t);
  const drags = (spec.drags || []).map((d) => ({...d, on: false, done: false})); const t0 = Date.now(), seen = [];
  const schemes = (spec.scheme || []).map((q) => ({t: q[0], v: q[1], done: false})), jss = (spec.js || []).map((j) => ({t: j[0], code: j[1], done: false})), types = (spec.type || []).map((q) => ({t0: q[0], t1: q[1], sel: q[2], text: q[3], done: false}));
  if (show) await p.evaluate(POINTER, [desk, spec.cursorSize || (desk ? Math.round(w / 34) : Math.round(w / 8))]);
  const cur = {x: px((spec.cur0 || [0.62, 0.66])[0], w), y: px((spec.cur0 || [0.62, 0.66])[1], h), last: -9};
  const centre = async (st) => { if (!st.sel) return [st.x, st.y]; const bx = await p.locator(st.sel).first().boundingBox().catch(() => null); if (!bx) return null; return [bx.x + bx.width * (spec.aim?.[0] ?? 0.5), bx.y + bx.height * (spec.aim?.[1] ?? 0.5)]; };
  for (let i = 0; i < N; i++) {
    const t = i / fps, y = K(t, scroll), nx = stops.find((q) => !q.done);
    if (nx && t >= nx.t - nx.mv) {      // glide to the next target: slow out, slow in, on a slight arc like a hand does
      const c = await centre(nx);
      if (!c) { console.log('tap target not found', nx.sel); nx.done = true; }
      else {
        if (!nx.from) nx.from = [cur.x, cur.y];
        const u = Math.min(1, (t - (nx.t - nx.mv)) / Math.max(0.05, nx.mv - 0.07)), e = E.inOut(u), dx = c[0] - nx.from[0], dy = c[1] - nx.from[1], bow = Math.sin(Math.PI * e) * Math.min(26, Math.hypot(dx, dy) * 0.07);
        const L = Math.hypot(dx, dy) || 1; cur.x = desk ? nx.from[0] + dx * e - dy / L * bow : c[0]; cur.y = desk ? nx.from[1] + dy * e + dx / L * bow : c[1];
        if (t >= nx.t) { nx.done = true; cur.x = c[0]; cur.y = c[1];
          if (nx.click) { if (desk) await p.mouse.move(cur.x, cur.y); if (!nx.fake) await p.mouse.click(cur.x, cur.y); seen.push([nx.t, Math.round(cur.x), Math.round(cur.y)]); cur.last = nx.t; } }
      }
    }
    if (desk) await p.mouse.move(cur.x, cur.y);
    if (show) {
      const dt = t - cur.last, press = dt >= 0 && dt < 0.12 ? 1 : nx && nx.click && nx.t - t < 0.05 && nx.t - t >= 0 ? 0.6 : 0, ring = dt >= 0 ? dt / 0.36 : 0;
      let a = 1, X = cur.x, Y = cur.y;
      if (!desk) {      // the finger is only there around a touch, or while it swipes
        const near = nx && nx.click && t >= nx.t - nx.mv ? Math.min(1, (t - (nx.t - nx.mv)) / 0.12) : 0, after = dt >= 0 && dt < 0.32 ? 1 - Math.max(0, (dt - 0.14) / 0.18) : 0; a = Math.max(near, after);
        const sw = (spec.swipes || []).find((q) => t >= q[0] - 0.12 && t <= q[1] + 0.16);
        if (sw) { const u = Math.min(1, Math.max(0, (t - sw[0]) / (sw[1] - sw[0]))), e = E.sine(u); X = sw[2] * w + Math.sin(u * Math.PI) * 6; Y = (sw[3] + (sw[4] - sw[3]) * e) * h; a = Math.max(a, Math.min(1, (t - sw[0] + 0.12) / 0.12) * Math.min(1, (sw[1] + 0.16 - t) / 0.16)); }
      }
      await p.evaluate(([x, y, pr, r, a]) => window.__ptr(x, y, pr, r, a), [X, Y, press, ring, a]);
    }
    for (const q of schemes) if (!q.done && t >= q.t) { q.done = true; await p.emulateMedia({colorScheme: q.v}); }      // the phone's light/dark setting flips
    for (const j of jss) if (!j.done && t >= j.t) { j.done = true; await p.evaluate(j.code).catch((e) => console.log('js failed', String(e).slice(0, 160))); }
    for (const q of types) if (!q.done && t >= q.t0) {     // typing into a field, letter by letter, as the page's own input events
      const n = Math.min(q.text.length, Math.ceil((t - q.t0) / Math.max(0.05, q.t1 - q.t0) * q.text.length)); if (n >= q.text.length) q.done = true;
      await p.evaluate(([s, v]) => { const e = document.querySelector(s); if (e) { e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); } }, [q.sel, q.text.slice(0, n)]);
    }
    for (const d of drags) {     // a finger drag: press at t0, glide, release at t1
      if (!d.on && !d.done && t >= d.t0) { d.on = true; await p.mouse.move(d.from[0], d.from[1]); await p.mouse.down(); seen.push([d.t0, d.from[0], d.from[1]]); }
      if (d.on) { const u = Math.min(1, (t - d.t0) / (d.t1 - d.t0)), e = E.sine(u); await p.mouse.move(d.from[0] + (d.to[0] - d.from[0]) * e, d.from[1] + (d.to[1] - d.from[1]) * e);
        if (u >= 1) { await p.mouse.up(); d.on = false; d.done = true; } }
    }
    await step(1000 / fps, y ? y[0] : null);
    await p.screenshot({path: path.join(out, 'f' + String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 92});
    if (i % 30 === 0) console.log(name, 'frame', i, '/', N, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  }
  if (bar) {      // complete every frame to the full phone screen: the page's top edge carries on under the status bar, clock and icons go on top
    const o = await c.newPage(); await o.setViewportSize({width: w, height: h + bar}); await o.setContent(PHONE_UI(w, h + bar, bar)); await o.screenshot({path: path.join(out, '_ui.png'), omitBackground: true}); await o.close();
    const tmp = path.join(out, '_p'); fs.mkdirSync(tmp, {recursive: true}); const B = Math.round(bar * dpr);
    require('child_process').execFileSync('ffmpeg', ['-v', 'error', '-y', '-start_number', '0', '-i', path.join(out, 'f%05d.jpg'), '-i', path.join(out, '_ui.png'), '-filter_complex',
      `[0]format=rgb24,split[a][b];[a]crop=iw:2:0:0,scale=${Math.round(w * dpr)}:${B}:flags=bilinear[t];[t][b]vstack[v];[v][1]overlay=0:0`, '-q:v', '2', '-start_number', '0', path.join(tmp, 'f%05d.jpg')]);
    for (const f of fs.readdirSync(tmp)) fs.renameSync(path.join(tmp, f), path.join(out, f)); fs.rmdirSync(tmp);
  }
  fs.writeFileSync(path.join(out, 'meta.json'), JSON.stringify({name, fps, n: N, bar, desktop: desk, swipes: spec.swipes || [], vw: w, vh: h, w: Math.round(w * dpr), h: Math.round(h * dpr), max, taps: seen, errs}));
  console.log(name, 'done', N, 'frames', errs.length ? errs : 'no errors'); await b.close();
})();
