// usage: node tests/demo-shots.js outDir demoId route1 route2 ...   (routes like "" "menu" "product/x")
// screenshots each route at 1440 and 390 (full page) and reports errors / horizontal overflow
const {chromium}=require('playwright');const path=require('path');const http=require('http');const fs=require('fs');
const root=path.resolve(__dirname,'../site');
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.woff2':'font/woff2','.jpg':'image/jpeg','.webp':'image/webp'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(root,p);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end('nf');return}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
 const port=srv.address().port;const [,,out,id,...routes]=process.argv;fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch();
 for(const [w,h] of [[1440,900],[390,844]]){
  const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1});const p=await c.newPage();
  const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url())});
  for(const rt of (routes.length?routes:[''])){
   await p.goto(`http://localhost:${port}/demos/${id}/index.html#/${rt}`);await p.waitForTimeout(700);
   await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,40))}scrollTo(0,0)});await p.waitForTimeout(900);
   const f=`${out}/${id}-${(rt||'home').replace(/\//g,'_')}-${w}.jpg`;await p.screenshot({path:f,fullPage:true,type:'jpeg',quality:60});
   const ow=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
   console.log(w,rt||'home','overflow',ow);
  }
  if(errs.length)console.log('ERR',w,JSON.stringify([...new Set(errs)]));await c.close();
 }
 await b.close();srv.close();});
