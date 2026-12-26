// رحّال — رحلات. Concept: you don't browse the trips, you fly to them.
// Scroll is the flight: the camera travels a route through the sky from postcard to postcard behind a paper plane, and the sky moves from dawn to night.
import {useState, useRef, useEffect} from 'react';
import {Experience, Sec, S, mobile, go, clamp, lerp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import BlurText from '@/bits/BlurText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import Counter from '@/bits/Counter.jsx';
import TiltedCard from '@/bits/TiltedCard.jsx';
import ShinyText from '@/bits/ShinyText.jsx';
import {DEST, STEPS} from './data.js';
import './style.css';

const N = DEST.length, hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a, b, t) => { const A = hex(a), B = hex(b); return `rgb(${A.map((x, i) => Math.round(lerp(x, B[i], t))).join(',')})`; };
const sky = (f) => { const i = clamp(Math.floor(f), 0, N - 2), t = clamp(f - i, 0, 1), s = t * t * (3 - 2 * t), de = document.documentElement; de.style.setProperty('--sky-a', mix(DEST[i].sky[0], DEST[i + 1].sky[0], s)); de.style.setProperty('--sky-b', mix(DEST[i].sky[1], DEST[i + 1].sky[1], s)); de.classList.toggle('night', f > N - 1.5); };
const toStop = (i) => { const e = document.querySelector('#fly'), sp = e.closest('.pin-spacer') || e, r = sp.getBoundingClientRect(); S.lenis?.scrollTo(scrollY + r.top + (r.height - innerHeight) * (i / (N - 1)), {duration: 1.6}); };

function App() {
  const [cur, setCur] = useState(0), [pick, setPick] = useState(0), [ppl, setPpl] = useState(2), arts = useRef([]), dot = useRef();
  const onFly = (p) => {
    const f = p * (N - 1), i = Math.round(f); setCur((x) => (x === i ? x : i)); sky(f);
    arts.current.forEach((el, k) => { if (!el) return; const o = clamp(1 - Math.abs(f - k) * 2.6, 0, 1); el.style.opacity = o; el.style.transform = `translateY(${(k - f) * 40}px)`; el.style.pointerEvents = o > 0.6 ? 'auto' : 'none'; });
    if (dot.current) dot.current.style.insetInlineStart = `${p * 100}%`;
  };
  const add = (i) => { setPick(i); go('#plan'); };
  useEffect(() => { S.onPick = (i) => toStop(i); onFly(0); }, []);
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.5], fov: 45, near: 0.1, far: 90}}>
      <header className="nav">
        <a className="brand" href="#top">رحّال</a>
        <nav><a href="#fly">الوجهات</a><a href="#how">كيف نرتّبها</a><a href="#plan">خطّطي رحلتك</a></nav>
        <button className="pill" onClick={() => go('#plan')}>خطّطي رحلتك</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <p className="eyebrow">رحلات جاهزة من السعودية</p>
          <h1 aria-label="وين ودّك تروحين؟"><BlurText text="وين ودّك" animateBy="words" delay={130} direction="bottom" /><BlurText text="تروحين؟" animateBy="words" delay={130} direction="bottom" className="l2" /></h1>
          <p className="lede">خمس وجهات، وكل شي مرتّب من الباب للباب. كمّلي تمرير وطيري عليها وحدة وحدة، واللي تعجبك أضيفيها لرحلتك.</p>
          <div className="cta"><Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => toStop(0)}>يلّا نطير</button></Magnet><span className="hint">{mobile ? 'التمرير هو الطيران' : 'التمرير هو الطيران، والماوس يوجّه الطيارة'}</span></div>
        </div>
      </Sec>

      <Sec k="fly" id="fly" pin len={mobile ? 5.5 : 6.5} className="fly" onProgress={onFly}>
        <div className="fly-in">
          <div className="arts">{DEST.map((d, i) => (
            <article key={d.t} ref={(el) => (arts.current[i] = el)}>
              <span dir="ltr">{String(i + 1).padStart(2, '0')} / {String(N).padStart(2, '0')}</span><h2>{d.t}</h2><p>{d.d}</p>
              <div className="meta"><b>{ar(d.n)} ليالي</b><b>من {ar(d.p)} ر.س <i>للشخص</i></b></div>
              <button className="add" onClick={() => add(i)}>أضيفيها لرحلتي <i>←</i></button>
            </article>))}
          </div>
          <div className="route" aria-hidden="true"><i ref={dot}>✈</i>{DEST.map((d, i) => <button key={d.t} tabIndex={-1} className={i <= cur ? 'on' : ''} style={{insetInlineStart: `${(i / (N - 1)) * 100}%`}} onClick={() => toStop(i)}><span>{d.k}</span></button>)}</div>
        </div>
      </Sec>

      <section className="how" id="how">
        <div className="how-t"><p className="eyebrow">كيف نرتّبها</p><h2>ثلاث خطوات،<br />والباقي علينا</h2>
          <ol>{STEPS.map(([t, d], i) => <li key={t}><b>{ar(i + 1)}</b><div><h3>{t}</h3><p>{d}</p></div></li>)}</ol>
        </div>
        <div className="how-p">
          <TiltedCard imageSrc="/demos/travel/img/map-s.webp" altText="خريطة وتخطيط رحلة" containerHeight={mobile ? '210px' : '340px'} containerWidth={mobile ? '160px' : '260px'} imageHeight={mobile ? '210px' : '340px'} imageWidth={mobile ? '160px' : '260px'} rotateAmplitude={14} scaleOnHover={1.06} showTooltip={false} flipOnClick={false} radius={18} />
          <TiltedCard imageSrc="/demos/travel/img/road-s.webp" altText="طريق سفر" containerHeight={mobile ? '210px' : '340px'} containerWidth={mobile ? '160px' : '260px'} imageHeight={mobile ? '210px' : '340px'} imageWidth={mobile ? '160px' : '260px'} rotateAmplitude={14} scaleOnHover={1.06} showTooltip={false} flipOnClick={false} radius={18} />
        </div>
      </section>

      <Sec k="plan" id="plan" className="plan">
        <div className="plan-in">
          <p className="eyebrow">خطّطي رحلتك</p>
          <h2><ShinyText text="الوجهة، وكم شخص" speed={3} color="#f4efe6" shineColor="#ffd58a" /></h2>
          <div className="chips" role="radiogroup" aria-label="الوجهة">{DEST.map((d, i) => <button key={d.t} role="radio" aria-checked={pick === i} className={pick === i ? 'on' : ''} onClick={() => setPick(i)}>{d.k}</button>)}</div>
          <div className="ppl"><span>عدد المسافرين</span><div><button aria-label="أقل" onClick={() => setPpl(Math.max(1, ppl - 1))}>−</button><b>{ar(ppl)}</b><button aria-label="أكثر" onClick={() => setPpl(Math.min(8, ppl + 1))}>+</button></div></div>
          <div className="sum"><small>{ar(DEST[pick].n)} ليالي · يبدأ من</small><span><Counter value={DEST[pick].p * ppl} locale="ar-SA" fontSize={mobile ? 40 : 58} fontWeight={700} duration={0.5} /><em>ر.س</em></span></div>
          <p className="fine">يشمل السكن والمواصلات هناك والمرشدة. تذاكر الطيران تنضاف حسب مدينتك، والسعر النهائي يوصلك في عرض مكتوب.</p>
          <Magnet padding={70} magnetStrength={2.5}><button className="btn" onClick={() => demoSend('طلب العرض')}>اطلبي عرض الرحلة</button></Magnet>
        </div>
        <footer><span>رحّال — رحلات وسياحة</span><span>الرياض، طريق الأمير تركي</span><span>الأحد – الخميس ٩ ص – ٦ م</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
