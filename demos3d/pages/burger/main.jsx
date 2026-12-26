// طبقة — سماش برجر. Realistic edition: real photography shown in depth, with a camera, focus and light that move.
import {useEffect, useRef, useState} from 'react';
import {useElyaScroll, Sec, S, go, gsap, useGSAP, mobile, reduced} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import {startBack} from './back.js';
import {STORY, BURGERS, ADDS, SIDES} from './data.js';
import './style.css';

const IMG = '/demos/burger/img/r/';
const Lines = ({as: T = 'h2', children, className = ''}) => <T className={'lines ' + className}>{[].concat(children).map((l, i) => <span className="ln" key={i}><span style={{'--i': i}}>{l}</span></span>)}</T>;

function App() {
  useElyaScroll();
  const cv = useRef(null), root = useRef(null);
  const [act, setAct] = useState(0), [pick, setPick] = useState('smash'), [adds, setAdds] = useState({});
  useEffect(() => startBack(cv.current) || undefined, []);
  useEffect(() => { S.pick = pick; }, [pick]);
  // text arrives as you reach it
  useGSAP(() => {
    gsap.utils.toArray('.rv').forEach((el) => gsap.fromTo(el, {autoAlpha: 0, y: 28}, {autoAlpha: 1, y: 0, duration: 1.1, ease: 'power3.out', scrollTrigger: {trigger: el, start: 'top 88%'}}));
    gsap.utils.toArray('.lines.io').forEach((el) => gsap.fromTo(el.querySelectorAll('.ln > span'), {yPercent: 115}, {yPercent: 0, duration: 1.15, ease: 'power4.out', stagger: 0.09, scrollTrigger: {trigger: el, start: 'top 86%'}}));
  }, {scope: root});
  const onStory = (p) => setAct(Math.min(STORY.length - 1, Math.floor(p * STORY.length)));
  const B = BURGERS.find((b) => b.k === pick), total = B.p + ADDS.reduce((a, x) => a + (adds[x.id] ? x.p : 0), 0);
  const C = STORY[act];
  return (
    <div className="exp" ref={root}>
      <div className="gl dp" aria-hidden="true">
        <picture className="poster"><source media="(max-width: 820px)" srcSet={IMG + 'smash-m.webp'} /><img src={IMG + 'smash.webp'} alt="" fetchPriority="high" /></picture>
        <canvas ref={cv} />
      </div>
      <div className="dom">
        <header className="nav">
          <a className="brand" href="#top" onClick={(e) => { e.preventDefault(); go('#top'); }}>طبقة<small>SMASH BURGER</small></a>
          <nav><a href="#story">القصة</a><a href="#menu">المنيو</a><a href="#visit">الفرع</a></nav>
          <button className="pill" onClick={() => go('#menu')}>اطلب</button>
        </header>

        <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
          <div className="hero-in">
            <p className="eyebrow"><i />سماش برجر · جدة</p>
            <Lines as="h1" className="in">{['طبقة', 'فوق طبقة']}</Lines>
            <p className="lede">لحم بقري طازج ينكبس على صاج حامي لين يتكرمل، وفوقه شيدر يذوب وهو على النار.</p>
            <div className="cta">
              <button className="btn" onClick={() => go('#menu')}>اطلب الحين</button>
              <a className="lnk" href="#story" onClick={(e) => { e.preventDefault(); go('#story'); }}>وش يميّزنا</a>
            </div>
          </div>
          <ul className="facts">
            <li><b>{ar(120)}<small>غ</small></b>لحم طازج بكل قرص</li>
            <li><b>{ar(90)}<small>ث</small></b>على صاج حامي</li>
            <li><b>{ar(8)}<small>د</small></b>وطلبك جاهز</li>
          </ul>
        </Sec>

        <Sec k="story" id="story" pin len={mobile ? 3.2 : 3.6} className="story" onProgress={onStory}>
          <div className="st-in">
            <p className="eyebrow"><i />وش داخل البرجر</p>
            <div className="st-now" key={act}>
              <span className="st-n">{ar(act + 1).padStart(2, '٠')}</span>
              <h2>{C.n}</h2>
              <p>{C.d}</p>
            </div>
            <ol className="st-steps" aria-hidden="true">{STORY.map((s, i) => <li key={s.k} className={i === act ? 'on' : i < act ? 'done' : ''}><i />{s.n}</li>)}</ol>
          </div>
        </Sec>

        <Sec k="pick" id="menu" className="pick">
          <div className="pk-in">
            <p className="eyebrow rv"><i />المنيو</p>
            <Lines className="io">{['اختار برجرك']}</Lines>
            <div className="pk-tabs" role="tablist" aria-label="أنواع البرجر">
              {BURGERS.map((b) => <button key={b.k} role="tab" aria-selected={b.k === pick} className={b.k === pick ? 'on' : ''} onClick={() => setPick(b.k)}>{b.n}</button>)}
            </div>
            <div className="pk-card" key={pick}>
              <h3>{B.n}</h3>
              {B.tag && <span className="pk-tag">{B.tag}</span>}
              <p>{B.d}</p>
            </div>
            <div className="pk-adds">
              <span>أضف عليه</span>
              {ADDS.map((x) => <button key={x.id} className={adds[x.id] ? 'on' : ''} aria-pressed={!!adds[x.id]} onClick={() => setAdds((a) => ({...a, [x.id]: !a[x.id]}))}>{x.n}<b>+{ar(x.p)}</b></button>)}
            </div>
            <div className="pk-total">
              <div><small>المجموع</small><strong key={total}>{ar(total)}<em>ر.س</em></strong></div>
              <button className="btn" onClick={() => demoSend('الطلب')}>أضف للطلب</button>
            </div>
          </div>
        </Sec>

        <section className="sides" id="sides">
          <div className="sd-in">
            <figure className="sd-ph rv"><img src={IMG + (mobile ? 'fries-m.webp' : 'fries.webp')} alt="بطاطس مقلية في سلة معدنية على طاولة خشب" loading="lazy" width="2000" height="1600" /></figure>
            <div className="sd-list">
              <p className="eyebrow rv"><i />جنب البرجر</p>
              <Lines className="io">{['والباقي', 'على نفس المستوى']}</Lines>
              <ul>{SIDES.map((s) => <li key={s.n} className="rv"><div><h3>{s.n}</h3><p>{s.d}</p></div><b>{ar(s.p)}<small>ر.س</small></b></li>)}</ul>
            </div>
          </div>
        </section>

        <Sec k="visit" id="visit" className="visit">
          <div className="vs-in">
            <p className="eyebrow rv"><i />الفرع</p>
            <Lines className="io">{['تعال', 'جرّبه حار']}</Lines>
            <dl className="rv">
              <div><dt>العنوان</dt><dd>شارع التحلية، جدة</dd></div>
              <div><dt>الدوام</dt><dd>كل يوم من {ar(12)} الظهر إلى {ar(2)} الفجر</dd></div>
              <div><dt>التوصيل</dt><dd>داخل جدة خلال {ar(35)} دقيقة</dd></div>
            </dl>
          </div>
        </Sec>

        <Sec k="order" id="order" className="order">
          <div className="or-in">
            <Lines className="io">{['جوعان؟']}</Lines>
            <p className="rv">نجهّزه في {ar(8)} دقايق. استلمه من الفرع أو يوصلك.</p>
            <button className="btn xl rv" onClick={() => demoSend('الطلب')}>اطلب الحين</button>
          </div>
          <footer>طبقة · سماش برجر · جدة</footer>
        </Sec>
      </div>
      <ElyaTag /><Toasts />
    </div>
  );
}
mount(App);
