// Renders brand-src/templates.html sections to PNG (social assets, OG image, app icons).
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:2000}});
await p.goto('file://'+path.resolve(__dirname,'../brand-src/templates.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
const out=path.resolve(__dirname,'../site/brand');require('fs').mkdirSync(out,{recursive:true});
for(const id of ['profile','tiktok-cover','ig-post','intro','outro','services','packages']) await p.locator('#'+id).screenshot({path:`${out}/${id}.png`});
await p.locator('#watermark').screenshot({path:`${out}/watermark.png`,omitBackground:true});
const img=path.resolve(__dirname,'../site/assets/img');
await p.locator('#og').screenshot({path:`${img}/og.jpg`});
await p.locator('#icon').screenshot({path:`${img}/icon-512.png`,omitBackground:true});
await b.close();})();
