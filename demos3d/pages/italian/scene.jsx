// 3D scene for لومي: a Margherita made of eight real slices. Scroll makes it (dough → sauce → cheese → oven → basil); at the end you take a slice.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, Lean, usePoses, Swarm, rnd} from '@/kit/three.jsx';

const A = Math.PI / 4, E = Math.PI / 8;
// How far each ingredient has come. Before the "make" section the pizza is whole; the section rewinds it to raw dough and makes it again.
const st = () => { const p = sec('make'), keep = 1 - ss(0, 0.06, p), f = (a, b) => Math.max(keep, ss(a, b, p)); return {p, sauce: f(0.15, 0.3), cheese: f(0.33, 0.5), bake: f(0.6, 0.8), basil: f(0.88, 0.97), oven: ss(0.5, 0.58, p) * (1 - ss(0.84, 0.92, p))}; };

function Slice({i, M}) {
  const w = useRef(), sauce = useRef(), blobs = useRef([]), leaf = useRef(), chars = useRef([]);
  const cheese = useMemo(() => Array.from({length: 4}, (_, k) => { const r = 0.42 + k * 0.2 + rnd(0.06), a = rnd(E - 0.14 / r * 0.5); return {x: Math.sin(a) * r, z: Math.cos(a) * r, s: rnd(0.13, 0.19), ry: rnd(3), d: rnd(0, 0.5)}; }), []);
  const hasLeaf = [0, 2, 3, 5, 7].includes(i), lf = useMemo(() => ({r: rnd(0.55, 0.95), a: rnd(0.15), ry: rnd(3), d: rnd(0, 0.4)}), []);
  useFrame((s3, dt) => {
    const q = st(), t = s3.clock.elapsedTime, out = ss(0.2, 0.55, sec('reserve')), taken = S.taken?.has(i), hov = S.hover === i && out > 0.5 && !taken ? 1 : 0, g = w.current;
    g.position.z = damp(g.position.z, out * 0.07 + hov * 0.22 + (taken ? 1.6 : 0), 6, dt);
    g.position.y = damp(g.position.y, hov * 0.26 + (taken ? 1.9 : 0), 6, dt);
    g.rotation.x = damp(g.rotation.x, -hov * 0.3 - (taken ? 0.9 : 0), 6, dt);
    const sc = damp(g.scale.x, taken ? 0.001 : 1, taken ? 3.2 : 7, dt); g.scale.setScalar(sc); g.visible = sc > 0.02;
    sauce.current.scale.setScalar(Math.max(0.001, q.sauce)); sauce.current.visible = q.sauce > 0.01;
    cheese.forEach((c, k) => { const m = blobs.current[k], a = ss(c.d, c.d + 0.5, q.cheese), melt = q.bake; m.visible = a > 0.01; m.position.y = 0.088 + (1 - a) * (1 - a) * 1.7; m.scale.set(c.s * a * (1 + melt * 0.42), 0.034 * a * (1 - melt * 0.45), c.s * 0.8 * a * (1 + melt * 0.42)); });
    if (hasLeaf) { const a = ss(lf.d, lf.d + 0.6, q.basil), m = leaf.current; m.visible = a > 0.01; m.position.y = 0.125 + (1 - a) * (1 - a) * 1.5; m.rotation.z = (1 - a) * Math.sin(t * 6 + i) * 0.8; m.scale.set(0.17 * a, 0.012, 0.1 * a); }
    chars.current.forEach((m) => { m.material.opacity = q.bake * 0.8; });
  });
  const ok = (e) => S.canPick && !e.nativeEvent?.target?.closest?.('button,a,input,.stepper,.nav');
  return (
    <group rotation-y={i * A}>
      <group ref={w} onClick={(e) => { if (!ok(e)) return; e.stopPropagation(); S.onTake?.(i); }} onPointerOver={(e) => { if (!ok(e)) return; e.stopPropagation(); S.hover = i; document.body.style.cursor = 'grab'; }} onPointerOut={() => { if (S.hover === i) S.hover = -1; document.body.style.cursor = ''; }}>
        <mesh material={M.dough} position={[0, 0.035, 0]}><cylinderGeometry args={[1.5, 1.46, 0.07, 10, 1, false, -E, A]} /></mesh>
        <mesh material={M.crust} position={[0, 0.075, 0]} rotation={[Math.PI / 2, 0, 3 * E]} scale={[1, 1, 0.78]}><torusGeometry args={[1.4, 0.115, 10, 10, A]} /></mesh>
        <mesh ref={sauce} material={M.sauce} position={[0, 0.074, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[1.3, 8, -5 * E, A]} /></mesh>
        {cheese.map((c, k) => <mesh key={k} ref={(m) => (blobs.current[k] = m)} material={M.cheese} position={[c.x, 0.09, c.z]} rotation={[0, c.ry, 0]}><sphereGeometry args={[1, 12, 8]} /></mesh>)}
        {hasLeaf && <mesh ref={leaf} material={M.basil} position={[Math.sin(lf.a) * lf.r, 0.125, Math.cos(lf.a) * lf.r]} rotation={[0.12, lf.ry, 0]}><sphereGeometry args={[1, 10, 6]} /></mesh>}
        {[-0.22, 0.17].map((a, k) => <mesh key={k} ref={(m) => (chars.current[k] = m)} position={[Math.sin(a) * 1.42, 0.168, Math.cos(a) * 1.42]} scale={[0.09 + k * 0.03, 0.012, 0.06]}><sphereGeometry args={[1, 8, 6]} /><meshBasicMaterial color="#2a160c" transparent opacity={0} /></mesh>)}
      </group>
    </group>
  );
}

function Pizza() {
  const g = useRef(), spin = useRef();
  const M = useMemo(() => ({
    dough: new THREE.MeshStandardMaterial({color: '#e6d2a4', roughness: 0.9, side: THREE.DoubleSide}), crust: new THREE.MeshStandardMaterial({color: '#e6d2a4', roughness: 0.85}),
    sauce: new THREE.MeshStandardMaterial({color: '#c22b1a', roughness: 0.32}), cheese: new THREE.MeshStandardMaterial({color: '#fbf6ea', roughness: 0.3}), basil: new THREE.MeshStandardMaterial({color: '#3f7d2c', roughness: 0.55}),
  }), []);
  const C = useMemo(() => ({raw: new THREE.Color('#e6d2a4'), baked: new THREE.Color('#d39a52'), ch0: new THREE.Color('#fbf6ea'), ch1: new THREE.Color('#f6e3a8'), s0: new THREE.Color('#c22b1a'), s1: new THREE.Color('#9d1d10')}), []);
  usePoses(g, [
    {p: [-1.55, -0.05, 0], r: [0.95, 0, 0.08], s: 0.9, m: {p: [0, 0.82, 0], r: [1.0, 0, 0], s: 0.6}},
    {p: [-1.6, -0.1, 0], r: [1.18, 0, 0], s: 0.95, m: {p: [0, 0.85, 0], r: [1.15, 0, 0], s: 0.6}},
    {p: [-1.6, -0.12, -3.3], r: [0.3, 0, 0], s: 0.78, m: {p: [0, 0.72, -3.4], r: [0.3, 0, 0], s: 0.56}},
    {p: [-1.6, -0.1, 0], r: [1.18, 0, 0], s: 0.95, m: {p: [0, 0.85, 0], r: [1.15, 0, 0], s: 0.6}},
    {p: [-1.6, 0, 0], r: [1.02, 0, 0], s: 0.92, m: {p: [0, 1.05, 0], r: [1.05, 0, 0], s: 0.5}},
  ], () => { const p = sec('make'); return ss(0.1, 0.9, sec('hero')) + ss(0.5, 0.6, p) + ss(0.8, 0.9, p) + ss(0.1, 0.5, sec('reserve')); }, 4.5);
  useFrame((s3, dt) => {
    const q = st(); S.canPick = sec('reserve') > 0.45;
    spin.current.rotation.y += dt * (S.canPick ? 0.05 : 0.16 + q.oven * 1.4);
    s3.scene.environmentIntensity = 1 - q.oven * 0.78;
    M.crust.color.copy(C.raw).lerp(C.baked, q.bake); M.dough.color.copy(C.raw).lerp(C.baked, q.bake * 0.6);
    M.cheese.color.copy(C.ch0).lerp(C.ch1, q.bake); M.sauce.color.copy(C.s0).lerp(C.s1, q.bake);
  });
  return <group ref={g}><Lean amt={0.16}><group ref={spin}>{Array.from({length: 8}, (_, i) => <Slice key={i} i={i} M={M} />)}</group></Lean></group>;
}

function Oven() {                                         // a brick arch with a live fire behind it; it rises only for the baking step
  const g = useRef(), light = useRef(), flames = useRef([]), glow = useRef();
  const tex = useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), gr = x.createRadialGradient(128, 230, 10, 128, 200, 190); gr.addColorStop(0, '#ffd27a'); gr.addColorStop(0.35, '#ff7a1f'); gr.addColorStop(0.75, '#5a1206'); gr.addColorStop(1, '#120503'); x.fillStyle = gr; x.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, []);
  const bricks = useMemo(() => Array.from({length: 13}, (_, k) => { const a = Math.PI * k / 12; return {x: Math.cos(a) * 2.05, y: Math.sin(a) * 1.72, r: a - Math.PI / 2, c: k % 2 ? '#8a4a32' : '#a35a3c'}; }), []);
  useFrame((s3, dt) => {
    const q = st(), t = s3.clock.elapsedTime, base = mobile ? [0, 0.2, -3.4] : [-1.6, -0.62, -3.3];
    g.current.position.set(base[0], base[1] - (1 - q.oven) * 7, base[2]); g.current.visible = q.oven > 0.01;
    const fl = 0.75 + Math.sin(t * 13) * 0.12 + Math.sin(t * 7.3) * 0.13;
    light.current.intensity = q.oven * 26 * fl; glow.current.opacity = q.oven;
    flames.current.forEach((m, k) => { m.scale.y = 0.7 + Math.sin(t * (9 + k * 2.1) + k) * 0.3 + Math.sin(t * 17 + k * 2) * 0.12; m.position.x = (k - 2) * 0.62 + Math.sin(t * 5 + k) * 0.04; });
  });
  return (
    <group ref={g} scale={mobile ? 0.62 : 1}>
      {bricks.map((b, k) => <mesh key={k} position={[b.x, b.y, 0]} rotation={[0, 0, b.r]}><boxGeometry args={[0.56, 0.5, 0.75]} /><meshStandardMaterial color={b.c} roughness={0.95} /></mesh>)}
      <mesh position={[0, -0.13, 0.1]}><boxGeometry args={[4.9, 0.26, 2.4]} /><meshStandardMaterial color="#6b3a28" roughness={1} /></mesh>
      <mesh position={[0, 0, -0.9]}><circleGeometry args={[1.85, 40, 0, Math.PI]} /><meshBasicMaterial ref={glow} map={tex} transparent /></mesh>
      {[0, 1, 2, 3, 4].map((k) => <mesh key={k} ref={(m) => (flames.current[k] = m)} position={[(k - 2) * 0.62, 0.3, -0.75]}><coneGeometry args={[0.2 + (k % 2) * 0.07, 0.95, 8]} /><meshBasicMaterial color={k % 2 ? '#ffb347' : '#ff7a1f'} transparent opacity={0.85} blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>)}
      <pointLight ref={light} position={[0, 0.7, 0.2]} color="#ff8a3c" intensity={0} distance={9} decay={1.6} />
    </group>
  );
}

function Embers() {                                       // sparks rise while the oven is on
  const geo = useMemo(() => new THREE.SphereGeometry(1, 6, 6), []), mat = useMemo(() => new THREE.MeshBasicMaterial({color: '#ffa24a', transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false}), []);
  useFrame(() => { mat.opacity = st().oven * 0.9; });
  return <Swarm count={mobile ? 26 : 60} geometry={geo} material={mat} init={() => ({x: rnd(mobile ? 1.4 : 3.2), z: rnd(-3.5, 1), sp: rnd(0.25, 0.8), ph: rnd(0, 10), s: rnd(0.012, 0.03)})}
    tick={(o, d, t) => { const y = ((t * d.sp + d.ph) % 4.4) - 2.2; o.position.set((mobile ? 0 : -1.6) + d.x + Math.sin(t * 1.3 + d.ph) * 0.2, y, d.z); o.scale.setScalar(d.s * (1 - Math.abs(y) / 2.3)); }} />;
}

export default function Scene() {
  return (
    <>
      <Studio warm="#ffe2bd" cool="#eaf2ff" intensity={0.85} />
      <ambientLight intensity={0.55} />
      <directionalLight position={[3, 6, 4]} intensity={2.2} />
      <Pizza /><Oven /><Embers />
    </>
  );
}
