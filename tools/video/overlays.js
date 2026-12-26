// Renders per-video PNG layers with Playwright (Arabic shaping): bg, hole (device frame with transparent screen), text A/B, end card.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const S=require('./scenes.js');const C=require('./copy.js');const DATA=require('./demo-meta.json');
const SRC=path.resolve(__dirname,'../../marketing/ads-src');const OUT=path.resolve(__dirname,'../../marketing/src/vlayers');fs.mkdirSync(OUT,{recursive:true});
const css=fs.readFileSync(SRC+'/ad.css','utf8').split('\n').filter(l=>l.startsWith('@font-face')).join('\n');
const logo=fs.readFileSync(SRC+'/logo.svg','utf8');
const L=(sc)=>sc.device==='mac'?{x:60,y:700,w:960,h:600,frame:'mac'}:{x:240,y:450,w:600,h:1298,frame:'phone'};
const base=(body,bg)=>`<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>${css}
*{box-sizing:border-box;margin:0}html,body{width:1080px;height:1920px;overflow:hidden;background:${bg||'transparent'};font-family:Plex,Inter,sans-serif;color:#F8F6F1}
.bg{position:absolute;inset:0;background:radial-gradient(900px 700px at 80% 8%,color-mix(in srgb,var(--ac,#7A3FA0) 40%,transparent),transparent 70%),radial-gradient(800px 800px at 10% 95%,#4b1d6b,transparent 70%),#14041C}
.grain{position:absolute;inset:0;opacity:.07;background-image:radial-gradient(#fff 1px,transparent 1px);background-size:6px 6px}
.t{position:absolute;left:70px;right:70px;text-align:center}
.k{display:inline-block;font-size:30px;font-weight:600;color:#14041C;background:#D6C4E5;padding:8px 26px;border-radius:99px;margin-bottom:22px}
.h{font-size:68px;line-height:1.28;font-weight:600;text-shadow:0 4px 30px #0009}
.s{font-size:44px;line-height:1.4;font-weight:500;text-shadow:0 4px 24px #000a}
.lab{position:absolute;bottom:60px;left:0;right:0;text-align:center;font-size:24px;color:#D6C4E5cc}
.lab svg{height:44px;width:auto;vertical-align:middle}
</style></head><body>${body}</body></html>`;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
 const shot=async(html,file,transparent=true)=>{await pg.setContent(html,{waitUntil:'load'});await pg.evaluate(()=>document.fonts.ready);await pg.screenshot({path:file,omitBackground:transparent})};
 for(const sc of S){const l=L(sc);const c=C[sc.id];const ac=(DATA[sc.id]||'#7A3FA0');const d=`${OUT}/${sc.id}`;fs.mkdirSync(d,{recursive:true});
  const ph=l.frame==='phone';
  // bg with device body
  const dev=ph?`<div style="position:absolute;left:${l.x-18}px;top:${l.y-18}px;width:${l.w+36}px;height:${l.h+36}px;border-radius:90px;background:linear-gradient(145deg,#3a2a44,#0d0612);box-shadow:0 0 0 2px #6b5577,0 60px 120px #000c,0 0 120px ${ac}44"></div>`
   :`<div style="position:absolute;left:${l.x-22}px;top:${l.y-22}px;width:${l.w+44}px;height:${l.h+44}px;border-radius:26px 26px 6px 6px;background:#0d0612;box-shadow:0 0 0 2px #5d4b69,0 60px 120px #000c,0 0 140px ${ac}44"></div>
     <div style="position:absolute;left:${l.x-50}px;top:${l.y+l.h+22}px;width:${l.w+100}px;height:30px;border-radius:0 0 30px 30px;background:linear-gradient(#b9adc2,#6e6178)"></div>`;
  await shot(base(`<div class="bg" style="--ac:${ac}"></div><div class="grain"></div>${dev}<div style="position:absolute;left:${l.x}px;top:${l.y}px;width:${l.w}px;height:${l.h}px;background:#000;border-radius:${ph?72:6}px"></div>`,'#14041C'),`${d}/bg.png`,false);
  // mask: only rounded corners + island drawn over screen (transparent elsewhere)
  const r=ph?72:6;await shot(base(`<div style="position:absolute;left:${l.x}px;top:${l.y}px;width:${l.w}px;height:${l.h}px;border-radius:${r}px;box-shadow:0 0 0 ${ph?18:22}px #0d0612"></div>${ph?`<div style="position:absolute;left:${l.x+l.w/2-95}px;top:${l.y+22}px;width:190px;height:54px;border-radius:30px;background:#000"></div>`:''}
   <div class="lab">${logo} &nbsp;·&nbsp; نموذج تصميم للعرض — الأسماء والأسعار خيالية</div>`),`${d}/mask.png`);
  const top=ph?150:250;
  await shot(base(`<div class="t" style="top:${ph?150:250}px"><div class="k">${c.k}</div><div class="h">${c.a}</div></div>`),`${d}/a.png`);
  await shot(base(ph?`<div class="t" style="top:150px"><div class="s" style="background:#14041Cd9;border:1px solid #D6C4E555;border-radius:34px;padding:22px 26px;display:inline-block">${c.b}</div></div>`
   :`<div class="t" style="top:1420px"><div class="s">${c.b}</div></div>`),`${d}/b.png`);
 }
 // shared end card
 await shot(base(`<div class="bg"></div><div class="grain"></div>
  <div class="t" style="top:560px"><div style="width:520px;margin:0 auto 60px">${logo.replace('<svg','<svg style="width:100%;height:auto"')}</div>
  <div class="h" style="font-size:60px">مشروعك يستاهل موقع يليق فيه</div>
  <div style="margin-top:70px;display:inline-flex;align-items:center;gap:18px;background:#25D366;color:#06210f;border-radius:99px;padding:22px 46px;font-size:46px;font-weight:600"><span>اطلب عبر واتساب</span><span style="font-family:Inter;direction:ltr">0558821176</span></div>
  <div class="s" style="font-size:32px;margin-top:40px;color:#D6C4E5">باقات تبدأ من ٤٩٩ ر.س · الأسعار واضحة قبل البداية</div></div>
  <div class="lab" style="bottom:120px;font-size:26px">النماذج المعروضة تصاميم عرض من elyaweb · الأسماء والأسعار فيها خيالية</div>`,'#14041C'),`${OUT}/end.png`,false);
 await b.close();console.log('layers ok')})();
