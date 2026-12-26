// «وين موقعك؟»: the same questions every day → they pile up into one giant question mark → it falls into its own dot → the dot
// becomes «موقعك» → the site answers each question in a different business → one link → the last question is for the viewer.
// Everything is a pure function of time: window.render(t); window.subs(t) = how many moments one frame needs (motion blur).
const $ = (s) => document.querySelector(s), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k, P = (t, a, d) => cl((t - a) / d);
const eo = (k) => 1 - Math.pow(1 - cl(k), 3), eo5 = (k) => 1 - Math.pow(1 - cl(k), 5), ei = (k) => Math.pow(cl(k), 3), eio = (k) => { k = cl(k); return k < .5 ? 8 * k ** 4 : 1 - 8 * (1 - k) ** 4; }, sm = (k) => { k = cl(k); return k * k * (3 - 2 * k); };
const back = (k, c = 1.6) => { k = cl(k); return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const spring = (x, f = 2.1, d = 6.5) => x <= 0 ? 0 : 1 - Math.exp(-d * x) * Math.cos(2 * Math.PI * f * x);
let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const T = window.T = { swap: [0, .52, .96, 1.32, 1.58], pull: 1.74, full: 3.02, sink: 4.06, sunk: 4.86, ans: 4.90, press: 6.30, w: [6.44, 8.02, 9.60], gal: 11.18, close: 12.50, q: 12.78, logo: 14.20, end: 16.2 };
const WORDS = ['بكم؟', 'وين موقعكم؟', 'متى تفتحون؟', 'فيه توصيل؟', 'بكم؟؟'];
const SIZE = [300, 140, 138, 156, 330];
const ASK = ['بكم؟', 'وين موقعكم؟', 'متى تفتحون؟', 'فيه توصيل؟', 'كم السعر؟', 'عندكم منيو؟', 'ألو؟', 'تفتحون الجمعة؟', 'أرسل الأسعار', 'ممكن اللوكيشن؟', 'السلام عليكم، بكم؟', 'باقي منه؟', 'تردون؟', 'بكم التوصيل؟', 'فيه مقاسات؟', 'كيف أطلب؟', '؟؟', 'وين فرعكم؟', 'للحين فاتحين؟', 'بكم هذا؟'];
const GLOW = [['rgba(139,79,214,.62)', 760, 420, 1], ['rgba(222,164,92,.34)', 200, 1650, 1], ['rgba(96,40,170,.55)', 980, 1500, 1]];
$('#bg').innerHTML = GLOW.map((g) => `<i style="background:radial-gradient(circle,${g[0]},transparent 62%)"></i>`).join('');

/* the question mark, laid in rows of real questions */
const M = document.createElement('canvas'); M.width = 900; M.height = 1200; const mc = M.getContext('2d', { willReadFrequently: true });
const B = [], Z = 4;
function build() {
  mc.fillStyle = '#fff'; mc.direction = 'rtl'; mc.textAlign = 'center'; mc.textBaseline = 'alphabetic'; mc.font = '900 1500px Al, Alexandria'; const g = mc.measureText('؟'), cx = 450 - (g.actualBoundingBoxRight - g.actualBoundingBoxLeft) / 2, cy = 600 + (g.actualBoundingBoxAscent - g.actualBoundingBoxDescent) / 2; mc.fillText('؟', cx, cy);
  const d = mc.getImageData(0, 0, 900, 1200).data, ins = (x, y) => x >= 0 && y >= 0 && x < 900 && y < 1200 && d[(Math.round(y) * 900 + Math.round(x)) * 4 + 3] > 120;
  const ms = document.createElement('canvas').getContext('2d'), H = 33, wide = (s) => { ms.font = '500 19px Al, Alexandria'; return ms.measureText(s).width + 27; };
  let ys = [], dot = [0, 0, 0];
  for (let y = 6; y < 1200; y += H + 5) for (let x = 0; x < 900;) {
    if (!ins(x, y + H / 2)) { x += 3; continue; } let e = x; while (e < 900 && ins(e, y + H / 2)) e += 3; if (e - x < 95) { x = e + 3; continue; } let left = e - x, at = x;
    while (left > 42) { const o = ASK.map((s, i) => [s, wide(s), i]).filter((o) => o[1] <= left + 14), k = o.length ? o[Math.floor(R() * o.length)] : ['؟', 42, 0]; let w = k[1]; if (left - w < 42) w = Math.max(w, Math.min(left, w + 24)); B.push({ s: k[0], w, x: at + w / 2 - 450, y: y + H / 2 - 600, z: (R() - .5) * 110, body: 1 }); at += w + 6; left -= w + 6; }
    x = e + 3;
  }
  const gl = document.createElement('img'); gl.id = 'halo'; gl.src = M.toDataURL(); gl.style.cssText = 'position:absolute;left:-450px;top:-600px;width:900px;height:1200px;transform:translateZ(-120px) scale(1.09);filter:brightness(0) saturate(100%) invert(38%) sepia(60%) saturate(2600%) hue-rotate(248deg) brightness(1.05) blur(46px);opacity:0'; $('#cam').append(gl);
  const low = Math.max(...B.map((b) => b.y)); const D = B.filter((b) => b.y > low - 175); T.dot = [D.reduce((a, b) => a + b.x, 0) / D.length, D.reduce((a, b) => a + b.y, 0) / D.length];
  for (let i = 0; i < 80; i++) { const s = ASK[Math.floor(R() * ASK.length)], z = -500 + R() * 1500; const r = 560 + R() * 520, a = R() * 6.283; B.push({ s, w: wide(s), x: Math.cos(a) * r * .8, y: Math.sin(a) * r, z, body: 0 }); }
  const lo = -600, hi = 600;
  for (const b of B) {
    b.H = H; b.r = (R() - .5) * 5; b.ry = (R() - .5) * 26; const d0 = Math.hypot(b.x - T.dot[0], b.y - T.dot[1]); b.d0 = d0; b.a0 = Math.atan2(b.y - T.dot[1], b.x - T.dot[0]); b.dl = d0 / 1500 + R() * .10; b.ph = R() * 6.28;
    const near = Math.hypot(b.x - CAM0[0], b.y - CAM0[1]) < 330; b.tb = near ? T.swap[Math.floor(R() * 4.99)] + R() * .16 + (R() < .22 ? .12 : 0) : R() * 1.6; if (near && R() < .14) b.tb = -1;
    const k = cl((b.y - lo) / (hi - lo)), gold = b.body && R() < .10 + .5 * Math.max(0, k - .62) * 2.6, lite = R();
    b.el = document.createElement('div'); b.el.className = 'b'; b.el.textContent = b.s;
    b.el.style.cssText = `width:${b.w * Z}px;height:${H * Z}px;left:${-b.w * Z / 2}px;top:${-H * Z / 2}px;font-size:${19 * Z}px;padding-bottom:${2 * Z}px;` + (gold ? 'background:linear-gradient(165deg,#ffe9bf,#dcae6c);color:#2a1206;' : lite < .30 ? 'background:linear-gradient(165deg,#ffffff,#d9cdec);color:#26103a;' : lite < .74 ? 'background:linear-gradient(165deg,#a877e8,#6a37b6);color:#fff;' : 'background:linear-gradient(165deg,#5a3a7e,#33184f);color:#efe6ff;') + `box-shadow:0 ${8 * Z}px ${15 * Z}px rgba(5,0,12,.6),inset 0 ${Z}px 0 rgba(255,255,255,.38)`;
    $('#cam').append(b.el);
  }
}
const CAM0 = [-150, -285];
const rot = (v, ax, ay, az) => { let [x, y, z] = v; const q = Math.PI / 180, r = (a, b, w) => [a * Math.cos(w * q) - b * Math.sin(w * q), a * Math.sin(w * q) + b * Math.cos(w * q)]; [x, y] = r(x, y, az); [z, x] = r(z, x, ay); [y, z] = r(y, z, ax); return [x, y, z]; };
/* words */
const put = (sel, words, extra = () => '') => { $(sel).innerHTML = words.map((w, i) => `<span style="margin:0 .13em;${extra(i)}">${w}</span>`).join(''); };
put('#reply', ['وأنت', 'ترد…', 'وترد…', 'وترد…'], (i) => i ? 'font-weight:700' : ''); put('#c1', ['خلّ', 'موقعك'], (i) => i ? 'font-weight:800;color:#210b30;margin-right:.34em' : ''); put('#c2', ['يردّ', 'عنك'], () => 'font-weight:300');
put('#e1', ['كل', 'الأجوبة'], (i) => i ? 'font-weight:700' : ''); put('#e2', ['في', 'رابط', 'واحد'], (i) => i ? 'font-weight:800;color:#210b30' + (i === 1 ? ';margin-right:.46em' : '') : ''); put('#f1', ['إيليا', 'تصمّمه', 'لك'], (i) => i === 1 ? 'font-weight:800;color:#e8c58c' : '');
$('#dots').innerHTML = '<i></i><i></i><i></i>'; $('#dots').style.cssText += 'left:540px;top:930px'; [...$('#dots').children].forEach((e) => e.style.cssText = 'position:absolute;width:40px;height:40px;margin:-20px;border-radius:50%;background:#e8c58c');
const arrive = (el, k, dx = -70, dy = 26, bl = 14) => { const e = eo(k); el.style.opacity = cl(k * 1.8).toFixed(3); el.style.transform = `translate(${((1 - e) * dx).toFixed(2)}px,${((1 - e) * dy).toFixed(2)}px)`; el.style.filter = k < 1 && bl * (1 - e) > .3 ? `blur(${(bl * (1 - e)).toFixed(1)}px)` : 'none'; };
/* the three businesses */
const IC = {
  clock: `<svg viewBox="0 0 136 136"><defs><linearGradient id="i1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe6b6"/><stop offset=".5" stop-color="#e0b271"/><stop offset="1" stop-color="#a8743a"/></linearGradient><radialGradient id="i2" cx=".35" cy=".25" r=".95"><stop offset="0" stop-color="#5b3280"/><stop offset="1" stop-color="#1d0a2c"/></radialGradient></defs><circle cx="68" cy="72" r="60" fill="#7d5426"/><circle cx="68" cy="67" r="60" fill="url(#i1)"/><circle cx="68" cy="67" r="48" fill="url(#i2)"/><path class="h1" d="M68 67V34" stroke="#fff" stroke-width="8" stroke-linecap="round"/><path class="h2" d="M68 67H92" stroke="#e8c58c" stroke-width="8" stroke-linecap="round"/><circle cx="68" cy="67" r="6" fill="#fff"/></svg>`,
  tag: `<svg viewBox="0 0 136 136"><defs><linearGradient id="i3" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe6b6"/><stop offset=".5" stop-color="#e0b271"/><stop offset="1" stop-color="#a8743a"/></linearGradient></defs><g transform="rotate(8 68 68)"><path d="M22 32h48l48 48a10 10 0 010 14l-34 34a10 10 0 01-14 0L22 80z" fill="#7d5426"/><path d="M22 24h48l48 48a10 10 0 010 14l-34 34a10 10 0 01-14 0L22 72z" fill="url(#i3)"/><circle cx="46" cy="48" r="10" fill="#241030"/><path d="M66 84l18-18M78 96l18-18" stroke="#241030" stroke-width="7" stroke-linecap="round"/></g></svg>`,
  truck: `<svg viewBox="0 0 136 136"><defs><linearGradient id="i4" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe6b6"/><stop offset=".5" stop-color="#e0b271"/><stop offset="1" stop-color="#a8743a"/></linearGradient></defs><rect x="6" y="36" width="78" height="62" rx="10" fill="#7d5426"/><rect x="6" y="30" width="78" height="62" rx="10" fill="url(#i4)"/><path d="M88 50h22l20 24v20a6 6 0 01-6 6H88z" fill="#33184a"/><path d="M95 58h12l13 16H95z" fill="#cbb6e6"/><g fill="#1d0a2c"><circle cx="34" cy="98" r="15"/><circle cx="104" cy="98" r="15"/></g><g fill="#fff"><circle cx="34" cy="98" r="6"/><circle cx="104" cy="98" r="6"/></g></svg>` };
const WD = [{ id: 'cafe', name: 'مقهاك', q: 'متى تفتحون؟', a: ['كل يوم من ٦ صباحًا', 'مفتوح الحين'], ic: 'clock', ry: -17, sc: [0, 900], fx: 0 }, { id: 'perfume', name: 'متجرك', q: 'بكم؟', a: ['السعر تحت كل عطر', 'واضح بدون سؤال'], ic: 'tag', ry: 17, sc: [0, 1010], fx: 0 }, { id: 'sweets', name: 'مشروعك', q: 'فيه توصيل؟', a: ['نوصل لباب بيتك', 'اطلبها من الموقع'], ic: 'truck', ry: -15, sc: [0, 760], fx: 0 }];
$('#W').innerHTML = WD.map((w, i) => `<div class="world" id="w${i}"><div class="ph" style="background-image:url(img/bg-${w.id}.jpg)"></div><div class="sh"></div><div class="full p3"><div class="k3"><div class="win"><img src="img/${w.id}.jpg"></div></div></div><div class="ln wn" style="top:172px;font-size:150px;font-weight:800;text-shadow:0 10px 50px rgba(0,0,0,.55)">${w.name}</div><div class="full p3"><div class="k3"><div class="flip"><div class="face q">${w.q}</div><div class="face a" style="transform:rotateX(180deg)"><div class="ic">${IC[w.ic]}</div><div><b>${w.a[0]}</b><small>${w.a[1]}</small></div></div></div></div></div></div>`).join('');
const GAL = ['salon', 'flowers', 'cafe', 'sweets', 'perfume', 'travel', 'jewelry'];
$('#gal').insertAdjacentHTML('afterbegin', '<div class="full" id="gph" style="background:url(img/bg-sweets.jpg) center/cover"></div>');
$('#gk').innerHTML = GAL.map((g) => `<div class="k3 gc" style="left:0;top:0"><div class="win"><img src="img/${g}.jpg"></div></div>`).join('');
const pose = (p) => `translate3d(${p.x.toFixed(2)}px,${p.y.toFixed(2)}px,${p.z.toFixed(2)}px) rotateX(${p.rx.toFixed(3)}deg) rotateY(${p.ry.toFixed(3)}deg) rotateZ(${p.rz.toFixed(3)}deg) scale(${(p.s ?? 1).toFixed(4)})`;
const winPose = (i, u) => { const w = WD[i], e = i ? 1 - Math.exp(-5.2 * Math.max(0, u + .22)) : eo5(P(u, -.05, .8)), d = u * .8; return { x: (1 - e) * (i === 1 ? -500 : 0), y: 130 + (1 - e) * (i === 2 ? 620 : i ? 0 : 420) - d * 14, z: mix(-560, -40, e) + d * 46, rx: 5 - d * 3, ry: w.ry * (1 + 1.5 * (1 - e)) + d * 9 * -Math.sign(w.ry), rz: (w.ry > 0 ? 2.6 : -2.6) * (1 - d * .3) }; };
const show = (el, on) => { el.style.display = on ? 'block' : 'none'; };
function goldBox(el, r, rad, glow, op = 1) { el.style.left = r[0] + 'px'; el.style.top = r[1] + 'px'; el.style.width = r[2] + 'px'; el.style.height = r[3] + 'px'; el.style.borderRadius = rad + 'px'; el.style.opacity = op; el.style.boxShadow = `0 0 ${60 * glow}px ${14 * glow}px rgba(240,196,124,${.55 * Math.min(1, glow)}),inset 0 2px 0 rgba(255,255,255,.7)`; }
let R1, R2; const rect = (a, b, px, py) => { const x = a.offsetLeft, L = $(b), y = L.offsetTop; return [x - px, y - py + 6, a.offsetWidth + 2 * px, L.offsetHeight + 2 * py]; };
const SH = () => window.shut || .02, near = (t, a, b) => t > a && t < b;
window.subs = (t) => near(t, T.pull + .12, T.pull + 1.05) ? 9 : near(t, T.sink + .1, T.sunk + .1) ? 11 : near(t, T.w[1] - .24, T.w[1] + .24) || near(t, T.w[2] - .24, T.w[2] + .24) || near(t, T.w[0] - .02, T.w[0] + .4) || near(t, T.close, T.q + .1) ? 13 : T.w.some((w) => near(t, w + .5, w + .84)) || near(t, T.gal - .02, T.gal + .55) ? 9 : T.w.some((w) => near(t, w + .84, w + 1.5)) || near(t, T.logo - .1, T.logo + .4) ? 7 : 4;
document.body.insertAdjacentHTML('afterbegin', '<svg width="0" height="0" style="position:absolute"><filter id="mw" x="-6%" y="-6%" width="112%" height="112%"><feGaussianBlur stdDeviation="0 0"/></filter><filter id="mp" x="0" y="-2%" width="100%" height="104%"><feGaussianBlur stdDeviation="0 0"/></filter></svg>');
const along = (id, el, f, t, n, ax) => { const v = Math.abs(f(t + .004) - f(t - .004)) / .008 * SH() / n * .5; if (v < .7) { el.style.filter = el.dataset.f || 'none'; return; } $('#' + id + ' feGaussianBlur').setAttribute('stdDeviation', ax === 'X' ? `${v.toFixed(1)} 0` : `0 ${v.toFixed(1)}`); el.style.filter = `url(#${id})`; };
window.render = (t) => {
  /* background light: it moves, and answers every hit */
  const hit = Math.max(...T.swap.map((s) => t >= s ? Math.exp(-(t - s) * 7) : 0)), I = $('#bg').children;
  GLOW.forEach((g, i) => { const x = g[1] + Math.sin(t * .9 + i * 2.1) * 170, y = g[2] + Math.cos(t * .7 + i * 1.7) * 210; I[i].style.left = '0'; I[i].style.top = '0'; I[i].style.transform = `translate(${x}px,${y}px) scale(${1 + .22 * hit * (i === 0)})`; let o = t < T.sink ? .72 + .28 * hit : t < T.ans ? .72 * (1 - sm(P(t, T.sink, .7))) + .06 : t < T.gal ? .95 * sm(P(t, T.ans, .5)) : t < T.close ? .8 : t < T.logo ? .22 + .34 * eo(P(t, T.q + .5, .4)) : .4 + .75 * eo(P(t, T.logo, .5)); I[i].style.opacity = o.toFixed(3); });
  /* A + B: the field of questions */
  const fOn = t < T.sunk + .12; show($('#field'), fOn);
  if (fOn) {
    const k = eio(P(t, T.pull, T.full - T.pull)), kick = T.swap.reduce((a, s) => a + (t >= s ? Math.exp(-(t - s) * 9) : 0), 0), D = mix(330 - t * 10, 1250, k) - kick * 16 * (1 - k) + Math.max(0, t - T.full) * 26, cx = mix(CAM0[0], 0, k), cy = mix(CAM0[1], -46, k);
    const rx = mix(7, 0, k), ryy = mix(-13, 0, k) + Math.sin(t * 1.3) * 1.6, rz = mix(-7, 0, k); { const [hx, hy, hz] = rot([-cx, -cy, -120], rx, ryy, rz), S = 1400 / (D - hz); $('#halo').style.transform = `translate(${hx * S}px,${hy * S}px) scale(${S * 1.09})`; }
    $('#halo').style.opacity = (.62 * sm(P(t, T.full - .75, .8)) * (1 - sm(P(t, T.sink, .4)))).toFixed(3);
    const dim = mix(.46, 1, k), F = mix(1.15, 0, k);
    for (const b of B) {
      const pk = P(t, b.tb, .34); let x = b.x, y = b.y, z = b.z + Math.sin(t * 1.7 + b.ph) * 7, s = back(pk, 2.2), r = b.r, ry = b.ry, o = cl(pk * 3) * dim, wh = 0;
      if (!b.body) o *= mix(1, .34, k);
      const q = P(t, T.sink + b.dl * .55, .46); if (q > 0) { const e = q * q * q, a = b.a0 + e * 1.9, d = b.d0 * (1 - e); x = T.dot[0] + Math.cos(a) * d; y = T.dot[1] + Math.sin(a) * d; z = mix(b.z, 0, e); s *= mix(1, .16, e); r += e * 160; wh = e; if (q >= 1) o = 0; }
      const [vx, vy, vz] = rot([x - cx, y - cy, z], rx, ryy, rz), dist = D - vz, S = 1400 / Math.max(1, dist); if (o < .01 || dist < 70 || Math.abs(vx * S) > 560 + b.w * S || Math.abs(vy * S) > 980 + b.w * S) { b.el.style.display = 'none'; continue; } b.el.style.display = 'flex';
      const Sf = 1400 / D, near = cl((dist - 60) / 130), bl = Math.min(26, Math.abs(S - Sf) * mix(3.4, 6, k) + F * 1.4) * Z / Math.max(.6, S);
      b.el.style.zIndex = Math.round(5000 - dist); b.el.style.opacity = (cl(pk * 3) * near * (b.body ? 1 : mix(1, .55, k)) * (o > 0)).toFixed(3); b.el.style.transform = `translate(${(vx * S).toFixed(2)}px,${(vy * S).toFixed(2)}px) rotateZ(${(r + rz).toFixed(2)}deg) perspective(${1400 * Z}px) rotateY(${((ry + ryy) * mix(1, .35, k)).toFixed(2)}deg) scale(${(s * S / Z).toFixed(4)})`;
      const br = dim * (b.body ? 1 : mix(1, .5, k)) * (1 + wh * .8); b.el.style.filter = `brightness(${br.toFixed(3)})` + (bl * S / Z > .3 ? ` blur(${bl.toFixed(2)}px)` : '');
    }
  }
  const sc = t < T.pull ? .66 : .66 * (1 - sm(P(t, T.pull, .4))); $('#scrim').style.background = `radial-gradient(ellipse 760px 470px at 50% 46%,rgba(10,2,16,${sc}),rgba(10,2,16,${sc * .25}) 78%,rgba(10,2,16,.0))`; show($('#scrim'), sc > .01);
  /* A: the words */
  show($('#A'), t < T.pull + .3);
  if (t < T.pull + .3) {
    let i = 0; T.swap.forEach((s, j) => { if (t >= s) i = j; }); const u = t - T.swap[i], big = $('#big'), out = ei(P(t, T.pull - .02, .3)); big.textContent = WORDS[i]; big.style.fontSize = SIZE[i] + 'px'; big.style.top = 926 - SIZE[i] * .60 + 'px';
    const g = 'linear-gradient(170deg,#fff1cf 8%,#e8c58c 48%,#c08a4a)'; big.style.background = g; big.style.webkitBackgroundClip = 'text'; big.style.color = 'transparent';
    const e = i || u > .25 ? eo5(P(u, 0, .26)) : mix(.55, 1, eo5(P(u, 0, .26))); big.style.transform = `scale(${(mix(1.5, 1, e) * mix(1, .22, out) + u * .025).toFixed(4)}) translateY(${(-out * 420).toFixed(1)}px)`; big.style.opacity = (cl(e * 1.4) * (1 - out)).toFixed(3); big.style.filter = `blur(${((1 - e) * 16 + out * 10).toFixed(2)}px) drop-shadow(0 0 ${(38 * Math.exp(-u * 5) + 12).toFixed(1)}px rgba(240,190,110,${(.55 * Math.exp(-u * 4) + .16).toFixed(3)}))`;
    $('#small').style.opacity = (1 - out).toFixed(3); $('#small').style.transform = `translateY(${-out * 160}px) scale(${1 + .03 * hit})`;
  }
  /* B: and you keep answering */
  show($('#B'), t > T.full - .5 && t < T.sunk); if (t > T.full - .5 && t < T.sunk) [...$('#reply').children].forEach((e, i) => { arrive(e, P(t, T.full - .42 + [0, .16, .5, .84][i], .3)); const o = ei(P(t, T.sink + .02 + i * .03, .3)); if (o > 0) { e.style.opacity = 1 - o; e.style.transform = `translateY(${o * 90}px)`; e.style.filter = `blur(${o * 12}px)`; } });
  /* C: the dot turns into the answer */
  const cOn = t > T.sink + .25 && t < T.w[0] + .5; show($('#C'), cOn);
  if (cOn) {
    const g = $('#gold'), dx = 540 + T.dot[0] * 1.02, dy = 960 + (T.dot[1] + 46) * 1.02, grow = P(t, T.sink + .3, .6), r0 = mix(6, 62, eo(grow)) * (1 + .10 * Math.sin(t * 60) * (grow < 1 ? 1 : 0)), mv = eio(P(t, T.ans, .42)), wd = back(P(t, T.ans + .30, .42), 1.3), [X, Y, Wd, H] = R1, X0 = X + Wd / 2, Y0 = Y + H / 2, x = mix(dx, X0, mv), y = mix(dy, Y0, mv) - Math.sin(mv * Math.PI) * 60, w = mix(2 * r0, Wd, wd), h = mix(2 * r0, H, eo(P(t, T.ans + .30, .3)));
    const pr = P(t, T.press, .10), pop = 1 - .07 * Math.sin(pr * Math.PI * .5) * (t < T.w[0] ? 1 : 0); const ww = w * pop, hh = h * pop;
    goldBox(g, [x - ww / 2, y - hh / 2, ww, hh], mix(r0, 40, wd), mix(1.5, .8, wd) + (grow < 1 ? grow : 0) + pr * 1.2, t < T.w[0] ? 1 : 0);
    const c = [...$('#c1').children, ...$('#c2').children]; arrive(c[0], P(t, T.ans + .52, .32), 80, 0); arrive(c[1], P(t, T.ans + .42, .26), 0, 30); arrive(c[2], P(t, T.ans + .70, .32)); arrive(c[3], P(t, T.ans + .84, .32)); c[1].style.transform += ` scale(${pop})`;
    if (t > T.w[0]) c.forEach((e) => e.style.opacity = 0);
  }
  /* D: three businesses, three answers */
  const wOn = t >= T.w[0] && t < T.gal + .02; show($('#W'), wOn);
  if (wOn) WD.forEach((w, i) => {
    const el = $('#w' + i), t0 = T.w[i], t1 = T.w[i + 1] ?? T.gal, u = t - t0, h = .19; const inn = i ? eio(P(t, t0 - h, 2 * h)) : 1, out = i < 2 ? eio(P(t, t1 - h, 2 * h)) : 0, on = t > t0 - h - .01 && t < t1 + h; show(el, on); if (!on) return;
    const ax = i === 1 ? 'X' : 'Y', ao = i === 0 ? 'X' : 'Y'; el.style.transform = `translate${ax}(${((1 - inn) * (ax === 'X' ? 1080 : 1920)).toFixed(1)}px) translate${ao}(${(-out * (ao === 'X' ? 1080 : 1920)).toFixed(1)}px)`;
    { const mv = Math.abs(t - t0) < Math.abs(t - t1) ? [t0, ax, ax === 'X' ? 1080 : 1920] : [t1, ao, ao === 'X' ? 1080 : 1920]; if (i || mv[0] !== t0) along('mw', el, (q) => eio(P(q, mv[0] - h, 2 * h)) * mv[2], t, subs(t), mv[1]); else el.style.filter = 'none'; }
    if (i === 0) { const e = eo5(P(u, 0, .46)), pr = .93, [X, Y, Wd, H] = R1, a = [X + Wd * (1 - pr) / 2, Y + H * (1 - pr) / 2]; el.style.clipPath = e >= 1 ? 'none' : `inset(${mix(a[1], 0, e)}px ${mix(1080 - a[0] - Wd * pr, 0, e)}px ${mix(1920 - a[1] - H * pr, 0, e)}px ${mix(a[0], 0, e)}px round ${mix(40, 0, e)}px)`; }
    const ph = el.querySelector('.ph'), v = Math.max(u, -.3); ph.style.transform = `scale(${1.2 - v * .055}) translateY(${-v * 12}px)`; ph.style.filter = 'blur(5px) saturate(1.08)';
    el.querySelector('.sh').style.background = `linear-gradient(180deg,rgba(12,2,18,.72) 0%,rgba(12,2,18,.30) 24%,rgba(12,2,18,.12) 48%,rgba(12,2,18,.62) 100%)`;
    const p = winPose(i, u); el.querySelector('.win').parentElement.style.transform = pose(p); const sy = (q) => mix(w.sc[0], w.sc[1], sm(P(q - t0, .62, .92))), im = el.querySelector('.win img'); im.style.transform = `translateY(${-sy(t)}px)`; if (Math.abs(t - t0 - 1) < .5) along('mp', im, sy, t, subs(t), 'Y'); else im.style.filter = 'none';
    const n = el.querySelector('.wn'), nk = P(u, i ? -.02 : .16, .3); arrive(n, nk, 0, 50, 18);
    const f = el.querySelector('.flip'), a = P(u, .10, .30), fl = spring(u - .58, 1.55, 7.5), lift = Math.sin(P(u, .55, .34) * Math.PI); f.style.transform = `translate3d(${mix(i === 1 ? -190 : 130, -26, eo(a))}px,${(mix(760, 300, back(a, 1.2)) - lift * 40).toFixed(1)}px,${(120 + lift * 170).toFixed(1)}px) rotateX(${(-180 * fl).toFixed(2)}deg) rotateZ(${mix(6, i === 1 ? 2 : -2, eo(a))}deg)`; f.style.opacity = cl(a * 4);
    const hh = f.querySelector('.h2'); if (hh) hh.setAttribute('transform', `rotate(${mix(-260, 90, eo(P(u, .62, .7)))} 68 67)`); const h1 = f.querySelector('.h1'); if (h1) h1.setAttribute('transform', `rotate(${mix(-900, 0, eo(P(u, .62, .7)))} 68 67)`);
  });
  /* E: all of it behind one link */
  const gOn = t >= T.gal && t < T.q + .1; show($('#gal'), gOn); show($('#E'), gOn);
  if (gOn) {
    const gp = $('#gph'), pu = T.gal - T.w[2] + (t - T.gal), pf = sm(P(t, T.gal - .02, .42)); gp.style.opacity = (1 - pf).toFixed(3); gp.style.transform = `translateY(${-pu * 12}px) scale(${(1.2 - pu * .055) * 1.06 * (1 - .12 * pf)})`; gp.style.filter = `blur(${5 + pf * 14}px) brightness(${.62 * (1 - pf * .5)})`; show(gp, pf < 1);
    const u = t - T.gal, e = eio(P(u, -.12, .82)), c = ei(P(t, T.close, .34)), c0 = winPose(2, T.gal - T.w[2]);
    [...$('#gk').children].forEach((el, j) => { const i = j - 3, en = i ? eo5(P(u, .16 + Math.abs(i) * .05, .8)) : 1, sl = -u * 26, tx = i * 470 + sl; const q = { x: tx + (1 - en) * Math.sign(i) * 900, y: 210 + Math.abs(i) * 10, z: -660 - Math.abs(i) * 170, rx: 3, ry: -i * 17, rz: 0 }; let p = i ? q : { x: mix(c0.x, q.x, e), y: mix(c0.y, q.y, e), z: mix(c0.z, q.z, e), rx: mix(c0.rx, q.rx, e), ry: mix(c0.ry, q.ry, e), rz: mix(c0.rz, 0, e) };
      p = { ...p, x: p.x * (1 - c), y: mix(p.y, -30, c), s: mix(1, .02, ei(P(t, T.close + .10, .30))), ry: p.ry * (1 - c) + c * 40 * Math.sign(i) }; el.style.transform = pose(p); el.style.opacity = i ? cl(en * 2) : 1; el.style.display = t > T.close + .40 ? 'none' : 'block';
      el.querySelector('.win').style.filter = Math.abs(i) > 1 ? `brightness(${1 - Math.abs(i) * .16}) blur(${(Math.abs(i) - 1) * 1.6}px)` : 'none'; el.querySelector('img').style.transform = `translateY(${-(i ? 90 + u * 120 : mix(WD[2].sc[1], WD[2].sc[1] - 0, 1))}px)`; });
    const w = [...$('#e1').children, ...$('#e2').children], o = ei(P(t, T.close - .02, .24)); w.forEach((x, i) => { arrive(x, P(u, .30 + i * .09, .3)); if (o > 0) { x.style.opacity = 1 - o; x.style.filter = `blur(${o * 12}px)`; } });
    const bk = back(P(u, .50, .34), 1.3), [X, Y, Wd, H] = R2, d = eio(P(t, T.close, .40)), gx = mix(X + Wd / 2, 540, d), gy = mix(Y + H / 2, 930, d), gw = mix(Wd * bk, 40, d), gh = mix(H, 40, d); goldBox($('#gold2'), [gx - gw / 2, gy - gh / 2, gw, gh], mix(32, 20, d), mix(.7, 1.6, d) + 0, cl(bk * 5) * (t < T.q ? 1 : 0));
  }
  /* F: the last question is for you */
  const lOn = t >= T.q; show($('#F'), lOn);
  if (lOn) {
    const u = t - T.q, D3 = [...$('#dots').children], ty = .56, bk = back(P(u, 0, .32), 1.5), g2 = back(P(u, ty, .30), 1.4), out = eio(P(t, T.logo - .10, .34)), bw = mix(mix(40, 300, bk), 900, g2), bh = mix(mix(40, 150, bk), 250, g2), lb = $('#lb');
    lb.style.cssText = `position:absolute;left:${540 - bw / 2}px;top:${930 - bh / 2}px;width:${bw}px;height:${bh}px;border-radius:${bh / 2}px ${bh / 2}px ${mix(bh / 2, 30, bk)}px ${bh / 2}px;background:linear-gradient(165deg,#8d56d3,#52288a);box-shadow:0 60px 120px rgba(0,0,0,.6),0 0 120px rgba(150,92,230,${.55 * g2}),inset 0 2px 0 rgba(255,255,255,.25),inset 0 0 0 1.5px rgba(255,255,255,.14);opacity:${1 - out};transform:scale(${1 + out * 1.6});filter:blur(${out * 22}px)`;
    D3.forEach((d, i) => { const o = u < ty ? 1 : 0; d.style.opacity = i === 1 ? o : o * cl(P(u, .06, .16)); d.style.transform = `translate(${(i - 1) * 62 * eo(P(u, .04, .22))}px,${-16 * Math.max(0, Math.sin((u - .1) * 13 - i * .9)) * P(u, .1, .2)}px) scale(${i === 1 ? mix(1, .72, P(u, 0, .2)) : .72})`; });
    const q = $('#lq'), k = P(u, ty + .04, .24); q.style.opacity = cl(k * 2) * (1 - out); q.style.transform = `scale(${mix(.8, 1, eo(k)) * (1 + out * 1.6)})`; q.style.filter = `blur(${(1 - eo(k)) * 10 + out * 22}px)`;
    const v = t - T.logo, lo = $('#logo'), le = eo5(P(v, 0, .55)); lo.style.opacity = cl(v * 7); lo.style.transform = `scale(${mix(1.9, 1, le) + Math.max(0, v) * .012})`; lo.style.filter = `blur(${((1 - le) * 26).toFixed(2)}px) drop-shadow(0 0 ${(70 * Math.exp(-Math.max(0, v) * 2.4) + 18).toFixed(1)}px rgba(240,196,124,.42))`; show(lo, v > 0);
    [...$('#f1').children].forEach((e, i) => arrive(e, P(v, .34 + i * .15, .34), -60, 24));
  }
  const fl = Math.max(t >= T.w[0] ? .55 * Math.exp(-(t - T.w[0]) * 13) : 0, t >= T.logo ? .20 * Math.exp(-(t - T.logo) * 11) : 0); $('#flash').style.opacity = fl.toFixed(3); show($('#flash'), fl > .004);
};
(async () => { await document.fonts.load('900 100px Alexandria', '؟'); await document.fonts.ready; build(); await Promise.all([...document.images].map((i) => i.decode().catch(() => { throw new Error('image ' + i.src); }))); await Promise.all(WD.map((w) => new Promise((r) => { const i = new Image(); i.onload = r; i.src = `img/bg-${w.id}.jpg`; })));
  R1 = rect($('#c1').children[1], '#c1', 26, 2); const a = $('#e2').children[1], b = $('#e2').children[2], l = Math.min(a.offsetLeft, b.offsetLeft), r = Math.max(a.offsetLeft + a.offsetWidth, b.offsetLeft + b.offsetWidth); R2 = [l - 34, $('#e2').offsetTop - 4, r - l + 68, $('#e2').offsetHeight + 14]; window.count = B.length; window.ready = 1; })();
