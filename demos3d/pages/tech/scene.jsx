// 3D scene for نَسَق: one system drawn as four glass layers. Scroll pulls them apart; data pulses run between them.
import {useMemo, useRef} from 'react';
import {RoundedBox} from '@react-three/drei';
import {S, sec, ss, damp, lerp, mobile, clamp, bell} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, usePoses, Swarm} from '@/kit/three.jsx';

const INK = '#0e0f14', BLUE = '#2337ff', W = 2.7, D = 1.8;
const rr = (x, a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, r); };
const ART = [
  (x) => { x.strokeRect(40, 40, 944, 592); x.fillStyle = INK; x.fillRect(40, 40, 944, 70); x.fillStyle = BLUE; x.fillRect(820, 58, 130, 34); x.strokeRect(784, 110, 200, 522);
    for (let i = 0; i < 5; i++) { x.fillStyle = i === 1 ? BLUE : INK; x.fillRect(812, 150 + i * 62, 144, 12); }
    for (let i = 0; i < 3; i++) { rr(x, 76 + i * 230, 150, 200, 120, 14); x.stroke(); x.fillStyle = INK; x.fillRect(100 + i * 230, 180, 90, 14); x.fillStyle = BLUE; x.fillRect(100 + i * 230, 214, 150, 30); }
    const h = [90, 150, 110, 210, 170, 250, 200, 280]; h.forEach((v, i) => { x.fillStyle = i === 5 ? BLUE : INK; x.fillRect(96 + i * 82, 590 - v, 46, v); }); },
  (x) => { const n = [[90, 90], [420, 60], [760, 110], [250, 300], [600, 320], [150, 500], [470, 520], [790, 480]]; x.lineWidth = 5;
    [[0, 1], [1, 2], [0, 3], [1, 4], [3, 4], [3, 5], [4, 6], [4, 7], [2, 7]].forEach(([a, b]) => { x.beginPath(); x.moveTo(n[a][0] + 80, n[a][1] + 40); x.lineTo(n[b][0] + 80, n[b][1] + 40); x.stroke(); });
    n.forEach(([a, b], i) => { rr(x, a, b, 160, 80, 16); x.fillStyle = i === 4 ? BLUE : '#f3f1ec'; x.fill(); x.stroke(); x.fillStyle = i === 4 ? '#fff' : INK; x.fillRect(a + 26, b + 34, 108, 12); }); },
  (x) => { for (let r = 0; r < 7; r++) for (let c = 0; c < 5; c++) { x.fillStyle = r === 0 ? INK : (r === 3 ? BLUE : 'transparent'); const a = 60 + c * 150, b = 60 + r * 62; if (r === 0 || r === 3) x.fillRect(a, b, 150, 62); x.strokeRect(a, b, 150, 62); if (r && r !== 3) { x.fillStyle = INK; x.fillRect(a + 20, b + 26, 60 + ((r * 7 + c * 13) % 5) * 12, 10); } }
    for (let i = 0; i < 3; i++) { const b = 110 + i * 150; x.fillStyle = '#f3f1ec'; x.beginPath(); x.ellipse(905, b + 90, 62, 22, 0, 0, 7); x.fill(); x.stroke(); x.fillRect(843, b, 124, 90); x.beginPath(); x.moveTo(843, b); x.lineTo(843, b + 90); x.moveTo(967, b); x.lineTo(967, b + 90); x.stroke(); x.beginPath(); x.ellipse(905, b, 62, 22, 0, 0, 7); x.fillStyle = i === 1 ? BLUE : '#f3f1ec'; x.fill(); x.stroke(); } },
  (x) => { for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) { const a = 60 + c * 232, b = 60 + r * 142; rr(x, a, b, 200, 110, 12); x.stroke(); for (let k = 0; k < 3; k++) { x.fillStyle = INK; x.fillRect(a + 20, b + 22 + k * 26, 110, 10); x.fillStyle = (r * 4 + c + k) % 5 === 0 ? BLUE : INK; x.beginPath(); x.arc(a + 168, b + 27 + k * 26, 7, 0, 7); x.fill(); } } },
];
const PINS = [[-1.05, -0.6], [1.05, -0.6], [-1.05, 0.6], [1.05, 0.6], [-0.3, 0.1], [0.45, -0.25], [0.1, 0.55], [-0.6, -0.35]];
const ST = {gap: 0.1};
const explode = () => Math.max(ss(0, 0.16, sec('stack')) * (1 - ss(0.5, 0.95, sec('work'))), 0.6 * ss(0.15, 0.5, sec('scope')));
const active = (i) => { const p = sec('stack'); if (p > 0.001 && p < 0.999) return bell(i / 4, (i + 1) / 4, p, 0.22); return S.lit?.[i] ? ss(0.15, 0.5, sec('scope')) : 0; };
const yOf = (i) => (1.5 - i) * ST.gap;

function Layer({i}) {
  const g = useRef(), edge = useRef(), glass = useRef(), over = useRef(false), a = useRef(0);
  const tex = useMemo(() => { const c = document.createElement('canvas'); c.width = 1024; c.height = 672; const x = c.getContext('2d'); x.strokeStyle = INK; x.lineWidth = 4; x.lineJoin = 'round'; ART[i](x); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }, []);
  const edges = useMemo(() => new THREE.EdgesGeometry(new THREE.BoxGeometry(W, 0.05, D)), []);
  useFrame((st, dt) => { a.current = damp(a.current, Math.max(active(i), over.current ? 0.7 : 0), 6, dt); const k = a.current; g.current.position.set(k * 0.22, yOf(i) + k * 0.06, k * 0.16); edge.current.opacity = 0.25 + k * 0.75; edge.current.color.set(k > 0.4 ? BLUE : INK); glass.current.opacity = lerp(0.62, 0.9, k); });
  return (
    <group ref={g} onClick={(e) => { if (e.nativeEvent.target.closest?.('button,a,input,.nav')) return; e.stopPropagation(); S.onLayer?.(i); }} onPointerOver={(e) => { e.stopPropagation(); over.current = true; document.body.style.cursor = 'pointer'; }} onPointerOut={() => { over.current = false; document.body.style.cursor = ''; }}>
      <RoundedBox args={[W, 0.05, D]} radius={0.022} smoothness={2} castShadow receiveShadow><meshPhysicalMaterial ref={glass} color="#fbfaf7" transparent opacity={0.62} roughness={0.12} clearcoat={1} clearcoatRoughness={0.1} /></RoundedBox>
      <mesh position={[0, 0.027, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[W - 0.12, D - 0.12]} /><meshBasicMaterial map={tex} transparent toneMapped={false} /></mesh>
      <lineSegments geometry={edges}><lineBasicMaterial ref={edge} color={INK} transparent opacity={0.25} /></lineSegments>
    </group>
  );
}

const dot = new THREE.SphereGeometry(0.035, 10, 10), dotMat = new THREE.MeshBasicMaterial({color: BLUE, toneMapped: false});
function Wires() {
  const lines = useRef(), geo = useMemo(() => { const p = []; PINS.forEach(([x, z]) => p.push(x, 0.5, z, x, -0.5, z)); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); return g; }, []);
  useFrame(() => { lines.current.scale.y = Math.max(0.001, ST.gap * 3); lines.current.material.opacity = ss(0.2, 0.6, ST.gap) * 0.5; });
  return (<>
    <lineSegments ref={lines} geometry={geo}><lineDashedMaterial color={INK} transparent opacity={0.4} /></lineSegments>
    <Swarm count={mobile ? 10 : 16} geometry={dot} material={dotMat} init={(i) => ({pin: PINS[i % PINS.length], sp: 0.22 + (i % 5) * 0.06, ph: (i * 0.37) % 1, dir: i % 3 ? 1 : -1})}
      tick={(o, d, t) => { const f = (t * d.sp + d.ph) % 1, k = d.dir > 0 ? f : 1 - f, top = ST.gap * 1.5; o.position.set(d.pin[0], lerp(top, -top, k), d.pin[1]); o.scale.setScalar(ss(0.25, 0.6, ST.gap) * (0.6 + Math.sin(f * Math.PI) * 0.6) + 0.0001); }} />
  </>);
}

function Stack() {
  const g = useRef(), spin = useRef();
  usePoses(g, [
    {p: [-1.6, -0.1, 0], r: [0.62, 0, 0], s: 0.74, m: {p: [0, 1.0, 0], r: [0.6, 0, 0], s: 0.45}},
    {p: [-1.65, 0.05, 0], r: [0.36, 0, 0], s: 0.62, m: {p: [0, 0.95, 0], r: [0.34, 0, 0], s: 0.38}},
    {p: [-1.65, 0, 0], r: [0.5, 0, 0], s: 0.6, m: {p: [0, 1.1, 0], r: [0.46, 0, 0], s: 0.36}},
  ], () => ss(0.3, 1, sec('hero')) + ss(0.1, 0.5, sec('scope')), 2.6);
  useFrame((st, dt) => {
    ST.gap = damp(ST.gap, lerp(0.085, 0.82, explode()), 4, dt);
    spin.current.rotation.y = damp(spin.current.rotation.y, -0.62 + S.mx * 0.3 + sec('stack') * 1.25 + Math.sin(st.clock.elapsedTime * 0.3) * 0.05, 3, dt);
    spin.current.rotation.x = damp(spin.current.rotation.x, -S.my * 0.12, 3, dt);
  });
  return <group ref={g}><group ref={spin}>{[0, 1, 2, 3].map((i) => <Layer key={i} i={i} />)}<Wires /></group></group>;
}

export default function Scene() {
  return (
    <>
      <Studio warm="#fff4e6" cool="#dfe6ff" intensity={0.9} />
      <ambientLight intensity={0.9} />
      <directionalLight position={[3, 7, 4]} intensity={1.6} castShadow={!mobile} shadow-mapSize={[1024, 1024]} shadow-bias={-0.0004} />
      <Stack />
    </>
  );
}
