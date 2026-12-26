// the states of the split-flap wall (film 4): each a 640×1102 picture cut into 40×58 flaps; one strip for the wall, one sharp strip for the cells round the count-down
const { chromium } = require('playwright'); const fs = require('fs'); const A = __dirname + '/art/';
const C = 40, R = 58, CW = 16, CH = 19, W = C * CW, H = R * CH; const G = JSON.parse(fs.readFileSync(A + 'logo.json'));
let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647; const AB = 'ابتجحدرسصطعفقكلمنهويABCDEFGHKLMNPRSTUVWXYZ0123456789✦·—/';
const cells = (op, fill) => { let s = ''; for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) if (rnd() < fill) s += `<b style="left:${c * CW}px;top:${r * CH}px;opacity:${(op * (.35 + .65 * rnd())).toFixed(2)}">${[...AB][Math.floor(rnd() * [...AB].length)]}</b>`; return s; };
const digit = d => `<b style="left:${20 * CW}px;top:${29 * CH}px;background:#1b1611;font-size:15.5px;font-weight:800;color:#ffb32e">${d}</b>`; const page = s => `<img src="data:image/png;base64,${fs.readFileSync(A + 'ph/' + s + '.png').toString('base64')}" style="position:absolute;left:0;top:0;width:640px">`;
const plane = `<svg viewBox="0 0 24 24" style="position:absolute;left:236px;top:130px;width:168px;transform:rotate(45deg)"><path fill="#ffb32e" d="M21 16v-2l-8-5V3.5A1.5 1.5 0 0 0 11.5 2 1.5 1.5 0 0 0 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/></svg>`;
const logo = `<svg viewBox="0 0 ${G.w} ${G.h}" style="position:absolute;left:44px;top:430px;width:552px">${G.shapes.map(s => `<path fill="#f3bd62" fill-rule="evenodd" d="${[s.pts, ...s.holes].map(l => 'M' + l.map(p => p.map(v => v.toFixed(1)).join(' ')).join('L') + 'Z').join('')}"/>`).join('')}</svg>`;
const big = (t, y, z) => `<div class="big" style="top:${y}px;font-size:${z}px">${t}</div>`;
const S = [cells(.55, .5) + digit('٣'), cells(.6, .5) + digit('٢'), cells(.7, .55) + digit('١'), cells(1, .9), plane + big('مشروعك', 352, 140) + big('على وشك', 512, 122) + big('الإقلاع', 652, 158), cells(1, .85), page('travel'), page('cafe'), page('flowers'), cells(1, .9), logo + `<div class="big" style="top:672px;font-size:54px;direction:ltr;font-weight:600;color:#ffe3b0">@elyaweb</div>`];
(async () => {
  const b = await chromium.launch(); const html = i => `<style>*{margin:0;box-sizing:border-box}body{width:${W}px;height:${H}px;background:#1b1611;overflow:hidden;position:relative;font-family:Alexandria}b{position:absolute;width:${CW}px;height:${CH}px;line-height:${CH}px;text-align:center;font-size:12.5px;font-weight:600;color:#ffad2b}.big{position:absolute;left:0;width:100%;text-align:center;direction:rtl;font-weight:800;color:#ffb32e;line-height:1.1;white-space:nowrap}</style><body>${S[i]}`;
  for (const [name, dsf, clip] of [['wall', 3, { x: 0, y: 0, width: W, height: H }], ['hero', 16, { x: 18 * CW, y: 27 * CH, width: 5 * CW, height: 5 * CH }]]) {
    const c = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: dsf }); const p = await c.newPage();
    for (let i = 0; i < S.length; i++) { await p.setContent(html(i)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250); await p.screenshot({ path: `${A}board/${name}-${i}.png`, clip }); }
    await c.close();
  } await b.close();
})();
// then: python3 films/art_board_join.py (joins the states side by side)
