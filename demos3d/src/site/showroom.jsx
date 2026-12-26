// The Élya showroom: the gallery shows the real sites, running live, never screenshots.
// One site is alive at a time (one iframe = one WebGL context), so it stays light on phones.
// The preview is driven through the kit's same-origin bridge: the pointer over the frame moves the site's 3D,
// and a slow guided scroll plays the site like a visitor browsing it. "Take control" hands the site over.
import {createRoot} from 'react-dom/client';
import {flushSync} from 'react-dom';
import {useEffect, useRef, useState, useMemo, useCallback} from 'react';
import gsap from 'gsap';
import {ScrollTrigger} from 'gsap/ScrollTrigger';
import {S, reduced} from '@/kit/store.js';
import DecryptedText from '@/bits/DecryptedText.jsx';

const E = () => window.Elya, DATA = () => window.ELYA_DATA;
const wide = () => matchMedia('(min-width: 1000px)').matches;
const num = (i, ar) => (ar ? (i + 1).toLocaleString('ar-SA', {minimumIntegerDigits: 2}) : String(i + 1).padStart(2, '0'));
const Ico = ({n}) => <span className="i" dangerouslySetInnerHTML={{__html: E().icon(n)}} />;

function Showroom({host, gl, lite}) {
  const mode = host.dataset.showroom || 'scroll';                    // scroll = full gallery, pick = short list (home)
  const [lang, setLang] = useState(E().lang);
  const [sector, setSector] = useState('all');
  const [big, setBig] = useState(wide());
  const ar = lang === 'ar', L = (a, e) => (ar ? a : e), t = (o) => (ar ? o.ar : o.en);
  const all = DATA().demos, picks = (host.dataset.ids || '').split(',').filter(Boolean);
  const list = useMemo(() => (picks.length ? picks.map((id) => all.find((d) => d.id === id)).filter(Boolean) : all).filter((d) => sector === 'all' || d.sector === sector), [sector]);
  const [cur, setCur] = useState(() => host.dataset.want || (location.hash && all.find((d) => '#' + d.id === location.hash)?.id) || list[0].id);
  const [device, setDevice] = useState('desktop');
  const [src, setSrc] = useState(null);              // what the frame is loading right now
  const [ask, setAsk] = useState(!(gl && !lite));   // data saver / reduced motion / no WebGL: wait for a tap before loading a live site
  const [awake, setAwake] = useState(false);         // stage is on screen
  const [status, setStatus] = useState('loading');   // loading → live
  const [take, setTake] = useState(false);           // visitor is driving the site
  const [box, setBox] = useState({w: 0, h: 0});
  const view = useRef(), frame = useRef(), wipe = useRef(), root = useRef(), listEl = useRef(), tourT = useRef(0), loadT = useRef(0), legacy = useRef(true), auto = useRef(0), live = useRef(false);
  const state = ask ? 'ask' : status;
  const d = all.find((x) => x.id === cur) || list[0];
  const dev = big ? device : 'phone';
  const url = `demos/${d.id}/`;

  useEffect(() => { const f = (e) => setLang(e.detail); document.addEventListener('elya:lang', f); return () => document.removeEventListener('elya:lang', f); }, []);
  useEffect(() => { const f = () => setBig(wide()); addEventListener('resize', f); return () => removeEventListener('resize', f); }, []);
  useEffect(() => { if (!list.find((x) => x.id === cur)) setCur(list[0].id); }, [list]);
  useEffect(() => { const f = (e) => { if (all.find((x) => x.id === e.detail)) { setSector('all'); setCur(e.detail); } }; addEventListener('elya:show', f); return () => removeEventListener('elya:show', f); }, []);

  // size of the stage → logical size of the site inside it
  useEffect(() => { const ro = new ResizeObserver(([e]) => setBox({w: e.contentRect.width, h: e.contentRect.height})); ro.observe(view.current); return () => ro.disconnect(); }, []);
  const geo = useMemo(() => {
    if (!box.w) return null;
    if (dev === 'phone') { const h = Math.min(box.h - 20, 760), s = h / 800; return {w: 390, h: 800, s, phone: true}; }
    const w = 1280, s = box.w / w; return {w, h: Math.round(box.h / s), s};
  }, [box, dev]);

  // load the chosen site behind a curtain in its own colour
  const post = (m) => { try { frame.current?.contentWindow?.postMessage({elya: 1, ...m}, location.origin); } catch (e) {} };
  const startTour = useCallback(() => { post({tour: 1, speed: dev === 'phone' ? 110 : 150, delay: 1, to: 0.94}); }, [dev]);
  useEffect(() => {
    if (ask || !awake) return;
    clearTimeout(loadT.current); clearTimeout(tourT.current);
    loadT.current = setTimeout(() => {
      setTake(false); setStatus('loading');
      gsap.killTweensOf(wipe.current);
      gsap.fromTo(wipe.current, {clipPath: 'inset(100% 0 0 0)', autoAlpha: 1}, {clipPath: 'inset(0% 0 0 0)', duration: reduced ? 0 : 0.5, ease: 'power3.inOut', onComplete: () => { legacy.current = true; live.current = false; cancelAnimationFrame(auto.current); setSrc(url + '?v=' + dev); }});
    }, 280);
    return () => clearTimeout(loadT.current);
  }, [cur, dev, ask, awake]);
  // Older sites have no tour of their own. They are on our own address, so the gallery scrolls them itself.
  const drive = useCallback(() => {
    cancelAnimationFrame(auto.current); if (reduced) return;
    let last = performance.now(), dir = 1, hold = 1200;
    const tick = (now) => {
      const w = frame.current?.contentWindow; let d; try { d = w.document.documentElement; } catch (e) { return; }
      const dt = Math.min(64, now - last); last = now; const max = d.scrollHeight - w.innerHeight;
      if (hold > 0) hold -= dt;
      else { const y = w.scrollY + (dir * (dev === 'phone' ? 110 : 150) * dt) / 1000; w.scrollTo(0, y);
        if (dir > 0 && y >= max * 0.94) { dir = -6; hold = 2200; } else if (dir < 0 && y <= 0) { dir = 1; hold = 3000; } }
      auto.current = requestAnimationFrame(tick);
    };
    auto.current = requestAnimationFrame(tick);
  }, [dev]);
  const reveal = useCallback(() => {
    if (live.current) return; live.current = true;
    setStatus('live');
    gsap.to(wipe.current, {clipPath: 'inset(0 0 100% 0)', duration: reduced ? 0 : 0.75, ease: 'power3.inOut', delay: 0.1});
    legacy.current ? drive() : startTour();
  }, [startTour, drive]);
  useEffect(() => {
    const onMsg = (e) => {
      if (e.origin !== location.origin || e.source !== frame.current?.contentWindow || e.data?.elya !== 1) return;
      if (e.data.ready) { legacy.current = false; reveal(); }
      if (e.data.tourEnd) tourT.current = setTimeout(() => { post({p: 0, dur: 2.2}); tourT.current = setTimeout(startTour, 3200); }, 2200);
    };
    addEventListener('message', onMsg); return () => { removeEventListener('message', onMsg); clearTimeout(tourT.current); cancelAnimationFrame(auto.current); };
  }, [reveal, startTour]);
  useEffect(() => { if (status !== 'loading' || !src) return; const x = setTimeout(reveal, 9000); return () => clearTimeout(x); }, [src, status]);   // never leave the curtain down

  // only run while the stage is on screen
  useEffect(() => {
    let away = 0;
    const io = new IntersectionObserver(([e]) => { clearTimeout(away); if (e.isIntersecting) setAwake(true); else away = setTimeout(() => setAwake(false), 2500); }, {rootMargin: '200px 0px'});
    io.observe(view.current); return () => { io.disconnect(); clearTimeout(away); };
  }, []);
  useEffect(() => { if (awake) return; setSrc(null); setTake(false); setStatus('loading'); clearTimeout(tourT.current); cancelAnimationFrame(auto.current); live.current = false; gsap.killTweensOf(wipe.current); gsap.set(wipe.current, {clipPath: 'inset(0% 0 0 0)', autoAlpha: 1}); }, [awake]);

  // the pointer over the preview moves the site's 3D
  const move = (e) => { if (take || !geo) return; const r = view.current.getBoundingClientRect(); post({mx: ((e.clientX - r.left) / r.width) * 2 - 1, my: -(((e.clientY - r.top) / r.height) * 2 - 1)}); };
  const grab = () => { setTake(true); post({tour: 0}); clearTimeout(tourT.current); cancelAnimationFrame(auto.current); };
  const drop = () => { setTake(false); legacy.current ? drive() : startTour(); };
  useEffect(() => { if (!take) return; const k = (e) => e.key === 'Escape' && drop(); addEventListener('keydown', k); return () => removeEventListener('keydown', k); }, [take]);

  // desktop gallery: the site in the middle of the list becomes the live one
  useEffect(() => {
    if (mode !== 'scroll' || !big) return;
    const items = [...listEl.current.children];
    const sts = items.map((el) => ScrollTrigger.create({trigger: el, start: 'top 56%', end: 'bottom 56%', onToggle: (s) => s.isActive && setCur(el.dataset.id)}));
    ScrollTrigger.refresh();
    return () => sts.forEach((s) => s.kill());
  }, [list, big, mode]);
  // phones: swipe the cards sideways, the one in the middle becomes the live one
  useEffect(() => {
    if (big) return; const el = listEl.current; let raf = 0;
    const f = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => {
      const c = el.getBoundingClientRect(), mid = c.left + c.width / 2; let best = null, bd = 1e9;
      for (const it of el.children) { const r = it.getBoundingClientRect(), dd = Math.abs(r.left + r.width / 2 - mid); if (dd < bd) { bd = dd; best = it; } }
      if (best) setCur(best.dataset.id);
    }); };
    el.addEventListener('scroll', f, {passive: true}); return () => { el.removeEventListener('scroll', f); cancelAnimationFrame(raf); };
  }, [big, list]);
  const choose = (id) => {
    setCur(id); const el = listEl.current.querySelector(`[data-id="${id}"]`); if (!el) return;
    if (!big) el.scrollIntoView({behavior: 'smooth', inline: 'center', block: 'nearest'});
    else if (mode === 'scroll') S.lenis ? S.lenis.scrollTo(el, {offset: -innerHeight * 0.36, duration: 1.1}) : el.scrollIntoView({block: 'center'});
  };
  // arriving from a 3D card on the home page, or from a link like work.html#cafe
  useEffect(() => { const w = host.dataset.want; if (w && all.find((x) => x.id === w)) { delete host.dataset.want; setTimeout(() => choose(w), 400); } }, []);

  const plan = DATA().plans.find((p) => p.id === d.plan);
  const wa = (x) => E().waLink({act: t(x.cat), plan: plan ? plan.name : '', design: `${x.name} / ${x.en} — ${location.origin}/demos/${x.id}/`, cost: plan ? (plan.from ? L('تبدأ من ', 'from ') : '') + E().money(plan.price) : ''});
  const sectors = DATA().sectors;

  return (
    <div className={`srm sr-${mode} ${take ? 'taking' : ''}`} ref={root} style={{'--acc': d.accent}}>
      {mode === 'scroll' && !picks.length && (   // a page that picks its own demos (a sector page) shows no sector filter
        <div className="filters sr-filters" role="group" aria-label={L('فلترة حسب النشاط', 'Filter by business type')}>
          {sectors.map(([id, a, e]) => <button key={id} type="button" className="chip" aria-pressed={sector === id} onClick={() => setSector(id)}>{L(a, e)}</button>)}
        </div>
      )}
      <div className="sr-grid">
        <ol className="sr-list" ref={listEl} data-lenis-prevent-touch>
          {list.map((x, i) => (
            <li key={x.id} data-id={x.id} className={'sr-item' + (x.id === cur ? ' on' : '')} style={{'--acc': x.accent}}>
              <button type="button" className="sr-hit" onClick={() => choose(x.id)} aria-pressed={x.id === cur}>
                <span className="sr-n lat">{num(i, ar)}</span>
                <span className="sr-name">{L(x.name, x.en)}<small className="lat">{L(x.en, x.name)}</small></span>
                <span className="sr-cat">{t(x.cat)}</span>
              </button>
              <div className="sr-more">
                <p>{t(x.idea)}</p>
                <ul className="wk-feat">{t(x.f).map((f) => <li key={f} className="tag">{f}</li>)}</ul>
                <div className="sr-acts">
                  <a className="btn sm" href={`demos/${x.id}/`}>{L('افتحه كامل', 'Open it full')}<Ico n="expand" /></a>
                  <a className="btn ghost sm" href={wa(x)} target="_blank" rel="noopener"><Ico n="wa" /><span>{L('اطلب مشابه', 'Order similar')}</span></a>
                </div>
              </div>
            </li>
          ))}
        </ol>
        <div className="sr-stage">
          <div className="sr-bar">
            <span className="sr-dots" aria-hidden="true"><i /><i /><i /></span>
            <span className="sr-url lat" dir="ltr"><Ico n="lock" /><DecryptedText key={d.id} text={`elyaweb/${d.id}`} animateOn="view" sequential speed={24} /></span>
            <span className={'sr-live ' + state}><i />{state === 'live' ? L('حي الآن', 'Live') : state === 'ask' ? L('متوقف', 'Paused') : L('يحمّل', 'Loading')}</span>
            {big && (
              <span className="sr-dev" role="group" aria-label={L('حجم المعاينة', 'Preview size')}>
                <button type="button" aria-pressed={device === 'desktop'} onClick={() => setDevice('desktop')} aria-label={L('كمبيوتر', 'Desktop')}><Ico n="monitor" /></button>
                <button type="button" aria-pressed={device === 'phone'} onClick={() => setDevice('phone')} aria-label={L('جوال', 'Phone')}><Ico n="phone" /></button>
              </span>
            )}
          </div>
          <div className={'sr-view dv-' + dev} ref={view} onPointerMove={move}>
            <span className="sr-ghost lat" aria-hidden="true">{d.en}</span>
            {geo && (
              <div className={'sr-frame' + (geo.phone ? ' is-phone' : '')} style={{width: geo.w, height: geo.h, transform: `translate(-50%,-50%) scale(${geo.s})`}}>
                {src && <iframe ref={frame} key={src} src={src} onLoad={() => { loadT.current = setTimeout(reveal, 700); }} title={L(`معاينة حيّة: ${d.name}`, `Live preview: ${d.en}`)} loading="eager" tabIndex={take ? 0 : -1} />}
              </div>
            )}
            <div className="sr-wipe" ref={wipe}>
              <span className="sr-wn">{L(d.name, d.en)}</span><span className="sr-wc">{t(d.cat)}</span>
              {state === 'ask'
                ? <button type="button" className="btn sm" onClick={() => setAsk(false)}><Ico n="play" />{L('شغّل المعاينة الحيّة', 'Play the live preview')}</button>
                : <i className="sr-load" />}
            </div>
            {state === 'live' && big && !take && <button type="button" className="sr-take" onClick={grab}><Ico n="spark" />{L('جرّبه بنفسك هنا', 'Take control here')}</button>}
            {take && <button type="button" className="sr-take back" onClick={drop}><Ico n="x" />{L('رجوع للمعرض', 'Back to the gallery')}</button>}
            {!big && <a className="sr-tap" href={url} aria-label={L(`افتح ${d.name} كامل`, `Open ${d.en} full`)} />}
          </div>
          <p className="sr-hint">{big ? L('الموقع اللي قدامك حقيقي ويشتغل الآن: حرّك الماوس فوقه وشوف كيف يتفاعل.', 'The site in front of you is real and running: move your mouse over it.') : L('هذا الموقع الحقيقي يشتغل قدامك. اسحب البطاقات، أو اضغط عليه وافتحه كامل.', 'This is the real site, running live. Swipe the cards, or tap it to open in full.')}</p>
        </div>
      </div>
    </div>
  );
}

// The plain list already fills this box. Hold its height while React takes over, so nothing on the page jumps.
export function mount(el, opts) {
  el.style.minHeight = el.offsetHeight + 'px'; el.innerHTML = '';
  const root = createRoot(el); flushSync(() => root.render(<Showroom host={el} {...opts} />));
  requestAnimationFrame(() => requestAnimationFrame(() => { el.style.minHeight = ''; }));
}
