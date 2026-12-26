// Élya film stage (studio only, never shipped to the public site).
// A dim room, a desk, the realistic laptop and phone from the site hero, and a camera that moves around them while
// the screens play footage filmed from the real pages. studio3/stage_film.js drives it one frame at a time:
//   await __load(spec)   → loads the clip description and the screen footage
//   await __render(i)    → draws frame i (camera, lid, screens, captions) and resolves when it is on the canvas
import {createRoot} from 'react-dom/client';
import {useRef, useMemo, useState} from 'react';
import {Canvas, useFrame, useThree} from '@react-three/fiber';
import {Environment, Lightformer, MeshReflectorMaterial} from '@react-three/drei';
import * as THREE from 'three';
import {Phone, Laptop, useBlob, Blob, PH, LW, LD} from './devices.jsx';

const C = {t: 0, spec: null, advance: null, seqs: {}};

const EASE = {lin: (u) => u, sine: (u) => -(Math.cos(Math.PI * u) - 1) / 2, out: (u) => 1 - Math.pow(1 - u, 3), inOut: (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2), cut: (u) => (u >= 1 ? 1 : 0)};
// keys: [[t, ...values, ease?]] → values at time t. A key whose ease is "cut" is jumped to, not travelled to.
function key(keys, t) {
  if (!keys || !keys.length) return null;
  const vals = (k) => k.slice(1).filter((v) => typeof v === 'number');
  if (t <= keys[0][0]) return vals(keys[0]);
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1], b = keys[i]; if (t > b[0]) continue;
    const e = typeof b[b.length - 1] === 'string' ? b[b.length - 1] : 'sine', u = EASE[e]((t - a[0]) / Math.max(1e-6, b[0] - a[0])), A = vals(a), B = vals(b);
    return A.map((v, j) => v + (B[j] - v) * u);
  }
  return vals(keys[keys.length - 1]);
}

// A screen fed by a numbered frame sequence, so what it shows depends only on the clip time.
class Seq {
  constructor(o) { Object.assign(this, {start: 0, fps: 30, from: 0, rate: 1, count: 1e9}, o); this.tex = new THREE.Texture(); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 16; this.i = -1; this.cache = new Map(); }
  // cuts: [[clipTime, frameIndex, otherSeq?]] — jump to that frame at that moment; a third value plays another footage folder from there
  index(t) {
    const cs = this.cuts || [], cut = cs.filter((c) => t >= c[0]).pop();      // a cut may also carry [3] how many frames that footage has and [4] its own speed
    const base = cut ? cut[1] + Math.max(0, t - cut[0]) * this.fps * (cut[4] || this.rate) : (t - this.from) * this.fps * this.rate, other = cut && cut[2];
    return [other || this.seq, (other ? 0 : this.start) + Math.min(((cut && cut[3]) || this.count) - 1, Math.max(0, Math.round(base)))];
  }
  async at(t) {
    const [dir, n] = this.index(t), i = dir + n; if (i === this.i) return; this.i = i;
    let img = this.cache.get(i);
    if (!img) { img = new Image(); img.src = `${dir}/f${String(n).padStart(5, '0')}.jpg`; await img.decode(); this.cache.set(i, img); if (this.cache.size > 40) this.cache.delete(this.cache.keys().next().value); }
    const was = this.tex.image; if (was && (was.width !== img.width || was.height !== img.height)) this.tex.dispose();      // footage of another size needs a fresh GPU texture
    this.tex.image = img; this.tex.needsUpdate = true;
  }
}

// The room's look can change from clip to clip: desk colour and shine, the three soft lights, and an optional wash of light on the far wall.
const LOOK = {bg: '#050406', desk: '#070608', mirror: 0.7, rough: 0.55, L: '#cfd8ff', LI: 1.1, R: '#ffd7b0', RI: 0.9, top: '#ffffff', TI: 0.38, key: '#c9d4ff', KI: 0.35, wall: null, wallA: 0.35, wallY: 4.5, spill: 'rgba(210,205,255,0.5)'};
function wash() {
  const c = document.createElement('canvas'); c.width = 256; c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(128, 64, 0, 128, 64, 128);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,.42)'); g.addColorStop(0.7, 'rgba(255,255,255,.1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.setTransform(1, 0, 0, 0.5, 0, 0); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c);
}

function Room({k}) {
  const w = useMemo(wash, []);
  return (
    <>
      <Environment resolution={512} frames={1}>
        <color attach="background" args={[k.bg]} />
        <Lightformer form="rect" intensity={k.LI} color={k.L} position={[-8, 3, 2]} scale={[2, 8, 1]} target={[0, 0.8, 0]} />
        <Lightformer form="rect" intensity={k.RI} color={k.R} position={[8, 2.5, -3]} scale={[1.6, 7, 1]} target={[0, 0.8, 0]} />
        <Lightformer form="rect" intensity={k.TI} color={k.top} position={[0, 9, 2]} scale={[8, 5, 1]} target={[0, 0, 0]} />
      </Environment>
      <ambientLight intensity={0.06} />
      <directionalLight position={[-6, 5, 3]} intensity={k.KI} color={k.key} />
      <mesh rotation-x={-Math.PI / 2} position-y={-0.001}>
        <planeGeometry args={[80, 80]} />
        <MeshReflectorMaterial resolution={1024} mirror={k.mirror} mixBlur={6} mixStrength={1.6} blur={[360, 120]} roughness={k.rough} metalness={0.25} color={k.desk} depthScale={0.6} minDepthThreshold={0.4} maxDepthThreshold={1.4} />
      </mesh>
      {k.wall && <mesh position={[0, k.wallY, -17]}><planeGeometry args={[46, 20]} /><meshBasicMaterial map={w} color={k.wall} transparent opacity={k.wallA} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} fog={false} /></mesh>}
    </>
  );
}

function Clip() {
  const st = useThree(); C.advance = st.advance; C.gl = st.gl;
  const lid = useRef(), ph = useRef(), phm = useRef(), phs = useRef(), lap = useRef(), [lab, setLab] = useState((C.spec && C.spec.label) || 'elyaweb'); C.setLabel = setLab;
  const s = C.spec, k = {...LOOK, ...(s.look || {})}, P = s.phoneAt || [2.15, 0, 1.05, -0.5];
  const shadow = useBlob('rgba(0,0,0,0.92)'), spill = useBlob(k.spill);
  // priority -1: this runs before the desk's own pass, so the reflection never lags a cut by one frame
  useFrame(({camera}) => {
    const s = C.spec, t = C.t; if (!s) return;
    const c = key(s.cam, t), n = s.shake ?? 1;
    const hx = (Math.sin(t * 1.3) + Math.sin(t * 2.1 + 1.7) * 0.5) * 0.014 * n, hy = (Math.sin(t * 1.7 + 0.4) + Math.sin(t * 2.9) * 0.4) * 0.011 * n;
    camera.position.set(c[0] + hx, c[1] + hy, c[2]); camera.fov = c[6]; camera.lookAt(c[3] + hx * 0.5, c[4] + hy * 0.5, c[5]);
    camera.rotation.z += Math.sin(t * 0.9 + 2) * 0.0035 * n + (c[7] || 0); camera.updateProjectionMatrix();
    if (lid.current) lid.current.rotation.x = -(key(s.lid, t) || [1.92])[0];
    const on = (q) => ((key(s.show?.[q], t) || [1])[0] > 0.5);   // show: {phone: [[t, 0|1, 'cut'], …]} hides a device for some shots
    if (ph.current) ph.current.visible = on('phone'); if (lap.current) lap.current.visible = on('laptop');
    // phk: [[t, x, lift, z, turn, tilt, ease]] moves the phone (tilt -1.57 lays it on the desk); lapk: [[t, x, z, turn, ease]] moves the laptop
    const p = key(s.phk, t) || [P[0], P[1], P[2], P[3], -0.08];
    if (ph.current && phm.current) { const rx = p[4] ?? -0.08; ph.current.position.set(p[0], 0, p[2]);
      phm.current.position.y = (PH / 2) * Math.abs(Math.cos(rx)) + 0.045 * Math.abs(Math.sin(rx)) + 0.004 + p[1]; phm.current.rotation.set(rx, p[3], 0, 'YXZ');
      if (phs.current) phs.current.material.opacity = 0.9 * Math.max(0, 1 - p[1] / 1.6); }
    const l = key(s.lapk, t); if (l && lap.current) { lap.current.position.set(l[0], 0, l[1]); lap.current.rotation.y = l[2]; }
    const ex = key(s.expo, t); if (ex) C.gl.toneMappingExposure = ex[0] * (s.exposure ?? 1);
  }, -1);
  return (
    <>
      <Room k={k} />
      <group ref={lap}>
        <Blob tex={shadow} size={[LW + 1.6, LD + 1.6]} position={[0, 0.003, 0.05]} />
        <Blob tex={spill} size={[5.4, 3.6]} position={[0, 0.005, 1.7]} add opacity={0.55} />
        <Laptop tex={C.seqs.laptop?.tex} lid={lid} label={lab} glow={s.glow ?? 1} spill={s.spill ?? 3} />
      </group>
      <group ref={ph} position={[P[0], 0, P[2]]}>
        <Blob ref={phs} tex={shadow} size={[1.5, 0.8]} position={[0, 0.004, 0]} opacity={0.9} />
        <Blob tex={spill} size={[2.2, 1.5]} position={[0.1, 0.006, 0.6]} add opacity={0.35} />
        <group ref={phm} position={[0, PH / 2 + 0.004, 0]} rotation={[-0.08, P[3], 0]}><Phone tex={C.seqs.phone?.tex} /></group>
      </group>
    </>
  );
}

/* captions: plain HTML above the canvas, placed by clip time.
   fx: rise (default) | blur | slam | pop | left | right | wipe | none.   words: 0.09 → the line arrives word by word, that many seconds apart.
   press: [t, …] → the element dips as if pressed (the end-card button).   style: extra inline CSS for one-off placement. */
const ov = document.getElementById('ov');
function texts(spec) {
  ov.innerHTML = '';
  return (spec.text || []).map((x) => {
    const el = document.createElement('div'); el.className = 'tx ' + (x.cls || 'cap') + ' ' + (x.pos || 'top'); el.innerHTML = x.html || ''; if (x.text) el.textContent = x.text; if (x.style) el.style.cssText += ';' + x.style;
    let ws = null;
    if (x.words || x.wt) { ws = []; const walk = (n) => { for (const c of [...n.childNodes]) {
      if (c.nodeType === 3) { const fr = document.createDocumentFragment(); c.textContent.split(/(\s+)/).reduce((o, q) => { const L = /^[A-Za-z0-9][A-Za-z0-9.\/+-]*$/; if (L.test(q) && o.length > 1 && /^\s+$/.test(o[o.length - 1]) && L.test(o[o.length - 2].split(' ').pop())) { o.pop(); o[o.length - 1] += ' ' + q; } else o.push(q); return o; }, []).forEach((q) => { if (!q) return; if (/^\s+$/.test(q)) fr.append(' '); else { const w = document.createElement('span'); w.className = 'w'; w.textContent = q; ws.push(w); fr.append(w); } }); c.replaceWith(fr); }
      else if (c.nodeType === 1) walk(c); } }; walk(el); }
    ov.append(el); return {...x, el, ws};
  });
}
const cl = (v) => Math.min(1, Math.max(0, v)), eo = (k) => 1 - Math.pow(1 - k, 3), back = (k) => 1 + 2.70158 * Math.pow(k - 1, 3) + 1.70158 * Math.pow(k - 1, 2);
function place(list, t) {
  const U = innerWidth / 1080;
  for (const x of list) {
    const [a, b] = x.t, fi = x.in ?? 0.35, fo = x.out ?? 0.22, fx = x.fx || 'rise', on = t >= a && t <= b, kin = on ? cl((t - a) / fi) : 0, kout = on ? cl((b - t) / fo) : 0, e = eo(kin), o = eo(kout);
    const dip = (x.press || []).reduce((m, p) => Math.max(m, t >= p && t < p + 0.22 ? Math.sin(((t - p) / 0.22) * Math.PI) : 0), 0), sc = 1 - 0.07 * dip;
    if (x.ws) {
      x.el.style.opacity = on ? o.toFixed(3) : 0; x.el.style.transform = `scale(${sc.toFixed(4)})`;
      x.ws.forEach((w, j) => { const k = cl((t - a - (x.wt ? (x.wt[j] ?? x.wt[x.wt.length - 1]) : j * x.words)) / (x.win ?? 0.22)), q = eo(k); w.style.opacity = q.toFixed(3); w.style.transform = `translateY(${((1 - q) * 0.42).toFixed(3)}em)`; w.style.filter = k < 1 && k > 0 ? `blur(${((1 - q) * 7 * U).toFixed(1)}px)` : ''; });
      continue;
    }
    let tr = '', fl = '', cp = '', op = e * o;
    if (fx === 'rise') tr = `translateY(${((1 - e * o) * (t < (a + b) / 2 ? 26 : -14) * U).toFixed(1)}px) scale(${(0.97 + 0.03 * e).toFixed(4)})`;
    else if (fx === 'blur') { fl = e < 1 ? `blur(${((1 - e) * 20 * U).toFixed(1)}px)` : ''; tr = `scale(${(1.06 - 0.06 * e).toFixed(4)})`; }
    else if (fx === 'slam') { tr = `scale(${(1 + 0.55 * Math.pow(1 - kin, 3)).toFixed(4)})`; op = cl(kin * 2.5) * o; }
    else if (fx === 'pop') { tr = `scale(${(0.55 + 0.45 * back(kin)).toFixed(4)})`; op = cl(kin * 2) * o; }
    else if (fx === 'left' || fx === 'right') tr = `translateX(${((1 - e) * (fx === 'left' ? -140 : 140) * U).toFixed(1)}px)`;
    else if (fx === 'wipe') { cp = `inset(-20% 0 -20% ${((1 - e) * 100).toFixed(2)}%)`; op = on ? o : 0; }
    x.el.style.opacity = op.toFixed(3); x.el.style.transform = tr + (dip ? ` scale(${sc.toFixed(4)})` : ''); x.el.style.filter = fl; x.el.style.clipPath = cp;
  }
}

let list = [], root = null;
function App() { const [n, setN] = useState(0); App.bump = () => setN((x) => x + 1); return C.spec ? <Clip key={n} /> : null; }
window.__load = async (spec) => {
  C.spec = spec; C.seqs = {}; C.t = 0; C.lab = null;
  for (const k of Object.keys(spec.screens || {})) { C.seqs[k] = new Seq(spec.screens[k]); await C.seqs[k].at(0); }
  list = texts(spec); document.documentElement.style.setProperty('--grain', spec.grain ?? 0.07); document.documentElement.style.setProperty('--ac', spec.accent || '#d6c4e5');
  if (!root) {
    root = createRoot(document.getElementById('gl'));
    root.render(<Canvas frameloop="never" dpr={spec.dpr || 1} camera={{position: [0, 2, 12], fov: 26, near: 0.1, far: 120}} gl={{antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance'}}
      onCreated={({gl}) => { gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = spec.exposure ?? 1; gl.setClearColor((spec.look && spec.look.bg) || '#040305'); }}><App /></Canvas>);
  } else App.bump();
  await document.fonts.ready; await new Promise((r) => setTimeout(r, 900));
  return true;
};
window.__render = async (i) => {
  const s = C.spec, t = i / (s.fps || 30); C.t = t;
  await Promise.all(Object.values(C.seqs).map((q) => q.at(t)));
  const lb = ((s.labels || []).filter((x) => t >= x[0]).pop() || [0, s.label || 'elyaweb'])[1];   // labels: [[t, 'address bar text']]
  if (lb !== C.lab) { C.lab = lb; if (C.setLabel) C.setLabel(lb); await new Promise((r) => setTimeout(r, 80)); }
  const fl = (s.flash || []).reduce((m, f) => (t >= f[0] && t < f[0] + 0.3 ? Math.max(m, (f[1] ?? 0.6) * Math.pow(1 - (t - f[0]) / 0.3, 2)) : m), 0); document.getElementById('fl').style.opacity = fl.toFixed(3);   // flash: [[t, strength]] — a short light hit on a cut
  const U = innerWidth / 1080, fo = key(s.focus, t), bk = key(s.fade, t);   // focus: [[t, blurPx]] pulls the picture in and out of focus; fade: [[t, 0..1]] black over the room (captions stay)
  document.getElementById('gl').style.filter = fo && fo[0] > 0.05 ? `blur(${(fo[0] * U).toFixed(2)}px)` : ''; document.getElementById('bk').style.opacity = bk ? bk[0].toFixed(3) : 0;
  const oc = document.getElementById('oc'), cu = s.ocur && t >= s.ocur[0][0] && t <= s.ocur[s.ocur.length - 1][0] ? key(s.ocur, t) : null;   // ocur: [[t, x, y]] a pointer over the captions (1080-wide units); oclick: [t, …] presses it
  if (cu) { const pr = (s.oclick || []).some((q) => t >= q && t < q + 0.12) ? 0.86 : 1; oc.style.opacity = 1; oc.style.transform = `translate(${(cu[0] * U).toFixed(1)}px,${(cu[1] * U).toFixed(1)}px) scale(${pr})`; } else oc.style.opacity = 0;
  place(list, t); document.documentElement.style.setProperty('--gx', ((i * 37) % 97) + 'px'); document.documentElement.style.setProperty('--gy', ((i * 61) % 89) + 'px');
  C.advance(t); if (window.__twice) C.advance(t);
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  return true;
};
window.ready = 1;
