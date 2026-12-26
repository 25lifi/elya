// ثريّا — مجوهرات. Concept: the visitor is the designer.
// A macro shot of the stone opens the page; then the ring turns once to show its details; then you pick metal and stone and spin it by hand.
import {useRef, useState} from 'react';
import {Experience, Sec, S, mobile, go, bell} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import ShinyText from '@/bits/ShinyText.jsx';
import LightRays from '@/bits/LightRays.jsx';
import DepthCarousel from '@/bits/DepthCarousel.jsx';
import SpecularButton from '@/bits/SpecularButton.jsx';
import BorderGlow from '@/bits/BorderGlow.jsx';
import GradientText from '@/bits/GradientText.jsx';
import {METALS, GEMS, BASE, DETAILS, PIECES} from './data.js';
import './style.css';

S.cfg = {metal: 0, gem: 0}; S.rotV = 0;

function App() {
  const [cfg, setCfg] = useState(S.cfg), [name, setName] = useState('');
  const set = (k, v) => { const c = {...S.cfg, [k]: v}; S.cfg = c; setCfg(c); S.rotV = 5; };
  const drag = useRef(null);
  const onDown = (e) => { drag.current = e.clientX; e.currentTarget.setPointerCapture?.(e.pointerId); };
  const onMove = (e) => { if (drag.current == null) return; S.rotV = (e.clientX - drag.current) * 0.35; drag.current = e.clientX; };
  const onUp = () => { drag.current = null; };
  const onDetail = (p, el) => el.querySelectorAll('.d').forEach((d, i) => { const a = bell(i / 3 - 0.03, (i + 1) / 3 + 0.03, p, 0.28) || (i === 0 && p < 0.04 ? 1 : 0) || (i === 2 && p > 0.96 ? 1 : 0); d.style.opacity = a; d.style.transform = `translate3d(0,${(1 - a) * 30}px,0)`; });
  const price = BASE + METALS[cfg.metal].p + GEMS[cfg.gem].p;
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}}>
      <header className="nav">
        <a className="brand" href="#top">ثريّا</a>
        <nav><a href="#detail">التفاصيل</a><a href="#design">صمّميه</a><a href="#pieces">القطع</a></nav>
        <button className="pill" onClick={() => go('#book')}>احجزي موعد</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="rays"><LightRays raysOrigin="top-center" raysColor="#ffe6a8" raysSpeed={0.7} lightSpread={0.9} rayLength={2.2} haze={0.15} intensity={0.9} followMouse mouseInfluence={0.18} maxDevicePixelRatio={mobile ? 1 : 1.5} /></div>
        <div className="hero-in">
          <p className="kicker"><ShinyText text="دار مجوهرات · الرياض" color="#9c8c63" shineColor="#fff2c7" speed={3.5} /></p>
          <h1 aria-label="قطعة وحدة، تُصاغ لك">
            <SplitText text="قطعة وحدة" tag="span" splitType="words" effect="blur" delay={140} duration={1.5} textAlign="center" />
            <SplitText text="تُصاغ لك" tag="span" splitType="words" effect="blur" delay={420} duration={1.5} textAlign="center" className="g" />
          </h1>
          <p className="lede">نصوغ كل خاتم بالطلب. اختاري المعدن والحجر، وشوفيه قدامك قبل ما نبدأ.</p>
          <SpecularButton size="lg" radius={99} tint="#d8b46a" tintOpacity={0.12} textColor="#f2ecdf" lineColor="#ffe6a8" onClick={() => go('#design')}>صمّمي خاتمك</SpecularButton>
        </div>
      </Sec>

      <Sec k="detail" id="detail" start="top top" end="bottom bottom" className="detail" onProgress={onDetail}>
        <div className="detail-in">
          {DETAILS.map((d, i) => <article className={'d d' + i} key={d.t}><span>{['٠١', '٠٢', '٠٣'][i]}</span><h2>{d.t}</h2><p>{d.d}</p></article>)}
        </div>
      </Sec>

      <Sec k="design" id="design" className="design">
        <div className="design-in">
          <div className="hit" onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} aria-hidden="true"><span>↔ اسحبي لتدوير الخاتم</span></div>
          <BorderGlow backgroundColor="#0c1f19" glowColor="45 80 70" colors={['#d8b46a', '#5cffc0', '#fff2c7']} borderRadius={28} glowRadius={36} className="panel-glow">
            <div className="panel">
              <p className="eyebrow">صمّميه</p>
              <h2>خاتمك، <GradientText colors={['#d8b46a', '#fff2c7', '#d8b46a']} animationSpeed={5}>على ذوقك</GradientText></h2>
              <fieldset><legend>المعدن</legend>
                <div className="sw">{METALS.map((m, i) => <button key={m.id} className={cfg.metal === i ? 'on' : ''} aria-pressed={cfg.metal === i} onClick={() => set('metal', i)}><i style={{background: `linear-gradient(135deg,#fff,${m.c} 40%,${m.c})`}} />{m.n}</button>)}</div>
              </fieldset>
              <fieldset><legend>الحجر</legend>
                <div className="sw">{GEMS.map((g, i) => <button key={g.id} className={cfg.gem === i ? 'on' : ''} aria-pressed={cfg.gem === i} onClick={() => set('gem', i)}><i className="gem" style={{background: `conic-gradient(from 20deg,#fff,${g.c},${g.e},${g.c},#fff)`}} />{g.n}</button>)}</div>
              </fieldset>
              <label className="eng"><span>نقش داخل الخاتم (اختياري)</span><input value={name} maxLength={14} onChange={(e) => setName(e.target.value)} placeholder="اسم أو تاريخ" /></label>
              <div className="sum">
                <div><small>السعر التقديري</small><strong>{ar(price)} <em>ر.س</em></strong></div>
                <button className="gold" onClick={() => demoSend('طلب التصميم')}>اطلبي هذا التصميم</button>
              </div>
            </div>
          </BorderGlow>
        </div>
      </Sec>

      <section className="pieces" id="pieces">
        <p className="eyebrow">القطع</p>
        <h2>من مشغلنا</h2>
        <div className="car"><DepthCarousel items={PIECES.map(([f, t]) => ({image: `/demos/jewelry/img/${f}.webp`, alt: t}))} cardWidth={mobile ? 230 : 320} cardHeight={mobile ? 300 : 410} radius={20} tint="#08130f" depth={mobile ? 140 : 240} spread={mobile ? 60 : 96} tilt={20} autoplay autoplayDelay={3600} /></div>
      </section>

      <Sec k="book" id="book" className="book">
        <div className="book-in">
          <h2>نقيس إصبعك، ونبدأ</h2>
          <p>الموعد نص ساعة في المشغل. نجهّز لك القياس والتصميم النهائي، والصياغة تاخذ ٣ أسابيع.</p>
          <SpecularButton size="lg" radius={99} tint="#d8b46a" tintOpacity={0.14} textColor="#f2ecdf" lineColor="#ffe6a8" onClick={() => demoSend('الحجز')}>احجزي موعد قياس</SpecularButton>
        </div>
        <footer><span>ثريّا — مجوهرات</span><span>الرياض، طريق التخصصي</span><span>بالموعد فقط</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
