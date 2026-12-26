// بَسمة — عيادة أسنان. Concept: try the result before you book.
// One 3D set of teeth carries the whole page: it goes crooked, straightens under a clear aligner with scroll, then takes the whitening shade you tap.
import {useState, useRef} from 'react';
import {Experience, Sec, S, mobile, go, clamp, bell, ss, lerp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import BlurText from '@/bits/BlurText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import Counter from '@/bits/Counter.jsx';
import SpotlightCard from '@/bits/SpotlightCard.jsx';
import BounceCards from '@/bits/BounceCards.jsx';
import StarBorder from '@/bits/StarBorder.jsx';
import {STEPS, SHADES, COLORS, SERVICES, DAYS, SLOTS} from './data.js';
import './style.css';

const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a, b, t) => { const A = hex(a), B = hex(b); return `rgb(${A.map((x, i) => Math.round(lerp(x, B[i], t))).join(',')})`; };
S.shade = 1 / 6;

function App() {
  const [month, setMonth] = useState(1), [sh, setSh] = useState(1), [day, setDay] = useState(1), [slot, setSlot] = useState(null), steps = useRef([]), bar = useRef();
  const onAlign = (p) => {
    steps.current.forEach((el, i) => { if (!el) return; const a = i / 4, o = i === 0 ? 1 - ss(0.2, 0.25, p) : i === 3 ? ss(0.75, 0.8, p) : bell(a, a + 0.25, p, 0.2); el.style.opacity = o; el.style.transform = `translateY(${(1 - o) * 18}px)`; el.style.pointerEvents = o > 0.5 ? 'auto' : 'none'; });
    const m = 1 + Math.round(clamp((p - 0.3) / 0.56, 0, 1) * 8); setMonth((x) => (x === m ? x : m)); if (bar.current) bar.current.style.transform = `scaleX(${clamp((p - 0.3) / 0.56, 0, 1)})`;
  };
  const onWhite = (p) => { const d = ss(0.18, 0.36, p) * (1 - ss(0.74, 0.92, p)), de = document.documentElement; de.style.setProperty('--bg', mix('#f2f6f4', '#0c2b31', d)); de.classList.toggle('dark', d > 0.5); };
  const pick = (i) => { setSh(i); S.shade = i / (SHADES.length - 1); };
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}} shadows>
      <header className="nav">
        <a className="brand" href="#top">بَسمة<i /></a>
        <nav><a href="#align">التقويم الشفاف</a><a href="#white">التبييض</a><a href="#services">الخدمات</a></nav>
        <button className="pill" onClick={() => go('#book')}>احجزي موعد</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <p className="eyebrow">عيادات أسنان · الرياض، حي الملقا</p>
          <h1 aria-label="شوفي ابتسامتك قبل ما تحجزين">
            <BlurText text="شوفي ابتسامتك" animateBy="words" delay={120} direction="bottom" className="l1" />
            <BlurText text="قبل ما تحجزين" animateBy="words" delay={120} direction="bottom" className="l2" />
          </h1>
          <p className="lede">تقويم شفاف، تبييض، وعناية دورية. كمّلي تمرير وجرّبي بنفسك كيف تتصفّ الأسنان وكيف تتغيّر درجتها.</p>
          <div className="cta">
            <Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#align')}>جرّبي التقويم</button></Magnet>
            <button className="link" onClick={() => go('#white')}>أو درجات التبييض</button>
          </div>
        </div>
      </Sec>

      <Sec k="align" id="align" pin len={mobile ? 4 : 4.6} className="align" onProgress={onAlign}>
        <div className="align-in">
          <p className="eyebrow">التقويم الشفاف</p>
          <div className="steps">{STEPS.map((s, i) => <article key={s.t} className="st" ref={(el) => (steps.current[i] = el)}><span>{ar(i + 1)} / ٤</span><h2>{s.t}</h2><p>{s.d}</p></article>)}</div>
          <div className="month"><small>الشهر</small><Counter value={month} locale="ar-SA" fontSize={mobile ? 44 : 72} fontWeight={800} duration={0.4} /><i><u ref={bar} /></i></div>
        </div>
      </Sec>

      <Sec k="white" id="white" className="white" onProgress={onWhite}>
        <div className="white-in">
          <p className="eyebrow">التبييض</p>
          <h2>اختاري الدرجة<br />وشوفيها على الأسنان</h2>
          <div className="scale" role="radiogroup" aria-label="درجة لون الأسنان">
            {SHADES.map((s, i) => <button key={s} role="radio" aria-checked={sh === i} className={sh === i ? 'on' : ''} onClick={() => pick(i)}><i style={{background: COLORS[i]}} /><b dir="ltr">{s}</b></button>)}
          </div>
          <div className="gain">{sh > 1 && <Counter value={sh - 1} locale="ar-SA" fontSize={mobile ? 40 : 56} fontWeight={800} duration={0.4} />}<p>{sh > 1 ? 'درجات أفتح من البداية' : sh === 1 ? 'هذي درجة البداية في المثال' : 'أغمق من البداية'}</p></div>
          <p className="fine">جلسة وحدة بالعيادة، حوالي ساعة. الدرجة اللي توصلين لها يحددها الطبيب بعد الفحص، وما نوعد بدرجة قبل ما نشوف أسنانك.</p>
        </div>
      </Sec>

      <section className="services" id="services">
        <div className="sv-h"><p className="eyebrow">الخدمات</p><h2>كل اللي تحتاجه أسنانك، في مكان واحد</h2></div>
        <div className="grid">{SERVICES.map((s) => (
          <SpotlightCard key={s.t} theme="light" spotlightColor="rgba(25,179,148,.35)" className="card" style={{padding: 0, borderRadius: 26}}>
            <img src={`/demos/dental/img/${s.f}-s.webp`} alt="" loading="lazy" /><div><h3>{s.t}</h3><p>{s.d}</p><b>{s.p}</b></div>
          </SpotlightCard>))}
        </div>
        <div className="clinic">
          <BounceCards images={['clinic', 'chair', 'care', 'xray', 'aligner'].map((f) => `/demos/dental/img/${f}-s.webp`)} containerWidth={mobile ? 340 : 760} containerHeight={mobile ? 190 : 300} cardSize={mobile ? 120 : 220} spread={mobile ? 52 : 120} rotation={7} arc={18} radius={mobile ? 18 : 30} borderColor="#fff" borderWidth={mobile ? 3 : 5} pushDistance={mobile ? 60 : 150} />
          <p>العيادة من جوّا. مرّي على الصور.</p>
        </div>
      </section>

      <Sec k="book" id="book" className="book">
        <div className="book-in">
          <p className="eyebrow">الحجز</p>
          <h2>اختاري يوم ووقت</h2>
          <div className="days" role="radiogroup" aria-label="اليوم">{DAYS.map((d, i) => <button key={d} role="radio" aria-checked={day === i} className={day === i ? 'on' : ''} onClick={() => { setDay(i); setSlot(null); }}>{d}</button>)}</div>
          <div className="slots" role="radiogroup" aria-label="الوقت">{SLOTS.map((s, i) => { const off = (i + day * 2) % 5 === 0; return <button key={s} role="radio" aria-checked={slot === i} disabled={off} className={slot === i ? 'on' : ''} onClick={() => setSlot(i)}>{s}{off && <small>محجوز</small>}</button>; })}</div>
          <StarBorder as="button" className="go" color="#19b394" duration={5} thickness={2} radius={99} theme="light" backgroundColor="#10353b" textColor="#fff" onClick={() => (slot === null ? document.querySelector('.slots').classList.add('nudge') : demoSend('الحجز'))}>{slot === null ? 'اختاري وقت أول' : `أكّدي ${DAYS[day]} ${SLOTS[slot]}`}</StarBorder>
        </div>
        <footer><span>بَسمة — عيادات الأسنان</span><span>السبت – الخميس، ٩ ص – ٩ م</span><span>الرياض، حي الملقا</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
