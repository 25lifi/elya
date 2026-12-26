// The 3D layer of the official Élya site.
// One fixed canvas sits behind the page. Objects follow real page elements marked data-3d="…", so the layout stays in
// HTML/CSS and the 3D always lands in the right place on every screen size.
//   data-3d="hero"   home page: a realistic laptop and phone on a dark table, each playing a real site we built
//   data-3d="sofa"   furniture world: an open-licence velvet sofa (see docs/IMAGE-CREDITS.md) that turns with the scroll
//   data-3d="perfume" perfume world: a glass bottle whose cap lifts as the page scrolls
//   data-3d="mark"   the Élya "e" alone, as a polished sculpture
//   data-3d="build"  the order page: a small site that assembles itself from the visitor's choices
import {createRoot} from 'react-dom/client';
import {useMemo, useRef, useEffect, useState, Suspense} from 'react';
import gsap from 'gsap';
import {SVGLoader} from 'three/examples/jsm/loaders/SVGLoader.js';
import {Stage, THREE, useFrame, useThree, glBusy} from '@/kit/stage.jsx';
import {Environment, Lightformer} from '@react-three/drei';
import {Sofa, Perfume} from './worlds.jsx';
import {Phone, Laptop, useScreen, useBlob, Blob, PH, LW, LD} from './devices.jsx';
import {S, mobile, damp, clamp, ss, bell} from '@/kit/store.js';

const E_BODY = 'M229 772Q166 772 122.0 745.0Q78 718 55.5 673.5Q33 629 33 579Q33 519 62.0 471.0Q91 423 141.0 394.0Q191 365 254 365Q313 365 346.0 393.0Q379 421 379 480Q379 493 377.0 501.0Q375 509 368 509H286Q289 451 272.5 418.0Q256 385 218 385Q173 385 147.5 426.5Q122 468 122 537Q122 595 140.0 637.5Q158 680 193.0 704.0Q228 728 279 728Q310 728 331.0 719.5Q352 711 376 698Q378 696 381.5 700.0Q385 704 383 707Q347 742 309.5 757.0Q272 772 229 772Z';
const E_BAR = 'M93 510 92 493 314 489V509Z';
const STAR = 'M0,-60 C6,-12 12,-6 60,0 C12,6 6,12 0,60 C-6,12 -12,6 -60,0 C-12,-6 -6,-12 0,-60Z';
const LAV = '#d6c4e5';

// SVG outline → solid with rounded edges. `box` = [cx, cy, height] of the artwork, so separate parts stay aligned.
function solid(d, box, depth, bevel, seg = 20) {
  const paths = new SVGLoader().parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${d}"/></svg>`).paths;
  const shapes = paths.flatMap((p) => p.toShapes(true));
  const g = new THREE.ExtrudeGeometry(shapes, {depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * 0.7, bevelSegments: 8, curveSegments: seg});
  g.translate(-box[0], -box[1], -depth / 2); g.rotateX(Math.PI); g.scale(1 / box[2], 1 / box[2], 1 / box[2]);
  g.computeVertexNormals();
  // Flat faces of polished metal mirror one patch of the room and read as plastic. Bending their normals a little, as if
  // the face were gently domed, gives them the soft gradient real polished metal has.
  const p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3();
  for (let i = 0; i < n.count; i++) {
    const nz = n.getZ(i); if (Math.abs(nz) < 0.98) continue;
    v.set(n.getX(i) + p.getX(i) * 0.5, n.getY(i) + p.getY(i) * 0.5, nz).normalize(); n.setXYZ(i, v.x, v.y, v.z);
  }
  return g;
}

// Where a page element sits, in world units at z = 0.
function useAnchor(sel) {
  const el = useMemo(() => document.querySelector(sel), [sel]);
  const {viewport: vp, size} = useThree();
  return () => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    if (r.bottom < -80 || r.top > size.height + 80 || r.width < 2) return null;
    const u = vp.width / size.width;
    return {x: (r.left + r.width / 2 - size.width / 2) * u, y: -(r.top + r.height / 2 - size.height / 2) * u, w: r.width * u, h: r.height * u};
  };
}

// Studio light for the still life: one big soft key from above, a lavender strip and a warm strip. The contrast between
// them is what makes polished metal and glass read as real.
function Lux() {
  return (
    <Environment resolution={mobile ? 256 : 512} frames={1}>
      <color attach="background" args={['#0b0710']} />
      <Lightformer form="rect" intensity={2.6} color="#f1e9ff" position={[-7, 1.5, 6]} scale={[5, 9, 1]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={0.3} color="#d9c9f2" position={[0, 0, 10]} scale={[6, 12, 1]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={2.2} color="#ffe9d6" position={[8, 6, 4]} scale={[4, 5, 1]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={6} color="#ffffff" position={[0, 7, 1]} scale={[10, 6, 1]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={9} color="#cdb6ff" position={[-8, 1.5, -1]} scale={[1.4, 10, 1]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={5} color="#ffe6cf" position={[8, 0.5, -2]} scale={[2, 8, 1]} target={[0, 0, 0]} />
      <Lightformer form="rect" intensity={0.6} color="#6b4f96" position={[0, -6, 0]} scale={[16, 16, 1]} target={[0, 0, 0]} />
    </Environment>
  );
}
function useMetal() {
  return useMemo(() => new THREE.MeshPhysicalMaterial({color: '#ece4f6', metalness: 1, roughness: 0.16, envMapIntensity: 1.2}), []);
}

// The Élya mark as a polished sculpture, with its small star fixed at the upper corner as in the logo.
function Sculpture({mat}) {
  const body = useMemo(() => solid(E_BODY, [208, 568, 407], 40, 12, 28), []);
  const bar = useMemo(() => solid(E_BAR, [208, 568, 407], 32, 8, 4), []);
  const star = useMemo(() => solid(STAR, [0, 0, 120], 10, 5, 10), []), sr = useRef();
  useFrame((st) => { if (sr.current) sr.current.rotation.y = st.clock.elapsedTime * 0.5; });
  return (
    <>
      <mesh geometry={body} material={mat} />
      <mesh geometry={bar} material={mat} />
      <mesh ref={sr} geometry={star} material={mat} position={[0.47, 0.44, 0.02]} scale={0.13} />
    </>
  );
}

// Home page: a laptop and a phone on a dark table, each playing a real site. The lid opens as the page arrives, the
// pair turns a little with the pointer and swings away as the page scrolls on.
function Hero() {
  const sel = '[data-3d="hero"]', at = useAnchor(sel), g = useRef(), rig = useRef(), lid = useRef(), ph = useRef(), t0 = useRef(null);
  const lap = useScreen('/assets/img/hero-laptop.webp', '/assets/video/hero-laptop.mp4', sel, {live: !mobile});
  const scr = useScreen('/assets/img/hero-screen.webp', '/assets/video/hero-screen.mp4', sel);
  const shadow = useBlob('rgba(0,0,0,0.9)'), spill = useBlob('rgba(255,206,160,0.55)');
  useFrame((st, dt) => {
    const o = g.current, a = at(); if (!o) return;
    o.visible = !!a; if (!a) return;
    const t = st.clock.elapsedTime; if (t0.current === null) t0.current = t;
    const k = ss(0.3, 2.4, t - t0.current), sc = clamp((window.scrollY || 0) / innerHeight, 0, 2);
    const fit = Math.min(a.w / (mobile ? 5.35 : 4.25), a.h / 2.75);   // a phone shows the pair whole, as its still picture does
    o.position.set(a.x - 0.1 * fit, a.y - 1.0 * fit, 0); o.scale.setScalar(damp(o.scale.x, fit, 6, dt));
    const r = rig.current;
    r.rotation.y = damp(r.rotation.y, 0.46 + S.mx * 0.16 + Math.sin(t * 0.3) * 0.03 - sc * 0.7, 4, dt);
    r.rotation.x = damp(r.rotation.x, 0.25 - S.my * 0.06 + sc * 0.1, 4, dt);
    lid.current.rotation.x = -(0.42 + 1.5 * k) + sc * 0.5;
    ph.current.rotation.y = damp(ph.current.rotation.y, -0.42 + S.mx * 0.14, 4, dt);
  });
  const open = (e) => { if (e.nativeEvent.target.closest?.('a,button,input,select,textarea,label,.nav,.srm')) return; e.stopPropagation(); const w = document.querySelector('.world'), y = w && w.getBoundingClientRect().top + scrollY + 2; if (w) (S.lenis ? S.lenis.scrollTo(y, {duration: 1.6}) : scrollTo({top: y, behavior: 'smooth'})); };
  const hand = {onClick: open, onPointerOver: () => (document.body.style.cursor = 'pointer'), onPointerOut: () => (document.body.style.cursor = '')};
  return (
    <group ref={g} visible={false}>
      <group ref={rig} rotation={[0.25, 0.46, 0]}>
        <Blob tex={shadow} size={[LW + 1.5, LD + 1.5]} position={[0, 0.002, 0.05]} />
        <Blob tex={spill} size={[4.6, 3]} position={[0, 0.004, 1.5]} add opacity={0.5} />
        <group {...hand}><Laptop tex={lap} lid={lid} label="elyaweb · نماذج حية" /></group>
        <Blob tex={shadow} size={[1.5, 0.8]} position={[1.78, 0.003, 1.0]} opacity={0.9} />
        <group ref={ph} position={[1.78, PH / 2 + 0.004, 1.0]} rotation={[-0.06, -0.42, 0]} {...hand}><Phone tex={scr} /></group>
      </group>
    </group>
  );
}

// Mount a heavy scene only once its page element is close to the screen.
function Near({sel, children}) {
  const [on, setOn] = useState(false);
  useEffect(() => { const el = document.querySelector(sel); if (!el) return; const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { glBusy(); setOn(true); io.disconnect(); } }, {rootMargin: '120% 0px'}); io.observe(el); return () => io.disconnect(); }, []);
  return on ? <Suspense fallback={null}>{children}</Suspense> : null;
}

// Inner pages: the mark alone.
function Mark() {
  const at = useAnchor('[data-3d="mark"]'), g = useRef(), spin = useRef({v: 0}), mat = useMetal();
  useFrame((st, dt) => {
    const o = g.current, a = at(); if (!o) return;
    o.visible = !!a; if (!a) return;
    const fit = Math.min(a.w / 1.7, a.h / 1.4), t = st.clock.elapsedTime, sc = clamp((window.scrollY || 0) / innerHeight, 0, 2);
    o.position.set(a.x, a.y + Math.sin(t * 0.9) * 0.03 * fit, 0); o.scale.setScalar(damp(o.scale.x, fit, 6, dt));
    const m = o.children[0];
    m.rotation.y = damp(m.rotation.y, S.mx * 0.5 + Math.sin(t * 0.5) * 0.16 + sc * 1.4 + spin.current.v, 5, dt);
    m.rotation.x = damp(m.rotation.x, -S.my * 0.28 + sc * 0.25, 5, dt);
  });
  const twirl = (e) => { if (e.nativeEvent.target.closest?.('a,button,input,select,textarea,label,.nav,.srm')) return; gsap.to(spin.current, {v: spin.current.v + Math.PI * 2, duration: 1.5, ease: 'power3.out'}); };
  return <group ref={g} visible={false}><group onClick={twirl}><Sculpture mat={mat} /></group></group>;
}

// Order page: glossy plates stack up as pages are added; the chosen colours tint the top one.
function Build() {
  const at = useAnchor('[data-3d="build"]'), g = useRef(), slabs = useRef([]);
  const geo = useMemo(() => new THREE.BoxGeometry(1, 0.035, 0.66), []);
  const mats = useMemo(() => Array.from({length: 12}, () => new THREE.MeshPhysicalMaterial({color: '#2e1040', metalness: 0.2, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08})), []);
  const lineMat = useMemo(() => new THREE.MeshBasicMaterial({color: LAV, toneMapped: false}), []);
  const cA = useMemo(() => new THREE.Color(), []), cB = useMemo(() => new THREE.Color(), []);
  useFrame((st, dt) => {
    const o = g.current, a = at(); if (!o) return;
    o.visible = !!a; if (!a) return;
    const od = S.order || {pages: 3, pal: null, feats: 0, two: false}, n = clamp(od.pages || 1, 1, 12), t = st.clock.elapsedTime;
    const fit = Math.min(a.w / 1.7, a.h / 1.25);
    o.position.set(a.x, a.y - 0.04 * fit, 0); o.scale.setScalar(damp(o.scale.x, fit, 6, dt));
    o.rotation.y = damp(o.rotation.y, -0.62 + S.mx * 0.35 + Math.sin(t * 0.4) * 0.08, 4, dt); o.rotation.x = damp(o.rotation.x, 0.5 - S.my * 0.12, 4, dt);
    const pal = od.pal || ['#21082F', '#D6C4E5', '#F8F6F1'], gap = Math.min(0.085, 0.62 / n);
    cA.set(pal[0]); cB.set(pal[1]); lineMat.color.lerp(cB, 1 - Math.exp(-5 * dt));
    for (let i = 0; i < 12; i++) {
      const s = slabs.current[i]; if (!s) continue; const on = i < n;
      s.position.y = damp(s.position.y, on ? (i - (n - 1) / 2) * gap : 0.9, 7, dt);
      s.position.x = damp(s.position.x, on ? (i - (n - 1) / 2) * 0.03 : 0, 7, dt);
      const k = damp(s.scale.x, on ? 1 : 0.001, 8, dt); s.scale.setScalar(k); s.visible = k > 0.01;
      mats[i].color.lerp(i === n - 1 ? cB : cA, 1 - Math.exp(-5 * dt));
      mats[i].emissive.copy(cB).multiplyScalar(i === n - 1 ? 0.12 : 0.04);
    }
    const top = slabs.current[n - 1]; const lines = o.children[1];
    if (top && lines) { lines.position.set(top.position.x, top.position.y + 0.022, 0); }
    const sh = o.children[2]; if (sh) { const k = damp(sh.scale.x, od.two ? 1 : 0.001, 8, dt); sh.scale.setScalar(k); sh.visible = k > 0.01; sh.position.y = (-(n - 1) / 2) * gap - 0.02; }
  });
  return (
    <group ref={g} visible={false}>
      <group>{mats.map((m, i) => <mesh key={i} ref={(o) => (slabs.current[i] = o)} geometry={geo} material={m} scale={0.001} />)}</group>
      <group>
        <mesh position={[0.26, 0, -0.22]} material={lineMat}><boxGeometry args={[0.34, 0.006, 0.05]} /></mesh>
        <mesh position={[-0.2, 0, -0.03]} material={lineMat}><boxGeometry args={[0.46, 0.006, 0.2]} /></mesh>
        <mesh position={[0.3, 0, 0.02]} material={lineMat}><boxGeometry args={[0.26, 0.006, 0.03]} /></mesh>
        <mesh position={[0.3, 0, 0.1]} material={lineMat}><boxGeometry args={[0.26, 0.006, 0.03]} /></mesh>
        <mesh position={[0.35, 0, 0.21]} material={lineMat}><boxGeometry args={[0.16, 0.006, 0.06]} /></mesh>
      </group>
      <mesh scale={0.001} rotation={[0, 0, 0]} position={[0.12, 0, 0.12]}><boxGeometry args={[1, 0.02, 0.66]} /><meshStandardMaterial color={LAV} transparent opacity={0.28} /></mesh>
    </group>
  );
}

// Stop drawing when nothing 3D is on screen (saves battery on phones); wake up on scroll.
function Sleep() {
  const {setFrameloop, invalidate} = useThree(), idle = useRef(0), off = useRef(false);
  const els = useMemo(() => [...document.querySelectorAll('[data-3d]')], []);
  const seen = () => els.some((e) => { const r = e.getBoundingClientRect(); return r.bottom > -120 && r.top < innerHeight + 120; });
  useEffect(() => {
    const wake = () => { if (off.current && seen()) { off.current = false; idle.current = 0; setFrameloop('always'); } };
    addEventListener('scroll', wake, {passive: true}); addEventListener('resize', wake);
    return () => { removeEventListener('scroll', wake); removeEventListener('resize', wake); };
  }, []);
  useFrame((_, dt) => { idle.current = seen() ? 0 : idle.current + dt; if (idle.current > 0.6 && !off.current) { off.current = true; setFrameloop('never'); invalidate(); } });
  return null;
}

function Scene() {
  const has = (k) => !!document.querySelector(`[data-3d="${k}"]`);
  return (
    <>
      <Lux />
      <ambientLight intensity={0.25} />
      <directionalLight position={[3, 4, 5]} intensity={1.2} color="#fff6ee" />
      {has('hero') && <Hero />}
      {has('sofa') && <Near sel='[data-3d="sofa"]'><Sofa /></Near>}
      {has('perfume') && <Near sel='[data-3d="perfume"]'><Perfume /></Near>}
      {has('mark') && <Mark />}
      {has('build') && <Build />}
      <Sleep />
    </>
  );
}

export function mount() {
  const el = document.createElement('div'); el.className = 'fx-gl'; el.setAttribute('aria-hidden', 'true');
  const tint = document.querySelector('.fx-tint'); tint ? tint.after(el) : document.body.prepend(el);   // colour layers of the worlds stay behind the canvas
  createRoot(el).render(<Stage camera={{position: [0, 0, 6.6], fov: 32}}><Scene /></Stage>);
}
