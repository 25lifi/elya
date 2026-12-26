// 3D scene for ركيزة: a three-storey building that starts as a blueprint (lines only) and is built phase by phase as you scroll.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, usePoses} from '@/kit/three.jsx';

const XS = [-1.65, -0.55, 0.55, 1.65], ZS = [-1.05, 0, 1.05], FH = 0.9;
const built = () => { const p = sec('phases'); return {p, a: ss(0.03, 0.22, p), b: ss(0.26, 0.5, p), c: ss(0.52, 0.76, p), d: ss(0.78, 0.97, p)}; };
const lineMat = new THREE.LineBasicMaterial({color: '#bfe3ff', transparent: true, opacity: 0.9});

// One building part: its blueprint outline is always there; the solid fades/moves in when its turn comes (order 0..1 inside its phase).
function Part({pos, size, ph, o = 0, color = '#c9ccd0', final, glass, from = [0, 0, 0], grow}) {
  const m = useRef(), g = useRef(), geo = useMemo(() => new THREE.BoxGeometry(...size), []), edges = useMemo(() => new THREE.EdgesGeometry(geo), [geo]);
  const c0 = useMemo(() => new THREE.Color(color), []), c1 = useMemo(() => new THREE.Color(final || color), []);
  useFrame(() => {
    const B = built(), k = ss(o * 0.7, o * 0.7 + 0.3, B[ph]), e = 1 - (1 - k) * (1 - k);
    m.current.visible = k > 0.005; m.current.material.opacity = (glass ? 0.55 : 1) * Math.min(1, k * 3);
    if (grow) { m.current.scale.y = Math.max(0.001, e); m.current.position.y = -size[1] / 2 * (1 - e); } else m.current.position.set(from[0] * (1 - e), from[1] * (1 - e), from[2] * (1 - e));
    m.current.material.color.copy(c0).lerp(c1, B.d);
  });
  return (
    <group ref={g} position={pos}>
      <lineSegments geometry={edges} material={lineMat} />
      <mesh ref={m} geometry={geo} castShadow receiveShadow><meshStandardMaterial color={color} roughness={glass ? 0.1 : 0.85} metalness={glass ? 0.4 : 0} transparent opacity={0} /></mesh>
    </group>
  );
}

function Crane() {                                        // tower crane: the jib follows the pointer, the hook swings; it leaves when the job is done
  const g = useRef(), jib = useRef(), hook = useRef();
  const y = <meshStandardMaterial color="#ffc21a" roughness={0.5} />;
  useFrame((st, dt) => {
    const B = built(), t = st.clock.elapsedTime, on = ss(0.0, 0.1, B.a) * (1 - ss(0.3, 0.9, B.d));
    g.current.scale.y = damp(g.current.scale.y, Math.max(0.001, on), 4, dt); g.current.visible = g.current.scale.y > 0.02;
    jib.current.rotation.y = damp(jib.current.rotation.y, 0.6 + S.mx * 1.1 + B.p * 2.2, 2.2, dt);
    hook.current.position.y = -0.7 - (Math.sin(t * 0.7) * 0.5 + 0.5) * 1.1; hook.current.rotation.z = Math.sin(t * 1.6) * 0.06;
  });
  return (
    <group ref={g} position={[2.35, 0, -1.5]}>
      <mesh position={[0, 2.1, 0]}><boxGeometry args={[0.16, 4.2, 0.16]} />{y}</mesh>
      {Array.from({length: 9}, (_, k) => <mesh key={k} position={[0, 0.3 + k * 0.45, 0]} rotation={[0, 0, k % 2 ? 0.7 : -0.7]}><boxGeometry args={[0.24, 0.025, 0.025]} /><meshStandardMaterial color="#1d2b3a" /></mesh>)}
      <group ref={jib} position={[0, 4.2, 0]}>
        <mesh position={[1.25, 0.05, 0]}><boxGeometry args={[3.5, 0.1, 0.12]} />{y}</mesh>
        <mesh position={[-0.55, 0.05, 0]}><boxGeometry args={[0.5, 0.26, 0.26]} /><meshStandardMaterial color="#5d6772" /></mesh>
        <mesh position={[0, 0.35, 0]}><boxGeometry args={[0.12, 0.6, 0.12]} />{y}</mesh>
        <group position={[2.3, 0, 0]}><group ref={hook}><mesh position={[0, 0.6, 0]}><cylinderGeometry args={[0.008, 0.008, 1.9, 4]} /><meshBasicMaterial color="#dfe8f0" /></mesh><mesh position={[0, -0.36, 0]}><boxGeometry args={[0.7, 0.08, 0.08]} /><meshStandardMaterial color="#d7dbe0" /></mesh></group></group>
      </group>
    </group>
  );
}

function Site() {
  const g = useRef(), grid = useRef(), trees = useRef([]);
  usePoses(g, [
    {p: [-1.75, -0.95, 0], r: [0.38, 0.7, 0], s: 0.5, m: {p: [0, 0.62, 0], r: [0.3, 0.7, 0], s: 0.36}},
    {p: [-1.75, -1.0, 0], r: [0.34, -0.5, 0], s: 0.52, m: {p: [0, 0.6, 0], r: [0.28, -0.4, 0], s: 0.36}},
    {p: [-1.65, -0.9, 0], r: [0.28, -1.3, 0], s: 0.56, m: {p: [0, 0.72, 0], r: [0.26, -1.2, 0], s: 0.38}},
  ], () => sec('phases') + ss(0.1, 0.7, sec('quote')), 2.6);
  useFrame((st, dt) => { const B = built(); lineMat.opacity = lerp(0.9, 0.0, B.d); grid.current.material.opacity = lerp(0.5, 0, B.d); trees.current.forEach((t, k) => { const s = ss(0.3 + k * 0.1, 0.7 + k * 0.1, B.d); t.scale.setScalar(Math.max(0.001, s)); }); });
  const parts = [];
  parts.push(<Part key="pad" pos={[0, -0.06, 0]} size={[4.3, 0.12, 3.1]} ph="a" o={0} color="#aeb3b8" final="#d9d5cc" from={[0, -0.6, 0]} />);
  XS.forEach((x, i) => ZS.forEach((z, j) => {
    const o = (i * 3 + j) / 12;
    parts.push(<Part key={`f${i}${j}`} pos={[x, -0.26, z]} size={[0.34, 0.28, 0.34]} ph="a" o={0.2 + o * 0.8} color="#9aa0a6" from={[0, -0.5, 0]} />);
    parts.push(<Part key={`c${i}${j}`} pos={[x, FH * 1.5, z]} size={[0.14, FH * 3, 0.14]} ph="b" o={o * 0.55} color="#b9bdc2" final="#f2efe8" grow />);
  }));
  [1, 2, 3].forEach((f) => parts.push(<Part key={`s${f}`} pos={[0, f * FH, 0]} size={[3.7, 0.09, 2.5]} ph="b" o={0.3 + f * 0.2} color="#c3c7cb" final="#f2efe8" from={[0, 1.6, 0]} />));
  [0, 1, 2].forEach((f) => {
    const y = f * FH + FH / 2 + 0.02, of = f / 3;
    [0, 1, 2].forEach((b) => { const x = (XS[b] + XS[b + 1]) / 2;
      parts.push(<Part key={`wf${f}${b}`} pos={[x, y, 1.05]} size={[0.94, FH - 0.14, 0.04]} ph="c" o={of + b * 0.08} color="#7fb6e0" final="#8ec4e8" glass from={[0, 0, 2.2]} />);
      parts.push(<Part key={`wb${f}${b}`} pos={[x, y, -1.05]} size={[0.94, FH - 0.14, 0.06]} ph="c" o={of + b * 0.08 + 0.1} color="#c9ccd0" final={b === 1 ? '#ffc21a' : '#f2efe8'} from={[0, 0, -2.2]} />); });
    [0, 1].forEach((b) => { const z = (ZS[b] + ZS[b + 1]) / 2;
      parts.push(<Part key={`wl${f}${b}`} pos={[-1.65, y, z]} size={[0.06, FH - 0.14, 0.9]} ph="c" o={of + b * 0.1 + 0.15} color="#c9ccd0" final={f === 0 ? '#1d2b3a' : '#f2efe8'} from={[-2.2, 0, 0]} />);
      parts.push(<Part key={`wr${f}${b}`} pos={[1.65, y, z]} size={[0.06, FH - 0.14, 0.9]} ph="c" o={of + b * 0.1 + 0.2} color={b ? '#7fb6e0' : '#c9ccd0'} final={b ? '#8ec4e8' : '#f2efe8'} glass={!!b} from={[2.2, 0, 0]} />); });
  });
  parts.push(<Part key="roof" pos={[0.7, 3 * FH + 0.22, -0.3]} size={[1.1, 0.36, 0.8]} ph="d" o={0.1} color="#c9ccd0" final="#1d2b3a" from={[0, 1.5, 0]} />);
  parts.push(<Part key="can" pos={[0, 0.5, 1.4]} size={[1.3, 0.06, 0.7]} ph="d" o={0.3} color="#ffc21a" from={[0, 0, 1.4]} />);
  return (
    <group ref={g}>
      <gridHelper ref={grid} args={[9, 18, '#bfe3ff', '#5f8fbd']} position={[0, -0.13, 0]} material-transparent material-opacity={0.5} />
      {parts}<Crane />
      {[[-2.6, 1.2], [-2.75, 0.3], [-2.5, -0.7], [2.7, 1.3], [1.6, 1.9]].map(([x, z], k) => <group key={k} ref={(t) => (trees.current[k] = t)} position={[x, 0, z]}><mesh position={[0, 0.2, 0]}><cylinderGeometry args={[0.03, 0.04, 0.4, 6]} /><meshStandardMaterial color="#6b4a32" /></mesh><mesh position={[0, 0.58, 0]}><icosahedronGeometry args={[0.3, 1]} /><meshStandardMaterial color="#6f9b5a" flatShading roughness={0.9} /></mesh></group>)}
    </group>
  );
}

export default function Scene() {
  const sun = useRef(), amb = useRef();
  useFrame((st) => { const d = built().d; sun.current.intensity = lerp(1.1, 2.8, d); amb.current.intensity = lerp(0.5, 0.75, d); st.scene.environmentIntensity = lerp(0.35, 1, d); });
  return (
    <>
      <Studio warm="#fff1d9" cool="#cfe6ff" intensity={0.8} />
      <ambientLight ref={amb} intensity={0.5} />
      <directionalLight ref={sun} position={[5, 8, 4]} intensity={1.1} castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={6} shadow-camera-bottom={-3} shadow-bias={-0.0005} />
      <Site />
    </>
  );
}
