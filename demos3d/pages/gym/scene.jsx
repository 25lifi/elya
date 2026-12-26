// 3D scene for نبض: an Olympic barbell on a lifting platform. Scroll loads it (the steel really bends); a tap lifts it for one rep.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, usePoses} from '@/kit/three.jsx';
import {STAGES} from './data.js';

const L = 4.4, SLEEVE = 1.42;                                  // bar length, where the sleeves start (from centre)
const KIND = {20: {r: 0.62, w: 0.1, c: '#141512', rim: '#d4ff3a'}, 10: {r: 0.5, w: 0.075, c: '#d4ff3a', rim: '#141512'}, 5: {r: 0.36, w: 0.055, c: '#eceee6', rim: '#141512'}};
const steel = new THREE.MeshStandardMaterial({color: '#c9ccd1', metalness: 1, roughness: 0.28});
const B = {bend: 0, y: 0, whip: 0};                           // live bar state shared by bar and plates
const curveY = (x) => -B.bend * (x / (L / 2)) ** 2 - B.whip * Math.sin((x / (L / 2)) * Math.PI * 0.5) ** 2;
const HERO = [20, 10];                                        // the hero shows a loaded bar; week 1 strips it back to the bare bar
const stage = () => clamp(Math.floor(sec('load') * STAGES.length), 0, STAGES.length - 1);

function Bar() {
  const m = useRef(), geo = useMemo(() => { const g = new THREE.CylinderGeometry(0.04, 0.04, L, 12, 48); g.rotateZ(Math.PI / 2); g.userData.base = g.attributes.position.array.slice(); return g; }, []);
  useFrame(() => { const p = geo.attributes.position, b = geo.userData.base; for (let i = 0; i < p.count; i++) p.setY(i, b[i * 3 + 1] + curveY(b[i * 3])); p.needsUpdate = true; geo.computeVertexNormals(); });
  return <mesh ref={m} geometry={geo} material={steel} castShadow />;
}
function OnBar({x, children}) {                               // anything fixed on the bar follows its curve
  const g = useRef();
  useFrame(() => { const dx = 0.01; g.current.position.set(x, curveY(x), 0); g.current.rotation.z = Math.atan2(curveY(x + dx) - curveY(x), dx); });
  return <group ref={g}>{children}</group>;
}
function Plate({kg, sgn}) {
  const g = useRef(), k = KIND[kg], pos = useRef(sgn * 4), on = useRef(0);
  useFrame((st, dt) => {
    const side = sec('hero') < 0.7 ? HERO : STAGES[stage()].side, idx = side.indexOf(kg), want = idx >= 0;
    let off = 0.06; for (let j = 0; j < Math.max(0, idx); j++) off += KIND[side[j]].w + 0.012;
    const tx = want ? sgn * (SLEEVE + off + k.w / 2) : sgn * 3.6;
    pos.current = damp(pos.current, tx, want ? 5 : 3.2, dt); on.current = damp(on.current, want ? 1 : 0, 6, dt);
    const x = pos.current; g.current.position.set(x, Math.abs(x) < L / 2 + 0.2 ? curveY(clamp(x, -L / 2, L / 2)) : curveY(sgn * L / 2), 0);
    g.current.rotation.z = Math.atan2(curveY(clamp(x, -2.2, 2.2) + 0.01) - curveY(clamp(x, -2.2, 2.2)), 0.01); g.current.rotation.x += dt * (1 - on.current) * 6 * sgn; g.current.scale.setScalar(Math.max(0.001, ss(0, 0.25, on.current)));
  });
  return (
    <group ref={g}><group rotation={[0, 0, Math.PI / 2]}>
      <mesh castShadow><cylinderGeometry args={[k.r, k.r, k.w, 48]} /><meshStandardMaterial color={k.c} roughness={0.62} /></mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[k.r - 0.02, k.w * 0.52, 10, 56]} /><meshStandardMaterial color={k.rim} roughness={0.5} /></mesh>
      <mesh material={steel}><cylinderGeometry args={[0.13, 0.13, k.w + 0.012, 24]} /></mesh>
    </group></group>
  );
}

function Platform() {
  const lines = useMemo(() => { const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#151613'; x.fillRect(0, 0, 1024, 512); x.fillStyle = '#1d1f1a'; x.fillRect(262, 0, 500, 512); x.strokeStyle = '#d4ff3a'; x.lineWidth = 7; x.strokeRect(22, 22, 980, 468); x.lineWidth = 3; x.globalAlpha = 0.55; x.beginPath(); x.moveTo(262, 22); x.lineTo(262, 490); x.moveTo(762, 22); x.lineTo(762, 490); x.stroke(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }, []);
  return <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.66, 0]} receiveShadow><planeGeometry args={[5.2, 2.6]} /><meshStandardMaterial map={lines} roughness={0.9} /></mesh>;
}

function Rig() {
  const g = useRef(), bar = useRef(), rep = useRef({t: 1, n: 0});
  usePoses(g, [
    {p: [-1.5, -0.15, 0], r: [0.3, 0.7, 0.05], s: 0.64, m: {p: [0, 0.9, 0], r: [0.3, 0.6, 0.05], s: 0.38}},
    {p: [-1.5, -0.1, 0], r: [0.22, 0.42, 0], s: 0.62, m: {p: [0, 0.95, 0], r: [0.24, 0.35, 0], s: 0.36}},
    {p: [-1.5, 0, 0], r: [0.34, -0.5, 0], s: 0.56, m: {p: [0, 1.15, 0], r: [0.3, -0.4, 0], s: 0.32}},
  ], () => ss(0.3, 1, sec('hero')) + ss(0.2, 0.7, sec('join')), 2.6);
  useFrame((st, dt) => {
    const t = st.clock.elapsedTime, r = rep.current, kg = (sec('hero') < 0.7 ? HERO : STAGES[stage()].side).reduce((a, b) => a + b, 0);
    if ((S.reps ?? 0) !== r.n) { r.n = S.reps; r.t = 0; }
    r.t = Math.min(1, r.t + dt / 1.15);                                       // one rep ≈ 1.15 s: up, lockout, down
    const up = Math.sin(Math.min(1, r.t) * Math.PI) ** 1.4, vel = Math.cos(r.t * Math.PI) * (r.t < 1 ? 1 : 0);
    const idle = sec('hero') < 0.6 ? 0.55 + Math.sin(t * 1.1) * 0.05 : 0;      // in the hero the bar hangs in the air
    bar.current.position.y = damp(bar.current.position.y, idle + up * 1.25, 9, dt);
    B.bend = damp(B.bend, 0.012 + kg * 0.0042, 4, dt); B.whip = damp(B.whip, vel * (0.02 + kg * 0.006) + Math.sin(t * 9) * 0.004 * (r.t < 1 ? 1 : 0), 10, dt);
    bar.current.rotation.x = damp(bar.current.rotation.x, S.my * 0.2, 3, dt); g.current.rotation.y += (S.mx * 0.22 - (g.current.userData.o ?? 0)) * 0.06; g.current.userData.o = (g.current.userData.o ?? 0) + (S.mx * 0.22 - (g.current.userData.o ?? 0)) * 0.06;
  });
  const hit = (e) => { if (e.nativeEvent.target.closest?.('button,a,input,.nav')) return; e.stopPropagation(); S.onRep?.(); };
  return (
    <group ref={g}>
      <Platform />
      <group ref={bar} onClick={hit} onPointerOver={() => (document.body.style.cursor = 'pointer')} onPointerOut={() => (document.body.style.cursor = '')}>
        <Bar />
        {[-1, 1].map((s) => (<group key={s}>
          <OnBar x={s * (SLEEVE + 0.4)}><mesh rotation={[0, 0, Math.PI / 2]} material={steel} castShadow><cylinderGeometry args={[0.062, 0.062, 0.82, 20]} /></mesh></OnBar>
          <OnBar x={s * (SLEEVE + 0.015)}><mesh rotation={[0, 0, Math.PI / 2]} material={steel}><cylinderGeometry args={[0.105, 0.105, 0.05, 24]} /></mesh></OnBar>
          {[20, 10, 5].map((kg) => <Plate key={kg} kg={kg} sgn={s} />)}
        </group>))}
        <mesh visible={false}><boxGeometry args={[L + 0.4, 1.3, 1.3]} /></mesh>
      </group>
    </group>
  );
}

export default function Scene() {
  return (
    <>
      <Studio warm="#fff3d6" cool="#e4ffa8" intensity={0.75} />
      <ambientLight intensity={0.25} />
      <spotLight position={[1, 7, 3]} angle={0.5} penumbra={0.8} intensity={120} castShadow={!mobile} shadow-mapSize={[1024, 1024]} shadow-bias={-0.0004} />
      <pointLight position={[-4, 1, 2]} intensity={14} color="#d4ff3a" />
      <Rig />
    </>
  );
}
