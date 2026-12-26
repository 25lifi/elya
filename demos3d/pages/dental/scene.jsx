// 3D scene for بَسمة: a full set of teeth built in code. They go crooked, then straighten under a clear aligner as you scroll; the shade follows the whitening scale.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, usePoses, Swarm, rnd, GlassEdge} from '@/kit/three.jsx';
import {COLORS} from './data.js';

const RX = 1.25, RZ = 1.7, W = [0.33, 0.27, 0.29, 0.27, 0.27, 0.38, 0.38], KIND = ['inc', 'inc', 'can', 'pre', 'pre', 'mol', 'mol'];
// arc-length table on the ellipse, so each tooth sits exactly next to its neighbour
const TAB = (() => { const t = [[0, 0]]; let L = 0, px = 0, pz = RZ; for (let i = 1; i <= 400; i++) { const a = (i / 400) * 1.7, x = RX * Math.sin(a), z = RZ * Math.cos(a); L += Math.hypot(x - px, z - pz); px = x; pz = z; t.push([L, a]); } return t; })();
const angAt = (l) => { for (let i = 1; i < TAB.length; i++) if (TAB[i][0] >= l) return TAB[i][1]; return 1.7; };
const SLOTS = (() => { const out = []; let l = 0; W.forEach((w, i) => { const a = angAt(l + w / 2); l += w; [-1, 1].forEach((sgn) => out.push({a: a * sgn, w, kind: KIND[i], i, sgn})); }); return out; })();
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return (x - Math.floor(x)) * 2 - 1; };

function toothGeo(kind, w) {
  const g = new THREE.SphereGeometry(0.5, 20, 16), p = g.attributes.position, h = kind === 'mol' ? 0.42 : kind === 'pre' ? 0.46 : kind === 'can' ? 0.55 : 0.54, d = kind === 'mol' ? 0.4 : kind === 'pre' ? 0.34 : 0.2;
  for (let i = 0; i < p.count; i++) {
    let x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    x = Math.sign(x) * Math.pow(Math.abs(x) * 2, 0.62) / 2; z = Math.sign(z) * Math.pow(Math.abs(z) * 2, 0.72) / 2;      // squarer cross-section
    const tip = Math.max(0, -y - 0.28);                                                                                  // biting end
    if (kind === 'inc') { y = y < -0.3 ? -0.3 + (y + 0.3) * 0.3 : y; z *= 0.75 + (y + 0.5) * 0.7; x *= 1 - Math.max(0, y - 0.1) * 0.5; }
    else if (kind === 'can') { x *= 1 - tip * 1.25; z *= 0.9 + (y + 0.5) * 0.6 - tip * 0.6; if (y < -0.4) y = -0.4 + (y + 0.4) * 0.5; x *= 1 - Math.max(0, y - 0.1) * 0.5; }
    else { const fl = y < -0.26; if (fl) y = -0.26 + (y + 0.26) * 0.22 - 0.05 * Math.cos(x * 12.5) * Math.cos(z * 12.5) * (kind === 'mol' ? 1 : 0.7) + 0.03; x *= 1 - Math.max(0, y) * 0.35; z *= 1 - Math.max(0, y) * 0.3; }
    p.setXYZ(i, x * w * 0.98, y * h, z * d * 1.6);
  }
  g.computeVertexNormals(); return g;
}

function archTube(r, yk, a0 = 1.52) {
  const pts = []; for (let i = 0; i <= 40; i++) { const a = -a0 + (i / 40) * a0 * 2; pts.push(new THREE.Vector3(RX * Math.sin(a), 0, RZ * Math.cos(a) - RZ)); }
  const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 72, r, 14, false); g.scale(1, yk, 1); return g;
}

const enamel = new THREE.MeshPhysicalMaterial({color: '#f1ead3', roughness: 0.2, clearcoat: 0.9, clearcoatRoughness: 0.12, sheen: 0.3, sheenColor: new THREE.Color('#ffffff')});
const gum = new THREE.MeshPhysicalMaterial({color: '#ee8d92', roughness: 0.32, clearcoat: 0.5, clearcoatRoughness: 0.3});
const crook = () => ss(0.5, 0.95, sec('hero')) * (1 - ss(0.3, 0.86, sec('align')));

function Tooth({s, upper}) {
  const m = useRef(), geo = useMemo(() => toothGeo(s.kind, s.w), []), n = s.i * 7 + (s.sgn > 0 ? 3 : 0) + (upper ? 0 : 40), front = s.i < 4 ? 1 : 0.45;
  const off = useMemo(() => ({ry: hash(n) * 0.55 * front, rz: hash(n + 1) * 0.2 * front, rx: hash(n + 4) * 0.16 * front, dz: hash(n + 2) * 0.15 * front, dy: hash(n + 3) * 0.07 * front}), []);
  const base = useMemo(() => ({x: RX * Math.sin(s.a), z: RZ * Math.cos(s.a) - RZ}), []);
  useFrame(() => { const k = crook(), t = m.current; t.position.set(base.x, off.dy * k, base.z + off.dz * k); t.rotation.set(off.rx * k, s.a + off.ry * k, off.rz * k); });
  return <mesh ref={m} geometry={geo} material={enamel} castShadow />;
}

function Arch({upper}) {
  const tube = useMemo(() => archTube(0.2, 1.25), []);
  return (
    <group scale={upper ? 1 : [0.93, -1, 0.93]} position={upper ? [0, 0, 0] : [0, 0, -0.1]}>
      {SLOTS.map((s) => <Tooth key={s.a} s={s} upper={upper} />)}
      <mesh geometry={tube} material={gum} position={[0, 0.34, -0.04]} />
    </group>
  );
}

function Aligner() {                                       // the clear tray: comes down over the upper teeth, leaves at the end
  const g = useRef(), geo = useMemo(() => archTube(0.235, 1.3, 1.48), []), mat = useRef();
  useFrame(() => { const p = sec('align'), on = ss(0.2, 0.4, p) * (1 - ss(0.86, 0.98, p)); g.current.position.y = lerp(1.5, 0.02, on); g.current.visible = on > 0.01; mat.current.opacity = on * 0.3; });
  return (
    <group ref={g}>
      <mesh geometry={geo}><meshPhysicalMaterial ref={mat} color="#cfeeff" transparent opacity={0.3} roughness={0.04} clearcoat={1} depthWrite={false} side={THREE.DoubleSide} /></mesh>
      <mesh geometry={geo} scale={1.004}><GlassEdge color="#ffffff" power={1.8} strength={0.85} /></mesh>
    </group>
  );
}

const star = new THREE.OctahedronGeometry(0.05, 0), starMat = new THREE.MeshBasicMaterial({color: '#ffffff'});
function Sparkle() {
  return <Swarm count={mobile ? 8 : 14} geometry={star} material={starMat}
    init={(i) => ({x: rnd(1.3), y: rnd(0.5), z: 0.25 - Math.abs(rnd(0.6)), ph: Math.random() * 6, sp: rnd(1.4, 2.6)})}
    tick={(o, d, t) => { const w = bell01(sec('white')) * ss(0.55, 1, S.shade ?? 0), tw = Math.max(0, Math.sin(t * d.sp + d.ph)); o.position.set(d.x, d.y, d.z + 0.2); o.rotation.z = t * 0.6 + d.ph; o.scale.set(0.35, 1, 0.35).multiplyScalar(w * tw * tw * 1.6 + 0.0001); }} />;
}
const bell01 = (p) => ss(0.22, 0.4, p) * (1 - ss(0.72, 0.9, p));

function Jaw() {
  const g = useRef(), spin = useRef(), low = useRef(), c = useMemo(() => new THREE.Color(), []), a = useMemo(() => new THREE.Color(), []), b = useMemo(() => new THREE.Color(), []), natural = useMemo(() => new THREE.Color(COLORS[3]), []);
  usePoses(g, [
    {p: [-1.6, 0.05, 0], r: [0.12, 0.55, 0], s: 0.8, m: {p: [0, 0.95, 0], r: [0.14, 0.4, 0], s: 0.54}},
    {p: [-1.6, -0.05, 0], r: [0.5, 0, 0], s: 0.86, m: {p: [0, 0.9, 0], r: [0.5, 0, 0], s: 0.56}},
    {p: [-1.6, 0, 0], r: [0.04, -0.25, 0], s: 0.9, m: {p: [0, 1.0, 0], r: [0.06, -0.2, 0], s: 0.58}},
    {p: [-1.7, 0, 0], r: [0.2, 0.7, 0], s: 0.72, m: {p: [0, 1.2, 0], r: [0.2, 0.5, 0], s: 0.44}},
  ], () => ss(0.2, 0.95, sec('hero')) + ss(0.05, 0.5, sec('white')) + ss(0.15, 0.6, sec('book')), 2.8);
  useFrame((st, dt) => {
    const t = st.clock.elapsedTime, p = sec('align'), w = bell01(sec('white'));
    spin.current.rotation.y = damp(spin.current.rotation.y, S.mx * 0.32 + (p > 0 && p < 1 ? Math.sin(p * Math.PI * 2) * 0.42 : 0), 3, dt);
    spin.current.rotation.x = damp(spin.current.rotation.x, -S.my * 0.14, 3, dt);
    spin.current.position.y = Math.sin(t * 0.8) * 0.035;
    const open = 0.05 + (0.5 + 0.5 * Math.sin(t * 0.55)) * 0.04 + (p > 0.001 && p < 0.999 ? 0.3 : 0) - w * 0.07 - ss(0.2, 0.6, sec('book')) * 0.04;
    low.current.position.y = damp(low.current.position.y, -0.56 - open, 3, dt);
    const f = (S.shade ?? 0.17) * (COLORS.length - 1), i = Math.min(Math.floor(f), COLORS.length - 2); a.set(COLORS[i]); b.set(COLORS[i + 1]); c.copy(a).lerp(b, f - i);
    enamel.color.lerp(natural.clone().lerp(c, ss(0.05, 0.3, sec('white')) * (1 - ss(0.8, 0.97, sec('white')))), 1 - Math.exp(-6 * dt));
  });
  return (
    <group ref={g}><group ref={spin}>
      <group position={[0, 0.3, 0.75]}>
        <Arch upper /><Aligner />
        <group ref={low} position={[0, -0.66, 0]}><Arch /></group>
        <Sparkle />
      </group>
    </group></group>
  );
}

export default function Scene() {
  return (
    <>
      <Studio warm="#ffe9d6" cool="#d6fff4" intensity={1.05} />
      <ambientLight intensity={0.55} />
      <directionalLight position={[2, 5, 6]} intensity={1.5} castShadow={!mobile} shadow-mapSize={[1024, 1024]} shadow-bias={-0.0004} />
      <pointLight position={[-3, -1, 3]} intensity={6} color="#9df0da" />
      <Jaw />
    </>
  );
}
