// 3D scene for كاكاو: a gift box of nine pieces. Scroll lifts the lid; each flavour rises to be seen; then you fill the box yourself.
import {useMemo, useRef} from 'react';
import {RoundedBox} from '@react-three/drei';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame, textTexture} from '@/kit/stage.jsx';
import {Studio, Lean, usePoses} from '@/kit/three.jsx';
import {KINDS} from './data.js';

const mat = (c, r = 0.35, o = {}) => <meshStandardMaterial color={c} roughness={r} {...o} />;
// Six pieces, each a different shape so you can tell them apart in the box.
const PIECE = [
  () => <mesh>{<sphereGeometry args={[0.24, 28, 20]} />}{mat('#3b1f14', 0.95)}</mesh>,
  () => <group><mesh position={[0, -0.06, 0]}><cylinderGeometry args={[0.24, 0.25, 0.14, 28]} />{mat('#8a5230', 0.3)}</mesh><mesh position={[0, 0.01, 0]} scale={[1, 0.8, 1]}><sphereGeometry args={[0.24, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2]} />{mat('#8a5230', 0.3)}</mesh><mesh position={[0, 0.17, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.09, 0.022, 8, 24]} />{mat('#d9a24a', 0.25)}</mesh></group>,
  () => <group><RoundedBox args={[0.42, 0.3, 0.42]} radius={0.06} smoothness={4}>{mat('#f1e3c8', 0.4)}</RoundedBox>{[-0.11, 0, 0.11].map((x) => <mesh key={x} position={[x, 0.155, 0]} rotation={[0, 0.5, 0]}><boxGeometry args={[0.03, 0.012, 0.46]} />{mat('#3b1f14', 0.4)}</mesh>)}</group>,
  () => <group><mesh><icosahedronGeometry args={[0.25, 1]} />{mat('#6b3a22', 0.5, {flatShading: true})}</mesh>{[[0.05, 0.22, 0.03], [-0.09, 0.2, -0.06], [0.1, 0.19, -0.1], [-0.03, 0.21, 0.11], [0.13, 0.17, 0.09], [-0.14, 0.16, 0.05]].map((p, k) => <mesh key={k} position={p} rotation={[k, k * 2, 0]}><dodecahedronGeometry args={[0.04, 0]} />{mat('#9bb36a', 0.7)}</mesh>)}</group>,
  () => <group><mesh position={[0, 0.02, 0]} rotation={[0, Math.PI / 4, 0]}><coneGeometry args={[0.3, 0.4, 4]} />{mat('#c98a3a', 0.16, {metalness: 0.1})}</mesh>{[[0.03, 0.12, 0.1], [-0.08, 0.05, 0.13], [0.1, 0.02, 0.12]].map((p, k) => <mesh key={k} position={p}><boxGeometry args={[0.025, 0.025, 0.025]} />{mat('#ffffff', 0.3)}</mesh>)}</group>,
  () => <group><mesh scale={[1, 0.72, 1]}><sphereGeometry args={[0.25, 28, 20]} />{mat('#d96a84', 0.28)}</mesh><mesh position={[0, 0.02, 0]} rotation={[Math.PI / 2, 0, 0.6]} scale={[1, 1, 0.5]}><torusGeometry args={[0.2, 0.02, 8, 30]} />{mat('#fff3ee', 0.4)}</mesh></group>,
];

function Slot({i}) {
  const g = useRef(), cup = useRef(), kind = useRef(S.box[i]), ph = useRef(1);
  const x = ((i % 3) - 1) * 0.64, z = (Math.floor(i / 3) - 1) * 0.64, K = useMemo(() => PIECE.map((P, k) => <group key={k} visible={false}><P /></group>), []);
  useFrame((st, dt) => {
    const want = S.box[i]; if (want !== kind.current) { ph.current = damp(ph.current, 0, 16, dt); if (ph.current < 0.04) { kind.current = want; ph.current = 0.001; } } else ph.current = damp(ph.current, 1, 9, dt);   // swap: shrink out, drop in
    const p = ph.current;
    g.current.children.forEach((c, k) => { c.visible = k === kind.current; });
    g.current.scale.setScalar(Math.max(0.001, p)); g.current.position.y = 0.2 + (1 - p) * 1.1 + Math.sin(st.clock.elapsedTime * 1.4 + i) * 0.006;
    g.current.rotation.y += dt * 0.25;
    const cur = S.cursor === i && S.building ? 1 : 0; cup.current.color.setHex(cur ? 0xc2385a : 0xcaa55a); cup.current.emissive.setHex(cur ? 0x5a1022 : 0x000000);
  });
  return (
    <group position={[x, 0, z]} onClick={(e) => { if (!S.building || e.nativeEvent?.target?.closest?.('button,a,.panel,.nav')) return; e.stopPropagation(); S.onSlot?.(i); }}>
      <mesh position={[0, 0.07, 0]}><cylinderGeometry args={[0.29, 0.22, 0.16, 20, 1, true]} /><meshStandardMaterial ref={cup} color="#caa55a" roughness={0.4} metalness={0.5} side={THREE.DoubleSide} /></mesh>
      <group ref={g}>{K}</group>
    </group>
  );
}

function Featured() {                                     // the flavour being described floats up, large, and turns
  const g = useRef(), shown = useRef(0), ph = useRef(0);
  const K = useMemo(() => PIECE.map((P, k) => <group key={k} visible={false}><P /></group>), []);
  useFrame((st, dt) => {
    const p = sec('kinds'), on = ss(0.02, 0.1, p) * (1 - ss(0.94, 1, p)), want = clamp(Math.floor(p * KINDS.length), 0, KINDS.length - 1);
    if (want !== shown.current) { ph.current = damp(ph.current, 0, 18, dt); if (ph.current < 0.05) shown.current = want; } else ph.current = damp(ph.current, on, 8, dt);
    g.current.children.forEach((c, k) => { c.visible = k === shown.current; });
    const s = ph.current * (mobile ? 1.5 : 2.3); g.current.scale.setScalar(Math.max(0.001, s)); g.current.visible = s > 0.02;
    g.current.rotation.y += dt * 0.9; g.current.rotation.x = 0.35 + Math.sin(st.clock.elapsedTime) * 0.08;
    g.current.position.set(mobile ? 0 : -1.75 + S.mx * 0.1, (mobile ? 1.2 : 0.85) + Math.sin(st.clock.elapsedTime * 1.3) * 0.06, 0.6);
  });
  return <group ref={g}>{K}</group>;
}

function Box() {
  const g = useRef(), lid = useRef(), logo = useMemo(() => textTexture('كاكاو', {font: '800 190px "Baloo Bhaijaan 2"', color: '#e7c986', w: 1024, h: 512}), []);
  usePoses(g, [
    {p: [-1.55, -0.45, 0], r: [0.62, -0.5, 0], s: 0.9, m: {p: [0, 0.55, 0], r: [0.7, -0.45, 0], s: 0.62}},
    {p: [-1.75, -1.5, 0], r: [0.75, -0.2, 0], s: 0.78, m: {p: [0, 0.1, 0], r: [0.8, -0.2, 0], s: 0.4}},
    {p: [-1.6, -0.3, 0], r: [1.12, 0, 0], s: 1.05, m: {p: [0, 1.15, 0], r: [1.12, 0, 0], s: 0.5}},
    {p: [-1.7, -0.6, 0], r: [0.6, 0.45, 0], s: 1, m: {p: [0, 0.75, 0], r: [0.65, 0.4, 0], s: 0.56}},
  ], () => ss(0.25, 1, sec('hero')) + ss(0, 0.5, sec('build')) + ss(0.1, 0.6, sec('order')), 4);
  useFrame((st, dt) => {
    const open = ss(0.05, 0.75, sec('hero')), close = ss(0.2, 0.7, sec('order'));
    S.building = sec('build') > 0.3 && sec('order') < 0.1;
    const o = open * (1 - close);
    lid.current.rotation.x = damp(lid.current.rotation.x, -o * 1.9, 5, dt); lid.current.position.y = damp(lid.current.position.y, 0.42 + o * 0.25, 5, dt);
  });
  return (
    <group ref={g}><Lean amt={0.14}>
      <RoundedBox args={[2.2, 0.34, 2.2]} radius={0.06} smoothness={4} position={[0, 0.0, 0]}>{mat('#2a1710', 0.55)}</RoundedBox>
      <mesh position={[0, 0.172, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[2.0, 2.0]} />{mat('#f3e6d6', 0.9)}</mesh>
      {[-0.32, 0.32].map((v) => <group key={v}><mesh position={[v, 0.24, 0]}><boxGeometry args={[0.02, 0.14, 2.0]} />{mat('#2a1710', 0.6)}</mesh><mesh position={[0, 0.24, v]}><boxGeometry args={[2.0, 0.14, 0.02]} />{mat('#2a1710', 0.6)}</mesh></group>)}
      {[[0, 1.06, 2.2, 0.08], [0, -1.06, 2.2, 0.08], [1.06, 0, 0.08, 2.2], [-1.06, 0, 0.08, 2.2]].map(([x, z, w, d], k) => <mesh key={k} position={[x, 0.26, z]}><boxGeometry args={[w, 0.22, d]} />{mat('#2a1710', 0.55)}</mesh>)}
      {Array.from({length: 9}, (_, i) => <Slot key={i} i={i} />)}
      <group ref={lid} position={[0, 0.42, -1.1]}>
        <group position={[0, 0, 1.1]}>
          <RoundedBox args={[2.26, 0.14, 2.26]} radius={0.05} smoothness={4}>{mat('#c2385a', 0.5)}</RoundedBox>
          <mesh position={[0, 0.073, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[1.5, 0.75]} /><meshStandardMaterial map={logo} transparent roughness={0.3} metalness={0.6} /></mesh>
          <mesh position={[0.72, 0.075, 0]}><boxGeometry args={[0.16, 0.012, 2.27]} />{mat('#e7c986', 0.3, {metalness: 0.7})}</mesh>
          <mesh position={[0, -0.06, 0]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[2.1, 2.1]} />{mat('#f3e6d6', 0.9)}</mesh>
        </group>
      </group>
    </Lean></group>
  );
}

export default function Scene() {
  return (
    <>
      <Studio warm="#ffe1cf" cool="#fff" intensity={0.95} />
      <ambientLight intensity={0.6} />
      <directionalLight position={[3, 6, 5]} intensity={2.1} />
      <Box /><Featured />
    </>
  );
}
