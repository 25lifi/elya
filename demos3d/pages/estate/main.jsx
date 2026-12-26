// مَسكن — عقار. Concept: the tower itself is the menu.
// It builds on load, then opens floor by floor: the visitor rides the lift (scroll, keypad or a click on the model) and reads each unit.
// The inside tour runs sideways while the afternoon turns to night and the windows light up.
import {useRef, useState, useEffect} from 'react';
import {Experience, Sec, S, mobile, go, clamp, lerp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import DotGrid from '@/bits/DotGrid.jsx';
import Counter from '@/bits/Counter.jsx';
import Magnet from '@/bits/Magnet.jsx';
import GlareHover from '@/bits/GlareHover.jsx';
import {FLOORS, unit, ROOMS} from './data.js';
import './style.css';

S.floor = 8; S.hover = 0;
const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a, b, t) => { const A = hex(a), B = hex(b); return `rgb(${A.map((x, i) => Math.round(lerp(x, B[i], t))).join(',')})`; };
const sky = (n) => n < 0.5 ? [mix('#dfe6ea', '#7a86ad', n * 2), mix('#eef0ea', '#f0b08a', n * 2)] : [mix('#7a86ad', '#070b16', n * 2 - 1), mix('#f0b08a', '#1b2238', n * 2 - 1)];
const keys = mobile ? [7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6] : [10, 11, 12, 7, 8, 9, 4, 5, 6, 1, 2, 3];

function App() {
  const [floor, setFloor] = useState(S.floor), lastAuto = useRef(0), track = useRef(null), view = useRef(null), clock = useRef(null);
  const pick = (f) => { S.floor = f; setFloor(f); };
  useEffect(() => { S.onFloor = pick; }, []);
  const onExplore = (p) => { const f = 1 + Math.round(clamp((p - 0.26) / 0.6, 0, 1) * (FLOORS - 1)); if (f !== lastAuto.current) { lastAuto.current = f; if (p > 0.02 && p < 0.98) pick(f); } };   // scrolling rides the lift
  const onRooms = (p) => {
    const n = clamp((p - 0.12) / 0.68, 0, 1), s = n * n * (3 - 2 * n), [a, b] = sky(s), de = document.documentElement;
    de.style.setProperty('--sky-a', a); de.style.setProperty('--sky-b', b); de.classList.toggle('night', s > 0.62);
    if (track.current && view.current) { const max = track.current.scrollWidth - view.current.clientWidth; track.current.style.transform = `translate3d(${max * clamp((p - 0.05) / 0.85, 0, 1)}px,0,0)`; }
    if (clock.current) { const m = Math.round(16 * 60 + s * 290), h = Math.floor(m / 60) - 12; clock.current.textContent = `${ar(h)}:${String(m % 60).padStart(2, '0').replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[d])} م`; }
  };
  const u = unit(floor);
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [8, 4.4, 10], fov: 30}} shadows>
      <header className="nav">
        <a className="brand" href="#top">مَسكن</a>
        <nav><a href="#explore">الأدوار</a><a href="#rooms">جوّا البرج</a><a href="#visit">الزيارة</a></nav>
        <button className="pill" onClick={() => go('#visit')}>احجزي زيارة</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="grid"><DotGrid dotSize={3} gap={26} baseColor="#c3c8c0" activeColor="#c8623a" proximity={150} strength={0.8} glow={0} fade={0.4} /></div>
        <div className="hero-in">
          <p className="kicker"><i />برج سكني · شمال الرياض · التسليم ١٤٤٩هـ</p>
          <h1 aria-label="اختاري دورك من البرج نفسه">
            <SplitText text="اختاري دورك" tag="span" splitType="words" delay={110} duration={1.2} from={{opacity: 0, y: 60}} to={{opacity: 1, y: 0}} textAlign="start" />
            <SplitText text="من البرج نفسه" tag="span" splitType="words" delay={110} duration={1.2} from={{opacity: 0, y: 60}} to={{opacity: 1, y: 0}} textAlign="start" className="t" />
          </h1>
          <p className="lede">١٢ دور و٤٦ وحدة. افتحي البرج، اطلعي بالمصعد، وشوفي مساحة كل وحدة وسعرها قبل ما تزورين.</p>
          <div className="cta">
            <Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#explore')}>افتحي البرج</button></Magnet>
            <button className="link" onClick={() => go('#rooms')}>جولة من جوّا ←</button>
          </div>
        </div>
        <ul className="facts"><li><b>١٢</b>دور</li><li><b>٤٦</b>وحدة</li><li><b>٩٦–٣١٠</b>م²</li></ul>
      </Sec>

      <Sec k="explore" id="explore" pin len={mobile ? 2.4 : 3} className="explore" onProgress={onExplore}>
        <div className="explore-in">
          <p className="hint" aria-hidden="true">{mobile ? 'كمّلي تمرير، المصعد يطلع' : 'اضغطي على أي دور في البرج'}</p>
          <div className="panel">
            <div className="lcd">
              <div className="num"><small>الدور</small><Counter value={floor} locale="ar-SA" fontSize={mobile ? 44 : 84} fontWeight={700} duration={0.55} /></div>
              <div className="info" key={u.t}>
                <h2>{u.t}</h2>
                <p>{u.rooms}</p>
              </div>
            </div>
            <dl>
              <div><dt>المساحة</dt><dd>{ar(u.area)} <em>م²</em></dd></div>
              <div><dt>يبدأ من</dt><dd>{ar(u.price)} <em>ر.س</em></dd></div>
            </dl>
            <div className="keys" role="radiogroup" aria-label="اختاري الدور">
              {keys.map((f) => <button key={f} role="radio" aria-checked={floor === f} className={floor === f ? 'on' : ''} onClick={() => pick(f)}>{ar(f)}</button>)}
            </div>
            <button className="btn wide" onClick={() => demoSend('طلب الزيارة')}>احجزي زيارة للدور {ar(floor)}</button>
          </div>
        </div>
      </Sec>

      <Sec k="rooms" id="rooms" pin len={mobile ? 2.6 : 3} className="rooms" onProgress={onRooms}>
        <div className="rooms-in">
          <div className="rooms-head">
            <div><p className="eyebrow">جوّا البرج</p><h2>من العصر، لين تولّع الأنوار</h2></div>
            <p className="clock"><small>الساعة</small><span ref={clock}>٤:٠٠ م</span></p>
          </div>
          <div className="view" ref={view}>
            <div className="track" ref={track}>
              {ROOMS.map(([f, t, d], i) => (
                <GlareHover key={f} width="auto" height="auto" background="transparent" borderRadius="18px" borderColor="transparent" glareColor="#ffffff" glareOpacity={0.28} glareSize={34} className="room">
                  <figure><img src={`/demos/estate/img/${f}.webp`} alt={t} loading="lazy" decoding="async" /><figcaption><span>{ar(i + 1)}</span><h3>{t}</h3><p>{d}</p></figcaption></figure>
                </GlareHover>
              ))}
            </div>
          </div>
        </div>
      </Sec>

      <Sec k="visit" id="visit" className="visit">
        <div className="visit-in">
          <p className="eyebrow">الزيارة</p>
          <h2>شوفي الشقة النموذجية، وخذي المخطط معك</h2>
          <p>الزيارة ساعة تقريباً، مع مستشار يجاوب على أسئلة التمويل والتسليم. المعرض مفتوح من ٤ العصر لين ١٠ الليل.</p>
          <Magnet padding={80} magnetStrength={2.5}><button className="btn glow" onClick={() => demoSend('طلب الزيارة')}>احجزي زيارتك</button></Magnet>
        </div>
        <footer><span>مَسكن — عقارات</span><span>الرياض، طريق الملك سلمان</span><span>يومياً ٤ م – ١٠ م</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
