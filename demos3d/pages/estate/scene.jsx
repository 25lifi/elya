// 3D scene for مَسكن: an architect's model on a round base. It builds itself on load, opens floor by floor, and goes from day to night.
import {useMemo, useRef} from 'react';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, rnd} from '@/kit/three.jsx';
import {FLOORS} from './data.js';

const H = 0.42, W = 2.3, D = 1.7, GAP = mobile ? 0.05 : 0.12;
const night = () => ss(0.12, 0.8, sec('rooms'));
const opened = () => ss(0.04, 0.26, sec('explore')) * (1 - ss(0.92, 1, sec('explore')));

function windows() {                                      // one strip of windows, some lit: used as the glow map at night
  const c = document.createElement('canvas'); c.width = 512; c.height = 32; const x = c.getContext('2d');
  x.fillStyle = '#000'; x.fillRect(0, 0, 512, 32);
  for (let i = 0; i < 16; i++) { const on = Math.random() > 0.38; x.fillStyle = on ? (Math.random() > 0.5 ? '#ffd9a0' : '#ffbf73') : '#1a1208'; x.fillRect(i * 32 + 3, 4, 26, 24); }
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}

function Floor({i, map}) {
  const g = useRef(), glass = useRef(), slab = useRef();
  const bal = i % 2 ? 1 : -1, top = i === FLOORS;
  const em = useMemo(() => { const t = map.clone(); t.offset.x = Math.random(); t.needsUpdate = true; return t; }, [map]);
  useFrame((st, dt) => {
    const t = st.clock.elapsedTime, built = clamp((t - 0.4) * 5.2 - (i - 1), 0, 1), e = opened(), n = night();
    const sel = S.floor === i ? e : 0, hov = S.hover === i ? e : 0;
    g.current.position.y = damp(g.current.position.y, (i - 1) * H + e * (i - 1) * GAP + (1 - built) * (1 - built) * 7, 9, dt);
    g.current.position.z = damp(g.current.position.z, sel * 0.5, 6, dt);
    g.current.visible = built > 0.01;
    glass.current.emissiveIntensity = n * 1.7 + sel * 0.25;
    glass.current.color.setHex(sel > 0.5 ? 0xd98a63 : 0x9fc0cf).multiplyScalar(1 - n * 0.75); glass.current.opacity = lerp(0.66, 0.95, Math.max(n, sel));
    slab.current.color.setHex(sel > 0.5 || hov > 0.5 ? 0xc8623a : 0xf4f5f2);
  });
  const ok = (e) => S.canPick && !e.nativeEvent?.target?.closest?.('button,a,input,.panel,.nav');
  return (
    <group ref={g} onClick={(e) => { if (!ok(e)) return; e.stopPropagation(); S.onFloor?.(i); }}
      onPointerOver={(e) => { if (!ok(e)) return; e.stopPropagation(); S.hover = i; document.body.style.cursor = 'pointer'; }} onPointerOut={() => { if (S.hover === i) S.hover = 0; document.body.style.cursor = ''; }}>
      <mesh position={[0, 0.03, 0]} castShadow receiveShadow><boxGeometry args={[W + 0.14, 0.06, D + 0.14]} /><meshStandardMaterial ref={slab} color="#f4f5f2" roughness={0.7} /></mesh>
      <mesh position={[0, H / 2 + 0.03, 0]} castShadow><boxGeometry args={[top ? W * 0.7 : W, H - 0.06, top ? D * 0.7 : D]} /><meshStandardMaterial ref={glass} color="#9fc0cf" roughness={0.12} metalness={0.35} transparent opacity={0.66} envMapIntensity={1.4} emissive="#ffffff" emissiveMap={em} emissiveIntensity={0} /></mesh>
      {!top && <mesh position={[bal * 0.5, 0.11, D / 2 + 0.17]} castShadow><boxGeometry args={[0.95, 0.14, 0.3]} /><meshStandardMaterial color="#e3e5e1" roughness={0.8} /></mesh>}
      {!top && [-1, -0.33, 0.33, 1].map((x) => <mesh key={x} position={[x * (W / 2 - 0.04), H / 2 + 0.03, D / 2 + 0.01]}><boxGeometry args={[0.035, H - 0.06, 0.035]} /><meshStandardMaterial color="#2b332f" roughness={0.5} /></mesh>)}
      {top && <mesh position={[0, 0.1, 0]}><boxGeometry args={[W + 0.02, 0.1, D + 0.02]} /><meshStandardMaterial color="#c9d6bf" roughness={1} /></mesh>}
    </group>
  );
}

function City() {                                         // neighbouring blocks, trees and street lamps: context for the model
  const N = mobile ? 16 : 30;
  const blocks = useMemo(() => Array.from({length: N}, (_, k) => { const a = (k / N) * Math.PI * 2 + rnd(0.2), r = rnd(4.8, 8.6); return {x: Math.cos(a) * r, z: Math.sin(a) * r, w: rnd(0.7, 1.5), d: rnd(0.7, 1.5), h: rnd(0.3, 1.5)}; }), []);
  const trees = useMemo(() => Array.from({length: mobile ? 14 : 28}, () => { const a = rnd(Math.PI), r = rnd(2.2, 3.8); return {x: Math.cos(a) * r, z: Math.sin(a) * r, s: rnd(0.16, 0.3)}; }), []);
  const bm = useMemo(() => new THREE.MeshStandardMaterial({color: '#eceeea', roughness: 0.9}), []), dayB = useMemo(() => new THREE.Color('#eceeea'), []), nightB = useMemo(() => new THREE.Color('#27304d'), []);
  const lm = useMemo(() => new THREE.MeshBasicMaterial({color: '#ffd9a0', transparent: true, opacity: 0}), []);
  useFrame(() => { const n = night(); bm.color.copy(dayB).lerp(nightB, n); lm.opacity = n; });
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><circleGeometry args={[10.5, 72]} /><meshStandardMaterial color="#dfe2dc" roughness={0.95} /></mesh>
      <mesh position={[0, -0.16, 0]}><cylinderGeometry args={[10.5, 10.5, 0.3, 72, 1, true]} /><meshStandardMaterial color="#c2c6bf" roughness={0.9} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 0]} receiveShadow><ringGeometry args={[2, 4, 64]} /><meshStandardMaterial color="#c9d6bf" roughness={1} /></mesh>
      <mesh position={[0, 0.05, 0]} receiveShadow castShadow><boxGeometry args={[W + 0.9, 0.1, D + 0.9]} /><meshStandardMaterial color="#cfd2cc" roughness={0.9} /></mesh>
      {blocks.map((b, k) => <mesh key={k} position={[b.x, b.h / 2, b.z]} castShadow receiveShadow material={bm}><boxGeometry args={[b.w, b.h, b.d]} /></mesh>)}
      {trees.map((t, k) => <mesh key={k} position={[t.x, t.s * 1.3, t.z]} castShadow><coneGeometry args={[t.s, t.s * 2.6, 7]} /><meshStandardMaterial color="#7f9a72" roughness={1} flatShading /></mesh>)}
      {Array.from({length: 12}, (_, k) => { const a = (k / 12) * Math.PI * 2; return <mesh key={k} position={[Math.cos(a) * 4.15, 0.34, Math.sin(a) * 4.15]} material={lm}><sphereGeometry args={[0.05, 10, 10]} /></mesh>; })}
    </group>
  );
}

export default function Scene() {
  const sun = useRef(), amb = useRef(), look = useMemo(() => new THREE.Vector3(), []), dayC = useMemo(() => new THREE.Color('#fff4e2'), []), duskC = useMemo(() => new THREE.Color('#ff9d6b'), []), nightC = useMemo(() => new THREE.Color('#5a78c8'), []), map = useMemo(windows, []);
  const R = mobile ? [24, 27, 24] : [13, 17.5, 11.5];
  useFrame((st, dt) => {
    const c = st.camera, n = night(), e = sec('explore'), open = opened(), v = ss(0.2, 0.75, sec('visit'));
    S.canPick = open > 0.6;
    const ang = 0.7 + sec('hero') * 0.5 + e * 1.5 + sec('rooms') * 1.1 + v * 0.55 + S.mx * 0.1;
    const rad = lerp(lerp(R[0], R[1], open), R[2], v), hy = lerp(lerp(4.4, 5.6, open), mobile ? 3 : 2.2, Math.max(n * 0.5, v)) + S.my * 0.3;
    c.position.set(damp(c.position.x, Math.sin(ang) * rad, 3.5, dt), damp(c.position.y, hy, 3.5, dt), damp(c.position.z, Math.cos(ang) * rad, 3.5, dt));
    look.set(0, lerp(2.5 + open * 1.0, 2.9, v), 0); c.lookAt(look);
    const {width: w, height: h} = st.size;                // off-axis view: the model stands beside the text on desktop, above it on mobile
    c.setViewOffset(w, h, mobile ? 0 : w * 0.2, mobile ? h * 0.23 : 0, w, h);
    const d = 1 - Math.abs(n * 2 - 1);
    sun.current.intensity = lerp(3.1, 0.3, n); sun.current.color.copy(dayC).lerp(duskC, d).lerp(nightC, ss(0.5, 1, n)); sun.current.position.set(6 - n * 10, 8 - n * 5.5, 4);
    amb.current.intensity = lerp(0.85, 0.32, n); amb.current.color.copy(dayC).lerp(nightC, n); st.scene.environmentIntensity = lerp(1, 0.1, n);
  });
  return (
    <>
      <Studio warm="#fff1d9" cool="#dbe9ff" intensity={0.7} />
      <ambientLight ref={amb} intensity={0.85} />
      <directionalLight ref={sun} position={[6, 8, 4]} intensity={3.1} castShadow shadow-mapSize={[1536, 1536]} shadow-camera-left={-9} shadow-camera-right={9} shadow-camera-top={10} shadow-camera-bottom={-4} shadow-bias={-0.0004} />
      <City />{Array.from({length: FLOORS}, (_, k) => <Floor key={k} i={k + 1} map={map} />)}
    </>
  );
}
