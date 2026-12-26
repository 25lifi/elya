/* Élya studio v4 kit: scenes built around real Élya sites filmed while they run (cap/live/<name>, made by live.js).
   An episode's scenes.js lists the footage it uses in USES and then calls these scene builders. */
const LIVE = {}, PEND = [];
const AR = (n) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d]);
function lv(name, w, h, css = '') { return `<div class="lv" data-live="${name}" style="width:${w}px;height:${h}px;${css}"><img alt=""></div>`; }
function play(node, tl) {                       // show the footage frame for `tl` seconds into the take (holds the last frame after its end)
  const m = LIVE[node.dataset.live]; if (!m) return;
  const f = Math.max(0, Math.min(m.n - 1, Math.round(tl * m.fps))); if (node._f === f) return; node._f = f;
  const img = node.firstElementChild; img.src = `/studio3/cap/live/${m.name}/f${String(f).padStart(5, '0')}.jpg`; PEND.push(img.decode().catch(() => 0));
}
function tapRings(node, tl) {                   // a ring wherever the take recorded a tap
  const m = LIVE[node.dataset.live]; if (!m || !m.taps || !m.taps.length) return;
  if (!node._r) node._r = m.taps.map(() => el('<div class="tapr"></div>', node));
  const k = node.offsetWidth / m.vw;
  m.taps.forEach(([tt, x, y], i) => { const u = P((tl - tt + 0.15) / 0.55), r = node._r[i]; r.style.left = x * k + 'px'; r.style.top = y * k + 'px';
    r.style.opacity = u > 0 && u < 1 ? ((1 - u) * 0.95).toFixed(3) : 0; r.style.transform = `scale(${(0.45 + 0.9 * E.out(u)).toFixed(3)})`; });
}
const PH = {w: 812, h: 1420};
function phone4(name, id) { return `<div class="ph4" id="${id}">${lv(name, 780, 1388, 'left:16px;top:16px;border-radius:62px')}<div class="isl4"></div></div>`; }
function setPhone(node, o) {
  node.style.opacity = o.a ?? 1;
  node.style.transform = `translate(${(o.cx - PH.w / 2).toFixed(1)}px,${(o.cy - PH.h / 2).toFixed(1)}px) perspective(2800px) rotateY(${(o.ry || 0).toFixed(2)}deg) rotateX(${(o.rx || 0).toFixed(2)}deg) rotate(${(o.rz || 0).toFixed(2)}deg) scale(${o.s.toFixed(4)})`;
}
const mixPose = (a, b, u) => { const o = {}; for (const k of ['cx', 'cy', 's', 'ry', 'rx', 'rz']) o[k] = lerp(a[k] || 0, b[k] ?? a[k] ?? 0, u); return o; };
const lblHTML = (id, ls) => (ls || []).map((l) => `<div class="lbl ${l.d ? 'd' : ''} ${id}l" style="left:${l.x}px;top:${l.y}px;z-index:5">${l.text}</div>`).join('');
const lblDraw = (id, ls, t) => document.querySelectorAll('.' + id + 'l').forEach((n, i) => { const l = ls[i], t0 = W(l.at[0], l.at[1], l.at[2] || 0), out = l.out ? P((t - W(l.out[0], l.out[1], l.out[2] || 0)) / 0.3) : 0;
  n.style.transform = `scale(${(pop(n, t, t0, 0.5, 0.6) * (1 - 0.3 * out)).toFixed(3)}) rotate(${l.r || 0}deg)`; if (out) n.style.opacity = 1 - out; });
const titleDraw = (node, ti, t, s) => { const ts = ti.li != null ? Math.max(s.t0, D.lines[ti.li].s) : s.t0; reveal(node, ti.text.split(' ').map((_, i) => ts + 0.03 + i * 0.11), t); };

/* big words on a calm background, optionally over blurred live footage */
function hook4(key, o) {
  const id = 'h' + key, top = o.top || 640;
  scene(key, o.cls || 'dark', (r) => {
    r.innerHTML = (o.bg ? lv(o.bg, 1080, 1922, 'left:0;top:0;filter:blur(16px) brightness(.4) saturate(1.25);transform:scale(1.1)') : `<div class="spot4" style="left:20px;top:${top - 300}px"></div>`)
      + `<div class="big ${o.small ? 's' : ''}" id="${id}t" style="top:${top}px">${words(o.text, o.accent || [])}</div>`
      + (o.sub ? `<div class="kicker" id="${id}s" style="top:${top + (o.subDy || 340)}px;font-size:42px;line-height:1.5;padding:0 90px;${o.cls === 'light' ? '' : 'color:rgba(248,246,241,.85)'}">${o.sub}</div>` : '');
  }, (t, s) => {
    const L0 = Math.max(s.t0, D.lines[o.li ?? 0].s); reveal($('#' + id + 't'), o.text.split(' ').map((_, i) => L0 + 0.02 + i * (o.gap || 0.13)), t);
    if (o.bg) play(s.root.querySelector('.lv'), t - s.t0 + (o.start || 0));
    if (o.sub) { const n = $('#' + id + 's'), ts = o.subAt ? W(o.subAt[0], o.subAt[1], o.subAt[2] || 0) : L0 + 0.9, a = E.out(P((t - ts) / 0.5)); n.style.opacity = a.toFixed(3); n.style.transform = `translateY(${(20 * (1 - a)).toFixed(1)}px)`; }
  }, o.trans === undefined ? null : o.trans);
}

/* a phone running the live site, with a title above and callouts that land on spoken words */
function phoneScene(key, o) {
  const id = 'p' + key;
  scene(key, o.cls || 'light', (r) => {
    r.innerHTML = `<div class="spot4" style="left:${o.from.cx - 520}px;top:${o.from.cy - 520}px;opacity:${o.cls === 'dark' ? 1 : 0.55}"></div>`
      + (o.num ? `<div class="num4" id="${id}n">${o.num}</div>` : '')
      + (o.title ? `<div class="big ${o.title.big ? '' : 's'}" id="${id}t" style="top:${o.titleTop || (o.title.big ? 135 : 150)}px;${o.num ? 'padding-right:120px;' : ''}">${words(o.title.text, o.title.accent || [])}</div>` : '')
      + phone4(o.name, id) + (o.badge === false ? '' : `<div class="badge4" id="${id}b">${o.badge || 'نموذج تجريبي'}</div>`) + lblHTML(id, o.labels);
  }, (t, s) => {
    const ph = $('#' + id), tl = t - s.t0, u = P(tl / (s.t1 - s.t0 + TR)), a = E.out5(P(tl / 0.9));
    const pose = mixPose(o.from, o.to || o.from, E.sine(u)); pose.s *= 0.92 + 0.08 * a; pose.cy += 80 * (1 - a); pose.a = P(tl / 0.3); setPhone(ph, pose);
    const L = ph.querySelector('.lv'); play(L, tl + (o.start || 0)); tapRings(L, tl + (o.start || 0));
    if (o.title) titleDraw($('#' + id + 't'), o.title, t, s);
    if (o.num) { const n = $('#' + id + 'n'); n.style.transform = `scale(${pop(n, t, s.t0 + 0.05, 0.5, 0.4).toFixed(3)})`; }
    if (o.labels) lblDraw(id, o.labels, t);
  }, o.trans === undefined ? {type: 'fade'} : o.trans);
}

/* the live site filling the whole frame */
function fullScene(key, o) {
  const id = 'f' + key;
  scene(key, 'dark', (r) => {
    r.innerHTML = lv(o.name, 1080, 1922, 'left:0;top:0;transform-origin:50% ' + (o.origin || '50%')) + '<div class="grad4"></div>'
      + (o.title ? `<div class="big s ondark" id="${id}t" style="top:${o.titleTop || 190}px">${words(o.title.text, o.title.accent || [])}</div>` : '')
      + (o.badge === false ? '' : `<div class="badge4">${o.badge || 'نموذج تجريبي'}</div>`) + lblHTML(id, o.labels);
  }, (t, s) => {
    const tl = t - s.t0, u = P(tl / (s.t1 - s.t0 + TR)), L = s.root.querySelector('.lv'), z = o.zoom || [1.0, 1.05];
    L.style.transform = `scale(${lerp(z[0], z[1], E.sine(u)).toFixed(4)})`; play(L, tl + (o.start || 0)); tapRings(L, tl + (o.start || 0));
    if (o.title) titleDraw($('#' + id + 't'), o.title, t, s);
    if (o.labels) lblDraw(id, o.labels, t);
  }, o.trans === undefined ? {type: 'fade'} : o.trans);
}

/* hard cuts between filmed sites, each landing on a spoken word. items: [{name, label, at:[line, word, dt], start}] */
function montage(key, o) {
  const id = 'm' + key;
  scene(key, 'dark', (r) => {
    r.innerHTML = o.items.map((it) => `<div class="${id}i" style="position:absolute;inset:0;visibility:hidden">${lv(it.name, 1080, 1922, 'left:0;top:0;transform-origin:50% 45%')}<div class="grad4"></div><div class="mlabel">${it.label}</div></div>`).join('')
      + `<div class="badge4">${o.badge || 'نماذج تجريبية'}</div>`;
  }, (t, s) => {
    const ts = o.items.map((it) => W(it.at[0], it.at[1], it.at[2] || 0)); ts[0] = Math.min(ts[0], s.t0);
    document.querySelectorAll('.' + id + 'i').forEach((n, i) => {
      const a = ts[i], b = ts[i + 1] ?? 1e9, on = t >= a && t < b; n.style.visibility = on ? 'visible' : 'hidden'; if (!on) return;
      const tl = t - a, L = n.querySelector('.lv'); L.style.transform = `scale(${(1.14 - 0.14 * E.out5(P(tl / 0.4)) + 0.025 * tl).toFixed(4)})`; play(L, tl + (o.items[i].start || 0));
      const lb = n.querySelector('.mlabel'); lb.style.transform = `translateY(${(50 * (1 - E.out5(P(tl / 0.32)))).toFixed(1)}px)`; lb.style.opacity = P(tl / 0.12).toFixed(3);
    });
  }, o.trans === undefined ? {type: 'fade'} : o.trans);
}

/* closing card */
function cta4(key, o) {
  const id = 'c' + key;
  scene(key, 'dark', (r) => {
    r.innerHTML = `<div class="spot4" style="left:20px;top:240px"></div><img id="${id}m" src="/site/assets/img/mark-plain.svg" alt="" style="position:absolute;left:400px;top:400px;width:280px">
      <div class="big s" id="${id}t" style="top:770px">${words(o.title, o.accent || [])}</div>
      <div class="cta4" id="${id}b">${o.btn || 'اطلب موقعك'}</div>
      <div class="kicker" id="${id}s" style="top:1300px;font-size:38px;color:rgba(248,246,241,.82)">${o.sub || 'الرابط في البايو'}</div>`;
  }, (t, s) => {
    const tl = t - s.t0, m = $('#' + id + 'm'); m.style.transform = `scale(${pop(m, t, s.t0 + 0.15, 0.7, 0.5).toFixed(3)}) rotate(${(Math.sin(tl * 1.2) * 2).toFixed(2)}deg)`;
    reveal($('#' + id + 't'), o.title.split(' ').map((_, i) => s.t0 + 0.3 + i * 0.12), t);
    const b = $('#' + id + 'b'); b.style.transform = `translateX(-50%) scale(${(pop(b, t, s.t0 + 0.95, 0.55, 0.6) * (1 + 0.02 * Math.sin(tl * 5))).toFixed(3)})`;
    $('#' + id + 's').style.opacity = P((tl - 1.3) / 0.4).toFixed(3);
  }, o.trans === undefined ? {type: 'circle', x: 540, y: 900} : o.trans);
}
