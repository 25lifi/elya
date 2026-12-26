// طبقة — سماش برجر. Concept: the burger is the menu.
// Scroll pulls it apart layer by layer; the builder lets you stack your own and watch it rebuild.
import {useState} from 'react';
import {Experience, Sec, S, mobile, go} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import ClickSpark from '@/bits/ClickSpark.jsx';
import TargetCursor from '@/bits/TargetCursor.jsx';
import {LogoLoop} from '@/bits/LogoLoop.jsx';
import BounceCards from '@/bits/BounceCards.jsx';
import ElectricBorder from '@/bits/ElectricBorder.jsx';
import {LAYERS, STORY, BASE, COMBOS} from './data.js';
import './style.css';

S.build = Object.fromEntries(LAYERS.map((l) => [l.id, !l.off]));
const WORDS = ['سماش', 'لحم طازج', 'خبز بطاطس', 'صوص طبقة', 'جبن يذوب', 'صاج حامي'].flatMap((w) => [{node: <span className="w">{w}</span>, title: w}, {node: <span className="w s">✺</span>, title: ''}]);
const by = Object.fromEntries(LAYERS.map((l) => [l.id, l]));

function App() {
  const [build, setBuild] = useState(S.build), [act, setAct] = useState(0);
  const toggle = (id) => { const b = {...S.build, [id]: !S.build[id]}; if (id === 'patty2' && !b.patty2) b.cheese2 = false; if (id === 'cheese2' && b.cheese2) b.patty2 = true; S.build = b; S.bump = performance.now(); setBuild(b); };
  const total = BASE + LAYERS.reduce((a, l) => a + (l.opt && build[l.id] ? l.p : 0), 0);
  const onLayers = (p, el) => { const i = Math.min(STORY.length - 1, Math.floor(p * STORY.length)); setAct(i); el.style.setProperty('--p', p); };
  const L = by[STORY[act]];
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 7.2], fov: 34}}>
      {!mobile && <TargetCursor targetSelector=".cursor-target" cursorColor="#111" blendMode="normal" spinDuration={3} hideDefaultCursor={false} showLabel={false} />}
      <header className="nav">
        <a className="brand" href="#top">طبقة</a>
        <nav><a href="#layers">الطبقات</a><a href="#build">ابني برجرك</a><a href="#menu">المنيو</a></nav>
        <button className="pill cursor-target" onClick={() => go('#build')}>اطلبي</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <span className="tag">جديد · دبل سماش بـ ٣٦ ر.س</span>
          <h1 aria-label="سماش، طبقة فوق طبقة">
            <SplitText text="سمـاش" tag="span" splitType="words" effect="pop" delay={60} duration={0.9} textAlign="start" className="big" />
            <SplitText text="طبقة فوق طبقة" tag="span" splitType="words" effect="rise" delay={110} duration={0.9} textAlign="start" className="sub" />
          </h1>
          <p className="lede">لحم طازج ننكبسه على صاج حامي لين يتكرمل. مرّري، والبرجر يتفكك قدامك.</p>
          <div className="cta">
            <Magnet padding={60} magnetStrength={3}><button className="btn cursor-target" onClick={() => go('#build')}>ابني برجرك</button></Magnet>
            <button className="btn line cursor-target" onClick={() => go('#menu')}>المنيو</button>
          </div>
        </div>
      </Sec>

      <div className="strip" aria-hidden="true"><LogoLoop logos={WORDS} speed={90} direction="right" logoHeight={mobile ? 34 : 54} gap={mobile ? 26 : 44} fadeOut={false} scrollBoost={1.2} ariaLabel="" /></div>

      <Sec k="layers" id="layers" pin len={3.4} className="layers" onProgress={onLayers}>
        <div className="layers-in">
          <p className="eyebrow">وش داخل البرجر؟</p>
          <div className="now" key={act}>
            <span className="idx">{ar(act + 1)}<small>/{ar(STORY.length)}</small></span>
            <h2>{L.n}</h2>
            <p>{L.d}</p>
          </div>
          <ol className="steps">{STORY.map((id, i) => <li key={id} className={i === act ? 'on' : i < act ? 'done' : ''}>{by[id].n}</li>)}</ol>
        </div>
        <i className="bar" aria-hidden="true" />
      </Sec>

      <Sec k="build" id="build" className="build">
        <div className="build-in">
          <p className="eyebrow">ابنيه على كيفك</p>
          <h2>اضغطي، والطبقة تنزل</h2>
          <div className="opts">
            {LAYERS.filter((l) => l.opt).map((l) => (
              <button key={l.id} className={'opt cursor-target' + (build[l.id] ? ' on' : '')} aria-pressed={!!build[l.id]} onClick={() => toggle(l.id)}>
                <i /><span>{l.n}</span><b>{l.p ? '+' + ar(l.p) : 'مجاناً'}</b>
              </button>
            ))}
          </div>
          <div className="total">
            <div><small>المجموع</small><strong key={total}>{ar(total)} <em>ر.س</em></strong></div>
            <ClickSpark sparkColor="#111" sparkCount={12} sparkRadius={40} style={{width: 'auto', height: 'auto', flex: 'none'}}><button className="btn cursor-target" onClick={() => demoSend('الطلب')}>أضيفي للسلة</button></ClickSpark>
          </div>
        </div>
      </Sec>

      <section className="menu" id="menu">
        <div className="menu-head"><p className="eyebrow">المنيو</p><h2>الباقي على نفس المستوى</h2></div>
        <div className="menu-in">
          <div className="pile"><BounceCards images={['classic', 'double', 'combo', 'fries', 'stack'].map((n) => `/demos/burger/img/${n}-s.webp`)} containerWidth={mobile ? 330 : 520} containerHeight={mobile ? 220 : 340} cardSize={mobile ? 130 : 210} spread={mobile ? 46 : 78} rotation={9} borderColor="#fff3df" borderWidth={6} radius={22} /></div>
          <ul className="list">
            {COMBOS.map((c, i) => {
              const row = <><div><h3>{c.n}</h3><p>{c.d}</p></div><b>{ar(c.p)}<small> ر.س</small></b></>;
              return i === 3
                ? <li key={c.n} className="hot"><ElectricBorder color="#ffc93c" speed={1.1} chaos={0.6} thickness={2} borderRadius={22} theme="dark" className="eb"><div className="row cursor-target" onClick={() => demoSend('الطلب')}>{row}<em>حار</em></div></ElectricBorder></li>
                : <li key={c.n}><div className="row cursor-target" onClick={() => demoSend('الطلب')}>{row}</div></li>;
            })}
          </ul>
        </div>
      </section>

      <Sec k="order" id="order" className="order">
        <h2>جوعانة؟</h2>
        <p>نجهّزه في ٨ دقايق. استلميه من الفرع أو يوصلك.</p>
        <Magnet padding={80} magnetStrength={2.5}><button className="btn xl cursor-target" onClick={() => demoSend('الطلب')}>اطلبي الحين</button></Magnet>
        <footer>طبقة — سماش برجر · جدة، شارع التحلية · ١٢ م – ٢ ص</footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
