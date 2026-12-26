// elyaweb end-to-end checks (Playwright + Chromium). Run: node tests/run.js
// Serves ./site locally; checks every page at 7 widths, links, language switch, WhatsApp links, calculator, gallery, demos.
const {chromium}=require('playwright');const path=require('path');const http=require('http');const fs=require('fs');
const root=path.resolve(__dirname,'../site');
const T={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.woff2':'font/woff2','.webmanifest':'application/manifest+json','.xml':'application/xml','.txt':'text/plain'};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0].split('#')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(root,p);
 fs.readFile(f,(e,d)=>{if(e){fs.readFile(path.join(root,'404.html'),(e2,d2)=>{r.writeHead(404,{'content-type':T['.html']});r.end(d2)});return}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});r.end(d)})});
const DEMOS=['italian','restaurant','burger','cafe','sweets','perfume','abaya','jewelry','flowers','furniture','salon','dental','gym','estate','build','tech','travel'];
const MAIN=['index.html','work.html','pricing.html','order.html','services.html','about.html','faq.html','contact.html','brand.html','legal.html','404.html','restaurants.html','cafes.html','stores.html','companies.html','clinics.html','care.html'];
const PAGES=[...MAIN,...DEMOS.map(d=>`demos/${d}/index.html`)];
const WIDTHS=[[320,640],[375,812],[390,844],[430,932],[768,1024],[1024,768],[1440,900]];
const NUM='966558821176';
const res=[];const ok=(name,pass,info='')=>{res.push({name,pass,info});console.log(`${pass?'PASS':'FAIL'}  ${name}${info?' — '+info:''}`)};
srv.listen(0,async()=>{const base=`http://localhost:${srv.address().port}/`;const b=await chromium.launch();const ctx=await b.newContext();
 // 1. every page, every width: no JS errors, no horizontal overflow
 for(const pg of PAGES){const errs=[];let worst=0;
  for(const [w,h] of WIDTHS){const p=await ctx.newPage();await p.setViewportSize({width:w,height:h});p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
   const r=await p.goto(base+pg,{waitUntil:'load'});if(pg!=='404.html'&&r.status()!==200)errs.push('HTTP '+r.status());await p.waitForTimeout(200);
   const ov=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);worst=Math.max(worst,ov);await p.close()}
  ok(`${pg} loads at 7 widths without errors`,errs.length===0,errs.slice(0,2).join(' | '));
  ok(`${pg} no horizontal scroll`,worst<=0,worst?`${worst}px`:'');}
 // 2. internal links & assets
 const p=await ctx.newPage();const missing=new Set();let checked=0;const seen=new Set();
 for(const pg of PAGES){await p.goto(base+pg);await p.waitForTimeout(150);
  const urls=await p.evaluate(()=>[...document.querySelectorAll('a[href],img[src],link[href],script[src]')].map(e=>e.href||e.src).filter(u=>u.startsWith(location.origin)));
  for(const u of new Set(urls)){const clean=u.split('#')[0].split('?')[0];if(seen.has(clean))continue;seen.add(clean);checked++;const rr=await ctx.request.get(clean);if(rr.status()!==200)missing.add(`${pg} → ${clean.replace(base,'')}`)}}
 ok(`internal links and files (${checked} unique checked)`,missing.size===0,[...missing].slice(0,5).join(', '));
 // 3. WhatsApp: every wa.me link uses the official number and the agreed message
 let waBad=[],waCount=0;
 for(const pg of MAIN){await p.goto(base+pg);await p.waitForTimeout(200);
  const links=await p.evaluate(()=>[...document.querySelectorAll('a[href*="wa.me"]')].map(a=>a.href));waCount+=links.length;
  for(const l of links){const u=new URL(l);if(u.pathname!=='/'+'966558821176')waBad.push(pg+' '+u.pathname);const t=u.searchParams.get('text')||'';if(!t.startsWith('السلام عليكم، حاب أطلب تصميم موقع إلكتروني من elyaweb.')||!t.includes('نوع النشاط:')||!t.includes('التكلفة التقديرية:'))waBad.push(pg+' text')}}
 ok(`WhatsApp links use ${NUM} + agreed message (${waCount} links on main pages)`,waBad.length===0&&waCount>30,waBad.slice(0,3).join(', '));
 for(const pg of ['index.html','contact.html']){await p.goto(base+pg);const has=await p.evaluate(()=>document.body.innerText.includes('0558821176'));ok(`${pg} shows the number 0558821176`,has)}
 await p.goto(base+'pricing.html');await p.waitForTimeout(200);
 const pl=await p.evaluate(()=>decodeURIComponent(new URL(document.querySelector('#plan-prestige a[href*="wa.me"]').href).searchParams.get('text')));
 ok('package button pre-fills package + price',pl.includes('Prestige')&&pl.includes('1,999'),pl.split('\n').slice(3,7).join(' / '));
 // the gallery is the live showroom (demos3d/src/site/showroom.jsx); without it the page lists every demo as a plain link
 await p.goto(base+'work.html');await p.waitForSelector('.sr-item',{timeout:15000});await p.waitForTimeout(400);
 const wk=await p.evaluate(()=>{const a=document.querySelector('.sr-item[data-id=dental] a[href*="wa.me"]');return a?new URL(a.href).searchParams.get('text'):''});
 ok('“order similar” pre-fills the demo name',wk.includes('بَسمة')&&wk.includes('/demos/dental/'),wk.split('\n')[4]);
 // 4. gallery filter
 const cnt=await p.evaluate(()=>document.querySelectorAll('.sr-item').length);
 const care=await p.evaluate(()=>{const b=[...document.querySelectorAll('.sr-filters .chip')].find(x=>/^عيادات|^Clinics/.test(x.textContent.trim()));if(b)b.click();return !!b});
 await p.waitForTimeout(300);const vis=await p.evaluate(()=>document.querySelectorAll('.sr-item').length);
 ok('gallery lists 17 demos and filters by activity',cnt===17&&care&&vis===3,`${cnt} total, ${vis} in clinics/salons/gyms`);
 // 5. order calculator
 await p.goto(base+'order.html?plan=commerce');await p.waitForTimeout(200);
 const t0=await p.textContent('#sum-total');ok('order page picks package from link',t0.replace(/\D/g,'')==='2499',t0);
 await p.check('input[name=act][value=perfume]',{force:true});await p.check('input[name=lang][value=two]',{force:true});await p.check('input[name=feat][value=seo]',{force:true});
 await p.click('[data-pg="1"]');await p.waitForTimeout(150);
 const t1=(await p.textContent('#sum-total')).replace(/\D/g,'');const exp=Math.round((2499+150)*1.25)+2499*0+150*0+300; // (base+1 page)*1.25 + SEO
 ok('calculator adds pages, 2nd language and add-ons correctly',+t1===Math.round((2499+150)*0.25)+2499+150+300,`${t1} SAR`);
 const om=await p.evaluate(()=>new URL(document.querySelector('[data-order-wa]').href).searchParams.get('text'));
 ok('order message includes activity, add-ons and cost',om.includes('عطور')&&om.includes('تهيئة متقدمة')&&om.includes(Number(t1).toLocaleString('en-US')),om.split('\n').slice(2,7).join(' / '));
 await p.goto(base+'order.html?demo=dental');await p.waitForTimeout(150);
 ok('order page picks design from a demo link',await p.evaluate(()=>document.getElementById('design').value==='dental'&&document.querySelector('input[name=act]:checked').value==='clinic'));
 // 6. language switch
 await p.goto(base+'index.html');await p.click('.nav-tools .lang');await p.waitForTimeout(250);
 const en=await p.evaluate(()=>({dir:document.documentElement.dir,h1:document.querySelector('h1').textContent,saved:localStorage.getItem('elyaweb-lang'),wa:new URL(document.querySelector('.wa-fab').href).searchParams.get('text').slice(0,5)}));
 ok('language switch to English (text, direction, WhatsApp message)',en.dir==='ltr'&&/deserves/.test(en.h1)&&en.saved==='en'&&en.wa==='Hello',JSON.stringify(en));
 await p.goto(base+'pricing.html');ok('English remembered across pages',(await p.textContent('#compare thead th'))==='Compare');
 await p.click('.nav-tools .lang');await p.waitForTimeout(200);ok('switch back to Arabic',await p.evaluate(()=>document.documentElement.dir==='rtl'));
 // 7. mobile menu + floating WhatsApp button
 const m=await ctx.newPage();await m.setViewportSize({width:390,height:844});await m.goto(base+'index.html');await m.click('.burger');await m.waitForTimeout(200);
 ok('mobile menu opens',await m.evaluate(()=>document.body.classList.contains('nav-open')&&getComputedStyle(document.getElementById('drawer')).display!=='none'));
 await m.goto(base+'index.html');const fb=await m.evaluate(()=>{const r=document.querySelector('.wa-fab').getBoundingClientRect();return {w:r.width,b:innerHeight-r.bottom}});
 ok('floating WhatsApp button is compact and inside the screen',fb.w<=56&&fb.b>=10,JSON.stringify(fb));
 // 8. demos: cart and key interactions
 await m.goto(base+'demos/perfume/index.html');await m.waitForTimeout(300);const added=await m.evaluate(()=>{const b=document.querySelector('[data-add]');if(!b)return false;b.click();return true});await m.waitForTimeout(200);
 ok('demo cart adds item',added&&(await m.textContent('[data-cart-count]')).trim()==='1');
 for(const d of DEMOS){await m.goto(base+`demos/${d}/index.html`);await m.waitForTimeout(150);const r=await m.evaluate(()=>({rib:document.body.innerText.includes('نموذج تصميم من elyaweb'),noidx:(document.querySelector('meta[name=robots]')||{}).content}));
  if(!r.rib||!/noindex/.test(r.noidx||''))ok(`demos/${d} labelled as demo + noindex`,false,JSON.stringify(r))}
 ok('all 17 demos show the “demo” label and are noindex',!res.some(x=>!x.pass&&x.name.includes('labelled')));
 // 9. reduced motion
 const rm=await b.newContext({reducedMotion:'reduce'});const rp=await rm.newPage();await rp.goto(base+'index.html');await rp.waitForTimeout(300);
 ok('reduced motion: all content visible',await rp.evaluate(()=>[...document.querySelectorAll('[data-r]')].every(e=>getComputedStyle(e).opacity==='1')));
 // 10. accessibility basics
 const a11y=[];for(const pg of PAGES){await p.goto(base+pg);await p.waitForTimeout(100);const r=await p.evaluate(()=>{const o=[];const h1=[...document.querySelectorAll('h1')].filter(h=>h.getClientRects().length);if(h1.length!==1)o.push('visible h1 count '+h1.length);document.querySelectorAll('img:not([alt])').forEach(i=>o.push('img no alt '+i.src));document.querySelectorAll('input:not([type=hidden]),select,textarea').forEach(i=>{if(!i.labels?.length&&!i.getAttribute('aria-label')&&!i.closest('label'))o.push('unlabelled '+(i.id||i.name))});document.querySelectorAll('button,a').forEach(bt=>{if(!bt.textContent.trim()&&!bt.getAttribute('aria-label')&&!bt.querySelector('img[alt]:not([alt=""])'))o.push('control without name '+bt.outerHTML.slice(0,60))});return o});if(r.length)a11y.push(pg+': '+r.slice(0,3).join('; '))}
 ok('a11y basics (1 h1, alt text, labels, control names)',a11y.length===0,a11y.slice(0,4).join(' || '));
 // 11. no secrets in the public site
 const leak=[];const walk=d=>{for(const f of fs.readdirSync(d)){const fp=path.join(d,f);if(fs.statSync(fp).isDirectory())walk(fp);else if(/\.(html|js|css|txt|json|xml|webmanifest)$|_headers/.test(f)){const s=fs.readFileSync(fp,'utf8');const body=/LICENSES\.txt$/.test(f)?s.replace(/<[^<>@\s]+@[^<>\s]+>/g,''):s;/* open-source licences must keep their authors' public addresses */if(/api[_-]?token|CLOUDFLARE_|sk-[a-z0-9]{20}|password\s*[:=]\s*["'][^"']{4,}|@gmail\.com/i.test(body))leak.push(fp.replace(root,''))}}};walk(root);
 ok('no tokens, passwords or personal emails in public files',leak.length===0,leak.join(', '));
 await b.close();srv.close();
 fs.mkdirSync(path.resolve(__dirname,'../docs'),{recursive:true});
 fs.writeFileSync(path.resolve(__dirname,'../docs/test-results.json'),JSON.stringify({date:new Date().toISOString(),browser:'Chromium (Playwright) headless, Linux',results:res},null,1));
 const f=res.filter(r=>!r.pass).length;console.log(`\n${res.length-f}/${res.length} passed`);process.exit(f?1:0);});
