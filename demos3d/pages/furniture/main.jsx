// دِفء — أثاث. Concept: furnish the room before you buy.
// An empty 3D room fills piece by piece as you scroll while the basket adds up. Then it is yours: change the sofa fabric, switch the lamp on, turn the room by hand.
import {useState, useRef, useEffect} from 'react';
import {Experience, Sec, S, mobile, go, clamp} from '@/kit/core.jsx';
import {ElyaTag, Toasts, demoSend, mount, ar} from '@/kit/ui.jsx';
import SplitText from '@/bits/SplitText.jsx';
import Magnet from '@/bits/Magnet.jsx';
import Counter from '@/bits/Counter.jsx';
import ImageTrail from '@/bits/ImageTrail.jsx';
import GlareHover from '@/bits/GlareHover.jsx';
import {PIECES, FABRICS, PHOTOS} from './data.js';
import './style.css';

S.fab = FABRICS[0][1]; S.eve = false; S.yaw = 0;
const sum = (n) => PIECES.slice(0, n).reduce((a, p) => a + p.p, 0);

function App() {
  const [n, setN] = useState(0), [fab, setFab] = useState(0), [eve, setEve] = useState(false);
  const onBuild = (p) => { const c = clamp(Math.floor(p * 6.7 + 0.35), 0, 6); setN((x) => (x === c ? x : c)); };
  const lamp = () => { const v = !eve; setEve(v); S.eve = v; document.documentElement.classList.toggle('eve', v); };
  const fabric = (i) => { setFab(i); S.fab = FABRICS[i][1]; };
  useEffect(() => {                                           // drag sideways on the page to turn the room
    let x0 = null, y0 = 0, base = 0, drag = false;
    const down = (e) => { if (e.target.closest('button,a,input,.gallery')) return; x0 = e.clientX; y0 = e.clientY; base = S.yaw; drag = false; };
    const move = (e) => { if (x0 === null) return; const dx = e.clientX - x0, dy = e.clientY - y0; if (!drag && Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(dy) * 1.3) drag = true; if (drag) S.yaw = clamp(base + dx * 0.006, -0.8, 0.8); };
    const up = () => { x0 = null; };
    addEventListener('pointerdown', down); addEventListener('pointermove', move); addEventListener('pointerup', up); addEventListener('pointercancel', up);
    return () => { removeEventListener('pointerdown', down); removeEventListener('pointermove', move); removeEventListener('pointerup', up); removeEventListener('pointercancel', up); };
  }, []);
  const piece = n ? PIECES[n - 1] : null;
  return (
    <Experience load={() => import('./scene.jsx')} camera={{position: [0, 0, 6.6], fov: 32}} shadows>
      <header className="nav">
        <a className="brand" href="#top">دِفء</a>
        <nav><a href="#build">أثّثي الغرفة</a><a href="#touch">لمستك</a><a href="#rooms">غرف من تنسيقنا</a></nav>
        <button className="pill" onClick={() => go('#order')}>السلة · {ar(6)}</button>
      </header>

      <Sec k="hero" id="top" start="top top" end="bottom top" className="hero">
        <div className="hero-in">
          <p className="eyebrow">أثاث وديكور · معرضنا في الرياض</p>
          <h1 aria-label="غرفة تشبهك، قبل ما تشترين">
            <SplitText text="غرفة تشبهك،" tag="span" splitType="words" delay={110} duration={1.1} textAlign="start" />
            <SplitText text="قبل ما تشترين" tag="span" splitType="words" delay={360} duration={1.1} textAlign="start" className="g" />
          </h1>
          <p className="lede">نفضّي لك الغرفة ونأثّثها قدامك قطعة قطعة. بعدها غيّري القماش، شغّلي الأباجورة، ولفّي الغرفة بيدك.</p>
          <div className="cta"><Magnet padding={60} magnetStrength={3}><button className="btn" onClick={() => go('#build')}>أثّثي الغرفة</button></Magnet><span className="hint">{mobile ? 'اسحبي يمين ويسار تلفّ الغرفة' : 'اسحبي بالماوس يمين ويسار تلفّ الغرفة'}</span></div>
        </div>
      </Sec>

      <Sec k="build" id="build" pin len={mobile ? 5 : 5.6} className="build" onProgress={onBuild}>
        <div className="build-in">
          <ol className="dots" aria-hidden="true">{PIECES.map((p, i) => <li key={p.t} className={i < n ? 'on' : ''} />)}</ol>
          <div className="piece" key={n}>
            <span>{n ? `${ar(n)} من ${ar(6)}` : 'نبدأ من الصفر'}</span>
            <h2>{piece ? piece.t : 'غرفة فاضية'}</h2>
            <p>{piece ? piece.d : 'جدران وأرضية ونافذة. كمّلي تمرير وكل قطعة تنزل في مكانها.'}</p>
            {piece && <b>{ar(piece.p)} ر.س</b>}
          </div>
          <div className="basket"><small>مجموع الغرفة</small><span>{n ? <><Counter value={sum(n)} locale="ar-SA" fontSize={mobile ? 38 : 60} fontWeight={600} duration={0.6} /><em>ر.س</em></> : <i>لسّا ما حطّينا شي</i>}</span></div>
        </div>
      </Sec>

      <Sec k="touch" id="touch" className="touch">
        <div className="touch-in">
          <p className="eyebrow">لمستك</p>
          <h2>نفس الغرفة،<br />بذوقك أنتِ</h2>
          <div className="row"><span>قماش الكنبة</span><div className="fab" role="radiogroup" aria-label="قماش الكنبة">{FABRICS.map(([nm, c], i) => <button key={nm} role="radio" aria-checked={fab === i} aria-label={nm} title={nm} className={fab === i ? 'on' : ''} style={{'--c': c}} onClick={() => fabric(i)} />)}</div><b>{FABRICS[fab][0]}</b></div>
          <div className="row"><span>الأباجورة</span><button className={'sw' + (eve ? ' on' : '')} role="switch" aria-checked={eve} onClick={lamp}><i /></button><b>{eve ? 'شغّالة، والجو مسائي' : 'مطفية'}</b></div>
          <p className="fine">الألوان على الشاشة تقريبية. نرسل لك عيّنات القماش للبيت قبل ما تعتمدين.</p>
        </div>
      </Sec>

      <section className="rooms" id="rooms">
        <div className="rooms-h"><p className="eyebrow">غرف من تنسيقنا</p><h2>{mobile ? 'مرّري إصبعك هنا' : 'حرّكي الماوس هنا'}</h2><p>كل حركة تطلّع لك غرفة.</p></div>
        <div className="gallery"><ImageTrail items={PHOTOS.map((f) => `/demos/furniture/img/${f}-s.webp`)} size={mobile ? 150 : 250} aspectRatio={1.3} radius={14} threshold={mobile ? 50 : 90} lifetime={0.9} rotation={8} sizeVariance={0.2} /></div>
      </section>

      <Sec k="order" id="order" className="order">
        <div className="order-in">
          <p className="eyebrow">السلة</p>
          <h2>الغرفة كاملة</h2>
          <ul className="list">{PIECES.map((p, i) => <li key={p.t}><span>{p.t}{i === 1 && <i> · {FABRICS[fab][0]}</i>}</span><b>{ar(p.p)}</b></li>)}</ul>
          <div className="tot"><span>المجموع</span><b>{ar(sum(6))} <em>ر.س</em></b></div>
          <p className="fine">التوصيل والتركيب داخل الرياض مشمول. المقاسات تتأكد بزيارة قبل الطلب.</p>
          <GlareHover width="auto" height="auto" background="transparent" borderRadius="14px" borderColor="transparent" glareColor="#ffffff" glareOpacity={0.4} glareSize={260} style={{display: 'inline-grid'}}><button className="btn" onClick={() => demoSend('الطلب')}>اطلبي زيارة قياس</button></GlareHover>
        </div>
        <footer><span>دِفء — أثاث وديكور</span><span>الرياض، حي الياسمين</span><span>يومياً ١٠ ص – ١١ م</span></footer>
      </Sec>
      <ElyaTag /><Toasts />
    </Experience>
  );
}
mount(App);
