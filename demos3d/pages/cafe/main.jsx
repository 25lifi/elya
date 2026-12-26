// حبّة — قهوة مختصة ومحمصة. Concept: you do the roasting.
// Beans float and dodge your pointer, a slider roasts them from green to dark, then the cup fills as you scroll.
import {useRef, useState} from 'react';
import {Experience, Sec, S, mobile, go, clamp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import TiltedCard from '@/bits/TiltedCard.jsx';
import Waves from '@/bits/Waves.jsx';
import ClickSpark from '@/bits/ClickSpark.jsx';
import GlareHover from '@/bits/GlareHover.jsx';
import {ROASTS, DRINKS, MENU} from './data.js';
import './style.css';

S.roast = 0.66; S.drink = 2;
const IMG = (n) => `/demos/cafe/img/${n}.webp`;

function App() {
  const [ri, setRi] = useState(2), [drink, setDrink] = useState(2);
  const touched = useRef(false), range = useRef(null);
  const setRoast = (v) => {
    S.roast = v; const i = Math.min(3, Math.round(v * 3)); setRi(i);
    document.documentElement.style.setProperty('--paper', ROASTS[i].bg); document.documentElement.style.setProperty('--roast', ROASTS[i].c);
    if (range.current) { range.current.value = Math.round(v * 100); range.current.style.setProperty('--v', v); }
  };
  const onRoast = (p) => { if (!touched.current) setRoast(p < 0.02 ? 0.66 : clamp((p - 0.12) / 0.7, 0, 1)); };          // scroll roasts for you until you grab the slider
  const R = ROASTS[ri], D = DRINKS[drink];
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 7], fov: 34}} shadows>
      <header className="nav">
        <a className="brand" href="#top"><i />حبّة</a>
        <nav><a href="#roast">التحميص</a><a href="#brew">التحضير</a><a href="#menu">المنيو</a><a href="#visit">زورينا</a></nav>
        <button className="pill" onClick={() => go('#menu')}>اطلبي الحين</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="waves"><Waves lineColor="#c9a98a" spacing={mobile ? 16 : 13} amplitude={26} mouseRadius={220} opacity={0.5} dpr={mobile ? 1 : 1.5} /></div>
        <div className="hero-in">
          <span className="chip"><b />نحمّص كل أحد · الخبر</span>
          <h1 aria-label="قهوتك انحمّصت هالأسبوع">
            <SplitText text="قهوتك" tag="span" splitType="words" delay={90} duration={1.1} textAlign="start" />
            <SplitText text="انحمّصت" tag="span" splitType="words" delay={240} duration={1.1} textAlign="start" className="hl" />
            <SplitText text="هالأسبوع" tag="span" splitType="words" delay={390} duration={1.1} textAlign="start" />
          </h1>
          <p className="lede">محمصة وكافيه. نحمّص بكميات صغيرة عشان توصلك القهوة وهي بأحلى أيامها. حرّكي المؤشر بين الحبوب وشوفي.</p>
          <div className="cta">
            <Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#roast')}>حمّصيها بنفسك</button></Magnet>
            <a className="link" href="#menu">شوفي المنيو ←</a>
          </div>
        </div>
        <div className="stamp" aria-hidden="true"><svg viewBox="0 0 120 120"><defs><path id="circ" d="M60,60 m-46,0 a46,46 0 1,1 92,0 a46,46 0 1,1 -92,0" /></defs><text><textPath href="#circ">SPECIALTY ROASTERS • KHOBAR • SINCE 2021 •</textPath></text></svg><b>☕</b></div>
      </Sec>

      <Sec k="roast" id="roast" pin len={2.6} className="roast" onProgress={onRoast}>
        <p className="eyebrow">درجة التحميص</p>
        <div className="roast-in">
          <h2 key={ri} className="pop">{R.t}</h2>
          <p key={'d' + ri} className="pop d">{R.d}</p>
        </div>
        <div className="slider">
          <input ref={range} type="range" min="0" max="100" defaultValue="66" aria-label="درجة التحميص" style={{'--v': 0.66}}
            onInput={(e) => { touched.current = true; setRoast(e.target.value / 100); }} />
          <div className="stops">{ROASTS.map((r, i) => <button key={r.t} className={ri === i ? 'on' : ''} onClick={() => { touched.current = true; setRoast(i / 3); }}><i style={{background: r.c}} />{r.t}</button>)}</div>
          <small>اسحبي المؤشر، والحبوب تتحمّص قدامك</small>
        </div>
      </Sec>

      <Sec k="brew" id="brew" className="brew">
        <div className="brew-in">
          <p className="eyebrow">التحضير</p>
          <h2>وكوبك يمتلي قدامك</h2>
          <div className="tabs" role="radiogroup" aria-label="نوع المشروب">
            {DRINKS.map((d, i) => <button key={d.id} role="radio" aria-checked={drink === i} className={drink === i ? 'on' : ''} onClick={() => { setDrink(i); S.drink = i; }}>{d.n}</button>)}
          </div>
          <div className="pick" key={D.id}>
            <p>{D.d}</p><strong>{ar(D.p)} <small>ر.س</small></strong>
          </div>
          <ClickSpark sparkColor="#d9622b" sparkCount={10} sparkRadius={34} style={{width: 'auto', height: 'auto', flex: 'none'}}><button className="btn dark" onClick={() => demoSend('الطلب')}>أضيفي {D.n} للطلب</button></ClickSpark>
        </div>
      </Sec>

      <section className="menu" id="menu">
        <header><p className="eyebrow">المنيو</p><h2>الأكثر طلباً</h2></header>
        <div className="grid">
          {MENU.map((m) => (
            <div className="item" key={m.n}>
              <TiltedCard imageSrc={IMG(m.img)} altText={m.n} containerHeight={mobile ? '220px' : '330px'} imageHeight={mobile ? '220px' : '330px'} imageWidth="100%" rotateAmplitude={13} scaleOnHover={1.06}
                showTooltip={false} flipOnClick={false} radius={26} glare={0.35} />
              <div className="meta"><h3>{m.n}</h3><b>{ar(m.p)} ر.س</b><p>{m.d}</p></div>
            </div>
          ))}
        </div>
      </section>

      <Sec k="visit" id="visit" className="visit">
        <h2>نشوفك <span>على كوب</span></h2>
        <ul>
          <li><small>الفرع</small>الخبر، حي اليرموك</li>
          <li><small>الدوام</small>٦ ص – ١٢ م، كل يوم</li>
          <li><small>الطلب المسبق</small>جاهز خلال ٧ دقايق</li>
        </ul>
        <GlareHover width="auto" height="auto" background="#2b1a12" borderRadius="99px" glareColor="#ffd9b0" glareOpacity={0.45} className="glare"><button className="btn dark big" onClick={() => demoSend('الحجز')}>احجزي طاولة</button></GlareHover>
        <footer>حبّة — قهوة مختصة ومحمصة · مواقع الفروع خيالية للعرض</footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
