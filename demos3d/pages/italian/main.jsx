// لومي — أوستيريا إيطالية. Concept: you watch your pizza being made.
// Scroll takes a Margherita from raw dough to the oven and back; the page itself heats up while it bakes. At the end you take a slice with your hand.
import {useRef, useState, useEffect} from 'react';
import {Experience, Sec, S, mobile, go, bell, clamp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, toast, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import Counter from '@/bits/Counter.jsx';
import FlowingMenu from '@/bits/FlowingMenu.jsx';
import Stepper, {Step} from '@/bits/Stepper.jsx';
import CircularText from '@/bits/CircularText.jsx';
import {STEPS, MENU, DAYS, TIMES, SEATS} from './data.js';
import './style.css';

S.taken = new Set(); S.hover = -1;

function App() {
  const [temp, setTemp] = useState(20), [taken, setTaken] = useState(0), [act, setAct] = useState(undefined), [bk, setBk] = useState({seats: 2, day: 0, time: 1});
  useEffect(() => { S.onTake = (i) => { if (S.taken.has(i)) return; S.taken.add(i); setTaken(S.taken.size); toast(S.taken.size === 8 ? 'خلصتي البيتزا كلها! بالعافية.' : 'بالعافية!'); }; }, []);
  const reset = () => { S.taken.clear(); setTaken(0); };
  const onMake = (p, el) => {
    el.querySelectorAll('.st').forEach((d, i) => { const [a, b] = STEPS[i].w, v = i === 4 ? clamp((p - a) / 0.04, 0, 1) : bell(a, b, p, 0.22) || (i === 0 && p < 0.03 ? 1 : 0); d.style.opacity = v; d.style.transform = `translate3d(0,${(1 - v) * 26}px,0)`; d.style.pointerEvents = v > 0.5 ? 'auto' : 'none'; });
    el.querySelectorAll('.dots i').forEach((d, i) => d.classList.toggle('on', p >= STEPS[i].w[0]));
    const heat = clamp((p - 0.5) / 0.08, 0, 1) * (1 - clamp((p - 0.84) / 0.08, 0, 1)), de = document.documentElement;
    de.style.setProperty('--heat', heat.toFixed(3)); de.classList.toggle('hot', heat > 0.5);
    const t = Math.round((20 + clamp((p - 0.56) / 0.24, 0, 1) * 465) / 5) * 5; setTemp((x) => (x === t ? x : t));
  };
  const onMenu = (p) => { if (mobile) { const i = clamp(Math.floor((p - 0.22) / 0.56 * MENU.length), 0, MENU.length - 1); setAct((x) => (x === i ? x : i)); } };
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}}>
      <header className="nav">
        <a className="brand" href="#top" dir="ltr">Lumi<small>لومي</small></a>
        <nav><a href="#make">كيف نسوّيها</a><a href="#menu">المنيو</a><a href="#reserve">الحجز</a></nav>
        <button className="pill" onClick={() => go('#reserve')}>احجزي طاولة</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <span className="word" aria-hidden="true" dir="ltr">Lumi</span>
        <div className="hero-in">
          <p className="kicker">أوستيريا إيطالية · جدة</p>
          <h1 aria-label="عجينة ٤٨ ساعة، ونار حطب">
            <SplitText text="عجينة ٤٨ ساعة،" tag="span" splitType="words" delay={120} duration={1.3} textAlign="start" />
            <SplitText text="ونار حطب" tag="span" splitType="words" delay={380} duration={1.3} textAlign="start" className="r" />
          </h1>
          <p className="lede">بيتزا نابوليتانا وباستا تنعجن كل صباح. كمّلي تمرير وشوفي المارغريتا تنسوّى قدامك، من العجينة لين الطاولة.</p>
          <div className="cta">
            <Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#make')}>شوفي كيف نسوّيها</button></Magnet>
            <button className="link" onClick={() => go('#menu')}>المنيو</button>
          </div>
        </div>
        <div className="stamp" aria-hidden="true"><CircularText text="LUMI OSTERIA ✦ FORNO A LEGNA ✦ " spinDuration={26} onHover="speedUp" size={164} fontSize={15} fontWeight={500} color="#1f3d2b"><b>٤٨<small>ساعة</small></b></CircularText></div>
      </Sec>

      <Sec k="make" id="make" pin len={mobile ? 4 : 4.6} className="make" onProgress={onMake}>
        <div className="make-in">
          <div className="steps">
            {STEPS.map((s, i) => (
              <article className={'st st' + i} key={s.t}>
                <span className="n">{ar(i + 1)}<em>/ {ar(STEPS.length)}</em></span>
                <h2>{s.t}</h2>
                <p>{s.d}</p>
                {i === 3 && <div className="temp"><Counter value={temp} locale="ar-SA" fontSize={mobile ? 46 : 74} fontWeight={600} duration={0.4} /><b>°م</b><small>٩٠ ثانية بس</small></div>}
                {i === 4 && <button className="btn" onClick={() => go('#menu')}>شوفي باقي المنيو</button>}
              </article>
            ))}
          </div>
          <div className="dots" aria-hidden="true">{STEPS.map((s) => <i key={s.t} />)}</div>
        </div>
      </Sec>

      <Sec k="menu" id="menu" className="menu" onProgress={onMenu}>
        <div className="gingham" aria-hidden="true" />
        <div className="menu-head"><p className="eyebrow">المنيو</p><h2>ستة أطباق، ونسوّيها زين</h2><p>{mobile ? 'كمّلي تمرير وتطلع لك صورة كل طبق.' : 'مرّي على اسم الطبق وتطلع لك صورته.'}</p></div>
        <div className="flow">
          <FlowingMenu items={MENU.map(([f, t, p]) => ({text: t, meta: `${ar(p)} ر.س`, marquee: `${t} · ${ar(p)} ر.س`, image: `/demos/italian/img/${f}-s.webp`}))}
            textColor="#f3ead8" bgColor="transparent" marqueeBgColor="#f3ead8" marqueeTextColor="#1f3d2b" borderColor="rgba(243,234,216,.2)" speed={50} direction="right" activeIndex={mobile ? act : undefined} onItemClick={(_, i) => mobile && setAct(i)} ariaLabel="المنيو" />
        </div>
        <p className="note">الأسعار شاملة الضريبة. عندنا عجينة بدون غلوتين بالطلب.</p>
      </Sec>

      <Sec k="reserve" id="reserve" className="reserve">
        <div className="reserve-in">
          <div className="take">
            <p className="eyebrow">خذي قطعة</p>
            <h2>{taken ? `أخذتي ${ar(taken)} من ٨` : (mobile ? 'اضغطي على أي قطعة' : 'مدّي يدك وخذي قطعة')}</h2>
            {taken > 0 && <button className="link" onClick={reset}>رجّعي البيتزا كاملة</button>}
          </div>
          <Stepper theme="light" accentColor="#c8321f" radius={18} width={430} backButtonText="رجوع" nextButtonText="التالي" completeButtonText="أكّدي الحجز" onFinalStepCompleted={() => demoSend('الحجز')}
            completedContent={<div className="done"><h3>Grazie!</h3><p>هذا نموذج عرض، فالحجز ما انرسل. في موقعك الحقيقي يوصلك الطلب على الواتساب مباشرة.</p></div>}>
            <Step title="كم شخص؟"><p className="q">الطاولة لكم شخص؟</p><div className="chips">{SEATS.map((n) => <button key={n} className={bk.seats === n ? 'on' : ''} aria-pressed={bk.seats === n} onClick={() => setBk({...bk, seats: n})}>{ar(n)}</button>)}</div></Step>
            <Step title="أي يوم؟"><p className="q">أي يوم يناسبكم؟</p><div className="chips">{DAYS.map((d, i) => <button key={d} className={bk.day === i ? 'on' : ''} aria-pressed={bk.day === i} onClick={() => setBk({...bk, day: i})}>{d}</button>)}</div></Step>
            <Step title="الوقت"><p className="q">وأي ساعة؟</p><div className="chips">{TIMES.map((t, i) => <button key={t} className={bk.time === i ? 'on' : ''} aria-pressed={bk.time === i} onClick={() => setBk({...bk, time: i})}>{t}</button>)}</div><p className="sum">طاولة لـ{ar(bk.seats)} · {DAYS[bk.day]} · {TIMES[bk.time]}</p></Step>
          </Stepper>
        </div>
        <footer><span dir="ltr">Lumi Osteria</span><span>جدة، حي الروضة</span><span>يومياً ١ م – ١٢ ص</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
