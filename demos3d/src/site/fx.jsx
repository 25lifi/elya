// Motion layer of the official Élya site. Loaded as a module on every page, after the content is already readable.
// Lenis = smooth scrolling. GSAP + ScrollTrigger = entrances and scroll-linked motion. The 3D scene (Three.js via
// React Three Fiber) and the live gallery are separate chunks, fetched only on pages that use them.
import gsap from 'gsap';
import {ScrollTrigger} from 'gsap/ScrollTrigger';
import Lenis from 'lenis';
import {S, reduced} from '@/kit/store.js';

gsap.registerPlugin(ScrollTrigger);
const D = document, H = D.documentElement, $$ = (s, r = D) => [...r.querySelectorAll(s)];
const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
const lite = reduced || !!navigator.connection?.saveData || /[?&]lite\b/.test(location.search);   // ?lite: the still version, for a device that struggles with 3D
H.classList.add('fx');

/* smooth scroll */
let lenis = null;
if (!reduced) {
  lenis = new Lenis({lerp: 0.1, wheelMultiplier: 0.95, anchors: {offset: -84}});
  S.lenis = lenis;
  lenis.on('scroll', (e) => { S.p = e.progress || 0; S.v = e.velocity || 0; ScrollTrigger.update(); });
  gsap.ticker.add((t) => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
  new MutationObserver(() => (D.body.classList.contains('nav-open') ? lenis.stop() : lenis.start())).observe(D.body, {attributes: true, attributeFilter: ['class']});
}
addEventListener('pointermove', (e) => { S.mx = (e.clientX / innerWidth) * 2 - 1; S.my = -((e.clientY / innerHeight) * 2 - 1); }, {passive: true});

/* reading progress under the header */
function progress() {
  const nav = D.querySelector('.nav'); if (!nav || nav.querySelector('.fx-prog')) return;
  const bar = D.createElement('i'); bar.className = 'fx-prog'; nav.append(bar);
  gsap.to(bar, {scaleX: 1, ease: 'none', scrollTrigger: {start: 0, end: 'max', scrub: 0.3}});
}

/* buttons lean toward the pointer */
function magnets() {
  if (!fine) return;
  $$('.hero .btn, .band .btn, .phead .btn, .nav .btn.wa').forEach((b) => {
    if (b.dataset.mag) return; b.dataset.mag = 1;
    const x = gsap.quickTo(b, 'x', {duration: 0.4, ease: 'power3'}), y = gsap.quickTo(b, 'y', {duration: 0.4, ease: 'power3'});
    b.addEventListener('pointermove', (e) => { const r = b.getBoundingClientRect(); x((e.clientX - r.left - r.width / 2) * 0.28); y((e.clientY - r.top - r.height / 2) * 0.4); });
    b.addEventListener('pointerleave', () => { x(0); y(0); });
  });
}

/* a soft light follows the pointer across cards */
if (fine) D.addEventListener('pointermove', (e) => {
  const c = e.target.closest?.('.card, .sr-item, .svc-row'); if (!c) return;
  const r = c.getBoundingClientRect(); c.style.setProperty('--mx', e.clientX - r.left + 'px'); c.style.setProperty('--my', e.clientY - r.top + 'px');
}, {passive: true});

/* prices count up when they come into view */
function counters() {
  if (reduced) return;
  $$('.offer .price b, .plan .price b').forEach((b) => {
    if (b.dataset.cnt) return; b.dataset.cnt = 1;
    const raw = b.textContent, n = parseInt(raw.replace(/[^\d]/g, ''), 10); if (!n) return;
    const o = {v: Math.round(n * 0.55)}, f = (v) => new Intl.NumberFormat('en-US').format(Math.round(v));
    ScrollTrigger.create({trigger: b, start: 'top 92%', once: true, onEnter: () => gsap.to(o, {v: n, duration: 1.3, ease: 'power3.out', onUpdate: () => (b.textContent = f(o.v)), onComplete: () => (b.textContent = raw)})});
  });
}

/* a band of words that moves with the scroll and speeds up with it */
function marquee() {
  $$('.fx-marq').forEach((m) => {
    if (m.dataset.on) return; m.dataset.on = 1;
    const track = m.firstElementChild; track.innerHTML += track.innerHTML;
    let x = 0; const dir = m.dataset.dir === 'r' ? 1 : -1;
    gsap.ticker.add((_, dt) => {
      const half = track.scrollWidth / 2; if (!half) return;
      x += dir * (0.035 * dt + S.v * 0.35); x = ((x % half) + half) % half;
      track.style.transform = `translate3d(${-x}px,0,0)`;
    });
  });
}

/* "how to order": the line draws itself and each step lights up as you pass it */
function steps() {
  const el = D.querySelector('.steps'); if (!el || el.dataset.on || reduced) return; el.dataset.on = 1;
  const items = $$('.step', el);
  ScrollTrigger.create({trigger: el, start: 'top 78%', end: 'bottom 55%', scrub: 0.4,
    onUpdate: (s) => { el.style.setProperty('--p', s.progress); items.forEach((it, i) => it.classList.toggle('on', s.progress > (i + 0.15) / items.length)); }});
}

/* gentle depth: the glow behind page heads drifts slower than the page */
function depth() {
  if (reduced) return;
  $$('.hero, .phead').forEach((h) => { if (h.dataset.dp) return; h.dataset.dp = 1; gsap.to(h, {'--gy': '26%', ease: 'none', scrollTrigger: {trigger: h, start: 'top top', end: 'bottom top', scrub: true}}); });
  $$('.band').forEach((b) => { if (b.dataset.dp) return; b.dataset.dp = 1; gsap.fromTo(b, {'--bx': '-12%'}, {'--bx': '12%', ease: 'none', scrollTrigger: {trigger: b, start: 'top bottom', end: 'bottom top', scrub: true}}); });
}

/* services: one open row at a time, height animated */
function services() {
  const list = D.querySelector('.svc-rows'); if (!list || list.dataset.on) return; list.dataset.on = 1;
  const open = (row, on) => {
    const body = row.querySelector('.svc-more'); row.classList.toggle('open', on); row.querySelector('.svc-head').setAttribute('aria-expanded', on);
    if (reduced) { body.style.height = on ? 'auto' : '0px'; return; }
    gsap.to(body, {height: on ? 'auto' : 0, duration: 0.55, ease: 'power3.inOut', onComplete: () => ScrollTrigger.refresh()});
    if (on) gsap.from(body.querySelectorAll('.svc-more > div > *'), {y: 18, opacity: 0, duration: 0.5, stagger: 0.05, delay: 0.15, ease: 'power2.out', clearProps: 'all'});
  };
  list.addEventListener('click', (e) => {
    const h = e.target.closest('.svc-head'); if (!h) return; const row = h.parentElement, was = row.classList.contains('open');
    $$('.svc-row.open', list).forEach((r) => open(r, false)); if (!was) open(row, true);
  });
  const want = location.hash && list.querySelector(location.hash);
  const first = (want && want.classList.contains('svc-row') ? want : list.querySelector('.svc-row')); if (first) { first.classList.add('open'); first.querySelector('.svc-head').setAttribute('aria-expanded', true); first.querySelector('.svc-more').style.height = 'auto'; }
}

/* order page → 3D preview */
S.order = window.ELYA_ORDER || null;
D.addEventListener('elya:order', (e) => { S.order = e.detail; });

/* heavy parts, only where the page asks for them */
function heavy() {
  // the 3D library draws with WebGL 2 only; an older browser keeps the still version and never downloads the scene
  const gl = (() => { try { return !!D.createElement('canvas').getContext('webgl2'); } catch (e) { return false; } })();
  // the stage keeps a note in this tab while the 3D starts and removes it once the 3D runs well; a note still there when a
  // page opens means the last start ended badly (a phone short of memory reloads the page without any error)
  const mark = (v) => { try { v === null ? sessionStorage.removeItem('elya-3d') : sessionStorage.setItem('elya-3d', v); } catch (e) {} };
  const read = () => { try { return sessionStorage.getItem('elya-3d'); } catch (e) { return null; } };
  // the same, for this device: once the 3D has crashed or failed here, the still version stays for three days (a technical
  // flag with a date, nothing about the visitor)
  const DEV = 'elya-3d-off';
  const devOff = () => { try { const t = +localStorage.getItem(DEV); return !!t && Date.now() - t < 3 * 864e5; } catch (e) { return false; } };
  const crashed = !!read(), calm = crashed || devOff();
  if (D.querySelector('[data-3d]') && gl && !lite && !H.dataset.gl) {
    H.dataset.gl = 1;
    if (calm) { if (crashed) { try { localStorage.setItem(DEV, String(Date.now())); } catch (e) {} } mark('off'); H.classList.add('gl-off'); }
    else {
      addEventListener('pagehide', () => { if (read() === 'starting') mark(null); });   // leaving in the normal way is not trouble
      // after the page itself is loaded and idle, so reading and tapping never wait for the 3D
      const go = () => { mark('starting'); return import('./scene.jsx').then((m) => {
        m.mount();
        // pinned worlds only have their full height while the 3D is on, so the scroll maths is measured again whenever it turns on or off
        let was = H.classList.contains('gl-on');
        new MutationObserver(() => { const on = H.classList.contains('gl-on'); if (on !== was) { was = on; requestAnimationFrame(() => ScrollTrigger.refresh()); } }).observe(H, {attributes: true, attributeFilter: ['class']});
      }).catch(() => { mark(null); }); };
      const idle = () => ('requestIdleCallback' in window ? requestIdleCallback(go, {timeout: 1200}) : setTimeout(go, 300));
      // on an iPhone or iPad the page is first shown and read with its still pictures, and the 3D starts at the first touch or
      // scroll: what a visitor sees first never waits for, or depends on, the graphics chip (in-app browsers start it cold)
      const ios = H.classList.contains('ios');
      const ready = () => (D.readyState === 'complete' ? idle() : addEventListener('load', idle, {once: true}));
      if (!ios) ready();
      else { const ev = ['touchstart', 'pointerdown', 'scroll', 'wheel', 'keydown']; const once = () => { ev.forEach((k) => removeEventListener(k, once)); setTimeout(ready, 250); }; ev.forEach((k) => addEventListener(k, once, {passive: true})); }
    }
  }
  $$('[data-showroom]').forEach((el) => {
    if (el.dataset.on) return; el.dataset.on = 1;
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); import('./showroom.jsx').then((m) => m.mount(el, {gl, lite: lite || calm})); } }, {rootMargin: '900px 0px'});
    io.observe(el);
  });
}
// a 3D card on the home page was clicked before the gallery loaded: bring the gallery in and pass the choice on
addEventListener('elya:show', (e) => {
  const el = D.querySelector('[data-showroom]'); if (!el) { location.href = 'work.html#' + e.detail; return; }
  el.dataset.want = e.detail; (lenis ? lenis.scrollTo(el, {offset: -90, duration: 1.4}) : el.scrollIntoView({behavior: 'smooth'}));
});

/* worlds: pinned scenes. The scroll position inside each one drives its 3D object and its captions. */
function worlds() {
  const ws = $$('.world'); if (!ws.length) return;
  let tint = D.querySelector('.fx-tint'); if (!tint) { tint = document.createElement('div'); tint.className = 'fx-tint'; tint.setAttribute('aria-hidden', 'true'); document.body.prepend(tint); }
  ws.forEach((w) => {
    if (w.dataset.on) return; w.dataset.on = 1;
    const layer = document.createElement('i'); layer.className = 't-' + w.dataset.world; tint.append(layer);
    const caps = $$('.wcap', w), set = (p) => { w.style.setProperty('--p', p.toFixed(3)); caps.forEach((c, i) => c.classList.toggle('on', p >= i / caps.length && (p < (i + 1) / caps.length || i === caps.length - 1))); };
    set(0); ScrollTrigger.create({trigger: w, start: 'top top', end: 'bottom bottom', onUpdate: (s) => set(s.progress)});
    // the stage colour follows the scroll: it comes in as the scene rises and leaves as it goes, with no sudden switch
    layer.style.transition = 'none'; layer.style.opacity = 0;
    const fade = {a: 0, b: 0}, mix = () => { layer.style.opacity = Math.min(fade.a, 1 - fade.b).toFixed(3); };
    ScrollTrigger.create({trigger: w, start: 'top 100%', end: 'top 30%', onUpdate: (s) => { fade.a = s.progress; mix(); }});
    ScrollTrigger.create({trigger: w, start: 'bottom 70%', end: 'bottom 0%', onUpdate: (s) => { fade.b = s.progress; mix(); }});
    ScrollTrigger.create({trigger: w, start: 'top 62%', end: 'bottom 38%', onToggle: (s) => { layer.classList.toggle('on', s.isActive); w.classList.toggle('in', s.isActive); H.dataset.world = ws.find((x) => x.classList.contains('in'))?.dataset.world || ''; }});
    w.addEventListener('click', (e) => {
      const b = e.target.closest('[data-sofa],[data-scent]'); if (!b) return;
      const k = b.dataset.sofa ? 'sofa' : 'scent'; S[k] = b.dataset[k]; w.dataset.pick = b.dataset[k]; $$(`[data-${k}]`, w).forEach((x) => x.setAttribute('aria-pressed', x === b));   // data-pick: the still version shows the matching picture
    });
  });
}
/* the design statement lights up word by word as it crosses the screen */
function say() {
  $$('[data-say]').forEach((el) => {
    if (el.dataset.on) return; el.dataset.on = 1; if (reduced) return;
    el.style.setProperty('--p', 0);
    ScrollTrigger.create({trigger: el.parentElement, start: 'top 84%', end: 'bottom 48%', onUpdate: (s) => el.style.setProperty('--p', s.progress.toFixed(3))});
  });
}
function all() { progress(); magnets(); counters(); marquee(); steps(); worlds(); say(); depth(); services(); heavy(); ScrollTrigger.refresh(); }
if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', all); else all();
D.addEventListener('elya:rendered', () => { magnets(); counters(); services(); ScrollTrigger.refresh(); });
addEventListener('load', () => ScrollTrigger.refresh());
