// 3D scene for ثريّا: one ring. Starts as a macro shot of the stone, pulls back, then you turn and design it.
import {useMemo, useRef} from 'react';
import {Sparkles} from '@react-three/drei';
import {S, sec, ss, damp, lerp, mobile} from '@/kit/core.jsx';
import {THREE, useFrame, Rig} from '@/kit/stage.jsx';
import {Studio, usePoses} from '@/kit/three.jsx';
import {METALS, GEMS} from './data.js';

const T = () => ss(0, 1, sec('hero')) + ss(0.05, 0.4, sec('design')) + ss(0.05, 0.45, sec('book'));

function Gem({mat, s = 1, ...p}) {                         // brilliant cut: crown + pavilion, flat facets
  return (
    <group scale={s} {...p}>
      <mesh position={[0, 0.07, 0]} material={mat}><cylinderGeometry args={[0.2, 0.36, 0.14, 8, 1]} /></mesh>
      <mesh position={[0, -0.17, 0]} rotation={[Math.PI, Math.PI / 8, 0]} material={mat}><coneGeometry args={[0.36, 0.34, 8, 1]} /></mesh>
    </group>
  );
}

function Ring() {
  const g = useRef(), turn = useRef(), glint = useRef();
  const metal = useMemo(() => new THREE.MeshStandardMaterial({color: METALS[0].c, metalness: 1, roughness: 0.14, envMapIntensity: 1.6}), []);
  const gem = useMemo(() => new THREE.MeshPhysicalMaterial({color: GEMS[0].c, emissive: GEMS[0].e, emissiveIntensity: 0.2, metalness: 0.93, roughness: 0.03, flatShading: true, envMapIntensity: 2.3, iridescence: 1, iridescenceIOR: 1.9, iridescenceThicknessRange: [200, 700]}), []);
  const side = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#ffffff', emissive: '#6fa8c9', emissiveIntensity: 0.2, metalness: 0.93, roughness: 0.03, flatShading: true, envMapIntensity: 2.3, iridescence: 1}), []);
  const c = useMemo(() => new THREE.Color(), []);
  const star = useMemo(() => { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'); const gr = x.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.12, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128); x.globalCompositeOperation = 'lighter'; for (const [w, h] of [[2, 128], [128, 2]]) { const l = x.createLinearGradient(0, 0, w > h ? 128 : 0, w > h ? 0 : 128); l.addColorStop(0, 'rgba(255,255,255,0)'); l.addColorStop(0.5, 'rgba(255,255,255,.85)'); l.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = l; x.fillRect(64 - w / 2, 64 - h / 2, w, h); } return new THREE.CanvasTexture(cv); }, []);
  usePoses(g, [
    {p: [0, -3.72, 1.2], r: [0.5, 0.25, 0.1], s: 2.1, m: {p: [0, -3.75, 1.5], r: [0.55, 0.2, 0], s: 2.1}},
    {p: [0, -0.2, 0], r: [0.28, 0, 0], s: 1.2, m: {p: [0, 0.4, 0], r: [0.3, 0, 0], s: 0.86}},
    {p: [-1.9, -0.6, 0], r: [0.3, 0.5, 0.06], s: 1.08, m: {p: [0, 1.35, 0], r: [0.32, 0.4, 0], s: 0.74}},
    {p: [0, 0.75, 0], r: [1.1, 0, 0.2], s: 1.0, m: {p: [0, 1.2, 0], r: [1.1, 0, 0.2], s: 0.72}},
  ], T, 3.2);
  useFrame((st, dt) => {
    const M = METALS[S.cfg.metal], G = GEMS[S.cfg.gem];
    c.set(M.c); metal.color.lerp(c, 1 - Math.exp(-dt * 4)); c.set(G.c); gem.color.lerp(c, 1 - Math.exp(-dt * 4)); c.set(G.e); gem.emissive.lerp(c, 1 - Math.exp(-dt * 4));
    S.rotV = (S.rotV || 0) * Math.pow(0.03, dt);                                              // inertia after a drag
    const idle = 0.25 * (1 - ss(0, 0.2, Math.abs(S.rotV)));
    turn.current.rotation.y += (S.rotV + idle) * dt + S.mx * dt * 0.15;
    turn.current.rotation.y += (sec('detail') - (turn.current.userData.d || 0)) * Math.PI * 2; turn.current.userData.d = sec('detail');   // one full turn across the details
    const t = st.clock.elapsedTime; glint.current.material.opacity = 0.15 + 0.85 * Math.pow(Math.abs(Math.sin(turn.current.rotation.y * 2 + t * 0.6)), 6);
    glint.current.rotation.z = t * 0.4; glint.current.quaternion.copy(st.camera.quaternion);
  });
  const prongs = [0, 1, 2, 3].map((i) => i * Math.PI / 2 + Math.PI / 4);
  return (
    <group ref={g}>
      <group ref={turn}>
        <mesh material={metal}><torusGeometry args={[1, 0.075, 28, 120]} /></mesh>
        <mesh material={metal} position={[0, 1.07, 0]}><cylinderGeometry args={[0.22, 0.1, 0.16, 24]} /></mesh>
        {prongs.map((a) => <mesh key={a} material={metal} position={[Math.cos(a) * 0.27, 1.26, Math.sin(a) * 0.27]} rotation={[Math.sin(a) * 0.25, 0, -Math.cos(a) * 0.25]}><cylinderGeometry args={[0.022, 0.03, 0.36, 8]} /></mesh>)}
        <Gem mat={gem} position={[0, 1.38, 0]} />
        {[-1, 1].flatMap((sd) => [1, 2, 3, 4].map((k) => { const a = Math.PI / 2 + sd * (0.2 + k * 0.13); return <Gem key={sd + '-' + k} mat={side} s={0.2 - k * 0.012} position={[Math.cos(a) * 1.085, Math.sin(a) * 1.085, 0]} rotation={[0, 0, a - Math.PI / 2]} />; }))}
        <mesh ref={glint} position={[0, 1.5, 0]}><planeGeometry args={[0.9, 0.9]} /><meshBasicMaterial map={star} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></mesh>
      </group>
    </group>
  );
}

export default function Scene() {
  const key = useRef();
  useFrame((st) => { const t = st.clock.elapsedTime; key.current.position.set(Math.sin(t * 0.5) * 4, 3.5, 3 + Math.cos(t * 0.5) * 2); });
  return (
    <>
      <Rig pos={[0, 0, mobile ? 8 : 6.6]} sway={0.45} />
      <Studio warm="#fff0c9" cool="#c9fff0" intensity={1.25} />
      <ambientLight intensity={0.25} />
      <pointLight ref={key} intensity={40} distance={14} color="#fff6e0" />
      <pointLight position={[-3, -2, 2]} intensity={12} distance={9} color="#5cffc0" />
      <Ring />
      <Sparkles count={mobile ? 40 : 90} scale={[9, 6, 4]} size={mobile ? 2.2 : 3} speed={0.3} opacity={0.6} color="#ffe9b0" />
    </>
  );
}
