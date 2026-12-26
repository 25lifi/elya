// «قرّب»: one dive that never stops. The dot of the word is a cup of coffee, the coffee holds a site, its mark holds a lake, the button
// holds a perfume, the glass holds a jewel, the stone is made of pixels; then all the way back out, and every layer was one design.
// pos(t) = how deep the camera is: 0 = the word, 1 = the coffee … 6 = the pixels, −1 = out on the stage.
const T = window.T = { dep: [.66, 1.98, 3.50, 5.00, 6.36, 7.62], dur: .68, out: 9.86, land: 11.30, press: 13.10, logo: 13.62, end: 15.8 };
T.arr = [0, ...T.dep.map((d) => d + T.dur)];
const GOLD = 'linear-gradient(170deg,#fff1cf 8%,#e8c58c 48%,#c08a4a)', DR = [.08, .08, .035, .035, .08, .08, .05], R = rng(11);
/* the way in: where the next world sits inside this one (px from the centre), its size, its turn, and the round window it opens through */
const PO = [
  { p: [0, 0], s: .08, a: -26, r0: 436, film: '#e8c58c', f: [.10, .62], on: [-1, 0] },
  { p: [272, 18], s: .080, a: 34, r0: 540, film: '#140904', f: [.30, .82], on: [.10, .34] },
  { p: [444, -751], s: .086, a: -30, r0: 540, film: '#1f3dbf', f: [.34, .84], on: [.12, .36] },
  { p: [-318, 682], s: .084, a: 28, r0: 540, film: '#ff5a36', f: [.30, .80], on: [.10, .30] },
  { p: [-104, 302], s: .076, a: -36, r0: 540, film: '#c4690c', f: [.34, .84], on: [.14, .40] },
  { p: [-32, -488], s: .080, a: 22, r0: 540, film: '#0f5a74', f: [.34, .84], on: [.12, .36] },
  { p: [0, 0], s: .5, a: 0 } ];                                                      // the word itself, seen on the stage (level 0 inside level −1)
const N = 7, img = (src, w, h, x, y, st = '') => `<img src="img/${src}" style="width:${w}px;height:${h}px;left:${1500 - x * w}px;top:${1700 - y * h}px;${st}">`;
const photo = (src, w, x, y, k = 1.5) => img(src, w, w * k, x, y);
const page = (src, side) => `<div style="inset:0;background:${side}"></div>` + `<div style="left:0;right:0;top:0;height:${1700 - 960 + 112}px;background:#1d0b2b"></div>` + `<img src="img/${src}" style="width:1080px;height:2285px;left:960px;top:740px">`;
const word = (s, y, size, st) => `<div class="tx" style="left:960px;width:1080px;top:${1700 + y}px;font-size:${size}px;${st}">${s}</div>`;
const LV = [
  `<div style="inset:0;background:#0b0312"></div><div class="g" style="left:300px;top:200px;width:2000px;height:2000px;background:radial-gradient(circle,rgba(139,79,214,.62),transparent 62%)"></div><div class="g" style="left:900px;top:1500px;width:1800px;height:1800px;background:radial-gradient(circle,rgba(222,164,92,.30),transparent 62%)"></div><svg id="w0" style="left:960px;top:740px;width:1080px;height:1920px;overflow:visible" viewBox="-540 -960 1080 1920"><defs><linearGradient id="wg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#d9c9ee"/></linearGradient><linearGradient id="dg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffeec6"/><stop offset=".5" stop-color="#e8c58c"/><stop offset="1" stop-color="#c08a4a"/></linearGradient></defs><text id="wt" x="0" y="90" text-anchor="middle" direction="rtl" font-family="Al,Alexandria" font-weight="800" font-size="392" fill="url(#wg)">قرّب</text><circle id="gd" fill="url(#dg)"/></svg>`,
  photo('cup.jpg', 1300, .492, .5) + word('أكثر', -795, 196, 'text-shadow:0 12px 60px rgba(40,14,0,.65)'),
  page('p-cafe.jpg', '#fff'),
  page('p-travel.jpg', 'transparent'),
  photo('perfume.jpg', 1330, .5, .515) + word('أكثر', -735, 216, 'color:#2a1020'),
  photo('necklace.jpg', 1330, .5, .5),
  `<canvas id="px" width="1500" height="1700" style="left:0;top:0;width:3000px;height:3400px"></canvas><div id="swp" style="left:1250px;top:200px;width:420px;height:3000px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.9),transparent);mix-blend-mode:overlay"></div><div style="inset:0;background:radial-gradient(ellipse 760px 380px at 50% 49%,rgba(1,6,12,.94),rgba(1,6,12,.78) 52%,rgba(1,6,12,0))"></div>` + `<div class="tx" id="deep" style="left:960px;width:1080px;top:${1700 - 130}px;font-size:129px;font-weight:300"></div>` ];
$('#lv').innerHTML = LV.map((h, i) => `<div class="lv" id="l${i}"><div class="in">${h}</div></div>`).join('');
const C = { mul: (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]], sub: (a, b) => [a[0] - b[0], a[1] - b[1]], add: (a, b) => [a[0] + b[0], a[1] + b[1]], div: (a, b) => { const d = b[0] ** 2 + b[1] ** 2; return [(a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d]; }, pol: (r, a) => [r * Math.cos(a), r * Math.sin(a)] };
const pos = (t) => {
  if (window.POS != null) return window.POS;
  if (t >= T.out) { const k = P(t, T.out, T.land - T.out), a = 6 + DR[6] * (T.out - T.arr[6]); return mix(a, -1, qn(k)); }
  let i = 0; while (i < 6 && t >= T.arr[i + 1]) i++; if (i === 6) return 6 + DR[6] * (t - T.arr[6]); const g = T.arr[i + 1] - T.arr[i];
  return i + DR[i] * (t - T.arr[i]) + (1 - DR[i] * g) * qn(P(t, T.dep[i], T.dur));
};
/* the view: inside world i, u of the way to the next one. x → F + (x − F)·σ^−u, σ = the next world's size and turn */
const view = (q) => { const i = q < 0 ? -1 : Math.min(5, Math.floor(q)), u = q - i, o = PO[i < 0 ? 6 : i], sg = C.pol(o.s, o.a * Math.PI / 180), F = C.div(o.p, [1 - sg[0], -sg[1]]), z = C.pol(Math.pow(o.s, -u), -o.a * Math.PI / 180 * u); return { i, u, o, F, z, off: C.sub(F, C.mul(F, z)), sg }; };
window.zoomv = (t) => { const v = view(pos(t)), d = (pos(t + .004) - pos(t - .004)) / .008; return [d * Math.log(1 / v.o.s), -d * v.o.a * Math.PI / 180, 540 + v.F[0], 960 + v.F[1]].map((x) => +x.toFixed(4)); };
window.subs = (t) => { const z = Math.abs(zoomv(t)[0]); return t > .24 && t < .5 ? 16 : t < .3 || (t > T.press && t < T.logo + .4) ? 6 : z > 3 ? 5 : 3; };
const setM = (el, z, o) => { el.style.transform = `matrix(${z[0]},${z[1]},${-z[1]},${z[0]},${o[0]},${o[1]})`; };
const inner = (i) => $('#l' + i + ' .in');
$('#stage').innerHTML = `<div class="abs" style="inset:0;background:#0a0210"></div><i class="abs" id="s0" style="width:1700px;height:1700px;left:-250px;top:-300px;background:radial-gradient(circle,rgba(139,79,214,.58),transparent 62%)"></i><i class="abs" id="s1" style="width:1500px;height:1500px;left:-700px;top:900px;background:radial-gradient(circle,rgba(222,164,92,.30),transparent 62%)"></i>`;
$('#sk').innerHTML = [0, 1, 2, 3, 4, 5, 6].map((i) => `<div class="card" style="background-image:url(img/lv${i}.jpg)"></div>`).join('') + '<div id="beam" class="abs" style="width:0;height:0;transform-style:preserve-3d"></div>';
put($('#e1'), ['كل', 'تفصيلة'], (i) => i ? 'font-weight:800' : ''); put($('#e2'), ['وراها', 'سبب'], (i) => i ? 'font-weight:800;color:#e8c58c' : ''); put($('#f1'), ['إيليا', 'تصمّم', 'موقعك'], (i) => i === 2 ? 'font-weight:800;color:#e8c58c' : ''); put($('#deep'), ['حتى', 'البكسل'], (i) => i ? 'font-weight:800' : '');
const portal = document.createElement('div'); portal.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0'; portal.innerHTML = '<i class="ring" id="rg"></i><i class="ring" id="rg2"></i>'; $('#lv').append(portal);
window.render = (t) => {
  const q = pos(t), v = view(q), stage = q < 0;
  for (let i = 0; i < N; i++) {
    const el = $('#l' + i), on = stage ? i === 0 && t < T.land + .02 : i === v.i || i === v.i + 1; show(el, on); if (!on) continue; const I = inner(i);
    let z, o, u; if (stage) { z = C.mul(v.z, v.sg); o = C.add(v.off, C.mul(v.z, v.o.p)); u = v.u; } else if (i === v.i) { z = v.z; o = v.off; } else { z = C.mul(v.z, v.sg); o = C.add(v.off, C.mul(v.z, v.o.p)); u = v.u; }
    setM(el, z, o); el.style.zIndex = i;
    let film = I.querySelector('.film'); if (!film) { film = document.createElement('div'); film.className = 'film'; film.style.cssText = 'inset:0'; I.append(film); }
    if (stage) { const k = P(-q, 0, 1), rr = mix(0, 88, sm(k)); I.style.clipPath = `inset(${740 - 600 * (1 - sm(k * 1.6))}px ${960 - 700 * (1 - sm(k * 1.6))}px round ${rr}px)`; film.style.opacity = 0; el.style.opacity = 1; }
    else if (i === v.i) { I.style.clipPath = 'none'; film.style.opacity = 0; el.style.opacity = 1; }
    else { const g = sm(P(u, .34, .50)), r0 = v.o.r0, hx = mix(r0, 540, g), hy = mix(r0, 960, g), rr = mix(r0, 110, g) * (1 - sm(P(u, .80, .20))); I.style.clipPath = `inset(${(1700 - hy).toFixed(1)}px ${(1500 - hx).toFixed(1)}px round ${rr.toFixed(1)}px)`; film.style.background = v.i === 0 ? 'linear-gradient(170deg,#ffeec6 30%,#e8c58c 50%,#c08a4a 72%)' : v.o.film; film.style.opacity = (1 - sm(P(u, v.o.f[0], v.o.f[1] - v.o.f[0]))).toFixed(3); el.style.opacity = sm(P(u, v.o.on[0], v.o.on[1] - v.o.on[0])).toFixed(3); }
  }
  /* the word lands, then its dot drops into place */
  { const e = eo5(P(t + .05, 0, .36)), w = $('#w0'), back0 = t > T.out; w.style.transform = back0 ? 'none' : `scale(${mix(1.55, 1, e)})`; w.style.filter = !back0 && e < .99 ? `blur(${(1 - e) * 22}px)` : 'none'; w.style.opacity = back0 ? 1 : cl(e * 1.5); $('#gd').style.opacity = back0 && q < .4 ? 1 : 0; if (t < .62) { const k = P(t, .10, .26), l1 = $('#l1'), y = -(1 - k * k) * 1150 - (t > .36 ? Math.abs(Math.sin((t - .36) * 15)) * 60 * Math.exp(-(t - .36) * 11) : 0), sq = t > .34 && t < .46 ? 1 - .18 * Math.sin((t - .34) / .12 * Math.PI) : 1; const s = PO[0].s; l1.style.transform = `translate(${v.off[0] + (PO[0].p[0]) * v.z[0]}px,${v.off[1] + PO[0].p[1] * v.z[0] + y}px) scale(${s * v.z[0] * (2 - sq)},${s * v.z[0] * sq})`; l1.style.opacity = k > 0 ? 1 : 0; } }
  /* a thin ring closes on the point the camera is about to enter */
  { const i = v.i, rg = $('#rg'), r2 = $('#rg2'), dep = T.dep[i], on = !stage && i < 6 && window.POS == null && t < T.out && v.u < .5 && t > dep - .46 && t < dep + .22; show(rg, on); show(r2, on || (window.POS == null && t > .34 && t < .7)); portal.style.zIndex = 20;
    if (on) { const c = C.add(v.off, C.mul(v.z, v.o.p)), k = eo5(P(t, dep - .46, .34)), pr = v.o.s * v.o.r0 * Math.hypot(...v.z), rad = pr * mix(4.2, 1.42, k), a = cl(P(t, dep - .46, .12)) * (1 - P(t, dep + .06, .16)); rg.style.cssText += `;left:${540 + c[0] - rad}px;top:${960 + c[1] - rad}px;width:${2 * rad}px;height:${2 * rad}px;border-width:5px;border-color:#fff;opacity:${a};box-shadow:0 0 26px rgba(0,0,0,.35)`; const rb = rad * 1.35; r2.style.cssText += `;left:${540 + c[0] - rb}px;top:${960 + c[1] - rb}px;width:${2 * rb}px;height:${2 * rb}px;border-width:2px;border-color:#fff;border-style:dashed;opacity:${a * .7};transform:rotate(${(t - dep) * 160}deg)`; }
    if (!on && t > .34 && t < .7) { const c = C.add(v.off, C.mul(v.z, PO[0].p)), k = P(t, .34, .36), rad = 40 + eo(k) * 380; r2.style.cssText += `;left:${540 + c[0] - rad}px;top:${960 + c[1] - rad}px;width:${2 * rad}px;height:${2 * rad}px;border-width:${6 * (1 - k)}px;border-color:#e8c58c;border-style:solid;opacity:${1 - k};transform:none`; } }
  { const D = [...$('#deep').children], a = T.arr[6]; D.forEach((e, i) => { if (t > T.out) { e.style.opacity = 1; e.style.transform = 'none'; e.style.filter = 'none'; } else arrive(e, P(t, a - .06 + i * .30, .34), -60, 20); }); $('#swp').style.transform = `translateX(${mix(-1500, 1700, P(t, a - .2, 1.7))}px) rotate(18deg)`; }
  /* out on the stage: the word, then every layer below it */
  const sOn = q < 0; show($('#stage'), sOn); show($('#stack'), sOn && t < T.logo + .1);
  if (sOn) {
    $('#s0').style.transform = `translate(${Math.sin(t * .9) * 120}px,${Math.cos(t * .7) * 140}px)`; $('#s1').style.transform = `translate(${Math.cos(t * .8) * 130}px,${Math.sin(t * .6) * 120}px)`; const dk = t > T.press ? 1 - .75 * sm(P(t, T.press, .4)) + .75 * sm(P(t, T.logo, .5)) : 1; $('#s0').style.opacity = $('#s1').style.opacity = dk;
    const k = eio(P(t, T.land - .06, .86)), pr = eio(P(t, T.press, .46)), c = ei(P(t, T.press + .34, .26)), o = 1 - pr, g = k * o, d = t - T.land;
    $('#sk').style.transform = `translate3d(0,${mix(-120, 80, g)}px,0) rotateX(${56 * g}deg) rotateZ(${-(36 + d * 5) * g}deg) scale(${mix(1, .75, g) * mix(1, .015, c)})`;
    [...$('#sk').children].slice(0, 7).forEach((e, i) => { const kk = eio(P(t, T.land - .06 + i * .035, .8)), sp = kk * o; e.style.transform = `translateZ(${((3 - i) * 190 * sp).toFixed(1)}px)`; e.style.display = t < T.land && i ? 'none' : 'block'; e.style.opacity = i ? cl(P(t, T.land + .02, .12)) : t < T.land + .0 ? 0 : 1; });
  }
  const eOn = t > T.land - .1 && t < T.logo; show($('#E'), eOn); if (eOn) [...$('#e1').children, ...$('#e2').children].forEach((e, i) => { arrive(e, P(t, T.land + .34 + i * .15, .32)); const o = ei(P(t, T.press + i * .02, .28)); if (o > 0) { e.style.opacity = 1 - o; e.style.filter = `blur(${o * 14}px)`; e.style.transform = `translateY(${o * 70}px)`; } });
  const lOn = t > T.logo - .02; show($('#F'), lOn);
  if (lOn) { const w = t - T.logo, lo = $('#logo'), le = eo5(P(w, 0, .55)); lo.style.opacity = cl(w * 7); lo.style.transform = `scale(${mix(.2, 1, le) + Math.max(0, w) * .012})`; lo.style.filter = `blur(${((1 - le) * 22).toFixed(2)}px) drop-shadow(0 0 ${(70 * Math.exp(-Math.max(0, w) * 2.4) + 18).toFixed(1)}px rgba(240,196,124,.42))`; [...$('#f1').children].forEach((e, i) => arrive(e, P(w, .34 + i * .15, .34), -60, 24)); }
  const fl = t >= T.logo ? .16 * Math.exp(-(t - T.logo) * 10) : 0; $('#flash').style.opacity = fl.toFixed(3); show($('#flash'), fl > .004);
};
/* the stone's own colours, on a real screen: three little lamps in every pixel */
let PXC; const CW = 120, NX = 25, NY = 29;
function drawPx() { const c = $('#px').getContext('2d'); c.setTransform(.5, 0, 0, .5, 0, 0); c.fillStyle = '#010407'; c.fillRect(0, 0, 3000, 3400); const w0 = CW * .27, g = CW * .06;
  for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) { const p = PXC[y][x], X = x * CW, Y = y * CW - 40; for (let s = 0; s < 3; s++) { const v = cl(p[s] * (.8 + .25 * p[3]) + .04), col = [[255, 70, 60], [60, 255, 170], [70, 135, 255]][s], x0 = X + g + s * (w0 + g); c.fillStyle = `rgba(${col[0]},${col[1]},${col[2]},${v})`; c.beginPath(); c.roundRect(x0, Y + 9, w0, CW - 18, 12); c.fill(); if (v > .45) { c.fillStyle = `rgba(255,255,255,${(v - .45) * .7})`; c.beginPath(); c.roundRect(x0 + 8, Y + 20, w0 - 16, CW - 40, 8); c.fill(); } } } }
(async () => {
  await document.fonts.load('800 100px Alexandria', 'قرّب'); await document.fonts.ready;
  /* where the dot under ب really is */
  const m = document.createElement('canvas'); m.width = 1080; m.height = 1920; const c = m.getContext('2d', { willReadFrequently: true }); c.direction = 'rtl'; c.textAlign = 'center'; c.font = '800 392px Al, Alexandria'; c.fillText('قرّب', 540, 1050); const d = c.getImageData(0, 0, 1080, 1920).data, A = (x, y) => d[(y * 1080 + x) * 4 + 3] > 110;
  let seedP; for (let y = 1500; y > 1050 && !seedP; y--) for (let x = 60; x < 480; x++) if (A(x, y)) { seedP = [x, y]; break; }
  const st = [seedP], seen = new Set([seedP + '']); let a = [1e9, 1e9, -1, -1]; while (st.length) { const [x, y] = st.pop(); a = [Math.min(a[0], x), Math.min(a[1], y), Math.max(a[2], x), Math.max(a[3], y)]; for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = [x + i, y + j]; if (A(...n) && !seen.has(n + '')) { seen.add(n + ''); st.push(n); } } }
  window.dot = a; const dia = Math.max(a[2] - a[0], a[3] - a[1]) * 1.16; PO[0].p = [(a[0] + a[2]) / 2 - 540, (a[1] + a[3]) / 2 - 960]; PO[0].s = dia / 2 / PO[0].r0;
  /* the dot is lifted out of the letter: a mask hides the printed one, the coffee takes its place */
  $('#wt').setAttribute('mask', 'url(#wm)'); for (const [k, v] of [['cx', PO[0].p[0]], ['cy', PO[0].p[1]], ['r', dia / 2]]) $('#gd').setAttribute(k, v); $('#w0 defs').insertAdjacentHTML('beforeend', `<mask id="wm" maskUnits="userSpaceOnUse" x="-540" y="-960" width="1080" height="1920"><rect x="-540" y="-960" width="1080" height="1920" fill="#fff"/><circle cx="${PO[0].p[0]}" cy="${PO[0].p[1]}" r="${dia / 2 + 4}" fill="#000"/></mask>`);
  await decode(); const e = GEM; PXC = [...Array(NY)].map((_, y) => [...Array(NX)].map((_, x) => { const o = (y * NX + x) * 3; return [e[o] / 255 * .42, e[o + 1] / 255 * 1.05, e[o + 2] / 255 * 1.3, R()]; })); drawPx();
  window.count = 0; window.ready = 1; })();
