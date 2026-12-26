// 3D scene for رحّال: a flight path through the sky. Five postcards hang along it; the camera flies from one to the next, led by a paper plane.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame, useThree} from '@/kit/stage.jsx';
import {Swarm, rnd} from '@/kit/three.jsx';
import {DEST} from './data.js';

const N = DEST.length, SP = 13, AHEAD = mobile ? 5.4 : 4.7;
const P = (t, v = new THREE.Vector3()) => v.set(Math.sin(t * 1.3) * 1.1, Math.sin(t * 0.9 + 1) * 0.35, -t * SP);
export const flightT = () => {                              // where we are on the route: slow near each stop, fast between
  const p = sec('fly'); if (p <= 0) return -0.5 + 0.5 * ss(0, 1, sec('hero'));
  const t = p * (N - 1), i = Math.min(Math.floor(t), N - 2), f = t - i; return i + f - (Math.sin(Math.PI * 2 * f) / (Math.PI * 2)) * 0.85;
};
const CAM = {q: new THREE.Quaternion(), T: -0.5, v: 0};

function Card({i}) {
  const g = useRef(), mat = useRef(), fr = useRef(), hov = useRef(0), over = useRef(false);
  const tex = useMemo(() => { const t = new THREE.TextureLoader().load(`/demos/travel/img/${DEST[i].f}${mobile ? '-s' : ''}.webp`); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }, []);
  const pos = useMemo(() => { const v = P(i + 0.36); v.z = -i * SP - AHEAD; v.y += 0.05; return v; }, []), k = mobile ? 0.5 : 1;
  useFrame((st, dt) => {
    const d = st.camera.position.distanceTo(pos), o = ss(0.9, 2.6, d) * (1 - ss(15, 26, d));
    hov.current = damp(hov.current, over.current ? 1 : 0, 6, dt);
    mat.current.opacity = o; fr.current.opacity = o; g.current.visible = o > 0.01;
    g.current.rotation.set(Math.sin(st.clock.elapsedTime * 0.5 + i) * 0.03 - S.my * 0.06, (i % 2 ? -0.16 : 0.16) + S.mx * 0.1, (i % 2 ? 0.035 : -0.035) * (1 - hov.current)); g.current.scale.setScalar(k * (1 + hov.current * 0.05));
  });
  return (
    <group ref={g} position={pos} onClick={(e) => { if (e.nativeEvent.target.closest?.('button,a,input,.nav')) return; e.stopPropagation(); S.onPick?.(i); }} onPointerOver={() => { over.current = true; document.body.style.cursor = 'pointer'; }} onPointerOut={() => { over.current = false; document.body.style.cursor = ''; }}>
      <mesh position={[0, -0.1, -0.01]}><planeGeometry args={[3.08, 2.3]} /><meshBasicMaterial ref={fr} color="#fffdf8" transparent toneMapped={false} /></mesh>
      <mesh><planeGeometry args={[2.86, 1.9]} /><meshBasicMaterial ref={mat} map={tex} transparent toneMapped={false} /></mesh>
    </group>
  );
}

function Plane() {
  const g = useRef(), v = useMemo(() => new THREE.Vector3(), []), q = useMemo(() => new THREE.Quaternion(), []), q2 = useMemo(() => new THREE.Quaternion(), []), e = useMemo(() => new THREE.Euler(), []), prev = useRef(0);
  const [geo, edges] = useMemo(() => {                      // a folded paper dart: two wings with a little dihedral and a keel underneath
    const A = [0, 0, -1.15], T = [0, 0, 1], L = [-0.78, 0.2, 1], R = [0.78, 0.2, 1], K = [0, -0.3, 0.85], g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([...A, ...L, ...T, ...A, ...T, ...R, ...A, ...T, ...K], 3)); g.computeVertexNormals(); return [g, new THREE.EdgesGeometry(g, 1)];
  }, []);
  useFrame((st, dt) => {
    const t = st.clock.elapsedTime, c = st.camera, sp = clamp(CAM.v, -3, 3);
    v.set((mobile ? -0.3 : -0.7) + S.mx * 0.3 + Math.sin(t * 0.9) * 0.08, (mobile ? -0.3 : -0.5) + S.my * 0.16 + Math.sin(t * 1.3) * 0.05, -2.6 - Math.abs(sp) * 0.5).applyMatrix4(c.matrixWorld);
    g.current.position.lerp(v, 1 - Math.exp(-5 * dt));
    const bank = (g.current.position.x - prev.current) / Math.max(dt, 0.001); prev.current = g.current.position.x;
    e.set(0.62 - sp * 0.06 + Math.sin(t * 1.3) * 0.05, -0.5 + S.mx * 0.3, clamp(-bank * 0.5, -0.7, 0.7) + 0.28 + Math.sin(t * 0.9) * 0.08); q.copy(c.quaternion).multiply(q2.setFromEuler(e));
    g.current.quaternion.slerp(q, 1 - Math.exp(-4 * dt));
  });
  return (
    <group ref={g} scale={mobile ? 0.22 : 0.3}>
      <mesh geometry={geo}><meshStandardMaterial color="#ffffff" side={THREE.DoubleSide} flatShading roughness={0.8} /></mesh>
      <lineSegments geometry={edges}><lineBasicMaterial color="#1c2233" transparent opacity={0.55} /></lineSegments>
    </group>
  );
}

function Route() {                                         // dashed line in the sky: the way ahead
  const line = useMemo(() => { const pts = []; for (let i = 0; i <= 420; i++) { const v = P(-0.6 + (i / 420) * (N + 0.2)); v.y -= 0.62; v.x -= 0.3; pts.push(v); } const g = new THREE.BufferGeometry().setFromPoints(pts), l = new THREE.Line(g, new THREE.LineDashedMaterial({color: '#ffffff', dashSize: 0.22, gapSize: 0.2, transparent: true, opacity: 0.75})); l.computeLineDistances(); l.frustumCulled = false; return l; }, []);
  return <primitive object={line} />;
}

const cloudGeo = new THREE.PlaneGeometry(1, 1);
function Clouds({mat}) {
  return <Swarm count={mobile ? 30 : 54} geometry={cloudGeo} material={mat}
    init={() => { const t = rnd(-0.7, N + 0.4), side = Math.random() < 0.5 ? -1 : 1, v = P(t); return {x: v.x + side * rnd(2.4, 7.5), y: rnd(-2.4, 2.8), z: v.z + rnd(2), sx: rnd(2.4, 5.6), sy: rnd(1, 2.1), dr: rnd(0.04, 0.12) * side, ph: Math.random() * 6}; }}
    tick={(o, d, t) => { o.position.set(d.x + Math.sin(t * 0.1 + d.ph) * 0.5, d.y, d.z); o.quaternion.copy(CAM.q); o.scale.set(d.sx, d.sy, 1); }} />;
}

export default function Scene() {
  const {camera} = useThree(), look = useMemo(() => new THREE.Vector3(), []), pos = useMemo(() => new THREE.Vector3(), []);
  const cloudMat = useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(0.45, 'rgba(255,255,255,.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.MeshBasicMaterial({map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, opacity: 0.85, toneMapped: false}); }, []);
  const stars = useMemo(() => { const a = []; for (let i = 0; i < 420; i++) a.push(rnd(26), rnd(-6, 14), -(N - 1) * SP - 14 - Math.random() * 40); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); return new THREE.Points(g, new THREE.PointsMaterial({color: '#fff6d8', size: 0.09, transparent: true, opacity: 0, depthWrite: false})); }, []);
  const day = useMemo(() => new THREE.Color('#ffffff'), []), dusk = useMemo(() => new THREE.Color('#6f6aa8'), []);
  useFrame((st, dt) => {
    const T = flightT(); CAM.v = damp(CAM.v, (T - CAM.T) / Math.max(dt, 0.001), 6, dt); CAM.T = T;
    P(T, pos); camera.position.lerp(pos, 1 - Math.exp(-6 * dt));
    P(T + 0.24, look); look.x += S.mx * 0.5; look.y += S.my * 0.3 + 0.02; camera.lookAt(look); camera.rotation.z += clamp(-CAM.v * 0.05, -0.12, 0.12);
    const {width: w, height: h} = st.size; camera.setViewOffset(w, h, mobile ? 0 : w * 0.2, mobile ? h * 0.2 : 0, w, h);   // the route sits beside the text, not under it
    CAM.q.copy(camera.quaternion);
    const night = ss(N - 1.75, N - 1.15, T); cloudMat.color.copy(day).lerp(dusk, night); cloudMat.opacity = lerp(0.85, 0.5, night); stars.material.opacity = night * 0.95;
  });
  return (
    <>
      <ambientLight intensity={1.5} />
      <directionalLight position={[3, 6, 2]} intensity={2.2} />
      {DEST.map((_, i) => <Card key={i} i={i} />)}
      <Route /><Clouds mat={cloudMat} /><Plane /><primitive object={stars} />
    </>
  );
}
