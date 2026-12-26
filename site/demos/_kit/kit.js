/* elyaweb demo kit v2 — shared behaviour for every demo site.
   - Router: <section data-view="name"> + links href="#/name" or "#/name/param". Kit.on('route', fn).
   - Kit.cart (sessionStorage only: no purchase, no payment, no data leaves the browser).
   - Kit.toast, Kit.modal, reveal on scroll ([data-k]), forms with [data-demo] never send anything.
   - Presentation Mode: ?mode=phone | desktop | vertical | present | vtour  (the iframe uses ?framed).
     The tour visits KIT.tour routes (default: the current one) and scrolls their [data-shot] blocks. */
(() => {
'use strict';
const D = document, H = D.documentElement, W = window;
const Q = new URLSearchParams(location.search);
const FRAMED = Q.has('framed');
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const cfg = W.KIT || {};
const fmt = n => new Intl.NumberFormat('en-US').format(n);
const money = n => `${fmt(n)} ${cfg.cur || 'ر.س'}`;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ic = p => `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
const IC = { phone:'<rect x="7" y="2" width="10" height="20" rx="2.5"/>', desk:'<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8"/>', vert:'<rect x="7" y="2" width="10" height="20" rx="1"/><path d="M3 6v12M21 6v12"/>', play:'<path d="M7 4l13 8-13 8z"/>', redo:'<path d="M4 12a8 8 0 0114-5.3L20 9M20 4v5h-5"/>', eye:'<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>', full:'<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>', x:'<path d="M6 6l12 12M18 6L6 18"/>', grid:'<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/>', rec:'<circle cx="12" cy="12" r="7"/>', link:'<path d="M10 14a5 5 0 007 0l3-3a5 5 0 00-7-7l-1 1M14 10a5 5 0 00-7 0l-3 3a5 5 0 007 7l1-1"/>' };
const listeners = {};
const on = (ev, fn) => (listeners[ev] = listeners[ev] || []).push(fn);
const emit = (ev, ...a) => (listeners[ev] || []).forEach(f => f(...a));

/* toast */
let tt;
const toast = m => { let t = D.querySelector('.kit-toast'); if (!t){ t = D.createElement('div'); t.className = 'kit-toast'; t.setAttribute('role','status'); t.setAttribute('aria-live','polite'); D.body.append(t); } t.textContent = m; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), 2600); };

/* modal */
let lastFocus;
function modal(html, opts = {}){
  closeModal(true);
  lastFocus = D.activeElement;
  const m = D.createElement('div'); m.className = 'kit-modal' + (opts.cls ? ' ' + opts.cls : '');
  m.innerHTML = `<div class="kit-modal-bg" data-close></div><div class="kit-modal-box" role="dialog" aria-modal="true" aria-label="${esc(opts.label || 'نافذة')}" tabindex="-1"><button type="button" class="kit-modal-x" data-close aria-label="إغلاق">${ic(IC.x)}</button>${html}</div>`;
  D.body.append(m); H.classList.add('kit-lock');
  requestAnimationFrame(() => m.classList.add('on'));
  m.addEventListener('click', e => { if (e.target.closest('[data-close]')) closeModal(); });
  m.querySelector('.kit-modal-box').focus();
  return m;
}
function closeModal(silent){ const m = D.querySelector('.kit-modal'); if (!m) return; m.remove(); H.classList.remove('kit-lock'); if (!silent && lastFocus && lastFocus.focus) lastFocus.focus({preventScroll:true}); }

/* reveal */
let io;
const reveal = () => {
  const els = D.querySelectorAll('[data-view].on [data-k]:not(.in), body:not(.kit-routed) [data-k]:not(.in), [data-k][data-always]:not(.in)');
  if (RM || !('IntersectionObserver' in W)) return els.forEach(e => e.classList.add('in'));
  io = io || new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } }), {rootMargin:'0px 0px -5% 0px', threshold:.05});
  els.forEach(e => io.observe(e));
};

/* router */
const views = () => [...D.querySelectorAll('[data-view]')];
let current = null;
function route(){
  const vs = views(); if (!vs.length) return;
  D.body.classList.add('kit-routed');
  const raw = (location.hash.match(/^#\/([^?]*)/) || [,''])[1];
  const [name, ...rest] = raw.split('/').filter(Boolean).map(decodeURIComponent);
  const v = vs.find(x => x.dataset.view === (name || 'home')) || vs.find(x => x.dataset.view === 'home') || vs[0];
  const changed = current !== null && current !== location.hash;
  current = location.hash;
  vs.forEach(x => { const act = x === v; x.classList.toggle('on', act); x.hidden = !act; });
  D.querySelectorAll('a[href^="#/"]').forEach(a => { const n = a.getAttribute('href').slice(2).split('/')[0] || 'home'; if (n === v.dataset.view) a.setAttribute('aria-current','page'); else a.removeAttribute('aria-current'); });
  emit('route', v.dataset.view, rest, v);
  const t = v.dataset.title; D.title = (t ? t + ' | ' : '') + (cfg.name || '');
  if (changed) W.scrollTo({top:0, behavior:'auto'});
  closeModal(true); reveal();
}
addEventListener('hashchange', route);
const go = path => { location.hash = '#/' + path; };

/* cart */
const KEY = 'kit-cart-' + (cfg.id || location.pathname);
let items = []; try { items = JSON.parse(sessionStorage.getItem(KEY) || '[]'); } catch(e){}
const count = () => items.reduce((a,b) => a + b.q, 0);
const save = () => { try { sessionStorage.setItem(KEY, JSON.stringify(items)); } catch(e){} D.querySelectorAll('[data-cart-count]').forEach(n => { n.textContent = count(); n.hidden = !count(); }); };
let drawer, scrim;
const drawCart = () => {
  if (!drawer) return;
  drawer.querySelector('.items').innerHTML = items.length ? items.map((it,i) => `<div class="it">${it.img ? `<img src="${esc(it.img)}" alt="" width="56" height="56">` : `<i style="background:${esc(it.c||'#ddd')}"></i>`}<div><div class="n">${esc(it.n)}</div><small>${esc(it.v||'')} ${money(it.p)}</small></div><div class="q"><button type="button" data-q="${i}" data-d="-1" aria-label="إنقاص ${esc(it.n)}">−</button><span>${it.q}</span><button type="button" data-q="${i}" data-d="1" aria-label="زيادة ${esc(it.n)}">+</button></div></div>`).join('') : `<p class="empty">${esc(cfg.cartEmpty || 'السلة فارغة. تصفّح المنتجات وأضف ما يعجبك.')}</p>`;
  drawer.querySelector('.tot b').textContent = money(cart.total());
  drawer.querySelector('.ck').disabled = !items.length;
};
const openCart = o => { drawer.classList.toggle('on', o); scrim.classList.toggle('on', o); H.classList.toggle('kit-lock', o); if (o){ drawCart(); drawer.querySelector('header button').focus(); } };
const cart = {
  add(it){ const f = items.find(x => x.n === it.n && x.v === it.v); f ? f.q++ : items.push({...it, q:1}); save(); drawCart(); toast(`تمت الإضافة: ${it.n}`); emit('cart'); },
  open(){ openCart(true); }, clear(){ items = []; save(); drawCart(); emit('cart'); },
  get items(){ return items; }, total(){ return items.reduce((a,b) => a + b.p*b.q, 0); }, count
};
function buildCart(){
  if (cfg.cart === false) return;
  scrim = D.createElement('div'); scrim.className = 'kit-scrim';
  drawer = D.createElement('aside'); drawer.className = 'kit-cart'; drawer.setAttribute('aria-label', cfg.cartTitle || 'السلة');
  drawer.innerHTML = `<header><span>${esc(cfg.cartTitle || 'السلة')}</span><button type="button" aria-label="إغلاق">${ic(IC.x)}</button></header><div class="items"></div>
    <footer><div class="tot"><span>الإجمالي</span><b></b></div><button class="ck" type="button">${esc(cfg.checkout || 'إتمام الطلب')}</button><p class="note">نموذج تصميم: لا يوجد بيع ولا دفع، ولا تُحفظ أي بيانات خارج جهازك.</p></footer>`;
  D.body.append(scrim, drawer);
  scrim.addEventListener('click', () => openCart(false));
  drawer.querySelector('header button').addEventListener('click', () => openCart(false));
  drawer.querySelector('.ck').addEventListener('click', () => { openCart(false); if (cfg.onCheckout) cfg.onCheckout(cart); else modal(`<h3>هنا تبدأ صفحة الدفع</h3><p>في الموقع الفعلي تنتقل لصفحة الدفع (مدى، Apple Pay، تابي، تمارا) بعد ربطها رسميًا. هذا نموذج تصميم ولم يُنفَّذ أي طلب.</p><button type="button" class="kit-btn" data-close>رجوع للتسوق</button>`, {label:'إتمام الطلب'}); });
  drawer.addEventListener('click', e => { const b = e.target.closest('[data-q]'); if (!b) return; const it = items[+b.dataset.q]; it.q += +b.dataset.d; if (it.q < 1) items.splice(+b.dataset.q,1); save(); drawCart(); emit('cart'); });
  save();
}

/* global clicks and forms */
D.addEventListener('click', e => {
  if (e.target.closest('[data-cart-open]')) { e.preventDefault(); openCart(true); }
  const add = e.target.closest('[data-add]');
  if (add) { e.preventDefault(); try { cart.add(JSON.parse(add.dataset.add)); } catch(x){} }
});
D.addEventListener('submit', e => {
  const f = e.target.closest('form[data-demo]'); if (!f) return;
  e.preventDefault();
  if (!f.checkValidity()) { f.reportValidity(); return; }
  const fn = cfg.forms && cfg.forms[f.dataset.demo];
  if (fn) fn(f, new FormData(f)); else { toast('تم. هذا نموذج تصميم ولم يُرسل أي شيء.'); f.reset(); }
});
addEventListener('keydown', e => { if (e.key !== 'Escape') return; if (D.querySelector('.kit-modal')) closeModal(); else if (drawer && drawer.classList.contains('on')) openCart(false); else if (stage) closeStage(); else panelSet(false); });

/* tour */
const wait = ms => new Promise(r => setTimeout(r, ms));
function smooth(to, dur){ return new Promise(res => { const from = W.scrollY, t0 = performance.now(); const ease = x => x < .5 ? 4*x*x*x : 1 - Math.pow(-2*x+2,3)/2;
  const step = now => { const k = Math.min(1,(now-t0)/dur); W.scrollTo(0, from + (to-from)*ease(k)); if (k < 1 && W.__touring) requestAnimationFrame(step); else res(); }; requestAnimationFrame(step); }); }
async function tour(){
  if (W.__touring) { W.__touring = false; return; }
  W.__touring = true;
  const routes = cfg.tour || [location.hash || '#/'];
  for (const r of routes){
    if (!W.__touring) break;
    if (location.hash !== r) { location.hash = r; await wait(300); }
    W.scrollTo(0,0); await wait(1500);
    const shots = [...D.querySelectorAll('[data-view].on [data-shot], body:not(.kit-routed) [data-shot]')];
    for (const s of shots){ if (!W.__touring) break; const y = s.getBoundingClientRect().top + W.scrollY - (parseInt(s.dataset.shotOffset)||0); await smooth(Math.min(y, D.documentElement.scrollHeight - innerHeight), 1300); await wait(+(s.dataset.shot)||2400); }
  }
  if (W.__touring){ if (cfg.tour) { location.hash = cfg.tour[0]; await wait(300); } await smooth(0, 1000); }
  W.__touring = false;
}

/* presentation stage */
let stage;
function frame(kind, autoTour){
  closeStage();
  stage = D.createElement('div'); stage.className = 'kit-stage';
  const size = kind === 'desktop' ? [1440, 900] : [390, 844];
  const name = cfg.name || D.title;
  const src = location.pathname + '?framed' + (location.hash || '');
  stage.innerHTML = `<button class="kit-x" type="button" aria-label="إغلاق وضع العرض">${ic(IC.x)}</button>
    ${kind === 'vertical' ? `<div class="cap t"><b>${esc(name)}</b><span>${esc(cfg.tag||'')}</span></div><div class="cap b">تصميم elyaweb · نموذج تجريبي</div>` : ''}
    <div class="kit-dev ${kind === 'desktop' ? 'desk' : ''}"><iframe title="${esc(name)}" src="${esc(src)}" width="${size[0]}" height="${size[1]}"></iframe></div>`;
  D.body.append(stage); H.classList.add('kit-lock');
  const dev = stage.querySelector('.kit-dev');
  const fit = () => { const pad = kind === 'vertical' ? .76 : .92; const k = Math.min((innerWidth*.94)/(size[0]+24), (innerHeight*pad)/(size[1]+24)); dev.style.transform = `scale(${k})`; dev.style.margin = `${-(size[1]+24)*(1-k)/2}px ${-(size[0]+24)*(1-k)/2}px`; };
  fit(); addEventListener('resize', fit); stage._fit = fit;
  stage.querySelector('.kit-x').addEventListener('click', closeStage);
  const f = stage.querySelector('iframe');
  if (autoTour) f.addEventListener('load', () => setTimeout(() => { try { f.contentWindow.Kit.tour(); } catch(x){} }, 600), {once:true});
  return f;
}
function closeStage(){ if (!stage) return; try { stage.querySelector('iframe').contentWindow.__touring = false; } catch(e){} removeEventListener('resize', stage._fit); stage.remove(); stage = null; H.classList.remove('kit-lock'); }

/* control panel */
let panelEl, fabEl;
function panelSet(o){ if (!panelEl) return; panelEl.classList.toggle('on', o); fabEl.setAttribute('aria-expanded', o); }
function panel(){
  fabEl = D.createElement('button'); fabEl.className = 'kit-fab'; fabEl.type = 'button'; fabEl.setAttribute('aria-expanded','false'); fabEl.setAttribute('aria-controls','kit-panel'); fabEl.setAttribute('aria-label','أدوات العرض والتصوير');
  fabEl.innerHTML = `<b aria-hidden="true">e</b>`;
  panelEl = D.createElement('div'); panelEl.className = 'kit-panel'; panelEl.id = 'kit-panel'; panelEl.setAttribute('role','dialog'); panelEl.setAttribute('aria-label','أدوات العرض والتصوير');
  const b = (id, icon, label) => `<button type="button" data-kit="${id}">${ic(icon)}<span>${label}</span></button>`;
  panelEl.innerHTML = `<h3>عرض وتصوير النموذج</h3>
    <div class="row">${b('phone',IC.phone,'جوال')}${b('desktop',IC.desk,'كمبيوتر')}${b('vertical',IC.vert,'9:16')}</div>
    <div class="row">${b('present',IC.play,'جولة تلقائية')}${b('vtour',IC.rec,'9:16 مع جولة')}${b('replay',IC.redo,'إعادة الحركة')}</div>
    <div class="row">${b('clean',IC.eye,'إخفاء الأدوات')}${b('full',IC.full,'ملء الشاشة')}${b('copy',IC.link,'نسخ الرابط')}</div>
    <a class="kit-back" href="../../work.html">${ic(IC.grid)}<span>كل النماذج في elyaweb</span></a>
    <small>للتصوير من الآيفون: شغّل «تسجيل الشاشة» من مركز التحكم ثم اختر «9:16 مع جولة».</small>`;
  D.body.append(fabEl, panelEl);
  fabEl.addEventListener('click', () => panelSet(!panelEl.classList.contains('on')));
  panelEl.addEventListener('click', async e => {
    const k = e.target.closest('[data-kit]')?.dataset.kit; if (!k) return;
    panelSet(false);
    if (k === 'phone' || k === 'desktop' || k === 'vertical') frame(k);
    if (k === 'vtour') frame('vertical', true);
    if (k === 'present') tour();
    if (k === 'replay') replay();
    if (k === 'clean'){ H.classList.toggle('kit-clean'); toast(H.classList.contains('kit-clean') ? 'الأدوات مخفية. اضغط الزاوية السفلية لإرجاعها.' : 'رجعت الأدوات'); }
    if (k === 'copy'){ const u = location.origin + location.pathname + location.hash; try { await navigator.clipboard.writeText(u); toast('تم نسخ رابط النموذج'); } catch(x){ prompt('انسخ الرابط:', u); } }
    if (k === 'full'){ try { if (D.fullscreenElement) await D.exitFullscreen(); else await H.requestFullscreen(); } catch(x){ toast('ملء الشاشة غير مدعوم هنا. على الآيفون استخدم «إخفاء الأدوات».'); } }
  });
  D.addEventListener('click', e => { if (panelEl.classList.contains('on') && !e.target.closest('.kit-panel,.kit-fab')) panelSet(false); });
}
function replay(){
  D.querySelectorAll('[data-k].in').forEach(e => e.classList.remove('in'));
  H.classList.remove('kit-play'); void H.offsetWidth; H.classList.add('kit-play');
  W.scrollTo({top:0, behavior:'auto'}); setTimeout(reveal, 60); emit('replay');
}
function ribbon(){
  try { if (sessionStorage.getItem('kit-ribbon-off')) return; } catch(x){}
  const r = D.createElement('div'); r.className = 'kit-ribbon';
  r.innerHTML = `<span>نموذج تصميم من <a href="../../work.html">elyaweb</a> · علامة وأسعار خيالية للعرض</span><button type="button" aria-label="إخفاء التنبيه">${ic(IC.x)}</button>`;
  D.body.prepend(r);
  r.querySelector('button').addEventListener('click', () => { r.remove(); try { sessionStorage.setItem('kit-ribbon-off','1'); } catch(x){} });
}

W.Kit = { cart, toast, modal, closeModal, reveal, replay, tour, money, fmt, esc, on, go, route };
W.addEventListener('error', () => H.classList.add('rv-off'));
const boot = () => { try { boot2(); } catch (e) { H.classList.add('rv-off'); if (W.__elyaDiag) W.__elyaDiag('kit: ' + e); } };
const boot2 = () => {
  if (FRAMED) H.classList.add('kit-framed'); else { ribbon(); panel(); }
  buildCart(); H.classList.add('kit-play');
  emit('boot');
  route(); reveal();
  /* hide-for-reveal only after boot worked; sweep shows what is on screen even if the observer never fires */
  const sweep = () => { const vh = W.innerHeight || 800; D.querySelectorAll('[data-k]:not(.in)').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && r.top < vh && r.bottom > 0) e.classList.add('in'); }); };
  H.classList.add('kit-rv'); sweep(); setTimeout(sweep, 900);
  let tk = false; W.addEventListener('scroll', () => { if (tk) return; tk = true; setTimeout(() => { tk = false; sweep(); }, 250); }, {passive:true});
  on('route', () => setTimeout(sweep, 60));
  const m = Q.get('mode');
  if (!FRAMED && m){ if (m === 'present') setTimeout(tour, 600); else if (m === 'vtour') frame('vertical', true); else if (['phone','desktop','vertical'].includes(m)) frame(m); }
};
D.readyState === 'loading' ? D.addEventListener('DOMContentLoaded', boot) : boot();
})();
