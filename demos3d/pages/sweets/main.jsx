// كاكاو — شوكولاتة. Concept: the box is yours to fill.
// Scroll lifts the lid, each flavour rises to introduce itself, then you swap pieces in and out and watch the price follow.
import {useEffect, useState} from 'react';
import {Experience, Sec, S, mobile, go, clamp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import ClickSpark from '@/bits/ClickSpark.jsx';
import Counter from '@/bits/Counter.jsx';
import CircularGallery from '@/bits/CircularGallery.jsx';
import {ScrollVelocity} from '@/bits/ScrollVelocity.jsx';
import {KINDS, START, BOX, SHOTS} from './data.js';
import './style.css';

S.box = [...START]; S.cursor = 0; S.building = false;

function App() {
  const [box, setBox] = useState(S.box), [cur, setCur] = useState(0), [k, setK] = useState(0);
  const sync = (b, c) => { S.box = b; S.cursor = c; setBox(b); setCur(c); };
  useEffect(() => { S.onSlot = (i) => sync(S.box, i); }, []);
  const put = (kind) => { const b = [...S.box]; b[S.cursor] = kind; sync(b, (S.cursor + 1) % 9); };
  const shuffle = () => sync(Array.from({length: 9}, () => Math.floor(Math.random() * KINDS.length)), 0);
  const onKinds = (p, el) => { const i = clamp(Math.floor(p * KINDS.length), 0, KINDS.length - 1); setK((x) => (x === i ? x : i)); el.style.setProperty('--tint', KINDS[i].c); };
  const price = BOX + box.reduce((a, i) => a + KINDS[i].p, 0), count = (i) => box.filter((x) => x === i).length;
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}}>
      <header className="nav">
        <a className="brand" href="#top">كاكاو</a>
        <nav><a href="#kinds">النكهات</a><a href="#build">عبّي علبتك</a><a href="#order">الطلب</a></nav>
        <button className="pill" onClick={() => go('#build')}>عبّي علبتك</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <p className="kicker">شوكولاتة تنصنع كل صباح · الدمام</p>
          <h1 aria-label="علبتك، تختارينها حبّة حبّة">
            <SplitText text="علبتك،" tag="span" splitType="words" delay={100} duration={1.1} effect="rise" textAlign="start" />
            <SplitText text="تختارينها" tag="span" splitType="words" delay={300} duration={1.1} textAlign="start" />
            <SplitText text="حبّة حبّة" tag="span" splitType="words" delay={500} duration={1.1} textAlign="start" className="p" />
          </h1>
          <p className="lede">ست نكهات وتسع خانات. افتحي العلبة، تعرّفي على كل حبّة، وبعدين رتّبيها على ذوقك.</p>
          <div className="cta">
            <Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#kinds')}>افتحي العلبة</button></Magnet>
            <span className="from">العلبة من <b>{ar(BOX + 9 * 8)}</b> ر.س</span>
          </div>
        </div>
      </Sec>

      <Sec k="kinds" id="kinds" pin len={mobile ? 4 : 4.6} className="kinds" onProgress={onKinds}>
        <div className="kinds-in">
          <div className="kcard" key={k}>
            <span className="idx">{ar(k + 1)} <em>من {ar(KINDS.length)}</em></span>
            <h2>{KINDS[k].n}</h2>
            <p>{KINDS[k].d}</p>
            <strong>{ar(KINDS[k].p)} <em>ر.س للحبّة</em></strong>
          </div>
          <div className="swatches" aria-hidden="true">{KINDS.map((x, i) => <i key={x.id} className={i === k ? 'on' : ''} style={{background: x.c}} />)}</div>
        </div>
      </Sec>

      <div className="strip" aria-hidden="true"><ScrollVelocity texts={['كاكاو بلجيكي ✦ تنصنع كل صباح ✦ بدون مواد حافظة ✦', 'توصيل مبرّد ✦ بطاقة إهداء بخط اليد ✦ علب مناسبات ✦']} velocity={38} numCopies={5} className="sv" /></div>

      <Sec k="build" id="build" className="build" start="top bottom" end="bottom bottom">
        <div className="build-in">
          <div className="panel">
            <p className="eyebrow">عبّي علبتك</p>
            <h2>اضغطي النكهة، وتنزل في الخانة</h2>
            <p className="how">{mobile ? 'الخانة الوردية هي اللي عليها الدور.' : 'الخانة الوردية هي اللي عليها الدور. تقدرين تضغطين أي خانة في العلبة وتبدّلينها.'}</p>
            <div className="kinds-grid">
              {KINDS.map((x, i) => (
                <button key={x.id} onClick={() => put(i)} className="kbtn">
                  <i style={{background: x.c}} /><span>{x.n}</span><small>{ar(x.p)} ر.س</small>{count(i) > 0 && <b>{ar(count(i))}×</b>}
                </button>
              ))}
            </div>
            <div className="sum">
              <div><small>علبة ٩ حبّات</small><span className="tot"><Counter value={price} locale="ar-SA" fontSize={mobile ? 34 : 44} fontWeight={800} duration={0.5} /><em>ر.س</em></span></div>
              <button className="link" onClick={shuffle}>لخبطيها عشوائي</button>
              <ClickSpark sparkColor="#c2385a" sparkCount={12} sparkRadius={34} style={{width: 'auto', height: 'auto', flex: 'none'}}><button className="btn sm" onClick={() => go('#order')}>تمام، سكّري العلبة</button></ClickSpark>
            </div>
          </div>
        </div>
      </Sec>

      <section className="shots" id="shots">
        <h2>وعندنا غير العلب</h2>
        <p>اسحبي يمين ويسار.</p>
        <div className="gal"><CircularGallery items={SHOTS.map((f) => ({image: `/demos/sweets/img/${f}.webp`, text: ''}))} bend={mobile ? 1.5 : 2.6} borderRadius={0.08} showTitles={false} itemSize={mobile ? 0.9 : 1} scrollSpeed={2} autoScroll={0.25} openOnClick={false} dpr={mobile ? 1 : 1.5} /></div>
      </section>

      <Sec k="order" id="order" className="order">
        <div className="order-in">
          <p className="eyebrow">الطلب</p>
          <h2>نسكّرها، ونربطها، ونوصّلها مبرّدة</h2>
          <p>علبتك بـ <b>{ar(price)} ر.س</b>. اكتبي لنا وش نكتب على البطاقة، والتوصيل نفس اليوم داخل الدمام والخبر.</p>
          <Magnet padding={80} magnetStrength={2.5}><button className="btn big" onClick={() => demoSend('الطلب')}>اطلبي العلبة</button></Magnet>
        </div>
        <footer><span>كاكاو — شوكولاتة وحلويات</span><span>الدمام، حي الشاطئ</span><span>يومياً ١٠ ص – ١١ م</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
