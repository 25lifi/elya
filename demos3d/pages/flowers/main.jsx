// بتلة — ورد وهدايا. Concept: the bouquet is alive and it is yours.
// It arrives as buds, opens flower by flower while you scroll, and then you choose its colours, size and paper and watch it change.
import {useState} from 'react';
import {Experience, Sec, S, mobile, go, bell, clamp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import ClickSpark from '@/bits/ClickSpark.jsx';
import Counter from '@/bits/Counter.jsx';
import CardSwap from '@/bits/CardSwap.jsx';
import GradientText from '@/bits/GradientText.jsx';
import {PALS, SIZES, WRAPS, STEPS, OCC} from './data.js';
import './style.css';

S.pal = 0; S.count = 12; S.wrap = 0;

function App() {
  const [cfg, setCfg] = useState({pal: 0, size: 1, wrap: 0}), [note, setNote] = useState('');
  const set = (k, v) => { const c = {...cfg, [k]: v}; setCfg(c); S.pal = c.pal; S.count = SIZES[c.size].n; S.wrap = c.wrap; };
  const onBloom = (p, el) => {
    el.querySelectorAll('.st').forEach((d, i) => { const a = i / 3, b = (i + 1) / 3, v = i === 2 ? clamp((p - a) / 0.06, 0, 1) : bell(a - 0.02, b + 0.02, p, 0.22) || (i === 0 && p < 0.04 ? 1 : 0); d.style.opacity = v; d.style.transform = `translate3d(0,${(1 - v) * 24}px,0)`; });
    el.querySelector('.pct b').textContent = ar(Math.round(clamp(p / 0.9, 0, 1) * 100));
  };
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}}>
      <header className="nav">
        <a className="brand" href="#top">بتلة</a>
        <nav><a href="#bloom">ورد اليوم</a><a href="#make">نسّقي باقتك</a><a href="#occ">المناسبات</a></nav>
        <button className="pill" onClick={() => go('#make')}>نسّقي باقتك</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <p className="kicker">ورد وهدايا · جدة</p>
          <h1 aria-label="ورد يتفتّح قدامك">
            <SplitText text="ورد يتفتّح" tag="span" splitType="words" delay={140} duration={1.4} effect="blur" textAlign="start" />
            <SplitText text="قدامك" tag="span" splitType="words" delay={420} duration={1.4} effect="blur" textAlign="start" className="b" />
          </h1>
          <p className="lede">الباقة توصلك براعم، وتفتح عندك. كمّلي تمرير وشوفيها تتفتّح وردة وردة، وبعدين نسّقيها بألوانك.</p>
          <div className="cta">
            <Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#bloom')}>شوفيها تتفتّح</button></Magnet>
            <button className="link" onClick={() => go('#make')}>نسّقي باقتك</button>
          </div>
        </div>
      </Sec>

      <Sec k="bloom" id="bloom" pin len={mobile ? 3 : 3.4} className="bloom" onProgress={onBloom}>
        <div className="bloom-in">
          <div className="steps">{STEPS.map((s, i) => <article className="st" key={s.t}><span className="n">{['أولاً', 'ثانياً', 'أخيراً'][i]}</span><h2>{s.t}</h2><p>{s.d}</p></article>)}</div>
          <p className="pct" aria-hidden="true"><b>٠</b>٪<small>متفتّحة</small></p>
        </div>
      </Sec>

      <Sec k="make" id="make" className="make" start="top bottom" end="bottom bottom">
        <div className="make-in">
          <div className="panel">
            <p className="eyebrow">نسّقي باقتك</p>
            <h2>اختاري، والباقة <GradientText colors={PALS[cfg.pal].c.concat(PALS[cfg.pal].c[0])} animationSpeed={4}>تتغيّر قدامك</GradientText></h2>
            <fieldset><legend>الألوان</legend>
              <div className="opts pal">{PALS.map((p, i) => <button key={p.n} aria-pressed={cfg.pal === i} className={cfg.pal === i ? 'on' : ''} onClick={() => set('pal', i)}><span>{p.c.map((c) => <i key={c} style={{background: c}} />)}</span>{p.n}</button>)}</div>
            </fieldset>
            <fieldset><legend>الحجم</legend>
              <div className="opts">{SIZES.map((s, i) => <button key={s.n} aria-pressed={cfg.size === i} className={cfg.size === i ? 'on' : ''} onClick={() => set('size', i)}><b>{ar(s.n)}</b> وردة</button>)}</div>
            </fieldset>
            <fieldset><legend>الورق</legend>
              <div className="opts">{WRAPS.map((w, i) => <button key={w.n} aria-pressed={cfg.wrap === i} className={cfg.wrap === i ? 'on' : ''} onClick={() => set('wrap', i)}><i className="dot" style={{background: w.c}} />{w.n}</button>)}</div>
            </fieldset>
            <label className="note"><span>البطاقة (اختياري) <em>{ar(40 - note.length)}</em></span><input value={note} maxLength={40} onChange={(e) => setNote(e.target.value)} placeholder="وش نكتب لها؟" /></label>
            <div className="sum">
              <span className="tot"><Counter value={SIZES[cfg.size].p} locale="ar-SA" fontSize={mobile ? 32 : 42} fontWeight={600} duration={0.5} /><em>ر.س</em></span>
              <ClickSpark sparkColor="#d9608a" sparkCount={12} sparkRadius={34} style={{width: 'auto', height: 'auto', flex: 'none'}}><button className="btn sm" onClick={() => demoSend('طلب الباقة')}>اطلبي هذي الباقة</button></ClickSpark>
            </div>
          </div>
        </div>
      </Sec>

      <section className="occ" id="occ">
        <div className="occ-in">
          <div className="occ-t">
            <p className="eyebrow">المناسبات</p>
            <h2>لكل مناسبة باقتها</h2>
            <p>اسحبي البطاقات أو خلّيها تقلّب لحالها. وإذا مناسبتك مو هنا، اكتبي لنا ونسوّي لك وحدة.</p>
            <ul>{OCC.map(([f, t]) => <li key={f}>{t}</li>)}</ul>
          </div>
          <div className="swap"><CardSwap items={OCC.map(([f, t]) => ({title: t, image: `/demos/flowers/img/${f}.webp`}))} width={mobile ? 250 : 380} height={mobile ? 300 : 440} cardDistance={mobile ? 26 : 46} verticalDistance={mobile ? 30 : 52} delay={3200} theme="light" cardRadius={22} /></div>
        </div>
      </section>

      <Sec k="send" id="send" className="send">
        <div className="send-in">
          <p className="eyebrow">التوصيل</p>
          <h2>توصل خلال ساعتين، وسيقانها في الماي</h2>
          <p>نوصّل داخل جدة من ٩ الصبح لين ١١ الليل. تقدرين تحددين الساعة، ونرسل لك صورة الباقة قبل ما تطلع.</p>
          <Magnet padding={80} magnetStrength={2.5}><button className="btn big" onClick={() => demoSend('الطلب')}>اطلبي باقة اليوم</button></Magnet>
        </div>
        <footer><span>بتلة — ورد وهدايا</span><span>جدة، حي الزهراء</span><span>يومياً ٩ ص – ١١ م</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
