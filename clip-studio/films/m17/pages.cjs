// The site of m17 («صنعة», home services, made up) drawn in its states, one picture each: node pages.cjs OUTDIR [SCALE]. The 3D tiles take their faces from these pictures.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const L = JSON.parse(fs.readFileSync(path.join(__dirname, 'layout.json'), 'utf8')), [out, K = 6] = process.argv.slice(2);
const F = 'file://' + path.join(__dirname, '../m15/fonts/');
const C = { l: { bg: '#e9e3da', bg2: '#f3eee6', tile: '#fdfbf7', ink: '#1a1222', soft: '#7a7080', line: '#ded6ca', key: '#fdfbf7' }, d: { bg: '#0d0613', bg2: '#150a1f', tile: '#23142f', ink: '#f6efe6', soft: '#a596b2', line: '#33203f', key: '#26163a' } };
const V = '#4c1fb8', V2 = '#6d3fe2', G = '#f3c37c';
const css = (c, en) => `@font-face{font-family:Al;font-weight:400;src:url(${F}almarai-arabic-400-normal.woff2);unicode-range:U+0600-06FF}@font-face{font-family:Al;font-weight:700;src:url(${F}almarai-arabic-700-normal.woff2);unicode-range:U+0600-06FF}
@font-face{font-family:Al;font-weight:400;src:url(${F}rubik-latin-400-normal.woff2);unicode-range:U+0000-02FF,U+2000-206F}@font-face{font-family:Al;font-weight:700;src:url(${F}rubik-latin-500-normal.woff2);unicode-range:U+0000-02FF,U+2000-206F}
*{margin:0;box-sizing:border-box}html,body{width:390px;height:844px;overflow:hidden;font-family:Al;color:${c.ink};direction:${en ? 'ltr' : 'rtl'}}.a{position:absolute;display:flex;align-items:center;justify-content:center;white-space:nowrap;font-weight:700}`;
const box = ([x, y, w, h], s, t, m) => `<div class="a" style="left:${m ? 390 - x - w : x}px;top:${y}px;width:${w}px;height:${h}px;${s}">${t}</div>`;
const page = (th, { tiles = 0, sel = 0, en = 0 } = {}) => { const c = C[th], o = []; const B = (r, s, t) => o.push(box(r, s, t, en));
  if (!tiles) {
    B([0, 47, 390, 16], `font-size:9.5px;font-weight:400;color:${c.soft};letter-spacing:.1px`, 'نموذج تصميم من <bdi style="margin:0 .3em">elyaweb</bdi> · علامة خيالية للعرض');
    B([250, 72, 124, 42], `font-size:29px;justify-content:flex-start;letter-spacing:${en ? '-.5px' : 0}`, en ? 'Sanaa' : 'صنعة');
    B([16, 490, 358, 20], `font-size:13.5px;justify-content:flex-start;color:${c.soft};padding:0 3px`, en ? 'Pick a day' : 'اختر اليوم'); B([16, 490, 358, 20], `font-size:13.5px;justify-content:flex-end;color:${c.soft};padding:0 3px;font-weight:400`, en ? 'January' : 'يناير');
    B([128, 836, 134, 4], `border-radius:9px;background:${c.ink};opacity:.55`, '');
  } else {
    const key = sel ? `background:linear-gradient(160deg,${V2},${V});color:#fff` : `background:${c.tile};color:${c.ink}`;
    B(L.toggle, `background:${c.tile}`, `<div style="width:50%;text-align:center;font-size:15px;color:${en ? c.soft : c.ink}">${en ? 'ع' : 'ع'}</div><div style="width:50%;text-align:center;font-size:14px;color:${c.soft}">EN</div>`);
    L.chips.forEach((r, i) => B(r, key + ';font-size:14.5px', (en ? L.chipsEn : L.chipsAr)[i]));
    L.svc.forEach((r, i) => B(r, `${key};font-size:15.5px;align-items:flex-end;justify-content:flex-start;padding:0 11px 10px`, (en ? L.svcEn : L.svcAr)[i]));
    const d = L.days; for (let r = 0; r < d.rows; r++) for (let q = 0; q < d.cols; q++) { const n = d.first + r * 7 + q; B([d.x + (6 - q) * d.px, d.y + r * d.py, d.w, d.h], key + ';font-size:19px;font-weight:400', n); }
    B(L.map, `background:${th === 'd' ? '#1a0f26' : '#efe9df'}`, '');
    B(L.cta, `background:linear-gradient(100deg,${V},${V2});color:#fff;font-size:18px`, en ? 'Book now' : 'أرسل طلبك');
  }
  return `<!doctype html><meta charset="utf-8"><style>${css(c, en)}</style><body style="background:${tiles ? c.tile : `linear-gradient(${c.bg2},${c.bg})`}">${o.join('')}`; };
// floating cards: w × h in the page's own pixels
const card = (w, h, bg, inner) => ({ w, h, html: `<!doctype html><meta charset="utf-8"><style>${css(C.l, 0)}html,body{width:${w}px;height:${h}px}</style><body style="background:${bg}">${inner}` });
const tick = (s, a, b) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="${a}"/><path d="M7 12.4l3.4 3.4L17 9" fill="none" stroke="${b}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const cards = {
  time0: card(104, 44, '#fdfbf7', `<div class="a" style="inset:0;font-size:19px;color:#1a1222;font-weight:400"><bdi>4:00</bdi></div>`), time1: card(104, 44, '#fdfbf7', `<div class="a" style="inset:0;font-size:19px;color:#1a1222;font-weight:400"><bdi>5:30</bdi></div>`), time2: card(104, 44, '#fdfbf7', `<div class="a" style="inset:0;font-size:19px;color:#1a1222;font-weight:400"><bdi>7:00</bdi></div>`),
  time1s: card(104, 44, V, `<div class="a" style="inset:0;font-size:19px;color:#fff;font-weight:400"><bdi>5:30</bdi></div>`),
  booked: card(300, 74, '#fdfbf7', `<div class="a" style="right:16px;top:0;height:74px;gap:13px">${tick(42, V, '#fff')}<div style="text-align:right"><div style="font-size:21px;line-height:1.25">تم الحجز</div><div style="font-size:14.5px;font-weight:400;color:#7a7080;line-height:1.3">الخميس 21 يناير · <bdi>5:30</bdi> م</div></div></div>`),
  order: card(330, 84, '#241433', `<div class="a" style="right:16px;top:0;height:84px;gap:14px;color:#fff"><div style="width:50px;height:50px;border-radius:14px;background:linear-gradient(150deg,${V2},${V});display:flex;align-items:center;justify-content:center"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7l8 6 8-6"/><rect x="3" y="5" width="18" height="14" rx="3"/></svg></div><div style="text-align:right"><div style="font-size:21px;line-height:1.3">وصلك طلب جديد</div><div style="font-size:15px;font-weight:400;color:#c9b8d8;line-height:1.35">صيانة مكيّف</div></div></div><div class="a" style="left:18px;top:17px;font-size:15px;font-weight:400;color:${G}"><bdi>2:14</bdi>&nbsp;ص</div>`) };
(async () => { fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch(), S = { baseL: page('l'), baseD: page('d'), baseE: page('l', { en: 1 }), tileL: page('l', { tiles: 1 }), tileD: page('d', { tiles: 1 }), tileS: page('l', { tiles: 1, sel: 1 }), tileE: page('l', { tiles: 1, en: 1 }) };
  const shot = async (n, w, h, html, k) => { const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: k }); fs.writeFileSync(`${out}/_${n}.html`, html); await p.goto('file://' + path.resolve(out, `_${n}.html`)); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: `${out}/${n}.png` }); fs.unlinkSync(`${out}/_${n}.html`); await p.close(); };
  for (const n in S) await shot(n, 390, 844, S[n], +K); for (const n in cards) await shot('c-' + n, cards[n].w, cards[n].h, cards[n].html, 8);
  fs.writeFileSync(`${out}/cards.json`, JSON.stringify(Object.fromEntries(Object.entries(cards).map(([n, c]) => [n, [c.w, c.h]])))); await b.close(); })();
