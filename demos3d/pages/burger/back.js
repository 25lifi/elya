// The backdrop of the page: one camera over real photographs. Scroll decides which shot is on and how the camera,
// the focus and the light move. Reads section progress from the shared store; never re-renders React.
import {createDepthStage} from '@/kit/depth.js';
import {S, mobile, damp, clamp, lerp, reduced} from '@/kit/store.js';
import {STORY, BURGERS} from './data.js';
const IMG = '/demos/burger/img/r/';
// where each shot sits: [desktop, phone] → centre x/y (from the top-left), height (screen heights), edge feather
const F = {
  hero: [{cx: 0.27, cy: 0.47, h: 1.22, fe: [0.2, 0.16]}, {cx: 0.5, cy: 0.245, h: 0.78, fe: [0.03, 0.24]}],
  macro: [{cx: 0.29, cy: 0.5, h: 0.92, fe: [0.2, 0.16]}, {cx: 0.5, cy: 0.3, h: 0.66, fe: [0.03, 0.22]}],
  cheese: [{cx: 0.3, cy: 0.5, h: 0.74, fe: [0.2, 0.2]}, {cx: 0.5, cy: 0.3, h: 0.5, fe: [0.05, 0.24]}],
  bun: [{cx: 0.3, cy: 0.5, h: 0.8, fe: [0.2, 0.2]}, {cx: 0.5, cy: 0.3, h: 0.52, fe: [0.05, 0.24]}],
  veg: [{cx: 0.28, cy: 0.5, h: 1.05, fe: [0.2, 0.16]}, {cx: 0.5, cy: 0.3, h: 0.72, fe: [0.03, 0.22]}],
  smash: [{cx: 0.28, cy: 0.44, h: 1.08, fe: [0.2, 0.18]}, {cx: 0.5, cy: 0.21, h: 0.62, fe: [0.03, 0.24]}],
  classic: [{cx: 0.28, cy: 0.5, h: 0.84, fe: [0.16, 0.16]}, {cx: 0.5, cy: 0.24, h: 0.46, fe: [0.05, 0.16]}],
  tower: [{cx: 0.29, cy: 0.5, h: 0.74, fe: [0.2, 0.2]}, {cx: 0.5, cy: 0.24, h: 0.42, fe: [0.05, 0.22]}],
  crispy: [{cx: 0.29, cy: 0.5, h: 0.66, fe: [0.16, 0.18]}, {cx: 0.5, cy: 0.24, h: 0.38, fe: [0.05, 0.2]}],
  place: [{cx: 0.5, cy: 0.5, h: 1.4, fe: [0.02, 0.02]}, {cx: 0.5, cy: 0.5, h: 1.08, fe: [0.01, 0.04]}],
  wood: [{cx: 0.5, cy: 0.36, h: 0.92, fe: [0.24, 0.24]}, {cx: 0.5, cy: 0.3, h: 0.6, fe: [0.05, 0.24]}],
};
const FOCUS = {smash: 0.62, macro: 0.75, cheese: 0.8, bun: 0.8, veg: 0.7, classic: 0.6, tower: 0.85, crispy: 0.75, place: 0.35, wood: 0.8};
const fr = (k) => F[k][mobile ? 1 : 0];

export function startBack(canvas) {
  const stg = createDepthStage(canvas, {bg: [10 / 255, 8 / 255, 6 / 255], maxDpr: mobile ? 1.5 : 1.75});
  if (!stg) return null;
  const st = stg.st, sfx = mobile ? '-m' : '', load = (k) => stg.load(k, `${IMG}${k}${sfx}.webp`, `${IMG}${k}-d.webp`);
  const els = {}, el = (id) => els[id] || (els[id] = document.getElementById(id));
  const mid = () => innerHeight * 0.5;
  const on = (id) => { const e = el(id); if (!e) return false; const r = (e.closest('.pin-spacer') || e).getBoundingClientRect(); return r.top <= mid() && r.bottom > mid(); };
  let last = performance.now(), t0 = last, raf = 0, prev = null, cur = {zoom: 1.1, focus: 0.6, blur: 0, amt: 0, steam: 0, expo: 0, dim: 1, lx: -0.9, ly: 0.5, tx: 0, ty: 0, r: null, fe: null};
  // what the camera should be doing right now
  function want(t) {
    const sec = S.sec, sway = Math.sin(t * 0.5);
    if (on('story')) { const p = clamp(sec.story ?? 0, 0, 0.9999), i = Math.floor(p * STORY.length), lp = p * STORY.length - i, k = STORY[i].k;
      return {key: k, f: fr(k), zoom: 1.02 + 0.12 * lp, focus: FOCUS[k], blur: 2.2, amt: 1, lx: lerp(-0.8, 0.8, lp), ly: 0.55, steam: i < 2 ? 0.5 : 0.12, expo: 1, dim: 1}; }
    if (on('menu')) { const k = S.pick || 'smash'; return {key: k, f: fr(k), zoom: 1.03 + 0.015 * sway, focus: FOCUS[k], blur: 1.6, amt: 0.9, lx: 0.5 * sway, ly: 0.6, steam: 0.22, expo: 1, dim: 1}; }
    if (on('sides')) return {key: prev?.key, f: prev?.f, ...prev, dim: 0};
    if (on('visit')) { const p = sec.visit ?? 0; return {key: 'place', f: fr('place'), zoom: 1.04 + 0.1 * p, focus: FOCUS.place, blur: 1.2, amt: 0.25, lx: 0, ly: 0.7, steam: 0, expo: 0.5, dim: 1}; }
    if (on('order')) { const p = sec.order ?? 0; return {key: 'wood', f: fr('wood'), zoom: 1.0 + 0.1 * p, focus: FOCUS.wood, blur: 2.4, amt: 0.9, lx: lerp(-0.7, 0.5, p), ly: 0.5, steam: 0.4, expo: 0.9, dim: 1}; }
    const p = sec.hero ?? 0, intro = clamp(t / 2.6, 0, 1), e = 1 - Math.pow(1 - intro, 3);
    return {key: 'smash', f: fr('hero'), zoom: 1.12 - 0.12 * e + 0.2 * p, focus: FOCUS.smash, blur: 1.4 + 3 * p, amt: 0.95, lx: lerp(-1.1, 0.45, e) + 0.25 * sway, ly: 0.55, steam: 0.42, expo: e * (1 - 0.35 * p), dim: 1};
  }
  function frame(now) {
    raf = requestAnimationFrame(frame);
    const dt = Math.min(0.05, (now - last) / 1000); last = now; const t = (now - t0) / 1000;
    if (document.hidden) return;
    const W = want(t); if (!W.key) return; prev = W;
    if (!stg.has(W.key)) { load(W.key); if (!st.b) return; }
    else if (W.key !== st.b) { st.a = st.b; st.rA = st.rB; st.fA = st.fB; st.zoomA = st.zoomB; st.b = W.key; st.mix = st.a ? 0 : 1; cur.r = null; }
    stg.resize();
    st.mix = Math.min(1, st.mix + dt / 0.9); st.zoomA += dt * 0.03;
    const R = stg.rect(st.b, stg.has(W.key) ? W.f : fr(st.b)), k = 5;
    cur.r = cur.r ? cur.r.map((v, i) => damp(v, R[i], k, dt)) : R; cur.fe = W.f.fe;
    for (const n of ['zoom', 'focus', 'blur', 'amt', 'steam', 'expo', 'lx', 'ly']) cur[n] = damp(cur[n], W[n], n === 'expo' ? 3 : 4, dt);
    cur.dim = damp(cur.dim, W.dim, 6, dt);
    // the camera leans with the pointer, breathes on its own, and tips a little with the scroll
    const idle = reduced ? 0 : 1, a = mobile ? 0.011 : 0.016;
    cur.tx = damp(cur.tx, S.mx * a + Math.sin(t * 0.43) * 0.005 * idle, 3, dt);
    cur.ty = damp(cur.ty, -S.my * a * 0.7 + Math.cos(t * 0.31) * 0.004 * idle + clamp(S.v * 0.0005, -0.02, 0.02), 3, dt);
    st.rB = cur.r; st.fB = cur.fe; st.zoomB = cur.zoom; st.focus = cur.focus; st.blur = cur.blur; st.lightAmt = cur.amt; st.steam = cur.steam; st.expo = cur.expo; st.dim = cur.dim;
    st.tilt = [cur.tx, cur.ty]; st.light = [cur.lx + S.mx * 0.5, cur.ly + S.my * 0.3]; st.time = t;
    if (cur.dim > 0.004) stg.draw();
    if (!document.documentElement.classList.contains('dp-on')) document.documentElement.classList.add('dp-on');
  }
  load('smash').then(() => { raf = requestAnimationFrame(frame);
    // the rest of the shots arrive quietly, in the order the page needs them
    const rest = [...STORY.map((s) => s.k), ...BURGERS.map((b) => b.k), 'place', 'wood'];
    (async () => { for (const k of rest) { try { await load(k); } catch (e) {} } })(); });
  return () => cancelAnimationFrame(raf);
}
