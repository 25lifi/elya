// 3D scene for بتلة: a hand-tied bouquet. Every flower is built petal by petal so it can open; scroll makes them bloom one after another.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, Lean, usePoses, Swarm, rnd} from '@/kit/three.jsx';
import {PALS, WRAPS} from './data.js';

const MAX = 20, BASE = new THREE.Vector3(0, -0.75, 0), UP = new THREE.Vector3(0, 1, 0);
const RINGS = mobile ? [[4, 0.1, 0.5, 0.8], [6, 0.28, 1.2, 1]] : [[5, 0.1, 0.45, 0.78], [6, 0.26, 0.95, 0.92], [7, 0.4, 1.4, 1.05]];   // petals, closed angle, open angle, size

function Flower({i, geo}) {
  const g = useRef(), head = useRef(), pivots = useRef([]), m = useMemo(() => new THREE.MeshStandardMaterial({color: PALS[0].c[i % 3], roughness: 0.62, side: THREE.DoubleSide}), []), col = useMemo(() => new THREE.Color(), []);
  const L = useMemo(() => { const r = 0.2 * Math.sqrt(i), a = i * 2.39996, h = new THREE.Vector3(Math.cos(a) * r, 0.62 - r * r * 0.32 + (i % 3) * 0.05, Math.sin(a) * r), d = h.clone().sub(BASE); return {len: d.length(), q: new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), d: i / MAX, ph: rnd(0, 6), sz: 0.82 + (i % 4) * 0.07}; }, [i]);
  const petals = useMemo(() => RINGS.flatMap(([n, c, o, sz], r) => Array.from({length: n}, (_, k) => ({a: (k / n) * Math.PI * 2 + r * 0.6, c, o, sz, r}))), []);
  useFrame((st, dt) => {
    const t = st.clock.elapsedTime, on = i < (S.count ?? 12), b = lerp(0.12, 1, ss(L.d * 0.62, L.d * 0.62 + 0.36, sec('bloom'))) , sc = damp(g.current.scale.x, on ? 1 : 0.001, on ? 5 : 9, dt);
    g.current.scale.setScalar(sc); g.current.visible = sc > 0.02;
    head.current.rotation.z = Math.sin(t * 0.9 + L.ph) * 0.05 + S.mx * 0.05; head.current.rotation.x = Math.sin(t * 0.7 + L.ph * 2) * 0.04;
    const hs = L.sz * lerp(0.7, 1, b); head.current.scale.setScalar(hs);
    petals.forEach((p, k) => { const pv = pivots.current[k]; if (pv) pv.rotation.x = damp(pv.rotation.x, lerp(p.c, p.o, b), 5, dt); });
    col.set(PALS[S.pal ?? 0].c[i % 3]); m.color.lerp(col, 1 - Math.exp(-5 * dt));
  });
  return (
    <group ref={g} position={BASE} quaternion={L.q}>
      <mesh position={[0, L.len / 2, 0]}><cylinderGeometry args={[0.014, 0.018, L.len, 6]} /><meshStandardMaterial color="#557a4b" roughness={0.8} /></mesh>
      <mesh position={[0.07, L.len * 0.62, 0]} rotation={[0, i, 0.9]} scale={[0.11, 0.02, 0.05]}><sphereGeometry args={[1, 8, 6]} /><meshStandardMaterial color="#6b9460" roughness={0.7} /></mesh>
      <group ref={head} position={[0, L.len, 0]}>
        <mesh position={[0, 0.03, 0]}><sphereGeometry args={[0.045, 10, 8]} /><meshStandardMaterial color="#e9c34f" roughness={0.6} /></mesh>
        <mesh position={[0, -0.01, 0]}><coneGeometry args={[0.07, 0.09, 8]} /><meshStandardMaterial color="#557a4b" roughness={0.8} /></mesh>
        {petals.map((p, k) => <group key={k} rotation={[0, p.a, 0]}><group ref={(e) => (pivots.current[k] = e)} rotation={[p.c, 0, 0]}><mesh geometry={geo} material={m} position={[0, 0.115 * p.sz, 0.012]} scale={[0.1 * p.sz, 0.125 * p.sz, 0.03]} /></group></group>)}
      </group>
    </group>
  );
}

function Bouquet() {
  const g = useRef(), wrap = useRef(), inner = useRef(), geo = useMemo(() => { const s = new THREE.SphereGeometry(1, 10, 8), p = s.attributes.position; for (let k = 0; k < p.count; k++) { const y = p.getY(k); p.setZ(k, p.getZ(k) + (y * y - 0.4) * 0.9); } s.computeVertexNormals(); return s; }, []), c = useMemo(() => new THREE.Color(), []);
  usePoses(g, [
    {p: [-1.65, -0.35, 0], r: [0.28, 0.2, 0.08], s: 1.35, m: {p: [0, 0.6, 0], r: [0.3, 0, 0], s: 0.86}},
    {p: [-1.7, -0.8, 0.5], r: [0.55, 0, 0], s: 1.45, m: {p: [0, 0.05, 0.8], r: [0.6, 0, 0], s: 1.05}},
    {p: [-1.65, -0.3, 0], r: [0.3, -0.25, -0.05], s: 1.32, m: {p: [0, 0.78, 0], r: [0.3, 0, 0], s: 0.76}},
    {p: [-1.65, -0.45, 0], r: [0.2, 0.3, 0.1], s: 1.4, m: {p: [0, 0.7, 0], r: [0.25, 0.2, 0], s: 0.8}},
  ], () => ss(0.2, 1, sec('hero')) + ss(0.1, 0.7, sec('make')) + ss(0.1, 0.6, sec('send')), 3.5);
  useFrame((st, dt) => { g.current.rotation.y += Math.sin(st.clock.elapsedTime * 0.4) * 0.0006; const w = WRAPS[S.wrap ?? 0], k = 1 - Math.exp(-5 * dt); wrap.current.color.lerp(c.set(w.c), k); inner.current.color.lerp(c.set(w.i), k); });
  return (
    <group ref={g}><Lean amt={0.2}>
      {Array.from({length: mobile ? 14 : MAX}, (_, i) => <Flower key={i} i={i} geo={geo} />)}
      <mesh position={[0, -0.35, 0]}><cylinderGeometry args={[0.62, 0.1, 1.0, 9, 1, true]} /><meshStandardMaterial ref={wrap} color="#c9a37a" roughness={0.9} side={THREE.DoubleSide} flatShading /></mesh>
      <mesh position={[0, -0.3, 0]} rotation={[0, 0.5, 0]}><cylinderGeometry args={[0.7, 0.09, 1.12, 7, 1, true]} /><meshStandardMaterial ref={inner} color="#f4ead9" roughness={0.9} side={THREE.DoubleSide} flatShading /></mesh>
      <mesh position={[0, -0.62, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.19, 0.03, 8, 24]} /><meshStandardMaterial color="#8c2f4f" roughness={0.4} /></mesh>
      {[-1, 1].map((s) => <mesh key={s} position={[s * 0.13, -0.62, 0.2]} rotation={[0.2, 0, s * 0.5]} scale={[0.13, 0.07, 0.03]}><sphereGeometry args={[1, 10, 8]} /><meshStandardMaterial color="#8c2f4f" roughness={0.4} /></mesh>)}
    </Lean></group>
  );
}

function Petals() {                                       // loose petals drift down the page; scroll speed stirs them
  const geo = useMemo(() => new THREE.SphereGeometry(1, 8, 6), []), mat = useMemo(() => new THREE.MeshStandardMaterial({color: '#f2a6bd', roughness: 0.7}), []), c = useMemo(() => new THREE.Color(), []);
  useFrame((_, dt) => { mat.color.lerp(c.set(PALS[S.pal ?? 0].c[0]), 1 - Math.exp(-4 * dt)); });
  return <Swarm count={mobile ? 14 : 34} geometry={geo} material={mat} init={() => ({x: rnd(mobile ? 1.6 : 4.2), z: rnd(-2.5, 1.5), sp: rnd(0.12, 0.3), ph: rnd(0, 20), s: rnd(0.05, 0.09), off: 0})}
    tick={(o, d, t, dt) => { d.off += dt * (d.sp + Math.abs(S.v) * 0.012); const y = 2.6 - ((d.off + d.ph) % 5.2); o.position.set(d.x + Math.sin(t * 0.7 + d.ph) * 0.35 + S.mx * 0.15, y, d.z); o.rotation.set(t * 0.9 + d.ph, t * 0.6, d.ph); o.scale.set(d.s, d.s * 1.3, d.s * 0.16); }} />;
}

export default function Scene() {
  return (
    <>
      <Studio warm="#fff0e2" cool="#f2f8ff" intensity={0.9} />
      <ambientLight intensity={0.75} />
      <directionalLight position={[3, 5, 5]} intensity={1.7} />
      <Bouquet /><Petals />
    </>
  );
}
