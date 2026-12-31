// n00: the pages of three ideas, one picture each: node pages.cjs OUTDIR [SCALE] [only]
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'); const [out, K = 4, only] = process.argv.slice(2);
const css = `*{margin:0;box-sizing:border-box}html,body{overflow:hidden;font-family:Alexandria;direction:rtl}.a{position:absolute;display:flex;align-items:center;justify-content:center;white-space:nowrap}`;
const H = JSON.parse(fs.readFileSync(path.join(__dirname, 'cells.json'))), hw = H.R * Math.sqrt(3), pos = c => [195 + c.x * hw, H.y0 + c.r * H.R * 1.5];
const S = {
  honey: { w: 390, h: 844, html: `<body><div style="position:absolute;left:0;top:0;width:390px;height:844px;overflow:hidden;background:radial-gradient(90% 50% at 50% 48%,#5a2c06,#2a1203 60%,#160901)">
    <div class="a" style="left:0;top:46px;width:390px;height:19px;font-size:9.5px;color:#f1c774">نموذج تصميم من <bdi style="margin:0 .3em">elyaweb</bdi> · علامة خيالية</div>
    <div class="a" style="right:24px;top:106px;width:26px;height:16px;border-top:2.6px solid #ffd98a;border-bottom:2.6px solid #ffd98a"></div>
    <div class="a" style="left:34px;top:64px;height:96px;font-size:66px;font-weight:800;color:#ffdc8f">شهد</div>
    <svg class="a" style="left:0;top:0" width="390" height="844" viewBox="0 0 390 844"><defs><radialGradient id="g"><stop offset="0" stop-color="#fff0bf"/><stop offset=".55" stop-color="#ffdd8a"/><stop offset="1" stop-color="#f0a93a"/></radialGradient></defs>
    ${H.cells.map(c => { const [x, y] = pos(c), P = [...Array(6)].map((_, k) => `${x + (H.R - 3) * Math.sin(k * Math.PI / 3)},${y - (H.R - 3) * Math.cos(k * Math.PI / 3)}`).join(' '); return `<polygon points="${P}" fill="url(#g)"/>`; }).join('')}</svg>
    ${H.cells.map(c => { const [x, y] = pos(c); return c.t ? `<div class="a" style="left:${x - 60}px;top:${y - 42}px;width:120px;height:60px;font-size:${c.t.length > 4 ? 27 : 33}px;font-weight:700;color:#3a1a02">${c.t}</div>` : ''; }).join('')}
    <div class="a" style="left:22px;top:760px;width:346px;height:56px;border-radius:28px;background:linear-gradient(100deg,#ffd77e,#f2a93b);color:#2f1502;font-size:22px;font-weight:700">أضف للسلة</div>
    <div class="a" style="left:128px;top:832px;width:134px;height:4px;border-radius:9px;background:#ffd98a;opacity:.5"></div></div></body>` },
  sea: { w: 1200, h: 750, html: `<body style="background:transparent"><div style="position:absolute;left:0;top:0;width:1200px;height:750px;overflow:hidden;color:#fff;text-shadow:0 2px 20px rgba(50,14,40,.45);background:linear-gradient(rgba(66,20,56,.62),rgba(66,20,56,.34) 34%,transparent 52%)">
    <div class="a" style="left:0;top:9px;width:1200px;height:20px;font-size:13px;opacity:.85">نموذج تصميم من <bdi style="margin:0 .3em">elyaweb</bdi> · علامة خيالية للعرض</div>
    <div class="a" style="right:52px;top:44px;font-size:42px;font-weight:800">ضفّة</div>
    ${['الشاليهات', 'المواعيد', 'الموقع'].map((x, i) => `<div class="a" style="right:${240 + i * 150}px;top:58px;font-size:20px;font-weight:500">${x}</div>`).join('')}
    <div class="a" style="left:52px;top:48px;height:46px;width:150px;border-radius:23px;border:1.6px solid rgba(255,255,255,.75);font-size:18px">English</div>
    <div class="a" style="left:0;top:142px;width:1200px;font-size:92px;font-weight:800">يومك على البحر</div>
    <div class="a" style="left:300px;top:278px;width:600px;height:70px;border-radius:35px;background:rgba(255,255,255,.94);color:#3a1730;text-shadow:none;font-size:22px;font-weight:600;justify-content:space-between;padding:0 34px 0 8px"><span>الخميس 14 يناير</span><span style="opacity:.35">|</span><span>4 أشخاص</span><span style="height:54px;border-radius:27px;background:#ff6a3d;color:#fff;padding:0 34px;display:flex;align-items:center;font-weight:700">احجز يومك</span></div></div></body>`, clear: 1 },
  oud: { w: 834, h: 1112, html: `<body style="background:transparent"><div style="position:absolute;left:0;top:0;width:834px;height:1112px;overflow:hidden;color:#f6e6cf">
    <div class="a" style="left:0;top:14px;width:834px;height:20px;font-size:14px;opacity:.8">نموذج تصميم من <bdi style="margin:0 .3em">elyaweb</bdi> · علامة خيالية للعرض</div>
    <div class="a" style="right:48px;top:52px;font-size:44px;font-weight:800;color:#ffd9a0">نفحة</div>
    <div class="a" style="left:48px;top:58px;height:46px;width:140px;border-radius:23px;border:1.5px solid rgba(255,217,160,.6);font-size:19px">English</div>
    <div class="a" style="left:0;top:860px;width:834px;font-size:40px;font-weight:800">عود يملى المجلس</div>
    ${['عود', 'عنبر', 'مسك', 'لبان'].map((x, i) => `<div class="a" style="right:${97 + i * 164}px;top:938px;width:148px;height:52px;border-radius:26px;font-size:22px;font-weight:600;${i ? 'border:1.5px solid rgba(255,217,160,.45)' : 'background:#ffd9a0;color:#2a1206'}">${x}</div>`).join('')}
    <div class="a" style="left:97px;top:1016px;width:640px;height:62px;border-radius:31px;background:linear-gradient(100deg,#e9a24d,#c8692a);color:#1d0a03;font-size:25px;font-weight:700">أضف للسلة</div></div></body>`, clear: 1 },
};
(async () => { fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch(); for (const n in S) { if (only && n !== only) continue; const q = S[n], p = await b.newPage({ viewport: { width: q.w, height: q.h }, deviceScaleFactor: +K }); await p.setContent(`<!doctype html><meta charset="utf-8"><style>${css}html,body{width:${q.w}px;height:${q.h}px}</style>` + q.html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250); await p.screenshot({ path: `${out}/${n}.png`, omitBackground: !!q.clear }); await p.close(); } await b.close(); })();
