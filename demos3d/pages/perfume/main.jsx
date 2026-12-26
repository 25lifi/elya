// أثر — دار عطور. Concept: one glass bottle is the whole show.
// Scroll opens it, walks through its three notes, then lets you change the perfume inside.
import {useState} from 'react';
import {Experience, Sec, S, bell, mobile, go} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import ScrollReveal from '@/bits/ScrollReveal.jsx';
import CurvedLoop from '@/bits/CurvedLoop.jsx';
import Magnet from '@/bits/Magnet.jsx';
import StarBorder from '@/bits/StarBorder.jsx';
import SpotlightCard from '@/bits/SpotlightCard.jsx';
import Silk from '@/bits/Silk.jsx';
import ShinyText from '@/bits/ShinyText.jsx';
import {PERFUMES, NOTES} from './data.js';
import './style.css';

S.tone = {liquid: PERFUMES[1].liquid, glow: PERFUMES[1].glow};

function App() {
  const [sel, setSel] = useState(1);
  const pick = (i) => { setSel(i); S.tone = {liquid: PERFUMES[i].liquid, glow: PERFUMES[i].glow}; S.spray = performance.now(); };
  const notes = (p, el) => {                                                                   // cross-fade the three note panels with the scroll
    el.querySelectorAll('.note').forEach((n, i) => {
      const a = bell(i / 3 - 0.02, (i + 1) / 3 + 0.02, p, 0.3) || (i === 0 && p < 0.05 ? 1 : 0) || (i === 2 && p > 0.95 ? 1 : 0);
      n.style.opacity = a; n.style.transform = `translate3d(0,${(1 - a) * (p * 3 > i + 0.5 ? -40 : 40)}px,0)`; n.style.pointerEvents = a > 0.5 ? 'auto' : 'none';
    });
    el.style.setProperty('--p', p);
    el.querySelectorAll('.rail i').forEach((d, i) => d.classList.toggle('on', Math.min(2, Math.floor(p * 3)) === i));
  };
  const P = PERFUMES[sel];
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.2], fov: 34}}>
      <header className="nav">
        <a className="brand" href="#top" aria-label="أثر">أثر<small>ATHAR</small></a>
        <nav><a href="#notes">النوتات</a><a href="#coll">المجموعة</a><a href="#story">الحكاية</a></nav>
        <button className="pill" onClick={() => go('#order')}>اطلب عيّنة</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="silk"><Silk speed={3.2} scale={1.1} color="#3b1f33" sheenColor="#d9a55b" noiseIntensity={1.1} rotation={0.4} dpr={mobile ? 1 : 1.5} /></div>
        <div className="hero-in">
          <p className="kicker"><ShinyText text="دار عطور · الرياض · منذ ٢٠١٩" color="#b89a6a" shineColor="#fff3d6" speed={3} /></p>
          <h1 aria-label="أثرك يسبقك">
            <SplitText text="أثرك" tag="span" splitType="words" delay={120} duration={1.3} textAlign="start" className="l1" />
            <SplitText text="يسبقك" tag="span" splitType="words" delay={380} duration={1.4} textAlign="start" className="l2" />
          </h1>
          <p className="lede">عطور نخلطها بكميات صغيرة، من ورد الطائف وعود كمبودي وعنبر طبيعي. حرّكي المؤشر، والقارورة تتبعك.</p>
          <div className="cta">
            <Magnet padding={70} magnetStrength={3}><button className="btn" onClick={() => go('#coll')}>اكتشفي المجموعة</button></Magnet>
            <button className="ghost" onClick={() => (S.spray = performance.now())}><span>✦</span> جرّبي رشّة</button>
          </div>
        </div>
        <div className="hint" aria-hidden="true"><i />مرّري للأسفل</div>
      </Sec>

      <Sec k="notes" id="notes" pin len={3.2} className="notes" onProgress={notes}>
        <p className="eyebrow">هرم النوتات</p>
        <div className="note-wrap">
          {NOTES.map((n, i) => (
            <article className={'note n' + i} key={n.k} style={{'--c': n.c}}>
              <span className="num">{['٠١', '٠٢', '٠٣'][i]}</span>
              <h2>{n.k}</h2><h3>{n.t}</h3><p>{n.d}</p>
            </article>
          ))}
        </div>
        <div className="rail" aria-hidden="true"><i /><i /><i /><b /></div>
      </Sec>

      <div className="band" aria-hidden="true">
        <CurvedLoop marqueeText="ATHAR ✦ OUD ✦ TAIF ROSE ✦ AMBER ✦ MUSK ✦ SAFFRON ✦ " speed={1.4} curveAmount={mobile ? 200 : 260} fontSize={mobile ? 150 : 92} fontWeight={400} color="#d9a55b" className="band-t" scrollBoost={1} />
      </div>

      <Sec k="coll" id="coll" className="coll">
        <div className="coll-in">
          <p className="eyebrow">المجموعة</p>
          <h2 className="h2">اختاري، والقارورة تتغيّر قدامك</h2>
          <div className="cards" role="radiogroup" aria-label="اختيار العطر">
            {PERFUMES.map((p, i) => (
              <SpotlightCard key={p.id} className={'card' + (sel === i ? ' on' : '')} spotlightColor={p.glow} intensity={0.22} role="radio" aria-checked={sel === i} tabIndex={0}
                onClick={() => pick(i)} onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), pick(i))}>
                <i className="dot" style={{background: p.liquid, boxShadow: `0 0 22px ${p.glow}`}} />
                <div><h3>{p.name}</h3><span className="en">{p.en}</span></div>
                <p>{p.notes}</p>
                <b>{ar(p.price)} <small>ر.س · {ar(p.ml)} مل</small></b>
              </SpotlightCard>
            ))}
          </div>
          <div className="buy">
            <div><span>اختيارك</span><strong>{P.name}</strong></div>
            <StarBorder as="button" color={P.glow} duration={5} className="add" onClick={() => demoSend('الطلب')}>أضيفي للسلة · {ar(P.price)} ر.س</StarBorder>
          </div>
        </div>
      </Sec>

      <section className="story" id="story">
        <p className="eyebrow">الحكاية</p>
        <ScrollReveal baseOpacity={0.12} enableBlur baseRotation={2} blurStrength={6} textClassName="story-t">
          بدأنا من معمل صغير في الرياض، بقارورة وحدة وورد جبناه من الطائف بأيدينا. ما نستعجل العطر، نخليه يرتاح أربعين يوم قبل ما يوصلك. عشان كذا رشّة وحدة تكفي.
        </ScrollReveal>
      </section>

      <Sec k="order" id="order" className="order">
        <div className="order-in">
          <h2>خلّي لك <em>أثر</em></h2>
          <p>اطلبي علبة العيّنات: ثلاث قوارير صغيرة، وتوصلك لباب البيت.</p>
          <Magnet padding={90} magnetStrength={2.5}><StarBorder as="button" color="#ffc46b" duration={4} className="big" onClick={() => demoSend('طلب العيّنات')}>اطلبي علبة العيّنات · ٩٥ ر.س</StarBorder></Magnet>
        </div>
        <footer><span>أثر — دار عطور</span><span>الرياض، حي السفارات</span><span>٩ ص – ١١ م</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
