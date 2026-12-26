// High-res screenshots for ads/videos: desktop (1440x900@2), iPad (820x1180@2), phone (390x844@3) home + inner route.
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const ROOT=path.resolve(__dirname,'../site');const OUT=path.resolve(__dirname,'../marketing/src/shots');
const R={italian:'#/menu',restaurant:'#/menu',burger:'#/build',cafe:'#/menu',sweets:'#/box',perfume:'#/finder',abaya:'#/shop',jewelry:'#/c',flowers:'#/build',furniture:'#/rooms',salon:'#/book',dental:'#/check',gym:'#/classes',estate:'#/list/buy',build:'#/quote',tech:'#/work',travel:'#/plan'};
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.webp':'image/webp','.woff2':'font/woff2','.png':'image/png','.jpg':'image/jpeg'};
const only=process.argv.slice(2);
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
 const port=srv.address().port;const b=await chromium.launch();
 const shot=async(url,vp,dsf,file)=>{const pg=await b.newPage({viewport:vp,deviceScaleFactor:dsf});await pg.goto(url,{waitUntil:'networkidle'});await pg.addStyleTag({content:'.kit-fab{display:none!important}'});
  await pg.evaluate(async()=>{for(let y=0;y<1500;y+=300){scrollTo(0,y);await new Promise(r=>setTimeout(r,80))}scrollTo(0,0)});await pg.waitForTimeout(900);await pg.screenshot({path:file,type:'jpeg',quality:90});await pg.close()};
 for(const [id,route] of Object.entries(R)){if(only.length&&!only.includes(id))continue;const u=`http://localhost:${port}/demos/${id}/`;
  await shot(u,{width:1440,height:900},2,`${OUT}/${id}-desk.jpg`);await shot(u,{width:820,height:1180},2,`${OUT}/${id}-pad.jpg`);
  await shot(u,{width:390,height:844},3,`${OUT}/${id}-phone.jpg`);await shot(u+route,{width:390,height:844},3,`${OUT}/${id}-phone2.jpg`);console.log(id)}
 if(!only.length||only.includes('main')){for(const [n,pg] of [['home',''],['pricing','pricing.html'],['order','order.html'],['work','work.html']]){const u=`http://localhost:${port}/${pg}`;
  await shot(u,{width:1440,height:900},2,`${OUT}/main-${n}-desk.jpg`);await shot(u,{width:390,height:844},3,`${OUT}/main-${n}-phone.jpg`)}console.log('main')}
 await b.close();srv.close()});
