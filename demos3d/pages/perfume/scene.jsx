// 3D scene for أثر: the bottle, its notes and the spray.
import {useMemo, useRef} from 'react';
import {RoundedBox, Float} from '@react-three/drei';
import {S, sec, ss, damp, mobile} from '@/kit/core.jsx';
import {THREE, useFrame, Rig, textTexture} from '@/kit/stage.jsx';
import {Studio, Lean, Swarm, usePoses, rnd, GlassEdge} from '@/kit/three.jsx';
import {PERFUMES, NOTES} from './data.js';

const tone = {liquid: new THREE.Color(PERFUMES[1].liquid), glow: new THREE.Color(PERFUMES[1].glow)};
const story = () => ss(0, 1, sec('hero')) + sec('notes') + ss(0.05, 0.5, sec('coll')) + ss(0.1, 0.62, sec('order'));

function Bottle() {
  const g = useRef(), cap = useRef(), liq = useRef(), glass = useRef();
  const label = useMemo(() => textTexture('', {w: 640, h: 448, lines: ['أثر'], font: '700 230px Amiri', color: '#2a1420', bg: '#f1e4cc'}), []);
  const sub = useMemo(() => textTexture('ATHAR · EAU DE PARFUM', {w: 768, h: 96, font: '400 44px Italiana', color: '#f6e7c6'}), []);
  usePoses(g, [
    {p: [-1.75, -0.1, 0], r: [0.08, 0.5, -0.06], s: 1, m: {p: [0, -1.5, 0], r: [0.1, 0.45, -0.05], s: 0.6}},
    {p: [0, -0.15, 0], r: [0, 0, 0], s: 1.05, m: {p: [0, 0.8, 0], r: [0, 0, 0], s: 0.66}},
    {p: [0, -0.15, 0], r: [0, Math.PI * 2, 0], s: 1.05, m: {p: [0, 0.8, 0], r: [0, Math.PI * 2, 0], s: 0.66}},
    {p: [-1.95, -0.05, 0], r: [0.05, Math.PI * 2 + 0.55, -0.05], s: 0.98, m: {p: [0, 1.25, 0], r: [0.08, Math.PI * 2 + 0.35, 0], s: 0.5}},
    {p: [0, 0.95, 0], r: [0.12, Math.PI * 4, 0], s: 0.74, m: {p: [0, 1.0, 0], r: [0.1, Math.PI * 4, 0], s: 0.56}},
  ], story);
  useFrame((st, dt) => {
    const n = sec('notes'), open = ss(0.02, 0.2, n) * (1 - ss(0.1, 0.5, sec('coll')));
    cap.current.position.y = damp(cap.current.position.y, 1.3 + open * 0.62, 4, dt);
    cap.current.position.x = damp(cap.current.position.x, open * 0.62, 4, dt);
    cap.current.rotation.z = damp(cap.current.rotation.z, -open * 0.5, 4, dt);
    cap.current.rotation.y += dt * (0.2 + open * 1.4);
    liq.current.color.lerp(tone.liquid, 1 - Math.exp(-dt * 3));
    liq.current.emissive.copy(liq.current.color).multiplyScalar(0.22 + 0.12 * Math.sin(st.clock.elapsedTime * 1.3));
    const sp = S.spray ? (performance.now() - S.spray) / 1000 : 9;                         // a spray gives the bottle a little kick
    g.current.position.y += Math.sin(Math.min(sp, 0.5) * Math.PI * 2) * 0.04 * (sp < 0.5 ? 1 : 0);
  });
  return (
    <group ref={g} onClick={(e) => { e.stopPropagation(); S.spray = performance.now(); }} onPointerOver={() => (document.body.style.cursor = 'pointer')} onPointerOut={() => (document.body.style.cursor = '')}>
      <Float speed={1.6} rotationIntensity={0.25} floatIntensity={0.5}>
        <Lean amt={0.3}>
          <RoundedBox args={[1.08, 1.3, 0.44]} radius={0.09} smoothness={5} position={[0, -0.14, 0]}>
            <meshPhysicalMaterial ref={liq} color="#d98a2b" roughness={0.15} metalness={0} clearcoat={0.6} transparent opacity={0.93} envMapIntensity={0.7} />
          </RoundedBox>
          <RoundedBox args={[1.28, 1.72, 0.64]} radius={0.13} smoothness={6} renderOrder={2}>
            <meshPhysicalMaterial ref={glass} color="#ffffff" roughness={0.02} metalness={0} transparent opacity={0.14} clearcoat={1} clearcoatRoughness={0.03} envMapIntensity={3.2} ior={1.5} reflectivity={1} depthWrite={false} />
          </RoundedBox>
          <RoundedBox args={[1.285, 1.725, 0.645]} radius={0.13} smoothness={6} renderOrder={4}><GlassEdge color="#ffe9c9" power={2.2} strength={0.85} /></RoundedBox>
          <mesh position={[0, 0.02, 0.326]} renderOrder={3}><planeGeometry args={[0.6, 0.42]} /><meshBasicMaterial map={label} toneMapped={false} /></mesh>
          <mesh position={[0, -0.42, 0.326]} renderOrder={3}><planeGeometry args={[0.8, 0.1]} /><meshBasicMaterial map={sub} transparent depthWrite={false} toneMapped={false} /></mesh>
          <mesh position={[0, 0.3, 0]}><cylinderGeometry args={[0.012, 0.012, 1.1, 8]} /><meshStandardMaterial color="#efe2c4" roughness={0.3} /></mesh>
          <mesh position={[0, 0.94, 0]}><cylinderGeometry args={[0.17, 0.2, 0.18, 40]} /><meshStandardMaterial color="#d7a95e" metalness={1} roughness={0.22} /></mesh>
          <mesh position={[0, 1.07, 0]}><cylinderGeometry args={[0.1, 0.1, 0.12, 24]} /><meshStandardMaterial color="#f1d9a3" metalness={1} roughness={0.3} /></mesh>
          <group ref={cap} position={[0, 1.3, 0]}>
            <mesh><cylinderGeometry args={[0.33, 0.33, 0.5, 6]} /><meshStandardMaterial color="#d9aa5c" metalness={0.92} roughness={0.2} emissive="#3a2408" envMapIntensity={1.6} flatShading /></mesh>
            <mesh position={[0, 0.27, 0]}><cylinderGeometry args={[0.27, 0.33, 0.05, 6]} /><meshStandardMaterial color="#f3dca6" metalness={1} roughness={0.12} flatShading /></mesh>
          </group>
        </Lean>
      </Float>
    </group>
  );
}

// The notes: a slow ring of glowing motes around the bottle, recoloured per note as you scroll.
function Motes() {
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color: '#ffd27a', transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false}), []);
  const geo = useMemo(() => new THREE.SphereGeometry(1, 8, 8), []);
  const cols = useMemo(() => NOTES.map((n) => new THREE.Color(n.c)), []), c = useMemo(() => new THREE.Color(), []);
  useFrame(() => {
    const n = sec('notes') * 2.999, i = Math.floor(n);
    c.copy(cols[i]).lerp(cols[Math.min(i + 1, 2)], ss(0.82, 1, n - i));
    mat.color.lerp(c, 0.12);
  });
  return (
    <Swarm count={mobile ? 110 : 240} geometry={geo} material={mat}
      init={() => ({r: rnd(1.25, 3.1), a: rnd(Math.PI), y: rnd(1.6), sp: rnd(0.12, 0.5) * (Math.random() < 0.5 ? -1 : 1), s: rnd(0.006, 0.024), ph: rnd(6)})}
      tick={(o, d, t) => {
        const vis = Math.max(ss(0.55, 1, sec('hero')), 0.16) * (1 - ss(0.25, 0.7, sec('coll'))), n = sec('notes');
        const a = d.a + t * d.sp + n * 3, r = d.r * (0.75 + 0.25 * Math.sin(t * 0.6 + d.ph)) * (1.1 - 0.25 * n);
        const bx = mobile ? 0 : -1.75 * (1 - ss(0, 1, sec('hero')));
        o.position.set(bx + Math.cos(a) * r, d.y + Math.sin(t * 0.8 + d.ph) * 0.25 - 0.1, Math.sin(a) * r * 0.75);
        o.scale.setScalar(d.s * vis * (1 + 0.6 * Math.sin(t * 2 + d.ph))); o.rotation.set(t * d.sp, a, 0);
      }} />
  );
}

// Tap the bottle (or the button) and it sprays.
function Spray() {
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color: '#fff', transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false}), []);
  const geo = useMemo(() => new THREE.SphereGeometry(1, 6, 6), []);
  useFrame(() => mat.color.lerp(tone.glow, 0.1));
  return (
    <Swarm count={mobile ? 50 : 90} geometry={geo} material={mat}
      init={() => ({d: new THREE.Vector3(rnd(0.55), rnd(0.2, 1), rnd(0.25, 1)).normalize(), v: rnd(1.2, 3.4), s: rnd(0.015, 0.05), o: rnd(0, 0.18)})}
      tick={(o, d) => {
        const t = S.spray ? (performance.now() - S.spray) / 1000 - d.o : -1;
        if (t < 0 || t > 1.5) { o.scale.setScalar(0); return; }
        const k = 1 - Math.exp(-t * 2.6), hx = mobile ? 0 : -1.75 * (1 - ss(0, 1, sec('hero'))) - 1.95 * ss(0.05, 0.5, sec('coll')) * (1 - ss(0.1, 0.62, sec('order')));
        o.position.set(hx + d.d.x * d.v * k, (mobile ? -0.2 : 0.95) + d.d.y * d.v * k * 0.6 - t * t * 0.25, 0.2 + d.d.z * d.v * k);
        o.scale.setScalar(d.s * (1 + t * 2.4) * (1 - t / 1.5));
      }} />
  );
}

export default function Scene() {
  const key = useRef();
  useFrame((_, dt) => { tone.liquid.set(S.tone.liquid); tone.glow.set(S.tone.glow); key.current.color.lerp(tone.glow, 1 - Math.exp(-dt * 2)); });
  return (
    <>
      <Rig pos={[0, 0, mobile ? 7.4 : 6.2]} sway={0.4} />
      <Studio warm="#ffcf99" cool="#e7b7ff" intensity={0.9} />
      <ambientLight intensity={0.25} />
      <directionalLight position={[3, 5, 4]} intensity={1.6} color="#fff1dc" />
      <pointLight ref={key} position={[-2.5, 0.5, 2.5]} intensity={14} distance={9} color="#ffc46b" />
      <pointLight position={[2.5, -1.5, -2]} intensity={10} distance={8} color="#a45cff" />
      <Bottle /><Motes /><Spray />
    </>
  );
}

