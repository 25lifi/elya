// Full-page screenshots of main-site pages (desktop + phone) + overflow/console checks.
// usage: node tests/page-shots.js OUTDIR page.html [page2.html ...]   (append @en for English)
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const ROOT=path.resolve(__dirname,'../site');const OUT=process.argv[2];const pages=process.argv.slice(3);
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.webp':'image/webp','.woff2':'font/woff2','.png':'image/png','.jpg':'image/jpeg','.webmanifest':'application/manifest+json'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
  const port=srv.address().port;const b=await chromium.launch();let bad=0;
  for(const spec of pages){const [pg0,lang]=spec.split('@');
    for(const [k,vp] of [['d',{width:1440,height:900}],['m',{width:390,height:844}]]){
      const ctx=await b.newContext({viewport:vp});if(lang)await ctx.addInitScript(l=>localStorage.setItem('elyaweb-lang',l),lang);
      const pg=await ctx.newPage();const errs=[];pg.on('console',m=>{if(m.type()==='error')errs.push(m.text())});pg.on('pageerror',e=>errs.push(String(e)));
      await pg.goto(`http://localhost:${port}/${pg0}`,{waitUntil:'networkidle'});
      await pg.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,0)});await pg.waitForTimeout(500);
      const ov=await pg.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
      const name=`${pg0.replace(/[^a-z0-9]/gi,'_')}${lang?'-'+lang:''}-${k}`;
      await pg.screenshot({path:`${OUT}/${name}.jpg`,fullPage:true,quality:70,type:'jpeg'});
      console.log(name,'overflow',ov,errs.length?'ERRORS '+errs.join(' | '):'');if(ov>0||errs.length)bad++;await ctx.close();}}
  await b.close();srv.close();process.exitCode=bad?1:0;});
