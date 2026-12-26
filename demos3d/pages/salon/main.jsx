// مَيْس — صالون نسائي. Concept: the vanity tray is the menu.
// Five tools on a marble tray; scroll turns the tray and the tool in front opens (lipstick twists up, scissors snip…). Your colour choice tints the tools and the page.
import {useState, useRef, useEffect} from 'react';
import {Experience, Sec, S, mobile, go, clamp, bell, ss} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import RotatingText from '@/bits/RotatingText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import Counter from '@/bits/Counter.jsx';
import GooeyNav from '@/bits/GooeyNav.jsx';
import CurvedLoop from '@/bits/CurvedLoop.jsx';
import DepthCarousel from '@/bits/DepthCarousel.jsx';
import {SVC, TINTS, PHOTOS} from './data.js';
import './style.css';

S.svcF = 0; S.tint = TINTS[0][1];
const toSvc = (i) => { const e = document.querySelector('#svc'), sp = e.closest('.pin-spacer') || e, r = sp.getBoundingClientRect(); S.lenis?.scrollTo(scrollY + r.top + (r.height - innerHeight) * (i / (SVC.length - 1)), {duration: 1.1}); };

function App() {
  const [cur, setCur] = useState(0), [tint, setTint] = useState(0), [pick, setPick] = useState([0, 2]), arts = useRef([]);
  const onSvc = (p) => {
    const f = p * (SVC.length - 1); S.svcF = f; const i = Math.round(f); setCur((x) => (x === i ? x : i));
    arts.current.forEach((el, k) => { if (!el) return; const o = clamp(1 - Math.abs(f - k) * 2.2, 0, 1); el.style.opacity = o; el.style.transform = `translateY(${(k - f) * 26}px)`; el.style.pointerEvents = o > 0.5 ? 'auto' : 'none'; });
  };
  useEffect(() => { S.onTool = (i) => toSvc(i); onSvc(0); }, []);
  const setT = (i) => { setTint(i); S.tint = TINTS[i][1]; document.documentElement.style.setProperty('--tint', TINTS[i][1]); };
  const toggle = (i) => setPick((p) => (p.includes(i) ? p.filter((x) => x !== i) : [...p, i]));
  const total = pick.reduce((a, i) => a + SVC[i].p, 0), mins = pick.reduce((a, i) => a + SVC[i].m, 0);
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}} shadows>
      <header className="nav">
        <a className="brand" href="#top">مَيْس</a>
        <nav><a href="#svc">الخدمات</a><a href="#tint">لون الموسم</a><a href="#visit">رتّبي زيارتك</a></nav>
        <button className="pill" onClick={() => go('#visit')}>احجزي</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <p className="eyebrow">صالون نسائي · جدة، حي الروضة</p>
          <h1 aria-label="تعالي مثل ما أنتِ، واطلعي مثل ما تحبين">
            <SplitText text="تعالي مثل ما أنتِ،" tag="span" splitType="words" delay={110} duration={1.1} textAlign="start" />
            <SplitText text="واطلعي مثل ما تحبين" tag="span" splitType="words" delay={380} duration={1.1} textAlign="start" className="t" />
          </h1>
          <p className="lede">اليوم دور <RotatingText texts={SVC.map((s) => s.k)} splitBy="words" rotationInterval={2400} mainClassName="rot" animatePresenceMode="popLayout" transition={{type: "tween", duration: 0.35, ease: "easeOut"}} />. كل أداة على الطاولة تفتح لك خدمتها، {mobile ? 'كمّلي تمرير أو اضغطي عليها.' : 'لفّيها بالتمرير أو اضغطي عليها.'}</p>
          <div className="cta"><Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#svc')}>لفّي الطاولة</button></Magnet></div>
        </div>
      </Sec>

      <Sec k="svc" id="svc" pin len={mobile ? 4.4 : 5} className="svc" onProgress={onSvc}>
        <div className="svc-in">
          <div className="tabs" dir="rtl"><GooeyNav items={SVC.map((s) => ({label: s.k, href: '#'}))} activeIndex={cur} onChange={(i) => toSvc(i)} theme="light" color={TINTS[tint][1]} activeTextColor="#ffffff" size={mobile ? 'sm' : 'md'} frame={false} particleCount={10} /></div>
          <div className="arts">{SVC.map((s, i) => (
            <article key={s.t} ref={(el) => (arts.current[i] = el)}>
              <span>{ar(i + 1)} — {ar(SVC.length)}</span><h2>{s.t}</h2><p>{s.d}</p>
              <div className="meta"><b>من {ar(s.p)} ر.س</b><i>{ar(s.m)} دقيقة تقريباً</i></div>
            </article>))}
          </div>
        </div>
      </Sec>

      <Sec k="tint" id="tint" className="tint">
        <div className="tint-in">
          <p className="eyebrow">لون الموسم</p>
          <h2>اختاري لونك،<br />والطاولة تتلوّن معك</h2>
          <div className="sw" role="radiogroup" aria-label="اللون">{TINTS.map(([n, c], i) => <button key={n} role="radio" aria-checked={tint === i} className={tint === i ? 'on' : ''} onClick={() => setT(i)}><i style={{background: c}} /><span>{n}</span></button>)}</div>
          <p className="fine">نفس الدرجة متوفرة أحمر شفاه وطلاء أظافر. جرّبيها عندنا قبل ما تعتمدينها.</p>
        </div>
      </Sec>

      <section className="gal" id="gal">
        <div className="loop" dir="ltr" aria-hidden="true"><CurvedLoop marqueeText="MAYS ✦ HAIR ✦ MAKEUP ✦ NAILS ✦ SKIN ✦ LASHES ✦ " speed={1.2} curveAmount={mobile ? 90 : 220} fontSize={mobile ? 46 : 84} fontWeight={400} interactive color="currentColor" /></div>
        <DepthCarousel items={PHOTOS.map((f) => ({image: `/demos/salon/img/${f}.webp`, alt: ''}))} cardWidth={mobile ? 210 : 320} cardHeight={mobile ? 280 : 420} radius={mobile ? 110 : 160} tint="#2b1524" depth={mobile ? 120 : 220} spread={mobile ? 52 : 90} tilt={18} visibleCards={3} showControls showIndicators={false} />
      </section>

      <Sec k="visit" id="visit" className="visit">
        <div className="visit-in">
          <p className="eyebrow">رتّبي زيارتك</p>
          <h2>وش تبين اليوم؟</h2>
          <div className="pick">{SVC.map((s, i) => <button key={s.t} aria-pressed={pick.includes(i)} className={pick.includes(i) ? 'on' : ''} onClick={() => toggle(i)}><b>{s.t}</b><small>{ar(s.m)} د · من {ar(s.p)}</small></button>)}</div>
          <div className="sum">
            <div><small>الوقت التقريبي</small><span><Counter value={mins} locale="ar-SA" fontSize={mobile ? 30 : 40} fontWeight={700} duration={0.45} /><em>دقيقة</em></span></div>
            <div><small>يبدأ من</small><span><Counter value={total} locale="ar-SA" fontSize={mobile ? 30 : 40} fontWeight={700} duration={0.45} /><em>ر.س</em></span></div>
          </div>
          <Magnet padding={70} magnetStrength={2.5}><button className="btn" disabled={!pick.length} onClick={() => demoSend('الحجز')}>{pick.length ? 'اطلبي موعد' : 'اختاري خدمة أول'}</button></Magnet>
        </div>
        <footer><span>مَيْس — صالون نسائي</span><span>يومياً ١٠ ص – ١٠ م، الجمعة ٤ م – ١١ م</span><span>جدة، حي الروضة</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
