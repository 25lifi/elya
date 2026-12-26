// Captures gallery screenshots of every demo (desktop 1440x900 + phone 390x844) as PNG into a temp dir.
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');
const ROOT=path.resolve(__dirname,'../site');const OUT=process.argv[2];const ids=process.argv.slice(3);
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.webp':'image/webp','.woff2':'font/woff2','.png':'image/png','.jpg':'image/jpeg'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
  const port=srv.address().port;const b=await chromium.launch();
  for(const id of ids){for(const [k,vp,dsf] of [['d',{width:1440,height:900},1],['m',{width:390,height:844},2]]){
    const pg=await b.newPage({viewport:vp,deviceScaleFactor:dsf});await pg.goto(`http://localhost:${port}/demos/${id}/`,{waitUntil:'networkidle'});
    await pg.addStyleTag({content:'.kit-fab{display:none!important}'});await pg.waitForTimeout(1500);
    await pg.screenshot({path:`${OUT}/${id}-${k}.png`});await pg.close();}}
  await b.close();srv.close();});
