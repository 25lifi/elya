// 3D scene for جمر: a fire bowl. The coals glow hotter under the pointer; a steak drops on the grate, sears, flips once and rests.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, usePoses, Swarm, rnd} from '@/kit/three.jsx';
import {DONE} from './data.js';

function Coals() {
  const ref = useRef(), N = mobile ? 46 : 84, o = useMemo(() => new THREE.Object3D(), []), v = useMemo(() => new THREE.Vector3(), []), col = useMemo(() => new THREE.Color(), []);
  const data = useMemo(() => Array.from({length: N}, () => { const a = rnd(Math.PI), r = Math.sqrt(Math.random()) * 1.22; return {x: Math.cos(a) * r, z: Math.sin(a) * r, y: rnd(-0.34, -0.2) + (1.22 - r) * 0.06, s: rnd(0.11, 0.2), rx: rnd(3), ry: rnd(3), sp: rnd(0.6, 2.2), ph: rnd(0, 6), h: 0}; }), []);
  const c0 = useMemo(() => new THREE.Color('#1c0e08'), []), c1 = useMemo(() => new THREE.Color('#ff4a0a'), []), c2 = useMemo(() => new THREE.Color('#ffd98a'), []);
  useFrame((st, dt) => {
    const m = ref.current, t = st.clock.elapsedTime, fan = clamp(Math.abs(S.v) * 0.012, 0, 0.6);
    for (let i = 0; i < N; i++) {
      const d = data[i]; o.position.set(d.x, d.y, d.z); o.rotation.set(d.rx, d.ry, 0); o.scale.setScalar(d.s); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
      v.set(d.x, d.y, d.z).applyMatrix4(m.matrixWorld).project(st.camera);
      const near = Math.exp(-((v.x - S.mx) ** 2 * (st.size.width / st.size.height) ** 2 + (v.y - S.my) ** 2) * 16);
      d.h = damp(d.h, 0.34 + Math.sin(t * d.sp + d.ph) * 0.16 + near * 0.9 + fan, near > d.h ? 9 : 1.6, dt);
      col.copy(c0).lerp(c1, clamp(d.h * 1.5, 0, 1)).lerp(c2, clamp(d.h - 0.75, 0, 1)); m.setColorAt(i, col);
    }
    m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true;
  });
  return <instancedMesh ref={ref} args={[null, null, N]} frustumCulled={false}><dodecahedronGeometry args={[1, 0]} /><meshBasicMaterial toneMapped={false} /></instancedMesh>;
}

const wob = (g, amp, f) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), k = 1 + Math.sin(a * f) * amp + Math.sin(a * f * 2.1 + 1.3) * amp * 0.6; p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } g.computeVertexNormals(); return g; };

function Steak() {
  const g = useRef(), meat = useRef(), marksA = useRef([]), marksB = useRef([]);
  const geo = useMemo(() => wob(new THREE.CylinderGeometry(0.6, 0.62, 0.17, 40, 2), 0.06, 3), []), fat = useMemo(() => wob(new THREE.TorusGeometry(0.6, 0.06, 8, 40, Math.PI * 1.1), 0, 1), []);
  const raw = useMemo(() => new THREE.Color('#a32f3a'), []), tgt = useMemo(() => new THREE.Color(), []);
  useFrame((st, dt) => {
    const p = sec('fire'), drop = ss(0.14, 0.26, p), sideA = ss(0.28, 0.46, p), flip = ss(0.5, 0.62, p), sideB = ss(0.64, 0.8, p), rest = ss(0.84, 0.96, p), sear = (sideA + sideB) / 2;
    g.current.visible = drop > 0.01;
    g.current.position.y = damp(g.current.position.y, lerp(2.6, 0.1, drop) + Math.sin(flip * Math.PI) * 0.7 + rest * 0.75, 8, dt);
    g.current.rotation.x = damp(g.current.rotation.x, flip * Math.PI, 8, dt);
    g.current.rotation.y += dt * rest * 0.5;
    tgt.set(DONE[S.done ?? 1].c); meat.current.color.copy(raw).lerp(tgt, sear);
    marksA.current.forEach((m) => { m.material.opacity = sideA * 0.9; }); marksB.current.forEach((m) => { m.material.opacity = sideB * 0.9; });
  });
  const marks = (ref, y) => [-0.33, -0.11, 0.11, 0.33].map((z, k) => <mesh key={k} ref={(m) => (ref.current[k] = m)} position={[0, y, z]} rotation={[0, 0.5, 0]}><boxGeometry args={[1.25 - Math.abs(z) * 1.3, 0.012, 0.06]} /><meshBasicMaterial color="#1d0d07" transparent opacity={0} /></mesh>);
  return (
    <group ref={g} position={[0.05, 2.6, 0.05]} scale={[1.32, 1, 1]}>
      <mesh geometry={geo}><meshStandardMaterial ref={meat} color="#a32f3a" roughness={0.72} /></mesh>
      <mesh geometry={fat} rotation={[Math.PI / 2, 0, 0.4]}><meshStandardMaterial color="#f1dcc0" roughness={0.5} /></mesh>
      {marks(marksB, 0.09)}{marks(marksA, -0.09)}
    </group>
  );
}

function Pit() {
  const g = useRef(), light = useRef();
  usePoses(g, [
    {p: [-1.55, -0.4, 0], r: [0.72, 0, 0.05], s: 0.95, m: {p: [0, 0.75, 0], r: [0.8, 0, 0], s: 0.62}},
    {p: [-1.55, -0.55, 0], r: [0.95, 0, 0], s: 1, m: {p: [0, 0.7, 0], r: [0.95, 0, 0], s: 0.6}},
    {p: [-1.6, -0.7, 0], r: [0.6, 0, -0.04], s: 1, m: {p: [0, 0.95, 0], r: [0.7, 0, 0], s: 0.52}},
  ], () => ss(0.1, 0.9, sec('hero')) + ss(0.1, 0.6, sec('book')), 4);
  useFrame((st) => { const t = st.clock.elapsedTime; light.current.intensity = 5.5 + Math.sin(t * 11) * 0.8 + Math.sin(t * 6.3) * 1 + clamp(Math.abs(S.v) * 0.05, 0, 4); g.current.rotation.y += 0.0009; });
  const iron = <meshStandardMaterial color="#1b1715" roughness={0.55} metalness={0.7} />;
  return (
    <group ref={g}>
      <mesh position={[0, -0.02, 0]} scale={[1, 0.42, 1]}><sphereGeometry args={[1.5, 48, 20, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /><meshStandardMaterial color="#15110f" roughness={0.6} metalness={0.6} side={THREE.DoubleSide} /></mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[1.5, 0.07, 12, 64]} />{iron}</mesh>
      {Array.from({length: 11}, (_, k) => { const x = (k - 5) * 0.26, L = Math.sqrt(Math.max(0.01, 1.47 * 1.47 - x * x)) * 2; return <mesh key={k} position={[x, 0.0, 0]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.022, 0.022, L, 6]} />{iron}</mesh>; })}
      {[0, 1, 2].map((k) => <mesh key={k} position={[Math.cos(k * 2.094 + 0.5) * 1.2, -1.05, Math.sin(k * 2.094 + 0.5) * 1.2]} rotation={[Math.sin(k * 2.094 + 0.5) * 0.18, 0, -Math.cos(k * 2.094 + 0.5) * 0.18]}><cylinderGeometry args={[0.05, 0.035, 1.1, 8]} />{iron}</mesh>)}
      <Coals /><Steak />
      <pointLight ref={light} position={[0, -0.22, 0]} color="#ff6a1f" intensity={5.5} distance={7} decay={1.7} />
    </group>
  );
}

function Sparks() {
  const geo = useMemo(() => new THREE.SphereGeometry(1, 5, 5), []), mat = useMemo(() => new THREE.MeshBasicMaterial({color: '#ffb35c', transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false}), []);
  const cx = mobile ? 0 : -1.65, cy = mobile ? 0.7 : -0.5;
  return <Swarm count={mobile ? 22 : 54} geometry={geo} material={mat} init={() => ({a: rnd(Math.PI), r: rnd(0.1, 1.1), sp: rnd(0.3, 0.9), ph: rnd(0, 9), s: rnd(0.008, 0.022)})}
    tick={(o, d, t) => { const k = ((t * d.sp * (1 + Math.abs(S.v) * 0.01) + d.ph) % 3) / 3; o.position.set(cx + Math.cos(d.a) * d.r * (mobile ? 0.6 : 1) + Math.sin(t * 2 + d.ph) * 0.12 * k, cy + k * 3.2, Math.sin(d.a) * d.r * 0.5 + 0.3); o.scale.setScalar(d.s * (1 - k) * (0.6 + 0.4 * Math.sin(t * 20 + d.ph))); }} />;
}

function Smoke() {
  const geo = useMemo(() => new THREE.PlaneGeometry(2, 2), []);
  const mat = useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.5, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.MeshBasicMaterial({color: '#a89a90', map: new THREE.CanvasTexture(c), transparent: true, opacity: 0.08, depthWrite: false}); }, []);
  const cx = mobile ? 0 : -1.65, cy = mobile ? 0.9 : -0.2;
  useFrame(() => { mat.opacity = 0.07 + ss(0.2, 0.9, sec('fire')) * (1 - ss(0.95, 1, sec('fire'))) * 0.1; });
  return <Swarm count={mobile ? 8 : 14} geometry={geo} material={mat} init={() => ({x: rnd(0.6), sp: rnd(0.1, 0.22), ph: rnd(0, 9)})}
    tick={(o, d, t) => { const k = ((t * d.sp + d.ph) % 1); o.position.set(cx + d.x + Math.sin(t * 0.6 + d.ph) * 0.3 * k, cy + k * 3.4, -0.4); o.scale.setScalar((0.3 + k * 1.1) * (1 - k * k * 0.3)); }} />;
}

export default function Scene() {
  return (
    <>
      <Studio warm="#ff9a5a" cool="#3a2a2a" tint="#553a30" intensity={0.35} />
      <ambientLight intensity={0.25} color="#ffcfa8" />
      <directionalLight position={[2, 5, 4]} intensity={0.9} color="#ffd9b8" />
      <Pit /><Sparks /><Smoke />
    </>
  );
}
