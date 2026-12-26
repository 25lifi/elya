// 3D scene for لين: one abaya on a hanger. Its cloth is recomputed every frame, so it sways, changes cut, and answers the pointer.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, usePoses} from '@/kit/three.jsx';
import {CUTS, FABRICS} from './data.js';

const U = mobile ? 44 : 72, V = mobile ? 26 : 40, TOP = 1.32, LEN = 2.85;

function Abaya() {
  const g = useRef(), turn = useRef(), sl = useRef([]), cuffs = useRef([]);
  const geo = useMemo(() => new THREE.PlaneGeometry(1, 1, U, V), []);
  const cloth = useMemo(() => new THREE.MeshPhysicalMaterial({color: FABRICS[0].c, roughness: 0.62, sheen: 1, sheenRoughness: 0.42, sheenColor: new THREE.Color(FABRICS[0].s), side: THREE.DoubleSide}), []);
  const P = useRef({...CUTS[0]}), wind = useRef(0), pmx = useRef(0), col = useMemo(() => new THREE.Color(), []);
  usePoses(g, [
    {p: [0, -0.02, 0], r: [0, 0, 0], s: 1.02, m: {p: [0, 0.78, 0], r: [0, 0, 0], s: 0.56}},
    {p: [-1.75, -0.02, 0], r: [0, 0.25, 0], s: 1.02, m: {p: [0, 0.8, 0], r: [0, 0, 0], s: 0.56}},
    {p: [-1.75, -0.02, 0], r: [0, -0.2, 0], s: 1.02, m: {p: [0, 0.95, 0], r: [0, 0, 0], s: 0.5}},
    {p: [-1.6, -0.05, 0.6], r: [0, 0.35, 0], s: 1.08, m: {p: [0, 0.8, 0], r: [0, 0.2, 0], s: 0.56}},
  ], () => ss(0.25, 1, sec('hero')) + ss(0, 0.5, sec('fabric')) + ss(0.1, 0.6, sec('book')), 3.2);
  useFrame((st, dt) => {
    const t = st.clock.elapsedTime, C = CUTS[S.cut ?? 0], p = P.current, k = 1 - Math.exp(-3.2 * dt);
    for (const key of ['flare', 'fold', 'f', 'open', 'cuff']) p[key] += (C[key] - p[key]) * k;
    wind.current = damp(wind.current, clamp(Math.abs(S.mx - pmx.current) / Math.max(dt, 0.001) * 0.9 + Math.abs(S.v) * 0.02 + Math.abs(S.rotV ?? 0) * 0.25, 0, 2.2), 2.5, dt); pmx.current = S.mx;
    const w = wind.current, pos = geo.attributes.position, span = Math.PI * 2 - p.open * 1.05;
    for (let v = 0; v <= V; v++) {
      const tv = v / V, y = TOP - tv * LEN, body = tv < 0.07 ? lerp(0.13, 0.36, ss(0, 0.07, tv)) : 0.36 + p.flare * Math.pow((tv - 0.07) / 0.93, 1.25);
      const sway = Math.sin(t * 1.1 + tv * 2.6) * 0.045 * tv * tv * (1 + w * 1.6), swz = Math.cos(t * 0.85 + tv * 3.1) * 0.03 * tv * tv * (1 + w);
      for (let u = 0; u <= U; u++) {
        const a = Math.PI + (u / U - 0.5) * span, fold = 1 + p.fold * (1 + w * 0.5) * Math.sin(a * p.f + Math.sin(tv * 4 + t * 0.8) * 0.9) * tv, r = body * fold;
        pos.setXYZ(v * (U + 1) + u, Math.sin(a) * r + sway, y, Math.cos(a) * r * 0.62 + swz);
      }
    }
    pos.needsUpdate = true; geo.computeVertexNormals();
    turn.current.rotation.y += (S.rotV ?? 0) * 0.02; S.rotV = damp(S.rotV ?? 0, 0, 3, dt);
    turn.current.scale.y = damp(turn.current.scale.y, (S.len ?? 145) / 145, 5, dt);
    sl.current.forEach((m, i) => { const s = i ? 1 : -1; m.rotation.z = s * (0.42 + Math.sin(t * 0.9 + i * 2) * 0.03 * (1 + w * 2) + p.open * 0.1); m.rotation.x = Math.sin(t * 0.7 + i) * 0.04 * (1 + w * 2); });
    cuffs.current.forEach((m) => { const sc = p.cuff / 0.25; m.scale.set(sc, 1, sc * 0.7); });
    const F = FABRICS[S.fab ?? 0], kc = 1 - Math.exp(-4 * dt); cloth.color.lerp(col.set(F.c), kc); cloth.sheenColor.lerp(col.set(F.s), kc);
  });
  const gold = <meshStandardMaterial color="#b8975a" roughness={0.3} metalness={0.9} />;
  return (
    <group ref={g}><group ref={turn}>
      <mesh geometry={geo} material={cloth} />
      <mesh position={[0, -0.1, 0]} scale={[1, 1, 0.62]}><cylinderGeometry args={[0.2, 0.34, 2.75, 24, 1, true]} /><meshStandardMaterial color="#d8c9ab" roughness={0.75} side={THREE.DoubleSide} /></mesh>
      {[-1, 1].map((s, i) => (
        <group key={s} ref={(m) => (sl.current[i] = m)} position={[s * 0.3, 1.16, 0]} rotation={[0, 0, s * 0.42]}>
          <group ref={(m) => (cuffs.current[i] = m)}><mesh material={cloth} position={[0, -0.56, 0]}><cylinderGeometry args={[0.115, 0.25, 1.12, 22, 1, true]} /></mesh></group>
          <mesh material={cloth} position={[0, -0.02, 0]} scale={[1, 1, 0.7]}><sphereGeometry args={[0.115, 14, 10]} /></mesh>
        </group>
      ))}
      <mesh position={[0, TOP + 0.005, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[1, 0.62, 1]}><torusGeometry args={[0.135, 0.012, 8, 32]} />{gold}</mesh>
      <mesh position={[0, 1.36, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.012, 0.012, 0.78, 8]} />{gold}</mesh>
      <mesh position={[0, 1.5, 0]} rotation={[0, 0, 0]}><torusGeometry args={[0.07, 0.01, 8, 20, Math.PI * 1.4]} />{gold}</mesh>
      <mesh position={[0, 1.42, 0]}><cylinderGeometry args={[0.01, 0.01, 0.12, 6]} />{gold}</mesh>
    </group>
    <mesh position={[0, TOP - LEN - 0.06, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[1.25, 40]} /><meshBasicMaterial map={useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), gr = x.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(40,30,20,.42)'); gr.addColorStop(1, 'rgba(40,30,20,0)'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); }, [])} transparent depthWrite={false} /></mesh>
    </group>
  );
}

export default function Scene() {
  useFrame((st) => { const c = st.camera; c.position.x = lerp(c.position.x, S.mx * 0.22, 0.04); c.position.y = lerp(c.position.y, S.my * 0.12, 0.04); c.lookAt(0, 0, 0); });
  return (
    <>
      <Studio warm="#fff0d8" cool="#e8eeff" intensity={1.05} />
      <ambientLight intensity={0.55} />
      <directionalLight position={[3, 5, 5]} intensity={2.4} />
      <directionalLight position={[-4, 2, -3]} intensity={1.1} color="#ffe6c4" />
      <Abaya />
    </>
  );
}
