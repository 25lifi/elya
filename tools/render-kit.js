// Renders the elyaweb social kit + site icons. node tools/render-kit.js
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
const SRC=path.resolve(__dirname,'../marketing/ads-src');const K=path.resolve(__dirname,'../marketing/brand-kit');const IMG=path.resolve(__dirname,'../site/assets/img');
const J=[['profile/elyaweb-profile-1080.png','item=profile',1080,1080],
 ['logos/elyaweb-logo-light-transparent.png','item=logo',2400,0,1],['logos/elyaweb-logo-dark-transparent.png','item=logo&t=dark',2400,0,1],
 ['logos/elyaweb-icon-1024.png','item=icon&w=1024',1024,1024,1],['watermark/elyaweb-watermark.png','item=wm',900,0,1],
 ...[['price','الأسعار'],['work','النماذج'],['food','مطاعم'],['shop','متاجر'],['biz','شركات'],['how','الطلب'],['wa','تواصل']].map(([i,n],k)=>[`highlight-covers/highlight-${k+1}-${i}.png`,`item=highlight&t=${i}:${encodeURIComponent(n)}`,1080,1920]),
 ...[['perfume','جولة في متجر عطور فاخر'],['italian','تخيل مطعمك بهالشكل'],['cafe','منيو كافيه بهوية خاصة'],['estate','موقع عقاري يقنع'],['flowers','نسّق باقتك من الجوال']].map(([d,t],k)=>[`video-covers/video-cover-${k+1}-${d}.png`,`item=vcover&d=${d}&t=${encodeURIComponent(t)}`,1080,1920]),
 ...['perfume','italian','estate','dental'].map(d=>[`templates/showcase-${d}.png`,`item=showcase&d=${d}`,1080,1350]),
 ['templates/new-service-qr-menu.png','item=service',1080,1350],['templates/new-service-booking.png',`item=service&d=salon&t=${encodeURIComponent('نظام حجز <em>مواعيد</em>')}&s=${encodeURIComponent('خل عملاءك يحجزون بأنفسهم. 700 ريال مع أي باقة.')}`,1080,1350],
 ['logos/elyaweb-profile-circle-preview.png','item=profile',1080,1080],
 ['../../site/assets/img/og.jpg','item=og',1200,630],
 ['../../site/assets/img/icon-512.png','item=icon&w=512',512,512,1],['../../site/assets/img/icon-192.png','item=icon&w=192',192,192,1],['../../site/assets/img/apple-touch-icon.png','item=icon&w=180',180,180,1],['../../site/assets/img/favicon-32.png','item=icon&w=32',32,32,1]];
(async()=>{const b=await chromium.launch();const pg=await b.newPage();
 for(const [f,qs,w,h,transp] of J){await pg.setViewportSize({width:w,height:h||400});await pg.goto(`file://${SRC}/kit.html?${qs}`);await pg.waitForSelector('body[data-ready]');await pg.waitForTimeout(80);
  const out=path.join(K,f);fs.mkdirSync(path.dirname(out),{recursive:true});
  const el=await pg.$('body > *:first-child');
  if(transp)await el.screenshot({path:out,omitBackground:true});else await pg.screenshot({path:out,clip:{x:0,y:0,width:w,height:h},type:out.endsWith('.jpg')?'jpeg':'png',quality:out.endsWith('.jpg')?88:undefined})}
 // price template = ad 18 post
 await b.close();console.log('kit done')})();
