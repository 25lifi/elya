// usage: node tests/shot.js page.html width height out.png [fullPage]
const {chromium}=require('playwright');const path=require('path');const http=require('http');const fs=require('fs');
const root=path.resolve(__dirname,'../site');
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.woff2':'font/woff2','.json':'application/json','.webmanifest':'application/manifest+json','.xml':'application/xml','.txt':'text/plain','.jpg':'image/jpeg','.webp':'image/webp'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0].split('#')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(root,p);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end('nf');return}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
 const port=srv.address().port;const [,,page,w,h,out,full,lang]=process.argv;
 const b=await chromium.launch();const c=await b.newContext({viewport:{width:+w,height:+h},deviceScaleFactor:1});
 const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 if(lang)await p.addInitScript(l=>{localStorage.setItem('elya-lang',l)},lang);
 await p.addInitScript(()=>sessionStorage.setItem('elya-seen','1'));
 await p.goto(`http://localhost:${port}/${page}`);await p.waitForTimeout(1500);
 if(full){await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,0)});await p.waitForTimeout(1200);}
 await p.screenshot({path:out,fullPage:!!full});
 const ow=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
 console.log('errors:',JSON.stringify(errs),'overflowX:',ow);await b.close();srv.close();});
