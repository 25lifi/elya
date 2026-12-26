// نبض — نادي رياضي. Concept: the page has a heartbeat.
// A barbell you load by scrolling (16 weeks of progress) and lift with a tap; a live pulse line and BPM follow your scroll speed and reps.
import {useState, useRef, useEffect} from 'react';
import {Experience, Sec, S, mobile, go, clamp, bell, gsap} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import DecryptedText from '@/bits/DecryptedText.jsx';
import Counter from '@/bits/Counter.jsx';
import FlyingPosters from '@/bits/FlyingPosters.jsx';
import ElectricBorder from '@/bits/ElectricBorder.jsx';
import ClickSpark from '@/bits/ClickSpark.jsx';
import {STAGES, total, CLASSES, PLANS} from './data.js';
import './style.css';

S.reps = 0; const HR = {bpm: 68, beat: 0};

// the pulse: one canvas line across the page. It speeds up with your scroll and jumps on every rep.
function Pulse() {
  const ref = useRef();
  useEffect(() => {
    const c = ref.current, x = c.getContext('2d'); let w, h, ph = 0, pts = [], last = performance.now();
    const fit = () => { const d = Math.min(2, devicePixelRatio); w = c.width = c.offsetWidth * d; h = c.height = c.offsetHeight * d; pts = new Array(Math.ceil(w / 3)).fill(0); }; fit(); addEventListener('resize', fit);
    const wave = (p) => (p < 0.08 ? Math.sin((p / 0.08) * Math.PI) * 0.12 : p < 0.16 ? 0 : p < 0.19 ? -(p - 0.16) / 0.03 * 0.25 : p < 0.23 ? -0.25 + ((p - 0.19) / 0.04) * 1.25 : p < 0.27 ? 1 - ((p - 0.23) / 0.04) * 1.35 : p < 0.3 ? -0.35 + ((p - 0.27) / 0.03) * 0.35 : p < 0.46 ? Math.sin(((p - 0.3) / 0.16) * Math.PI) * 0.2 : 0);
    const tick = () => {
      const now = performance.now(), dt = Math.min(0.05, (now - last) / 1000); last = now;
      const target = 68 + Math.min(60, Math.abs(S.v) * 0.035) + HR.beat; HR.bpm += (target - HR.bpm) * (1 - Math.exp(-2.5 * dt)); HR.beat *= Math.exp(-0.22 * dt);
      const steps = Math.max(1, Math.round(dt * 60 * 2)); for (let i = 0; i < steps; i++) { ph = (ph + (HR.bpm / 60) * (dt / steps)) % 1; pts.push(wave(ph)); pts.shift(); }
      x.clearRect(0, 0, w, h); x.lineWidth = Math.max(2, w / 700); x.lineJoin = 'round'; x.strokeStyle = '#d4ff3a'; x.shadowColor = '#d4ff3a'; x.shadowBlur = 14; x.beginPath();
      for (let i = 0; i < pts.length; i++) { const px = i * 3, py = h * 0.62 - pts[i] * h * 0.5; i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke();
    };
    gsap.ticker.add(tick); return () => { gsap.ticker.remove(tick); removeEventListener('resize', fit); };
  }, []);
  return <canvas ref={ref} className="pulse" aria-hidden="true" />;
}

function App() {
  const [st, setSt] = useState(0), [reps, setReps] = useState(0), [bpm, setBpm] = useState(68), [yearly, setYearly] = useState(false), arts = useRef([]);
  const onLoad = (p) => {
    const f = p * STAGES.length, i = clamp(Math.floor(f), 0, STAGES.length - 1); setSt((x) => (x === i ? x : i));
    arts.current.forEach((el, k) => { if (!el) return; const a = k / STAGES.length, o = k === 0 ? 1 - clamp((p - 0.17) / 0.03, 0, 1) : k === STAGES.length - 1 ? clamp((p - a) / 0.03, 0, 1) : bell(a, a + 1 / STAGES.length, p, 0.16); el.style.opacity = o; el.style.transform = `translateX(${(1 - o) * -30}px)`; });
  };
  const rep = () => { S.reps += 1; setReps(S.reps); HR.beat = Math.min(70, HR.beat + 14); };
  useEffect(() => { S.onRep = rep; onLoad(0); const i = setInterval(() => setBpm(Math.round(HR.bpm)), 400); return () => clearInterval(i); }, []);
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}} shadows>
      <Pulse />
      <header className="nav">
        <a className="brand" href="#top">نبض</a>
        <nav><a href="#load">البرنامج</a><a href="#classes">الحصص</a><a href="#join">الاشتراك</a></nav>
        <button className="pill" onClick={() => go('#join')}>حصة تجربة</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <p className="tag" dir="ltr"><DecryptedText text="WOMEN ONLY · KHOBAR · 05:00 — 23:00" animateOn="view" sequential speed={24} /></p>
          <h1 aria-label="أقوى من أمس">
            <SplitText text="أقوى" tag="span" splitType="words" delay={90} duration={0.9} textAlign="start" />
            <SplitText text="من أمس" tag="span" splitType="words" delay={300} duration={0.9} textAlign="start" className="v" />
          </h1>
          <p className="lede">نادي نسائي في الخبر. برنامج قوة يزيد وزنك بالتدريج، ومدربة تتابعك أسبوع بأسبوع. كمّلي تمرير وشوفي ستة عشر أسبوع في دقيقة.</p>
          <div className="cta"><ClickSpark sparkColor="#d4ff3a" sparkCount={10} sparkRadius={26} style={{width: 'auto', height: 'auto', flex: 'none'}}><button className="btn" onClick={() => go('#load')}>ابدئي من الأسبوع ١</button></ClickSpark></div>
        </div>
        <div className="vitals" aria-live="off"><small>نبض الصفحة</small><span><Counter value={bpm} locale="ar-SA" fontSize={mobile ? 26 : 34} fontWeight={900} duration={0.3} /><em dir="ltr">BPM</em></span></div>
      </Sec>

      <Sec k="load" id="load" pin len={mobile ? 4.4 : 5} className="load" onProgress={onLoad}>
        <div className="load-in">
          <div className="kg"><span><Counter value={total(st)} locale="ar-SA" fontSize={mobile ? 62 : 120} fontWeight={900} duration={0.5} /><em>كجم</em></span></div>
          <div className="arts">{STAGES.map((s, i) => <article key={s.w} ref={(el) => (arts.current[i] = el)}><span>{s.w}</span><h2>{s.t}</h2><p>{s.d}</p></article>)}</div>
          <div className="lift">
            <ClickSpark sparkColor="#d4ff3a" sparkCount={12} sparkRadius={30} style={{width: 'auto', height: 'auto', flex: 'none'}}><button className="rep" onClick={rep}>ارفعي<i>↑</i></button></ClickSpark>
            <p><b>{ar(reps)}</b> {reps === 1 ? 'تكرار' : 'تكرارات'} · {mobile ? 'اضغطي الزر أو البار' : 'اضغطي الزر أو البار نفسه'}</p>
          </div>
          <ol className="weeks" aria-hidden="true">{STAGES.map((s, i) => <li key={s.w} className={i <= st ? 'on' : ''} />)}</ol>
        </div>
      </Sec>

      <section className="classes" id="classes">
        <div className="cl-h"><p className="tag" dir="ltr">06 CLASSES / WEEK</p><h2>الحصص</h2><p>ست حصص جماعية بالأسبوع، كلها داخلة في الاشتراك. {mobile ? 'كمّلي تمرير والصور تطير معك.' : 'كمّلي تمرير، أو اسحبي الصور.'}</p><ul>{CLASSES.map(([, n]) => <li key={n}>{n}</li>)}</ul></div>
        <div className="posters"><FlyingPosters items={CLASSES.map(([f]) => `/demos/gym/img/${f}.webp`)} planeWidth={mobile ? 270 : 300} planeHeight={mobile ? 180 : 205} distortion={1.3} rotation={32} columns={mobile ? 1 : 2} columnGap={26} gap={mobile ? 26 : 30} wheel={false} drag={!mobile} pageScroll={1} radius={6} /></div>
      </section>

      <Sec k="join" id="join" className="join">
        <div className="join-in">
          <h2>الاشتراك</h2>
          <button className={'tog' + (yearly ? ' y' : '')} role="switch" aria-checked={yearly} onClick={() => setYearly(!yearly)}><span>شهر بشهر</span><i /><span>سنوي</span></button>
          <div className="plans">{PLANS.map((p) => { const card = (
            <div className={'plan' + (p.hot ? ' hot' : '')}><h3>{p.t}</h3>
              <div className="price">{p.m ? <><Counter value={yearly ? p.y : p.m} locale="ar-SA" fontSize={mobile ? 30 : 38} fontWeight={900} duration={0.5} /><em>ر.س / شهر</em></> : <b>مجاناً</b>}</div>
              <ul>{p.f.map((x) => <li key={x}>{x}</li>)}</ul>
              <button className={p.hot ? 'btn' : 'ghost'} onClick={() => demoSend('طلب الاشتراك')}>{p.m ? 'اشتركي' : 'احجزيها'}</button>
            </div>);
            return p.hot ? <ElectricBorder key={p.t} color="#d4ff3a" speed={0.8} chaos={0.35} thickness={1.6} borderRadius={10} theme="dark">{card}</ElectricBorder> : <div key={p.t}>{card}</div>; })}
          </div>
        </div>
        <footer><span>نبض — نادي نسائي</span><span>الخبر، حي اليرموك</span><span>يومياً ٥ ص – ١١ م</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
