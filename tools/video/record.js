// Real screen recordings of the demos via Chrome DevTools screencast (high-res frames + timestamps).
// Output: marketing/src/rec/<id>/frames + list.txt -> <id>.mp4 (30fps). Usage: node tools/video/record.js [ids]
const {chromium}=require('playwright');const http=require('http');const fs=require('fs');const path=require('path');const {execFileSync}=require('child_process');
const ROOT=path.resolve(__dirname,'../../site');const OUT=path.resolve(__dirname,'../../marketing/src/rec');
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.webp':'image/webp','.woff2':'font/woff2','.png':'image/png','.jpg':'image/jpeg'};
const S=require('./scenes.js');const only=process.argv.slice(2);
const TAP=`(()=>{const s=document.createElement('style');s.textContent='.tapdot{position:fixed;z-index:99999;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(0,0,0,.25);pointer-events:none;animation:tp .6s ease-out forwards}@keyframes tp{from{transform:scale(.4);opacity:1}to{transform:scale(1.5);opacity:0}}';document.documentElement.appendChild(s);
 addEventListener('pointerdown',e=>{const d=document.createElement('div');d.className='tapdot';d.style.left=e.clientX+'px';d.style.top=e.clientY+'px';document.body.appendChild(d);setTimeout(()=>d.remove(),700)},true)})()`;
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
 const port=srv.address().port;const b=await chromium.launch();
 for(const sc of S){if(only.length&&!only.includes(sc.id))continue;
  const desk=sc.device==='mac';const vp=desk?{width:1440,height:900}:{width:390,height:844};const dsf=desk?1:2.77;
  const ctx=await b.newContext({viewport:vp,deviceScaleFactor:dsf,hasTouch:false,reducedMotion:'no-preference'});
  await ctx.addInitScript(()=>{try{sessionStorage.clear()}catch(e){}});
  const pg=await ctx.newPage();await pg.goto(`http://localhost:${port}/${sc.url}`,{waitUntil:'networkidle'});
  await pg.addStyleTag({content:'.kit-fab{display:none!important}html{scroll-behavior:auto!important}'});await pg.evaluate(TAP);await pg.waitForTimeout(1200);
  const dir=`${OUT}/${sc.id}`;fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
  const cdp=await ctx.newCDPSession(pg);const frames=[];let n=0;
  cdp.on('Page.screencastFrame',async f=>{const file=`${dir}/f${String(n++).padStart(5,'0')}.jpg`;fs.writeFileSync(file,Buffer.from(f.data,'base64'));frames.push([file,f.metadata.timestamp]);cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{})});
  await cdp.send('Page.startScreencast',{format:'jpeg',quality:88,maxWidth:Math.round(vp.width*dsf),maxHeight:Math.round(vp.height*dsf),everyNthFrame:1});
  const t0=Date.now()/1000;
  // keep frames flowing on static moments: tiny invisible repaint
  await pg.evaluate(()=>{const d=document.createElement('div');d.style.cssText='position:fixed;left:0;top:0;width:1px;height:1px;z-index:-1;opacity:.01';document.body.appendChild(d);let i=0;setInterval(()=>{d.style.background=(i++%2)?'#000':'#fff'},33)});
  const scrollTo=async(y,ms)=>pg.evaluate(([y,ms])=>new Promise(r=>{const s=scrollY,t=performance.now();const e=x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2;const f=n=>{const k=Math.min(1,(n-t)/ms);scrollTo(0,s+(y-s)*e(k));k<1?requestAnimationFrame(f):r()};requestAnimationFrame(f)}),[y,ms]);
  for(const a of sc.steps){try{
   if(a[0]==='wait')await pg.waitForTimeout(a[1]);
   else if(a[0]==='scroll')await scrollTo(a[1],a[2]||1500);
   else if(a[0]==='go'){const l=pg.locator(`a[href="${a[1]}"]:visible`).first();if(await l.count()){await l.click({timeout:2000})}else await pg.evaluate(h=>location.hash=h,a[1]);await pg.waitForTimeout(a[2]||900)}
   else if(a[0]==='click'||a[0]==='text'){const l=a[0]==='click'?pg.locator(a[1]).filter({visible:true}).nth(a[2]||0):pg.locator(a[3]||'label,button,a').filter({hasText:a[1],visible:true}).first();
    const h=await l.elementHandle({timeout:2000});const y=await h.evaluate(e=>{const r=e.getBoundingClientRect();return scrollY+r.top+r.height/2-innerHeight*0.55});
    await scrollTo(Math.max(0,y),700);await pg.waitForTimeout(200);const bb=await h.boundingBox();await pg.mouse.click(bb.x+bb.width/2,bb.y+bb.height/2);await pg.waitForTimeout((a[0]==='click'?a[3]:a[2])||700)}
   else if(a[0]==='eval')await pg.evaluate(a[1]);
  }catch(e){console.log(`  ${sc.id}: step ${JSON.stringify(a).slice(0,60)} skipped (${e.message.split('\n')[0].slice(0,80)})`)}}
  await pg.waitForTimeout(400);await cdp.send('Page.stopScreencast');await pg.waitForTimeout(300);await ctx.close();
  // concat list with real durations -> constant 30fps video
  let list='';for(let i=0;i<frames.length;i++){const d=i<frames.length-1?Math.max(0.001,frames[i+1][1]-frames[i][1]):0.1;list+=`file '${frames[i][0]}'\nduration ${d.toFixed(4)}\n`}list+=`file '${frames[frames.length-1][0]}'\n`;
  fs.writeFileSync(`${dir}/list.txt`,list);
  const W=desk?1440:1080,H=desk?900:Math.round(1080*844/390/2)*2;
  execFileSync('ffmpeg',['-y','-loglevel','error','-f','concat','-safe','0','-i',`${dir}/list.txt`,'-vf',`scale=${W}:${H}:flags=lanczos,fps=30,format=yuv420p`,'-c:v','libx264','-crf','16','-preset','medium',`${OUT}/${sc.id}.mp4`]);
  fs.rmSync(dir,{recursive:true,force:true});
  console.log(sc.id,frames.length,'frames',(frames.at(-1)[1]-frames[0][1]).toFixed(1)+'s')}
 await b.close();srv.close()});
