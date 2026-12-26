// لين — أتيليه عبايات. Concept: the cloth is the whole show.
// One abaya hangs in the middle of the page and never leaves: scroll changes its cut, you change its fabric and length, and you turn it with your hand.
import {useRef, useState} from 'react';
import {Experience, Sec, S, mobile, go, clamp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import ShinyText from '@/bits/ShinyText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import ElasticSlider from '@/bits/ElasticSlider.jsx';
import CircularText from '@/bits/CircularText.jsx';
import Counter from '@/bits/Counter.jsx';
import {CUTS, FABRICS} from './data.js';
import './style.css';

S.cut = 0; S.fab = 0; S.len = 145; S.rotV = 0;

function App() {
  const [cut, setCut] = useState(0), [fab, setFab] = useState(0), [len, setLen] = useState(145), last = useRef(-1), drag = useRef(null);
  const pickCut = (i) => { S.cut = i; setCut(i); }, pickFab = (i) => { S.fab = i; setFab(i); };
  const onCuts = (p) => { const i = clamp(Math.floor(p * 3), 0, 2); if (i !== last.current && p > 0.01 && p < 0.99) { last.current = i; pickCut(i); } };
  const onDown = (e) => { drag.current = e.clientX; e.currentTarget.setPointerCapture?.(e.pointerId); };
  const onMove = (e) => { if (drag.current == null) return; S.rotV = (e.clientX - drag.current) * 0.5; drag.current = e.clientX; };
  const onUp = () => { drag.current = null; };
  const F = FABRICS[fab];
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 7.4], fov: 30}}>
      <header className="nav">
        <a className="brand" href="#top"><span dir="ltr">Léne</span><small>لين</small></a>
        <nav><a href="#cuts">القصّات</a><a href="#fabric">القماش والمقاس</a><a href="#book">موعد القياس</a></nav>
        <button className="pill" onClick={() => go('#book')}>موعد قياس</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="h-r">
          <p className="kicker"><ShinyText text="أتيليه عبايات · الرياض" color="#8d7f6c" shineColor="#1b1a19" speed={4} /></p>
          <h1 aria-label="تتفصّل عليك، مو على المقاس">
            <SplitText text="تتفصّل عليك،" tag="span" splitType="words" delay={160} duration={1.6} effect="blur" textAlign="start" />
            <SplitText text="مو على المقاس" tag="span" splitType="words" delay={520} duration={1.6} effect="blur" textAlign="start" className="i" />
          </h1>
        </div>
        <div className="h-l">
          <p>ثلاث قصّات وأربعة أقمشة. كل عباية تنقصّ على طولك وكتفك، وتجهز خلال عشرة أيام.</p>
          <Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#cuts')}>شوفي القصّات</button></Magnet>
          <span className="scroll" aria-hidden="true">حرّكي الماوس، القماش يتحرك معك</span>
        </div>
        <div className="stamp" aria-hidden="true"><CircularText text="ATELIER LÉNE ✦ RIYADH ✦ MADE TO MEASURE ✦ " spinDuration={30} size={150} fontSize={12} fontWeight={500} color="#8d7f6c" /></div>
      </Sec>

      <Sec k="cuts" id="cuts" pin len={mobile ? 2.8 : 3.2} className="cuts" onProgress={onCuts}>
        <div className="cuts-in">
          <div className="ccard" key={cut}>
            <span className="idx" dir="ltr">0{cut + 1} <em>/ 03</em></span>
            <h2>{CUTS[cut].n}</h2>
            <p>{CUTS[cut].d}</p>
          </div>
          <div className="ctabs" role="tablist" aria-label="القصّات">{CUTS.map((c, i) => <button key={c.n} role="tab" aria-selected={cut === i} className={cut === i ? 'on' : ''} onClick={() => pickCut(i)}>{c.n}</button>)}</div>
        </div>
      </Sec>

      <Sec k="fabric" id="fabric" className="fabric" start="top bottom" end="bottom bottom">
        <div className="fabric-in">
          <div className="hit" onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} aria-hidden="true"><span>↔ اسحبي ودوّريها</span></div>
          <div className="panel">
            <p className="eyebrow">القماش والمقاس</p>
            <h2>اختاري قماشها، وحددي طولها</h2>
            <div className="fabs" role="radiogroup" aria-label="القماش">
              {FABRICS.map((f, i) => <button key={f.n} role="radio" aria-checked={fab === i} className={fab === i ? 'on' : ''} onClick={() => pickFab(i)}><i style={{background: `linear-gradient(135deg,${f.s},${f.c} 55%)`}} /><span>{f.n}<small>{f.d}</small></span></button>)}
            </div>
            <div className="len">
              <div className="len-h"><span>الطول من الكتف</span><b>{ar(len)} <em>سم</em></b></div>
              <div className="sl" dir="ltr"><ElasticSlider value={len} startingValue={130} maxValue={160} isStepped stepSize={1} onChange={(v) => { const n = Math.round(v); S.len = n; setLen(n); }} leftIcon={<span className="ic">١٣٠</span>} rightIcon={<span className="ic">١٦٠</span>} valuePosition="none" thickness={5} activeThickness={10} rangeColor="#1b1a19" ariaLabel="طول العباية بالسنتيمتر" style={{width: '100%'}} /></div>
            </div>
            <div className="sum">
              <div><small>{CUTS[cut].n} · {F.n}</small><span className="tot"><Counter value={F.p + cut * 120} locale="ar-SA" fontSize={mobile ? 32 : 42} fontWeight={700} duration={0.5} /><em>ر.س</em></span></div>
              <button className="btn dark" onClick={() => demoSend('طلب التفصيل')}>اطلبي تفصيلها</button>
            </div>
          </div>
        </div>
      </Sec>

      <section className="look" id="look">
        <figure className="a"><img src="/demos/abaya/img/rack.webp" alt="عبايات معلّقة في الأتيليه" loading="lazy" decoding="async" /></figure>
        <div className="look-t">
          <p className="eyebrow">الأتيليه</p>
          <h2>كل قطعة تنقصّ مرة وحدة، لصاحبتها</h2>
          <p>ما نخزّن مقاسات جاهزة. ناخذ ستة قياسات، ونقصّ القماش وأنتِ موجودة، وتجرّبينها قبل آخر غرزة.</p>
          <ul><li><b>٦</b>قياسات</li><li><b>١٠</b>أيام</li><li><b>١</b>بروفة</li></ul>
        </div>
        <figure className="b"><img src="/demos/abaya/img/pampas.webp" alt="ركن الاستقبال في الأتيليه" loading="lazy" decoding="async" /></figure>
      </section>

      <Sec k="book" id="book" className="book">
        <div className="book-in">
          <p className="eyebrow">موعد القياس</p>
          <h2>نص ساعة، وتطلعين بقصّتك</h2>
          <p>الموعد في الأتيليه أو نجيك البيت داخل الرياض. القياس مجاني، والدفع بعد البروفة.</p>
          <Magnet padding={80} magnetStrength={2.5}><button className="btn big" onClick={() => demoSend('حجز الموعد')}>احجزي موعد قياس</button></Magnet>
        </div>
        <footer><span dir="ltr">Atelier Léne</span><span>الرياض، حي السفارات</span><span>بالموعد، السبت – الخميس</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
