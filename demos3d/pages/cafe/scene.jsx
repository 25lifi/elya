// 3D scene for حبّة: a ceramic cup that fills, and a cloud of beans you roast yourself.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile} from '@/kit/core.jsx';
import {THREE, useFrame, Rig} from '@/kit/stage.jsx';
import {Studio, Lean, Swarm, usePoses, rnd} from '@/kit/three.jsx';
import {ROASTS, DRINKS} from './data.js';

const story = () => ss(0, 1, sec('hero')) + ss(0.08, 0.5, sec('brew')) + ss(0.05, 0.45, sec('visit'));
const roastCols = ROASTS.map((r) => new THREE.Color(r.c));

function beanGeo() {                                    // an ellipsoid with a pressed-in crease = a coffee bean
  const g = new THREE.SphereGeometry(1, 22, 14), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    let x = p.getX(i) * 0.62, y = p.getY(i), z = p.getZ(i) * 0.5;
    if (z > 0) z -= 0.26 * Math.exp(-(x * x) / 0.012) * (1 - y * y * 0.6);
    p.setXYZ(i, x, y, z);
  }
  g.computeVertexNormals(); return g;
}
function latteArt() {                                   // rosetta drawn in code
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
  x.fillStyle = '#b98455'; x.fillRect(0, 0, 512, 512); x.translate(256, 256);
  const g = x.createRadialGradient(0, 0, 60, 0, 0, 256); g.addColorStop(0, '#c99564'); g.addColorStop(1, '#8a5a34'); x.fillStyle = g; x.beginPath(); x.arc(0, 0, 256, 0, 7); x.fill();
  x.fillStyle = '#fbf1e2'; x.strokeStyle = '#fbf1e2';
  for (let i = 0; i < 6; i++) { const y = -120 + i * 44, w = 120 - Math.abs(i - 2) * 16; x.beginPath(); x.ellipse(0, y, w, 26, 0, 0, Math.PI); x.fill(); }
  x.fillStyle = '#b98455'; for (let i = 0; i < 6; i++) { const y = -128 + i * 44, w = 100 - Math.abs(i - 2) * 16; x.beginPath(); x.ellipse(0, y, w, 18, 0, 0, Math.PI); x.fill(); }
  x.lineWidth = 7; x.beginPath(); x.moveTo(0, -150); x.lineTo(0, 150); x.stroke();
  x.beginPath(); x.fillStyle = '#fbf1e2'; x.moveTo(0, 170); x.bezierCurveTo(-50, 120, -40, 90, 0, 120); x.bezierCurveTo(40, 90, 50, 120, 0, 170); x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

function Cup() {
  const g = useRef(), liq = useRef(), lm = useRef(), art = useRef(), stream = useRef();
  const cup = useMemo(() => new THREE.LatheGeometry([[0, 0], [0.62, 0], [0.7, 0.06], [0.98, 0.95], [1, 1.02], [0.95, 1.02], [0.9, 0.95], [0.64, 0.12], [0, 0.1]].map(([x, y]) => new THREE.Vector2(x, y)), 56), []);
  const saucer = useMemo(() => new THREE.LatheGeometry([[0, 0], [1.1, 0], [1.5, 0.12], [1.52, 0.17], [1.1, 0.07], [0, 0.06]].map(([x, y]) => new THREE.Vector2(x, y)), 56), []);
  const tex = useMemo(latteArt, []), col = useMemo(() => new THREE.Color(DRINKS[2].liquid), []), tc = useMemo(() => new THREE.Color(), []);
  usePoses(g, [
    {p: [-1.7, -0.55, 0], r: [0.62, -0.35, 0.05], s: 1.05, m: {p: [0, -2.3, 0], r: [0.8, -0.2, 0], s: 0.54}},
    {p: [-4.4, -2.2, -1], r: [0.3, -1.4, 0.2], s: 0.6, m: {p: [0, -4.2, -1], r: [0.6, -1, 0], s: 0.5}},
    {p: [-1.7, -0.35, 0], r: [0.52, -0.4, 0], s: 0.9, m: {p: [0, 1.25, 0], r: [0.72, 0.3, 0], s: 0.6}},
    {p: [0, -1.2, 0.4], r: [0.95, Math.PI * 2, 0], s: 1.0, m: {p: [0, -1.5, 0], r: [0.95, Math.PI * 2, 0], s: 0.74}},
  ], story);
  useFrame((st, dt) => {
    const d = DRINKS[S.drink ?? 2], b = sec('brew'), fill = b > 0.001 ? ss(0.18, 0.55, b) : 1, y = lerp(0.14, 0.9, fill);
    liq.current.position.y = damp(liq.current.position.y, y, 5, dt);
    const r = lerp(0.64, 0.9, (liq.current.position.y - 0.12) / 0.83); liq.current.scale.set(r, 1, r);
    tc.set(d.liquid); col.lerp(tc, 1 - Math.exp(-dt * 4)); lm.current.color.copy(col);
    art.current.material.opacity = damp(art.current.material.opacity, d.foam * (fill > 0.9 ? 1 : 0), 3, dt); art.current.rotation.z += dt * 0.12;
    const pouring = b > 0.14 && b < 0.56 ? 1 : 0;
    stream.current.scale.set(damp(stream.current.scale.x, pouring, 8, dt), 1, damp(stream.current.scale.z, pouring, 8, dt)); stream.current.material.color.copy(col);
  });
  return (
    <group ref={g}>
      <Lean amt={0.22}>
        <mesh geometry={cup} castShadow><meshPhysicalMaterial color="#f7efe4" roughness={0.22} clearcoat={0.9} clearcoatRoughness={0.15} side={THREE.DoubleSide} /></mesh>
        <mesh position={[1.12, 0.56, 0]} rotation={[0, 0, -0.25]}><torusGeometry args={[0.3, 0.075, 14, 28, Math.PI * 1.25]} /><meshPhysicalMaterial color="#f7efe4" roughness={0.22} clearcoat={0.9} /></mesh>
        <group ref={liq} position={[0, 0.9, 0]}>
          <mesh rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[1, 48]} /><meshStandardMaterial ref={lm} color="#b98455" roughness={0.35} /></mesh>
        </group>
        <mesh ref={art} position={[0, 0.905, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.88, 48]} /><meshBasicMaterial map={tex} transparent opacity={1} toneMapped={false} /></mesh>
        <mesh ref={stream} position={[0, 1.9, 0]}><cylinderGeometry args={[0.018, 0.028, 2, 10]} /><meshStandardMaterial color="#5a2c12" roughness={0.2} /></mesh>
        <mesh geometry={saucer} position={[0, -0.12, 0]} receiveShadow><meshPhysicalMaterial color="#efe3d2" roughness={0.3} clearcoat={0.6} /></mesh>
      </Lean>
    </group>
  );
}

function Steam() {
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color: '#ffffff', transparent: true, opacity: 0.16, depthWrite: false}), []);
  const geo = useMemo(() => new THREE.SphereGeometry(1, 10, 10), []);
  return (
    <Swarm count={mobile ? 14 : 26} geometry={geo} material={mat} init={(i) => ({o: i / 26, x: rnd(0.35), z: rnd(0.3), s: rnd(0.12, 0.3)})}
      tick={(o, d, t) => {
        const on = ss(0.5, 0.7, sec('brew')) * (1 - ss(0.05, 0.3, sec('visit'))) * (mobile ? 0.8 : 1), k = (t * 0.22 + d.o) % 1;
        o.position.set((mobile ? 0 : -1.75) + d.x + Math.sin(k * 6 + d.o * 9) * 0.22, (mobile ? 1.7 : 0.2) + k * 2.1, 0.5 + d.z);
        o.scale.setScalar(d.s * (0.5 + k * 1.6) * Math.sin(k * Math.PI) * on);
      }} />
  );
}

// Beans drift around the hero, then gather in the middle for the roast, and dodge the pointer everywhere.
function Beans() {
  const geo = useMemo(beanGeo, []), mat = useMemo(() => new THREE.MeshStandardMaterial({color: roastCols[2], roughness: 0.42, metalness: 0.05}), []);
  const c = useMemo(() => new THREE.Color(), []), v = useMemo(() => new THREE.Vector3(), []);
  useFrame((st) => {
    const r = (S.roast ?? 0.66) * 2.999, i = Math.min(Math.floor(r), 2);
    c.copy(roastCols[i]).lerp(roastCols[i + 1], r - i); mat.color.lerp(c, 0.12); mat.roughness = lerp(0.6, 0.3, (S.roast ?? 0.66));
    v.set(S.mx * st.viewport.width / 2, S.my * st.viewport.height / 2, 0);
  });
  const N = mobile ? 70 : 150;
  return (
    <Swarm count={N} geometry={geo} material={mat} castShadow
      init={(i) => ({h: new THREE.Vector3(rnd(mobile ? 2.2 : 5.5), rnd(mobile ? 3.6 : 2.6), rnd(-2.5, 0.8)), a: (i / N) * Math.PI * 2 * 5, rr: 0.5 + (i / N) * (mobile ? 1.0 : 1.5), ry: rnd(0.55), s: rnd(0.1, 0.19), sp: rnd(0.2, 0.9), ph: rnd(6), cur: new THREE.Vector3(rnd(6), rnd(4), -1)})}
      tick={(o, d, t, dt) => {
        const g = ss(0.02, 0.16, sec('roast')) * (1 - ss(0.86, 1, sec('roast'))), far = ss(0.3, 0.7, sec('brew'));
        const a = d.a + t * 0.25 * (0.5 + d.rr * 0.3), gx = Math.cos(a) * d.rr * (mobile ? 0.8 : 1.15), gy = (mobile ? -0.6 : -0.35) + d.ry * (mobile ? 1.3 : 1) + Math.sin(a * 0.5 + t) * 0.12, gz = Math.sin(a) * d.rr * 0.6;
        let tx = lerp(d.h.x, gx, g), ty = lerp(d.h.y + Math.sin(t * d.sp + d.ph) * 0.3, gy, g) - far * 1.5 * (d.h.y < 0 ? 1 : -1), tz = lerp(d.h.z, gz, g);
        const dx = tx - v.x, dy = ty - v.y, dist = Math.hypot(dx, dy), push = Math.max(0, 1 - dist / 1.5) * 0.9;        // pointer repels
        if (dist > 0.001) { tx += (dx / dist) * push; ty += (dy / dist) * push; }
        d.cur.x = damp(d.cur.x, tx, 3.2, dt); d.cur.y = damp(d.cur.y, ty, 3.2, dt); d.cur.z = damp(d.cur.z, tz, 3.2, dt);
        o.position.copy(d.cur); o.rotation.set(t * d.sp + d.ph, t * d.sp * 0.7 + d.ph, d.ph); o.scale.setScalar(d.s * (1 + g * 0.25));
      }} />
  );
}

export default function Scene() {
  return (
    <>
      <Rig pos={[0, 0, mobile ? 8.6 : 7]} sway={0.3} />
      <Studio warm="#ffe2bd" cool="#fff6ea" intensity={0.85} />
      <ambientLight intensity={0.75} color="#fff3e2" />
      <directionalLight position={[4, 6, 5]} intensity={2.2} color="#fff0db" castShadow shadow-mapSize={[1024, 1024]} />
      <directionalLight position={[-5, 2, -2]} intensity={0.7} color="#ffb27a" />
      <Cup /><Steam /><Beans />
    </>
  );
}
