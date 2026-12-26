// Export all ads to PNG: marketing/ads/<folder>/<size>/elyaweb-ad-XX-<size>.png  (usage: node tools/render-ads.js [ids...])
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
const SRC=path.resolve(__dirname,'../marketing/ads-src');const OUT=path.resolve(__dirname,'../marketing/ads');
const ADS=(()=>{const w={};new Function('window',fs.readFileSync(SRC+'/ads.js','utf8'))(w);return w.ADS})();
const only=process.argv.slice(2).map(Number);const SIZES={story:[1080,1920],post:[1080,1350],square:[1080,1080]};
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
 for(const a of ADS){if(only.length&&!only.includes(a.id))continue;
  for(const [s,[w,h]] of Object.entries(SIZES)){await pg.setViewportSize({width:w,height:h});await pg.goto(`file://${SRC}/ad.html?id=${a.id}&size=${s}`);await pg.waitForSelector('body[data-ready]');await pg.waitForTimeout(100);
   const dir=`${OUT}/${a.folder}/${s==='story'?'1080x1920-tiktok-reels-story':s==='post'?'1080x1350-instagram-post':'1080x1080-square'}`;fs.mkdirSync(dir,{recursive:true});
   await pg.screenshot({path:`${dir}/elyaweb-ad-${String(a.id).padStart(2,'0')}-${s}.png`,clip:{x:0,y:0,width:w,height:h}})}
  process.stdout.write(a.id+' ')}
 await b.close()})();
