// 3D scene for طبقة: a burger built from separate layers, so it can explode, rebuild and react.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile} from '@/kit/core.jsx';
import {THREE, useFrame, Rig} from '@/kit/stage.jsx';
import {Studio, Lean, usePoses, rnd} from '@/kit/three.jsx';
import {LAYERS, STORY} from './data.js';

const wobble = (g, amp, f, y = true) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), r = Math.hypot(p.getX(i), p.getZ(i)); if (r > 0.3) { const k = 1 + Math.sin(a * f) * amp + Math.sin(a * f * 2.3 + 1) * amp * 0.5; p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); if (y) p.setY(i, p.getY(i) + Math.sin(a * f * 1.5) * amp * 0.9 * (r > 0.8 ? 1 : 0)); } } g.computeVertexNormals(); return g; };

function Seeds() {
  const ref = useRef(), o = useMemo(() => new THREE.Object3D(), []);
  const N = 46;
  const set = (m) => { if (!m) return; for (let i = 0; i < N; i++) { const th = rnd(0.15, 1.0), ph = rnd(0, Math.PI * 2), r = 1.0; o.position.set(Math.sin(th) * Math.cos(ph) * r, Math.cos(th) * r * 0.52 + 0.01, Math.sin(th) * Math.sin(ph) * r); o.lookAt(o.position.clone().multiplyScalar(2)); o.rotateZ(rnd(3)); o.scale.set(0.035, 0.06, 0.018); o.updateMatrix(); m.setMatrixAt(i, o.matrix); } m.instanceMatrix.needsUpdate = true; };
  return <instancedMesh ref={(m) => { ref.current = m; set(m); }} args={[null, null, N]}><sphereGeometry args={[1, 8, 6]} /><meshStandardMaterial color="#fff1d0" roughness={0.5} /></instancedMesh>;
}

const PARTS = {
  bun_b: () => <group><mesh position={[0, 0.15, 0]}><cylinderGeometry args={[1, 0.86, 0.3, 48]} /><meshStandardMaterial color="#d98f45" roughness={0.6} /></mesh><mesh position={[0, 0.301, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.97, 48]} /><meshStandardMaterial color="#f3d9a4" roughness={0.8} /></mesh></group>,
  sauce: () => <mesh position={[0, 0.035, 0]} geometry={useMemo(() => wobble(new THREE.CylinderGeometry(0.9, 0.96, 0.07, 40, 1), 0.07, 5, false), [])}><meshStandardMaterial color="#f08a4b" roughness={0.25} /></mesh>,
  patty: () => <mesh position={[0, 0.12, 0]} geometry={useMemo(() => wobble(new THREE.CylinderGeometry(1.06, 1.08, 0.24, 44, 2), 0.035, 9, false), [])}><meshStandardMaterial color="#4a2413" roughness={0.9} /></mesh>,
  cheese: () => <mesh position={[0, 0.03, 0]} rotation={[0, Math.PI / 4, 0]} geometry={useMemo(() => { const g = new THREE.BoxGeometry(1.74, 0.05, 1.74, 10, 1, 10), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const d = Math.max(Math.abs(p.getX(i)), Math.abs(p.getZ(i))), c = Math.abs(p.getX(i)) + Math.abs(p.getZ(i)); if (c > 1.2) p.setY(i, p.getY(i) - (c - 1.2) * 0.42); } g.computeVertexNormals(); return g; }, [])}><meshStandardMaterial color="#ffb81f" roughness={0.35} /></mesh>,
  tomato: () => <group>{[[-0.42, 0.1], [0.44, -0.16], [0.02, 0.5]].map(([x, z], i) => <mesh key={i} position={[x, 0.05, z]}><cylinderGeometry args={[0.5, 0.5, 0.09, 28]} /><meshStandardMaterial color="#d92b1e" roughness={0.3} /></mesh>)}</group>,
  jalapeno: () => <group>{[[-0.5, -0.3], [0.5, 0.35], [0.1, -0.55], [-0.15, 0.45], [0.55, -0.3]].map(([x, z], i) => <mesh key={i} position={[x, 0.04, z]} rotation={[Math.PI / 2, 0, i]}><torusGeometry args={[0.16, 0.06, 8, 18]} /><meshStandardMaterial color="#4f9a2c" roughness={0.4} /></mesh>)}</group>,
  lettuce: () => <mesh position={[0, 0.05, 0]} geometry={useMemo(() => wobble(new THREE.CylinderGeometry(1.14, 1.14, 0.05, 64, 1), 0.06, 11), [])}><meshStandardMaterial color="#7cc142" roughness={0.6} side={THREE.DoubleSide} /></mesh>,
  bun_t: () => <group><mesh scale={[1, 0.52, 1]}><sphereGeometry args={[1, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshStandardMaterial color="#d98a3d" roughness={0.45} /></mesh><mesh rotation={[Math.PI / 2, 0, 0]}><circleGeometry args={[1, 48]} /><meshStandardMaterial color="#f3d9a4" roughness={0.8} /></mesh><Seeds /></group>,
};
PARTS.patty2 = PARTS.patty; PARTS.cheese2 = PARTS.cheese;

function Layer({L, i}) {
  const g = useRef(), Part = PARTS[L.id];
  useFrame((st, dt) => {
    const on = S.build[L.id] !== false, n = sec('layers'), e = ss(0.04, 0.22, n) * (1 - ss(0.86, 0.99, n));
    let y = 0, idx = 0; for (let j = 0; j < i; j++) if (S.build[LAYERS[j].id] !== false) { y += LAYERS[j].h; idx++; }
    const act = STORY[Math.min(STORY.length - 1, Math.floor(n * STORY.length))] === L.id && e > 0.5 ? 1 : 0;
    const ty = y + e * idx * 0.3 + (on ? 0 : 2.2), tx = act * 0.55, sc = on ? 1 + act * 0.06 : 0.001;
    g.current.position.y = damp(g.current.position.y, ty, on ? 7 : 4, dt);
    g.current.position.x = damp(g.current.position.x, tx, 6, dt);
    const s = damp(g.current.scale.x, sc, 8, dt); g.current.scale.setScalar(s);
    g.current.rotation.y = damp(g.current.rotation.y, e * (i % 2 ? 0.5 : -0.5) + act * 0.6, 4, dt);
    g.current.visible = s > 0.01;
  });
  return <group ref={g}><Part /></group>;
}

function Burger() {
  const g = useRef(), spin = useRef();
  usePoses(g, [
    {p: [-1.9, -0.75, 0], r: [0.42, 0, -0.08], s: 1.1, m: {p: [0, -2.15, 0], r: [0.5, 0, 0], s: 0.72}},
    {p: [-1.2, -1.75, 0], r: [0.16, 0, 0], s: 0.86, m: {p: [0, 0.25, 0], r: [0.2, 0, 0], s: 0.54}},
    {p: [-1.9, -0.9, 0], r: [0.36, 0, 0.04], s: 1.05, m: {p: [0, 1.35, 0], r: [0.42, 0, 0], s: 0.52}},
    {p: [0, -2.35, 0], r: [0.5, 0, 0], s: 1.05, m: {p: [0, -2.05, 0], r: [0.5, 0, 0], s: 0.7}},
  ], () => ss(0, 1, sec('hero')) + ss(0.05, 0.4, sec('build')) + ss(0.05, 0.45, sec('order')));
  useFrame((st, dt) => { spin.current.rotation.y += dt * (0.35 + Math.abs(S.v) * 0.004); if (S.bump && performance.now() - S.bump < 260) spin.current.position.y = Math.sin((performance.now() - S.bump) / 260 * Math.PI) * 0.12; else spin.current.position.y = 0; });
  return <group ref={g}><Lean amt={0.28}><group ref={spin}>{LAYERS.map((L, i) => <Layer key={L.id} L={L} i={i} />)}</group></Lean></group>;
}

// Crumbs and sesame floating in the air: they scatter faster when you scroll.
function Bits() {
  const ref = useRef(), o = useMemo(() => new THREE.Object3D(), []), N = mobile ? 28 : 60;
  const data = useMemo(() => Array.from({length: N}, () => ({x: rnd(6), y: rnd(4), z: rnd(-4, -0.5), s: rnd(0.03, 0.09), sp: rnd(0.2, 1), ph: rnd(6)})), []);
  useFrame((st) => { const t = st.clock.elapsedTime, m = ref.current; for (let i = 0; i < N; i++) { const d = data[i]; o.position.set(d.x + Math.sin(t * d.sp + d.ph) * 0.3, ((d.y + t * d.sp * 0.25 + S.p * 9 * d.sp + 4) % 8) - 4, d.z); o.rotation.set(t * d.sp, d.ph + t, 0); o.scale.set(d.s, d.s * 1.6, d.s * 0.5); o.updateMatrix(); m.setMatrixAt(i, o.matrix); } m.instanceMatrix.needsUpdate = true; });
  return <instancedMesh ref={ref} args={[null, null, N]} frustumCulled={false}><sphereGeometry args={[1, 8, 6]} /><meshStandardMaterial color="#ffe9b8" roughness={0.6} /></instancedMesh>;
}

export default function Scene() {
  return (
    <>
      <Rig pos={[0, 0, mobile ? 9 : 7.2]} sway={0.35} />
      <Studio warm="#ffd08a" cool="#fff0dc" intensity={0.8} />
      <ambientLight intensity={0.9} color="#fff1dd" />
      <directionalLight position={[3, 6, 5]} intensity={2.6} color="#fff3e0" />
      <directionalLight position={[-4, 1, 2]} intensity={1.1} color="#ffb347" />
      <Burger /><Bits />
    </>
  );
}
