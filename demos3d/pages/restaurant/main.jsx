// جمر — مطبخ على الحطب. Concept: you stand at the fire.
// The coals answer the pointer (move over them and they glow), scrolling cooks one cut start to finish, and you choose how done you want it.
import {useState} from 'react';
import {Experience, Sec, S, mobile, go, bell, clamp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import ShinyText from '@/bits/ShinyText.jsx';
import Heatwave from '@/bits/Heatwave.jsx';
import Magnet from '@/bits/Magnet.jsx';
import ClickSpark from '@/bits/ClickSpark.jsx';
import Stack from '@/bits/Stack.jsx';
import Counter from '@/bits/Counter.jsx';
import {STEPS, DONE, MENU} from './data.js';
import './style.css';

S.done = 1;

function App() {
  const [done, setDone] = useState(1);
  const pick = (i) => { S.done = i; setDone(i); };
  const onFire = (p, el) => {
    el.querySelectorAll('.st').forEach((d, i) => { const [a, b] = STEPS[i].w, v = i === 3 ? clamp((p - a) / 0.05, 0, 1) : bell(a, b, p, 0.2) || (i === 0 && p < 0.03 ? 1 : 0); d.style.opacity = v; d.style.transform = `translate3d(0,${(1 - v) * 26}px,0)`; d.style.pointerEvents = v > 0.5 ? 'auto' : 'none'; });
    el.querySelector('.bar i').style.transform = `scaleX(${p})`;
  };
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}}>
      <header className="nav">
        <a className="brand" href="#top">جمر</a>
        <nav><a href="#fire">النار</a><a href="#menu">القائمة</a><a href="#book">الحجز</a></nav>
        <button className="pill" onClick={() => go('#book')}>احجزي طاولة</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="heat"><Heatwave colors={['#2a0d05', '#8f1d0e', '#ff5a14', '#ffb35c']} source="bottom" heat={0.9} fill={0.22} haze={0.4} speed={0.5} grain={0.3} fade={0.5} opacity={0.5} mouseStrength={0.6} dpr={1} /></div>
        <div className="hero-in">
          <p className="kicker"><ShinyText text="مطبخ على الحطب · الخبر" color="#b08a70" shineColor="#ffd9a8" speed={3.5} /></p>
          <h1 aria-label="كل شي يبدأ من الجمر">
            <SplitText text="كل شي يبدأ" tag="span" splitType="words" delay={130} duration={1.3} textAlign="start" />
            <SplitText text="من الجمر" tag="span" splitType="words" delay={420} duration={1.3} textAlign="start" className="e" />
          </h1>
          <p className="lede">لحم يتعتّق عندنا، وحطب يولّع من العصر. تعالي عند النار وشوفي القطعة تنشوي من أولها.</p>
          <div className="cta">
            <Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#fire')}>قرّبي من النار</button></Magnet>
            <button className="link" onClick={() => go('#menu')}>القائمة</button>
          </div>
        </div>
        {!mobile && <p className="hint" aria-hidden="true">حرّكي الماوس فوق الجمر ↙</p>}
      </Sec>

      <Sec k="fire" id="fire" pin len={mobile ? 3.6 : 4.2} className="fire" onProgress={onFire}>
        <div className="fire-in">
          <div className="steps">
            {STEPS.map((s, i) => (
              <article className="st" key={s.t}>
                <span className="n">{['الأولى', 'الثانية', 'الثالثة', 'الأخيرة'][i]}</span>
                <h2>{s.t}</h2>
                <p>{s.d}</p>
                {i >= 1 && i <= 2 && (
                  <div className="done">
                    <small>تبينها كيف؟</small>
                    <div className="chips" role="radiogroup" aria-label="درجة الاستواء">{DONE.map((d, k) => <button key={d.n} role="radio" aria-checked={done === k} className={done === k ? 'on' : ''} onClick={() => pick(k)}><i style={{background: d.c}} />{d.n}</button>)}</div>
                    <p className="core"><Counter value={DONE[done].t} locale="ar-SA" fontSize={mobile ? 34 : 46} fontWeight={700} duration={0.5} /><b>°م في القلب</b><span className="m">{DONE[done].m}</span></p>
                  </div>
                )}
                {i === 3 && <ClickSpark sparkColor="#ffb35c" sparkCount={12} sparkRadius={36} style={{width: 'auto', height: 'auto', flex: 'none', display: 'inline-block'}}><button className="btn" onClick={() => go('#menu')}>شوفي القائمة</button></ClickSpark>}
              </article>
            ))}
          </div>
          <div className="bar" aria-hidden="true"><i /></div>
        </div>
      </Sec>

      <section className="menu" id="menu">
        <div className="menu-in">
          <div className="list">
            <p className="eyebrow">القائمة</p>
            <h2>خمس أطباق، كلها تمرّ على النار</h2>
            <ul>{MENU.map(([f, t, p]) => <li key={f}><span>{t}</span><i /><b>{ar(p)} <em>ر.س</em></b></li>)}</ul>
            <p className="note">اسحبي الصور وقلّبيها. القطع توزن قبل الشوي والأسعار شاملة الضريبة.</p>
          </div>
          <div className="pile">
            <Stack layout="fan" visible={4} spread={0.6} tilt={24} radius={18} sendToBackOnClick autoplay autoplayDelay={3400} pauseOnHover
              cards={MENU.map(([f, t]) => <figure className="dish" key={f}><img src={`/demos/restaurant/img/${f}.webp`} alt={t} loading="lazy" decoding="async" draggable={false} /><figcaption>{t}</figcaption></figure>)} />
          </div>
        </div>
      </section>

      <Sec k="book" id="book" className="book">
        <div className="book-in">
          <p className="eyebrow">الحجز</p>
          <h2>طاولتك جنب النار</h2>
          <p>نفتح من ٦ المغرب. الطاولات اللي على الشوّاية ٨ بس، فالحجز لها قبل بيوم.</p>
          <Magnet padding={80} magnetStrength={2.5}><button className="btn big" onClick={() => demoSend('الحجز')}>احجزي طاولة</button></Magnet>
        </div>
        <footer><span>جمر — مطبخ على الحطب</span><span>الخبر، الكورنيش</span><span>يومياً ٦ م – ١ ص</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
