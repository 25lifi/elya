// 3D scene for مَيْس: a marble vanity tray with five beauty tools built in code. Scroll turns the tray; the tool in front opens up.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, usePoses, Swarm, rnd} from '@/kit/three.jsx';

const N = 5, STEP = (Math.PI * 2) / N, R = 1.12;
const gold = new THREE.MeshStandardMaterial({color: '#d6ad68', metalness: 1, roughness: 0.22});
const lacquer = new THREE.MeshPhysicalMaterial({color: '#20141b', roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.1});
const steel = new THREE.MeshStandardMaterial({color: '#e3e6ea', metalness: 1, roughness: 0.16});
const tintMat = new THREE.MeshPhysicalMaterial({color: '#a3264f', roughness: 0.32, clearcoat: 0.6, clearcoatRoughness: 0.25});
const glossTint = new THREE.MeshPhysicalMaterial({color: '#a3264f', roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.04});
const frost = new THREE.MeshPhysicalMaterial({color: '#f4e7dd', roughness: 0.42, clearcoat: 0.5});
const cream = new THREE.MeshStandardMaterial({color: '#fffaf4', roughness: 0.6});
const lathe = (pts, seg = 36) => new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), seg);
const engaged = () => ss(0.55, 0.98, sec('hero')) * (1 - ss(0.25, 0.6, sec('visit')));
const tintOn = () => ss(0.12, 0.34, sec('tint')) * (1 - ss(0.8, 0.98, sec('tint')));
const svcF = () => lerp(S.svcF ?? 0, 0.5, ss(0.12, 0.34, sec('tint')));                     // in the colour section the lipstick and the polish both face you
const act = (i) => Math.max(engaged() * (1 - tintOn()) * clamp(1 - Math.abs(svcF() - i), 0, 1), i < 2 ? tintOn() * 0.85 : 0);

function Lipstick({A}) {
  const cap = useRef(), bullet = useRef();
  const bg = useMemo(() => { const g = new THREE.CylinderGeometry(0.105, 0.105, 0.42, 28, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > 0) p.setY(i, 0.21 - (0.105 - p.getX(i)) * 0.85); g.computeVertexNormals(); return g; }, []);
  useFrame(() => { const a = A(), e = a * a * (3 - 2 * a); cap.current.position.set(e * 0.42, 0.74 + e * 0.5, 0); cap.current.rotation.z = -e * 0.7; bullet.current.position.y = lerp(0.42, 0.78, e); bullet.current.rotation.y = e * 2.4; });
  return (<>
    <mesh position={[0, 0.2, 0]} material={gold} castShadow><cylinderGeometry args={[0.165, 0.165, 0.4, 32]} /></mesh>
    <mesh position={[0, 0.47, 0]} material={lacquer}><cylinderGeometry args={[0.14, 0.14, 0.16, 32]} /></mesh>
    <mesh ref={bullet} geometry={bg} material={tintMat} />
    <mesh ref={cap} material={gold} castShadow><cylinderGeometry args={[0.172, 0.172, 0.6, 32]} /></mesh>
  </>);
}
function Polish({A}) {
  const cap = useRef(), geo = useMemo(() => lathe([[0, 0], [0.25, 0], [0.3, 0.05], [0.3, 0.3], [0.22, 0.43], [0.09, 0.47], [0.09, 0.54], [0, 0.54]]), []);
  useFrame((st) => { const a = A(), e = a * a * (3 - 2 * a); cap.current.position.set(-e * 0.3, 0.8 + e * 0.52, 0); cap.current.rotation.z = e * (0.55 + Math.sin(st.clock.elapsedTime * 2.2) * 0.08); });
  return (<>
    <mesh geometry={geo} material={glossTint} castShadow />
    <group ref={cap}>
      <mesh material={lacquer} castShadow><cylinderGeometry args={[0.07, 0.088, 0.56, 24]} /></mesh>
      <mesh position={[0, -0.42, 0]} material={steel}><cylinderGeometry args={[0.012, 0.012, 0.3, 8]} /></mesh>
      <mesh position={[0, -0.6, 0]} material={glossTint}><cylinderGeometry args={[0.03, 0.022, 0.1, 10]} /></mesh>
    </group>
  </>);
}
function Scissors({A}) {
  const a1 = useRef(), a2 = useRef();
  const blade = useMemo(() => { const g = new THREE.BoxGeometry(0.085, 0.62, 0.02), p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > 0) p.setX(i, p.getX(i) * 0.12 + 0.03); g.translate(0, 0.33, 0); g.computeVertexNormals(); return g; }, []);
  useFrame((st) => { const a = A(), o = 0.16 + a * (0.3 + 0.24 * Math.sin(st.clock.elapsedTime * 6)); a1.current.rotation.z = o; a2.current.rotation.z = -o; });
  const Arm = ({r, flip}) => (
    <group ref={r} scale={[flip ? -1 : 1, 1, 1]} position={[0, 0, flip ? 0.012 : -0.012]}>
      <mesh geometry={blade} material={steel} castShadow />
      <mesh position={[0.03, -0.16, 0]} rotation={[0, 0, -0.2]} material={steel}><boxGeometry args={[0.045, 0.34, 0.02]} /></mesh>
      <mesh position={[0.1, -0.42, 0]} material={gold} castShadow><torusGeometry args={[0.1, 0.026, 12, 28]} /></mesh>
    </group>
  );
  return <group position={[0, 0.62, 0]} rotation={[0, 0, 0.12]}><Arm r={a1} /><Arm r={a2} flip /><mesh rotation={[Math.PI / 2, 0, 0]} material={gold}><cylinderGeometry args={[0.03, 0.03, 0.06, 12]} /></mesh></group>;
}
function Jar({A}) {
  const lid = useRef(), geo = useMemo(() => lathe([[0, 0], [0.28, 0], [0.33, 0.05], [0.33, 0.3], [0.3, 0.34], [0, 0.34]]), []), sw = useMemo(() => lathe([[0, 0], [0.25, 0], [0.22, 0.03], [0.12, 0.06], [0.05, 0.12], [0, 0.15]], 28), []);
  useFrame((st) => { const a = A(), e = a * a * (3 - 2 * a); lid.current.position.set(e * 0.36, 0.41 + e * 0.52, 0); lid.current.rotation.z = -e * 0.6; lid.current.rotation.y = e * 1.4; });
  return (<>
    <mesh geometry={geo} material={frost} castShadow />
    <mesh geometry={sw} material={cream} position={[0, 0.335, 0]} />
    <group ref={lid}><mesh material={gold} castShadow><cylinderGeometry args={[0.345, 0.345, 0.14, 40]} /></mesh></group>
  </>);
}
function Mascara({A}) {
  const w = useRef(), br = useMemo(() => { const g = new THREE.CylinderGeometry(0.036, 0.026, 0.22, 10, 14), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = 1 + 0.35 * Math.sin(p.getY(i) * 90); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } g.computeVertexNormals(); return g; }, []);
  useFrame((st) => { const a = A(), e = a * a * (3 - 2 * a); w.current.position.set(-e * 0.26, 0.86 + e * 0.62, 0); w.current.rotation.z = e * (0.6 + Math.sin(st.clock.elapsedTime * 2) * 0.06); });
  return (<>
    <mesh position={[0, 0.31, 0]} material={lacquer} castShadow><cylinderGeometry args={[0.088, 0.088, 0.62, 28]} /></mesh>
    <mesh position={[0, 0.62, 0]} material={gold}><cylinderGeometry args={[0.092, 0.092, 0.05, 28]} /></mesh>
    <group ref={w}>
      <mesh material={gold} castShadow><cylinderGeometry args={[0.088, 0.088, 0.42, 28]} /></mesh>
      <mesh position={[0, -0.38, 0]} material={steel}><cylinderGeometry args={[0.011, 0.011, 0.36, 8]} /></mesh>
      <mesh position={[0, -0.6, 0]} geometry={br} material={lacquer} />
    </group>
  </>);
}

const TOOLS = [Lipstick, Polish, Scissors, Jar, Mascara];
function Slot({i, ring, children}) {
  const g = useRef(), face = useRef();
  useFrame((st, dt) => { const a = act(i), t = st.clock.elapsedTime; g.current.position.y = damp(g.current.position.y, 0.05 + a * 0.16 + Math.sin(t * 1.1 + i) * 0.012, 5, dt); g.current.scale.setScalar(damp(g.current.scale.x, 0.92 + a * 0.4, 5, dt)); face.current.rotation.y = -(ring.current.rotation.y + i * STEP) + S.mx * 0.25; });
  return <group rotation={[0, i * STEP, 0]}><group ref={g} position={[0, 0, R]} onClick={(e) => { if (e.nativeEvent.target.closest?.('button,a,input,.nav')) return; e.stopPropagation(); S.onTool?.(i); }} onPointerOver={() => (document.body.style.cursor = 'pointer')} onPointerOut={() => (document.body.style.cursor = '')}><group ref={face}>{children}</group></group></group>;
}

const dust = new THREE.SphereGeometry(0.014, 6, 6), dustMat = new THREE.MeshBasicMaterial({color: '#e2bd7b', transparent: true, opacity: 0.8});
function Vanity() {
  const g = useRef(), ring = useRef(), auto = useRef(0), c = useMemo(() => new THREE.Color(), []);
  usePoses(g, [
    {p: [-1.55, -0.62, 0], r: [0.36, 0, 0], s: 0.72, m: {p: [0, 0.42, 0], r: [0.34, 0, 0], s: 0.47}},
    {p: [-1.55, -0.72, 0], r: [0.3, 0, 0], s: 0.78, m: {p: [0, 0.4, 0], r: [0.3, 0, 0], s: 0.5}},
    {p: [-1.6, -0.6, 0], r: [0.5, 0, 0], s: 0.68, m: {p: [0, 0.95, 0], r: [0.46, 0, 0], s: 0.4}},
  ], () => ss(0.4, 1, sec('hero')) + ss(0.25, 0.7, sec('visit')), 2.6);
  useFrame((st, dt) => {
    const on = engaged(); auto.current += dt * 0.22; const cur = ring.current.rotation.y;
    let target = -svcF() * STEP; target += Math.round((cur - target) / (Math.PI * 2)) * Math.PI * 2;
    if (on > 0.02) { ring.current.rotation.y = damp(cur, target, 4, dt); auto.current = ring.current.rotation.y; } else ring.current.rotation.y = damp(cur, auto.current, 3, dt);
    c.set(S.tint || '#a3264f'); tintMat.color.lerp(c, 1 - Math.exp(-6 * dt)); glossTint.color.copy(tintMat.color);
  });
  return (
    <group ref={g}>
      <mesh position={[0, -0.04, 0]} receiveShadow><cylinderGeometry args={[1.72, 1.66, 0.08, 72]} /><meshPhysicalMaterial color="#f5ece4" roughness={0.3} clearcoat={0.7} clearcoatRoughness={0.2} /></mesh>
      <mesh position={[0, 0.005, 0]} rotation={[Math.PI / 2, 0, 0]} material={gold}><torusGeometry args={[1.72, 0.022, 10, 96]} /></mesh>
      <mesh position={[0, 0.002, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.5, 0.515, 64]} /><meshBasicMaterial color="#c9a25e" /></mesh>
      <group ref={ring}>{TOOLS.map((T, i) => <Slot key={i} i={i} ring={ring}><T A={() => act(i)} /></Slot>)}</group>
      <Swarm count={mobile ? 16 : 34} geometry={dust} material={dustMat} init={() => ({x: rnd(1.9), y: rnd(0.2, 1.9), z: rnd(1.6), sp: rnd(0.1, 0.3), ph: Math.random() * 6})} tick={(o, d, t) => { o.position.set(d.x + Math.sin(t * d.sp + d.ph) * 0.2, d.y + Math.sin(t * d.sp * 1.7 + d.ph) * 0.15, d.z); o.scale.setScalar(0.6 + Math.sin(t * 2 + d.ph) * 0.4); }} />
    </group>
  );
}

export default function Scene() {
  return (
    <>
      <Studio warm="#ffe6cf" cool="#ffe0ea" intensity={1.1} />
      <ambientLight intensity={0.5} />
      <directionalLight position={[3, 6, 4]} intensity={1.7} castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-3} shadow-camera-right={3} shadow-camera-top={3} shadow-camera-bottom={-3} shadow-bias={-0.0004} shadow-radius={6} />
      <Vanity />
    </>
  );
}
