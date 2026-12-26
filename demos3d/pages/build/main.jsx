// ركيزة — مقاولات. Concept: the drawing becomes the building.
// The page opens as a blueprint. Scroll runs the whole job (foundations, frame, façade, handover) and the paper turns into daylight at the end.
import {useState} from 'react';
import {Experience, Sec, S, mobile, go, clamp, lerp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import DecryptedText from '@/bits/DecryptedText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import Counter from '@/bits/Counter.jsx';
import {ChromaGrid} from '@/bits/ChromaGrid.jsx';
import ElasticSlider from '@/bits/ElasticSlider.jsx';
import {PHASES, WORK, KINDS} from './data.js';
import './style.css';

const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a, b, t) => { const A = hex(a), B = hex(b); return `rgb(${A.map((x, i) => Math.round(lerp(x, B[i], t))).join(',')})`; };

function App() {
  const [ph, setPh] = useState(0), [pct, setPct] = useState(0), [kind, setKind] = useState(0), [area, setArea] = useState(400);
  const onPhases = (p) => {
    const i = clamp(Math.floor(p * 4), 0, 3); setPh((x) => (x === i ? x : i)); const v = Math.round(clamp((p - 0.03) / 0.94, 0, 1) * 100); setPct((x) => (x === v ? x : v));
    const d = clamp((p - 0.78) / 0.19, 0, 1), s = d * d * (3 - 2 * d), de = document.documentElement;
    de.style.setProperty('--paper', mix('#0f2a47', '#e9e6df', s)); de.style.setProperty('--grid', String(1 - s)); de.classList.toggle('day', s > 0.5);
  };
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}} shadows>
      <header className="nav">
        <a className="brand" href="#top">ركيزة</a>
        <nav><a href="#phases">كيف نبني</a><a href="#work">مشاريعنا</a><a href="#quote">التسعيرة</a></nav>
        <button className="pill" onClick={() => go('#quote')}>اطلبي تسعيرة</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <p className="tag" dir="ltr"><DecryptedText text="SHEET A-101 · SCALE 1:100 · REV 04" animateOn="view" sequential speed={28} /></p>
          <h1 aria-label="من المخطط، لين المفتاح">
            <SplitText text="من المخطط،" tag="span" splitType="words" delay={110} duration={1.1} textAlign="start" />
            <SplitText text="لين المفتاح" tag="span" splitType="words" delay={360} duration={1.1} textAlign="start" className="y" />
          </h1>
          <p className="lede">مقاولات عامة في المنطقة الشرقية. نبني السكني والتجاري، وتتابعين مشروعك مرحلة مرحلة مثل ما تشوفينه الحين.</p>
          <div className="cta">
            <Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#phases')}>شوفي كيف نبني</button></Magnet>
            <span className="hint">{mobile ? 'كمّلي تمرير، المبنى ينبني' : 'حرّكي الماوس والرافعة تتبعك'}</span>
          </div>
        </div>
        <ul className="dims" aria-hidden="true" dir="ltr"><li>W 16.50</li><li>D 10.50</li><li>H 13.20</li></ul>
      </Sec>

      <Sec k="phases" id="phases" pin len={mobile ? 4.2 : 5} className="phases" onProgress={onPhases}>
        <div className="phases-in">
          <ol className="tl">
            {PHASES.map((p, i) => (
              <li key={p.t} className={i === ph ? 'on' : i < ph ? 'done' : ''}>
                <span className="num">{ar(i + 1)}</span>
                <div><h2>{p.t}</h2><div className="body"><p>{p.d}</p><small>{p.w}</small></div></div>
              </li>
            ))}
          </ol>
          <div className="meter"><small>نسبة الإنجاز</small><span><Counter value={pct} locale="ar-SA" fontSize={mobile ? 40 : 64} fontWeight={800} duration={0.35} /><b>٪</b></span><i><u style={{transform: `scaleX(${pct / 100})`}} /></i></div>
        </div>
      </Sec>

      <section className="work" id="work">
        <div className="work-h"><p className="eyebrow">مشاريعنا</p><h2>خمسة مشاريع من آخر سنتين</h2><p>{mobile ? 'اضغطي على أي مشروع وتتلوّن صورته.' : 'مرّي بالماوس، والصورة تتلوّن تحته.'}</p></div>
        <ChromaGrid items={WORK.map(([f, t, s]) => ({image: `/demos/build/img/${f}.webp`, title: t, subtitle: s, accent: '#ffc21a'}))} columns={mobile ? 2 : 3} minCardWidth={mobile ? 150 : 240} gap={mobile ? 8 : 14} radius={mobile ? 180 : 300} aspectRatio="4 / 3" cardRadius={4} theme="dark" />
      </section>

      <Sec k="quote" id="quote" className="quote">
        <div className="quote-in">
          <p className="eyebrow">التسعيرة</p>
          <h2>قولي لنا وش تبنين</h2>
          <div className="chips" role="radiogroup" aria-label="نوع المشروع">{KINDS.map((k, i) => <button key={k} role="radio" aria-checked={kind === i} className={kind === i ? 'on' : ''} onClick={() => setKind(i)}>{k}</button>)}</div>
          <div className="area"><div><span>مساحة البناء التقريبية</span><b>{ar(area)} <em>م²</em></b></div>
            <div dir="ltr"><ElasticSlider value={area} startingValue={100} maxValue={2000} isStepped stepSize={50} onChange={(v) => setArea(Math.round(v / 50) * 50)} leftIcon={<span className="ic">١٠٠</span>} rightIcon={<span className="ic">٢٠٠٠</span>} valuePosition="none" thickness={5} activeThickness={11} rangeColor="#ffc21a" ariaLabel="مساحة البناء" style={{width: '100%'}} /></div></div>
          <p className="fine">نزور الموقع أول، وبعدها نرسل تسعيرة مفصّلة بالبنود خلال خمسة أيام عمل. الزيارة بدون التزام.</p>
          <Magnet padding={80} magnetStrength={2.5}><button className="btn" onClick={() => demoSend('طلب التسعيرة')}>اطلبي زيارة وتسعيرة</button></Magnet>
        </div>
        <footer><span>ركيزة للمقاولات العامة</span><span>الدمام، طريق الملك فهد</span><span>الأحد – الخميس ٧ ص – ٤ م</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
