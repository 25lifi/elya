// نَسَق — حلول تقنية. Concept: see inside the system.
// One slab that scroll pulls apart into its four layers (interface, logic, data, infrastructure) with live data pulses; pick your project's modules and the layers they touch light up.
import {useState, useRef, useEffect} from 'react';
import {Experience, Sec, S, mobile, go, clamp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import ScrollReveal from '@/bits/ScrollReveal.jsx';
import Magnet from '@/bits/Magnet.jsx';
import Counter from '@/bits/Counter.jsx';
import BorderGlow from '@/bits/BorderGlow.jsx';
import TargetCursor from '@/bits/TargetCursor.jsx';
import {LAYERS, MODS, WORK} from './data.js';
import './style.css';

const toLayer = (i) => { const e = document.querySelector('#stack'), sp = e.closest('.pin-spacer') || e, r = sp.getBoundingClientRect(); S.lenis?.scrollTo(scrollY + r.top + (r.height - innerHeight) * ((i + 0.5) / 4), {duration: 1.2}); };

function App() {
  const [cur, setCur] = useState(0), [on, setOn] = useState([0, 2]), arts = useRef([]), bar = useRef();
  const onStack = (p) => {
    const f = p * 4, i = clamp(Math.floor(f), 0, 3); setCur((x) => (x === i ? x : i));
    arts.current.forEach((el, k) => { if (!el) return; const o = (k === 0 && f < 0.5) || (k === 3 && f > 3.5) ? 1 : clamp(1 - Math.abs(f - 0.5 - k) * 2.4 + 0.35, 0, 1); el.style.opacity = o; el.style.transform = `translateY(${clamp(k + 0.5 - f, k === 3 ? 0 : -9, k === 0 ? 0 : 9) * 34}px)`; el.style.pointerEvents = o > 0.6 ? 'auto' : 'none'; });
    if (bar.current) bar.current.style.transform = `scaleY(${p})`;
  };
  const lit = (list) => { const l = [false, false, false, false]; list.forEach((m) => MODS[m].l.forEach((x) => (l[x] = true))); S.lit = l; return l; };
  const toggle = (i) => setOn((p) => { const n = p.includes(i) ? p.filter((x) => x !== i) : [...p, i]; lit(n); return n; });
  useEffect(() => { S.onLayer = toLayer; lit(on); onStack(0); }, []);
  const weeks = on.length ? 2 + on.reduce((a, i) => a + MODS[i].w, 0) : 0, L = lit(on);
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}} shadows>
      {!mobile && <TargetCursor targetSelector=".cursor-target" cursorColor="#2337ff" cursorColorOnTarget="#2337ff" spinDuration={6} size={30} cornerSize={9} thickness={2} blendMode="normal" showLabel={false} hideDefaultCursor={false} />}
      <header className="nav">
        <a className="brand cursor-target" href="#top">نَسَق<i /></a>
        <nav><a className="cursor-target" href="#stack">داخل النظام</a><a className="cursor-target" href="#work">وش نبني</a><a className="cursor-target" href="#scope">حجم مشروعك</a></nav>
        <button className="pill cursor-target" onClick={() => go('#scope')}>ابدئي مشروعك</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <p className="tag" dir="ltr">SYSTEMS FOR BUSINESS — RIYADH</p>
          <h1 aria-label="نظام واحد يمشّي شغلك كله">
            <SplitText text="نظام واحد" tag="span" splitType="words" delay={110} duration={1} textAlign="start" />
            <SplitText text="يمشّي شغلك كله" tag="span" splitType="words" delay={320} duration={1} textAlign="start" className="b" />
          </h1>
          <p className="lede">نبني أنظمة وتطبيقات للشركات. اللي على اليسار نظام كامل مضغوط في لوح واحد، كمّلي تمرير ونفتحه لك طبقة طبقة.</p>
          <div className="cta"><Magnet padding={60} magnetStrength={3}><button className="btn cursor-target" onClick={() => go('#stack')}>افتحي النظام</button></Magnet><span className="hint" dir="ltr">04 LAYERS · 01 SYSTEM</span></div>
        </div>
      </Sec>

      <Sec k="stack" id="stack" pin len={mobile ? 4.4 : 5} className="stack" onProgress={onStack}>
        <div className="stack-in">
          <ol className="idx" dir="ltr">{LAYERS.map((l, i) => <li key={l.k} className={(i === cur ? 'on ' : '') + 'cursor-target'} onClick={() => toLayer(i)}><b>0{i + 1}</b>{l.k}</li>)}<i><u ref={bar} /></i></ol>
          <div className="arts">{LAYERS.map((l, i) => <article key={l.k} ref={(el) => (arts.current[i] = el)}><span>الطبقة {ar(i + 1)} من ٤</span><h2>{l.t}</h2><p>{l.d}</p></article>)}</div>
        </div>
      </Sec>

      <section className="work" id="work">
        <div className="say"><ScrollReveal baseOpacity={0.12} enableBlur={false} baseRotation={0} containerClassName="sr" textClassName="sr-t">ما نبيع برنامج جاهز ونطلب منك تتأقلمين معه. نجلس معك، نفهم شغلك يوم بيوم، ونبني النظام عليه.</ScrollReveal></div>
        <div className="cards">{WORK.map(([f, t, d]) => (
          <BorderGlow key={t} glowColor="233 100 60" backgroundColor="#ffffff" borderRadius={14} glowRadius={30} glowIntensity={1} colors={['#2337ff', '#7d8bff', '#2337ff']} fillOpacity={0.12} className="card cursor-target">
            <img src={`/demos/tech/img/${f}-s.webp`} alt="" loading="lazy" /><div><h3>{t}</h3><p>{d}</p></div>
          </BorderGlow>))}
        </div>
      </section>

      <Sec k="scope" id="scope" className="scope">
        <div className="scope-in">
          <p className="tag" dir="ltr">SCOPE / ESTIMATE</p>
          <h2>وش يحتاج مشروعك؟</h2>
          <div className="mods">{MODS.map((m, i) => <button key={m.t} aria-pressed={on.includes(i)} className={(on.includes(i) ? 'on ' : '') + 'cursor-target'} onClick={() => toggle(i)}><i />{m.t}</button>)}</div>
          <div className="est">
            <div><small>مدة تقريبية</small><span>{weeks ? <><Counter value={weeks} locale="ar-SA" fontSize={mobile ? 44 : 64} fontWeight={700} duration={0.5} /><em>أسبوع</em></> : <i>اختاري مكوّن واحد على الأقل</i>}</span></div>
            <ul dir="ltr">{LAYERS.map((l, i) => <li key={l.k} className={L[i] ? 'on' : ''}>{l.k}</li>)}</ul>
          </div>
          <p className="fine">الطبقات اللي تضيء في النموذج هي اللي يلمسها مشروعك. المدة تقدير أولي، والعرض النهائي بعد جلسة فهم المتطلبات.</p>
          <Magnet padding={70} magnetStrength={2.5}><button className="btn cursor-target" disabled={!weeks} onClick={() => demoSend('طلب الجلسة')}>احجزي جلسة فهم المتطلبات</button></Magnet>
        </div>
        <footer><span>نَسَق — حلول تقنية للأعمال</span><span>الرياض، طريق الملك عبدالله</span><span>الأحد – الخميس ٩ ص – ٥ م</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
