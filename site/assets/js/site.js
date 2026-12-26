/* elyaweb — shared site script (no dependencies)
   header/footer, AR/EN switch, WhatsApp helpers, light reveal. */
(() => {
'use strict';
const D = document, H = D.documentElement;
H.classList.remove('no-js'); H.classList.add('js');
const ROOT = (D.currentScript && D.currentScript.getAttribute('data-root')) || '';
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const store = { get(k){ try{return localStorage.getItem(k)}catch(e){return null} }, set(k,v){ try{localStorage.setItem(k,v)}catch(e){} } }; // language preference only

/* Official contact — the only place the number is defined. */
const WA = { num:'966558821176', local:'0558821176', intl:'+966 55 882 1176' };

const P = {
  arrow:'<path d="M19 12H5M11 6l-6 6 6 6"/>',
  up:'<path d="M12 19V5M6 11l6-6 6 6"/>',
  check:'<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',
  screen:'<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
  code:'<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>',
  bag:'<path d="M5 8h14l-1 12H6L5 8z"/><path d="M9 8V6a3 3 0 016 0v2"/>',
  land:'<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h5M8 16h3"/>',
  redo:'<path d="M4 12a8 8 0 0114-5.3L20 9M20 4v5h-5M20 12a8 8 0 01-14 5.3L4 15M4 20v-5h5"/>',
  ui:'<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M3 9h18M9 21V9"/>',
  ux:'<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/>',
  user:'<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0116 0"/>',
  building:'<path d="M4 21V5l8-3v19M12 21V9l8 3v9M2 21h20M7 8h2M7 12h2M7 16h2M15 14h2M15 17h2"/>',
  globe:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 010 18M12 3a14 14 0 000 18"/>',
  box:'<path d="M3 7l9-4 9 4-9 4-9-4zM3 7v10l9 4 9-4V7M12 11v10"/>',
  home:'<path d="M3 11l9-7 9 7M5 9.5V20h14V9.5M10 20v-6h4v6"/>',
  cup:'<path d="M4 9h13v5a6 6 0 01-6 6h-1a6 6 0 01-6-6V9zM17 11h1.5a2.5 2.5 0 010 5H17M8 3v3M12 3v3"/>',
  drop:'<path d="M12 3c4 5 6 8 6 11a6 6 0 01-12 0c0-3 2-6 6-11z"/>',
  dress:'<path d="M9 3h6l-1 5 4 13H6l4-13-1-5z"/>',
  seed:'<path d="M12 21V11M12 11c0-4 3-7 7-7 0 4-3 7-7 7zM12 14c0-3-2.5-5.5-6-5.5 0 3.5 2.5 5.5 6 5.5z"/>',
  spark:'<path d="M12 2c.6 5 2 7.4 7 8-5 .6-6.4 3-7 8-.6-5-2-7.4-7-8 5-.6 6.4-3 7-8z"/>',
  bolt:'<path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z"/>',
  wrench:'<path d="M14.5 6.5a4 4 0 00-5.4 5.1L3 17.7 6.3 21l6.1-6.1a4 4 0 005.1-5.4l-2.6 2.6-2.4-.6-.6-2.4 2.6-2.6z"/>',
  diamond:'<path d="M6 3h12l3 6-9 12L3 9l3-6zM3 9h18M9 3l3 18 3-18"/>',
  plane:'<path d="M21 15.5l-8-4.5V5a1.5 1.5 0 00-3 0v6l-8 4.5V18l8-2.5V20l-2.5 1.5V23L12 22l4.5 1v-1.5L14 20v-4.5l7 2.5v-2.5z"/>',
  chip:'<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
  layers:'<path d="M12 3l9 5-9 5-9-5 9-5zM3 13l9 5 9-5M3 17.5l9 5 9-5"/>',
  play:'<path d="M7 4l13 8-13 8V4z"/>',
  phone:'<rect x="7" y="2" width="10" height="20" rx="2.5"/><path d="M11 18h2"/>',
  monitor:'<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8"/>',
  vertical:'<rect x="7" y="2" width="10" height="20" rx="1"/><path d="M3 6v12M21 6v12"/>',
  expand:'<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
  eye:'<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  x:'<path d="M6 6l12 12M18 6L6 18"/>',
  copy:'<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 00-1-1H5a1 1 0 00-1 1v10a1 1 0 001 1h3"/>',
  lock:'<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 018 0v3"/>',
  chart:'<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  calc:'<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8M8 11h1M12 11h1M16 11h0M8 15h1M12 15h1M8 18h1M12 18h1M16 15v3"/>',
  palette:'<path d="M12 3a9 9 0 100 18c1.2 0 2-1 2-2 0-.6-.3-1-.6-1.4-.3-.4-.5-.8-.5-1.3 0-1 .8-1.8 1.8-1.8H17a4 4 0 004-4c0-4.4-4-7.5-9-7.5z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="15" cy="7" r="1"/>',
  tiktok:'<path d="M14 3v11.5a3.5 3.5 0 11-3.5-3.5M14 3c.5 2.6 2.4 4.4 5 4.6"/>',
  chat:'<path d="M4 5h16v11H9l-5 4V5z"/>',
  file:'<path d="M6 2h8l4 4v16H6V2zM14 2v4h4M9 13h6M9 17h6"/>',
  cart:'<path d="M3 4h2l2.4 11h10.2L20 7H6.3"/><circle cx="9" cy="19.5" r="1.3"/><circle cx="17" cy="19.5" r="1.3"/>',
  search:'<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
  heart:'<path d="M12 20s-8-4.6-8-10.4A4.4 4.4 0 0112 7a4.4 4.4 0 018 2.6C20 15.4 12 20 12 20z"/>',
  minus:'<path d="M5 12h14"/>', plus:'<path d="M12 5v14M5 12h14"/>',
  shield:'<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6l8-3z"/>',
  wa:'<path d="M3.5 20.5l1.3-4.2A8.5 8.5 0 1112 20.5a8.4 8.4 0 01-4.2-1.1l-4.3 1.1z"/><path d="M9 8.6c.2-.4.4-.5.7-.5h.5c.2 0 .4 0 .5.4l.7 1.6c.1.2 0 .4-.1.6l-.5.6c-.1.1-.2.3 0 .5.6 1 1.4 1.8 2.5 2.3.2.1.4.1.5-.1l.6-.7c.2-.2.4-.2.6-.1l1.6.8c.2.1.3.2.3.4 0 .7-.4 1.4-1 1.6-.6.3-1.6.4-3.4-.5a9 9 0 01-3.5-3.4c-.6-1.1-.7-2.2-.3-3z"/>',
  pin:'<path d="M12 21s-7-6.2-7-11.5a7 7 0 0114 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
  clock:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  link:'<path d="M10 14a4 4 0 005.7 0l3-3a4 4 0 00-5.7-5.7l-1 1M14 10a4 4 0 00-5.7 0l-3 3a4 4 0 005.7 5.7l1-1"/>',
  gauge:'<path d="M4 18a9 9 0 1116 0M12 13l4-4"/>'
};
const icon = (n, cls='') => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" class="${cls}">${P[n]||''}</svg>`;

let lang = store.get('elyaweb-lang') || (H.lang === 'en' ? 'en' : 'ar');
const tr = o => (o && typeof o === 'object' && !Array.isArray(o)) ? (o[lang] ?? o.ar) : o;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = n => new Intl.NumberFormat(lang === 'ar' ? 'ar-SA-u-nu-latn' : 'en-US').format(n);
const money = n => lang === 'ar' ? `${fmt(n)} ريال` : `SAR ${fmt(n)}`;

/* WhatsApp message in the agreed format. Empty fields stay so the client can fill them. */
/* Source tag: a visitor arriving via ?ref=tiktok or the /start page (bio link) gets one extra line in the WhatsApp text,
   so the owner can count TikTok inquiries. Nothing is collected or sent anywhere; kept for this tab only. */
const REF = (() => { const names = {tiktok:['تيك توك','TikTok'], instagram:['إنستقرام','Instagram'], snapchat:['سناب شات','Snapchat']};
  let r = ''; try { r = new URLSearchParams(location.search).get('ref') || sessionStorage.getItem('elyaweb-ref') || (/^start(\.html)?$/.test(location.pathname.split('/').pop()) ? 'tiktok' : ''); if (names[r]) sessionStorage.setItem('elyaweb-ref', r); } catch (e) {}
  return names[r] || null; })();
function waText(o = {}){
  if (REF) o = {...o, extra: [o.extra, lang === 'en' ? `Found you via: ${REF[1]}` : `وصلت لكم من: ${REF[0]}`].filter(Boolean).join('\n')};
  if (o.msg) return [tr(o.msg), o.extra, tr(o.ask)].filter(Boolean).join('\n');  // a short free message (the start page): greeting, source line, then the question the visitor answers
  if (lang === 'en') return ['Hello, I would like to order a website design from elyaweb.','',
    `Business type: ${o.act||''}`, `Package: ${o.plan||''}`, `Preferred design: ${o.design||''}`, `Add-ons: ${o.addons||''}`, `Estimated cost: ${o.cost||''}`].concat(o.extra ? ['', o.extra] : []).join('\n');
  return ['السلام عليكم، حاب أطلب تصميم موقع إلكتروني من elyaweb.','',
    `نوع النشاط: ${o.act||''}`, `الباقة المطلوبة: ${o.plan||''}`, `التصميم المفضل: ${o.design||''}`, `الخدمات الإضافية: ${o.addons||''}`, `التكلفة التقديرية: ${o.cost||''}`].concat(o.extra ? ['', o.extra] : []).join('\n');
}
const waLink = o => `https://wa.me/${WA.num}?text=${encodeURIComponent(waText(o))}`;

function applyLang(l){
  lang = l; store.set('elyaweb-lang', l);
  H.lang = l; H.dir = l === 'ar' ? 'rtl' : 'ltr';
  D.querySelectorAll('[data-en]').forEach(el => {
    if (!el.hasAttribute('data-ar')) el.setAttribute('data-ar', el.innerHTML);
    el.innerHTML = l === 'en' ? el.getAttribute('data-en') : el.getAttribute('data-ar');
  });
  for (const a of ['label','ph','title']) D.querySelectorAll(`[data-en-${a}]`).forEach(el => {
    const attr = {label:'aria-label',ph:'placeholder',title:'title'}[a];
    if (!el.hasAttribute(`data-ar-${a}`)) el.setAttribute(`data-ar-${a}`, el.getAttribute(attr) || '');
    el.setAttribute(attr, el.getAttribute(l === 'en' ? `data-en-${a}` : `data-ar-${a}`));
  });
  const t = D.querySelector('meta[name="title-en"]');
  if (t){ if (!t.dataset.ar) t.dataset.ar = D.title; D.title = l === 'en' ? t.content : t.dataset.ar; }
  D.querySelectorAll('.lang').forEach(b => { b.textContent = l === 'ar' ? 'EN' : 'ع'; b.setAttribute('aria-label', l === 'ar' ? 'EN, switch to English' : 'ع، التبديل إلى العربية'); });
  D.querySelectorAll('[data-wa]').forEach(a => { let o = {}; try { o = JSON.parse(a.dataset.wa || '{}'); } catch(e){} a.href = waLink(o); });
  D.dispatchEvent(new CustomEvent('elya:lang', {detail:l}));
  reveal();
}

const NAV = [
  ['index.html',{ar:'الرئيسية',en:'Home'}],
  ['work.html',{ar:'النماذج',en:'Work'}],
  ['pricing.html',{ar:'الباقات والأسعار',en:'Pricing'}],
  ['services.html',{ar:'الخدمات',en:'Services'}],
  ['order.html',{ar:'اطلب موقعك',en:'Order'}],
  ['faq.html',{ar:'الأسئلة',en:'FAQ'}],
  ['contact.html',{ar:'تواصل',en:'Contact'}]
];
const here = (location.pathname.split('/').pop() || 'index.html');
const dual = o => `data-en="${esc(o.en)}"`;
const waAttr = (o={}) => `href="${waLink(o)}" data-wa='${esc(JSON.stringify(o))}' target="_blank" rel="noopener"`;

function header(){
  const links = NAV.map(([h,t]) => `<li><a href="${ROOT}${h}" ${h===here?'aria-current="page"':''} ${dual(t)}>${t.ar}</a></li>`).join('');
  const dl = NAV.map(([h,t]) => `<a class="dl" href="${ROOT}${h}" ${h===here?'aria-current="page"':''}><span ${dual(t)}>${t.ar}</span>${icon('arrow','arr')}</a>`).join('');
  return `<a class="skip" href="#main" data-en="Skip to content">تخطَّ إلى المحتوى</a>
<header class="nav" id="nav"><div class="wrap nav-in">
  <a class="brand" href="${ROOT}index.html" aria-label="elyaweb — الرئيسية" data-en-label="elyaweb — Home"><img src="${ROOT}assets/img/logo.svg" alt="elyaweb" width="140" height="37"></a>
  <nav aria-label="القائمة الرئيسية" data-en-label="Main menu"><ul class="nav-links">${links}</ul></nav>
  <div class="nav-tools">
    <button class="lang" type="button">EN</button>
    <a class="btn wa sm hide-m" ${waAttr()}>${icon('wa')}<span data-en="WhatsApp us">راسلنا واتساب</span></a>
    <button class="burger" type="button" aria-expanded="false" aria-controls="drawer" aria-label="فتح القائمة" data-en-label="Open menu"><span></span><span></span></button>
  </div>
</div></header>
<div class="drawer" id="drawer" aria-label="القائمة" data-en-label="Menu">${dl}
  <a class="btn wa" ${waAttr()}>${icon('wa')}<span data-en="WhatsApp us">راسلنا واتساب</span></a>
  <p class="note center" style="margin:10px auto 0"><bdi class="tel">${WA.local}</bdi></p></div>`;
}
function footer(){
  const col = (title, items) => `<div><p class="fh" ${dual(title)}>${title.ar}</p><ul>${items.map(([h,t]) => `<li><a href="${ROOT}${h}" ${dual(t)}>${t.ar}</a></li>`).join('')}</ul></div>`;
  return `<footer class="foot"><div class="wrap">
  <div class="foot-grid">
    <div class="foot-brand"><img src="${ROOT}assets/img/logo.svg" alt="elyaweb" width="150" height="40" loading="lazy">
      <p data-en="A Saudi studio designing websites and online stores with an identity of their own.">استوديو سعودي يصمم مواقع ومتاجر إلكترونية بهوية تشبه مشروعك.</p></div>
    ${col({ar:'استكشف',en:'Explore'},[['work.html',{ar:'النماذج',en:'Work'}],['pricing.html',{ar:'الباقات والأسعار',en:'Pricing'}],['services.html',{ar:'الخدمات',en:'Services'}],['about.html',{ar:'عن elyaweb',en:'About'}]])}
    ${col({ar:'حسب نشاطك',en:'By business'},[['restaurants.html',{ar:'مواقع المطاعم',en:'Restaurants'}],['cafes.html',{ar:'مواقع الكافيهات',en:'Cafés'}],['stores.html',{ar:'المتاجر',en:'Stores'}],['companies.html',{ar:'مواقع الشركات',en:'Companies'}],['clinics.html',{ar:'مواقع العيادات',en:'Clinics'}],['care.html',{ar:'الصالونات والأندية',en:'Salons & gyms'}]])}
    ${col({ar:'معلومات',en:'Info'},[['order.html',{ar:'اطلب موقعك',en:'Order your site'}],['faq.html',{ar:'الأسئلة الشائعة',en:'FAQ'}],['brand.html',{ar:'الهوية',en:'Brand'}],['legal.html',{ar:'الخصوصية والشروط',en:'Privacy & terms'}]])}
    <div><p class="fh" data-en="Contact">التواصل</p><ul>
      <li><a class="wa-line" ${waAttr()}>${icon('wa')}<bdi class="tel">${WA.local}</bdi></a></li>
      <li><a href="tel:+${WA.num}" data-en="Call: +966 55 882 1176">اتصال: <bdi class="tel">${WA.intl}</bdi></a></li>
      <li><a href="https://www.tiktok.com/@elyaweb" target="_blank" rel="noopener">TikTok <bdi dir="ltr">@elyaweb</bdi></a></li></ul></div>
  </div>
  <div class="foot-bottom"><span>© <span class="num">${new Date().getFullYear()}</span> elyaweb</span><span data-en="Gallery demos use fictional brands. No online payments on this site.">نماذج المعرض بعلامات خيالية · لا يوجد دفع إلكتروني في الموقع</span></div>
</div></footer>
<a class="wa-fab" ${waAttr()} aria-label="راسلنا على واتساب" data-en-label="Message us on WhatsApp">${icon('wa')}<span data-en="WhatsApp">واتساب</span></a>
<div class="toast" role="status" aria-live="polite"></div>`;
}

let io;
function reveal(){
  const els = D.querySelectorAll('[data-r]:not(.in)');
  if (REDUCED || !('IntersectionObserver' in window)){ els.forEach(e => e.classList.add('in')); return; }
  io = io || new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } }), {rootMargin:'0px 0px -6% 0px', threshold:.06});
  els.forEach(e => io.observe(e));
}
function menu(){
  const b = D.querySelector('.burger'), dr = D.getElementById('drawer'); if (!b) return;
  const set = open => { D.body.classList.toggle('nav-open', open); b.setAttribute('aria-expanded', open); b.setAttribute('aria-label', open ? (lang==='ar'?'إغلاق القائمة':'Close menu') : (lang==='ar'?'فتح القائمة':'Open menu')); };
  b.addEventListener('click', () => set(!D.body.classList.contains('nav-open')));
  dr.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && D.body.classList.contains('nav-open')){ set(false); b.focus(); } });
  addEventListener('resize', () => { if (innerWidth > 1060) set(false); });
}
function fab(){ // hide the floating button while the footer or a WhatsApp button of the page is on screen, so it never covers a button
  const f = D.querySelector('.wa-fab'), ft = D.querySelector('.foot'); if (!f || !ft || !('IntersectionObserver' in window)) return;
  const seen = new Set(), own = [ft, ...D.querySelectorAll('main .btn.wa, main .hero-ctas, main .end-row')];
  const io = new IntersectionObserver(es => { es.forEach(e => e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)); f.classList.toggle('away', seen.size > 0); });
  own.forEach(el => io.observe(el));
  // on small screens, tuck it away while scrolling down so it never sits on top of what you read
  let last = scrollY, tk = false;
  addEventListener('scroll', () => { if (tk) return; tk = true; requestAnimationFrame(() => { tk = false; const y = scrollY; if (innerWidth < 900 && Math.abs(y - last) > 6){ f.classList.toggle('down', y > last && y > 300); last = y; } }); }, {passive:true});
}
let toastT;
function toast(msg){ const t = D.querySelector('.toast'); if (!t) return; t.textContent = msg; t.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on'), 2400); }
async function copy(text){ try { await navigator.clipboard.writeText(text); toast(lang==='ar'?'تم النسخ':'Copied'); } catch(e){ toast(lang==='ar'?'ما قدرنا ننسخ، انسخه يدويًا':'Copy failed — please copy manually'); } }

/* Each step runs on its own: one failing step (e.g. an older iPhone browser) never stops the rest,
   and content is only hidden for the reveal effect once everything has worked. */
const safe = (f, name) => { try { f(); } catch (e) { H.classList.add('rv-off'); if (window.__elyaDiag) window.__elyaDiag(name + ': ' + e); } };
const hs = D.getElementById('site-header'), fs = D.getElementById('site-footer');
safe(() => { if (hs) hs.outerHTML = header(); }, 'header');
safe(() => { if (fs) fs.outerHTML = footer(); }, 'footer');
safe(() => D.querySelectorAll('[data-icon]').forEach(el => el.insertAdjacentHTML('afterbegin', icon(el.dataset.icon, el.dataset.iconClass || ''))), 'icons');
window.Elya = { icon, tr, esc, fmt, money, toast, copy, reveal, WA, waText, waLink, waAttr, get lang(){ return lang; }, setLang: applyLang, REDUCED };
D.addEventListener('click', e => { if (e.target.closest('.lang')) applyLang(lang === 'ar' ? 'en' : 'ar'); });
safe(menu, 'menu'); safe(fab, 'fab');
safe(() => D.dispatchEvent(new CustomEvent('elya:ready')), 'ready');
safe(() => applyLang(lang), 'lang');
D.addEventListener('elya:rendered', () => safe(reveal, 'reveal'));
/* turn the reveal effect on, with a sweep that shows anything already on screen even if the observer never fires */
const sweep = () => { const vh = innerHeight || 800; D.querySelectorAll('[data-r]:not(.in)').forEach(e => { const r = e.getBoundingClientRect(); if (r.top < vh && r.bottom > 0) e.classList.add('in'); }); };
safe(() => { if (!H.classList.contains('rv-off')){ H.classList.add('rv'); reveal(); sweep(); setTimeout(sweep, 900); let tk = false; addEventListener('scroll', () => { if (tk) return; tk = true; setTimeout(() => { tk = false; sweep(); }, 250); }, {passive:true}); } }, 'rv');
addEventListener('error', () => H.classList.add('rv-off'));
})();
