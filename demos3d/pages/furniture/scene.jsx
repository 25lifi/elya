// 3D scene for دِفء: a room corner that furnishes itself. Every piece is built in code and drops in when its turn comes.
import {useMemo, useRef} from 'react';
import {RoundedBox} from '@react-three/drei';
import {S, sec, ss, damp, lerp, mobile, clamp} from '@/kit/core.jsx';
import {THREE, useFrame} from '@/kit/stage.jsx';
import {Studio, usePoses} from '@/kit/three.jsx';

const fabric = new THREE.MeshStandardMaterial({color: '#66744f', roughness: 0.95});
const fabric2 = new THREE.MeshStandardMaterial({color: '#59663f', roughness: 0.95});
const wood = new THREE.MeshStandardMaterial({color: '#7b5236', roughness: 0.55});
const leather = new THREE.MeshStandardMaterial({color: '#b0703f', roughness: 0.6});
const cream = new THREE.MeshStandardMaterial({color: '#efe6d8', roughness: 0.9});
const brass = new THREE.MeshStandardMaterial({color: '#c9a25e', metalness: 1, roughness: 0.3});
const placed = () => (sec('hero') < 0.75 || sec('build') >= 0.999 ? 6 : clamp(Math.floor(sec('build') * 6.7 + 0.35), 0, 6));   // how many pieces are in the room

function Drop({i, children, ...p}) {                         // a piece falls into place when its turn comes, and lifts away when you scroll back
  const g = useRef(), k = useRef(1);
  useFrame((st, dt) => { const on = placed() > i; k.current = damp(k.current, on ? 1 : 0, on ? 6 : 9, dt); const e = k.current, b = e + Math.sin(e * Math.PI) * 0.12; g.current.visible = e > 0.015; g.current.position.y = (1 - b) * 3.4; g.current.scale.set(1, 0.85 + 0.15 * e, 1); });
  return <group {...p}><group ref={g}>{children}</group></group>;
}
const Box = ({s, r = 0.07, m, ...p}) => <RoundedBox args={s} radius={r} smoothness={3} material={m} castShadow receiveShadow {...p} />;
const Leg = ({p, h = 0.14}) => <mesh position={[p[0], h / 2, p[1]]} material={wood} castShadow><cylinderGeometry args={[0.035, 0.025, h, 10]} /></mesh>;

function Sofa() {
  return (<>
    <Box s={[2.3, 0.3, 0.92]} m={fabric} position={[0, 0.3, 0]} />
    <Box s={[2.3, 0.62, 0.24]} m={fabric} position={[0, 0.66, -0.36]} r={0.1} />
    <Box s={[0.24, 0.5, 0.92]} m={fabric} position={[-1.1, 0.5, 0]} r={0.1} /><Box s={[0.24, 0.5, 0.92]} m={fabric} position={[1.1, 0.5, 0]} r={0.1} />
    {[-0.62, 0, 0.62].map((x) => <Box key={x} s={[0.6, 0.17, 0.68]} m={fabric2} position={[x, 0.52, 0.08]} r={0.08} />)}
    <Box s={[0.42, 0.42, 0.14]} m={cream} position={[-0.72, 0.78, -0.12]} rotation={[-0.3, 0.2, 0.1]} r={0.06} />
    <Box s={[0.38, 0.38, 0.14]} m={leather} position={[0.74, 0.76, -0.1]} rotation={[-0.34, -0.25, -0.08]} r={0.06} />
    {[[-1.05, -0.36], [1.05, -0.36], [-1.05, 0.36], [1.05, 0.36]].map((p, k) => <Leg key={k} p={p} />)}
  </>);
}
function Chair() {
  return (<group rotation={[0, -1.0, 0]}>
    <Box s={[0.82, 0.22, 0.8]} m={leather} position={[0, 0.36, 0]} />
    <Box s={[0.82, 0.62, 0.18]} m={leather} position={[0, 0.7, -0.36]} rotation={[-0.16, 0, 0]} r={0.08} />
    <Box s={[0.12, 0.3, 0.8]} m={wood} position={[-0.44, 0.44, 0]} r={0.04} /><Box s={[0.12, 0.3, 0.8]} m={wood} position={[0.44, 0.44, 0]} r={0.04} />
    {[[-0.36, -0.32], [0.36, -0.32], [-0.36, 0.32], [0.36, 0.32]].map((p, k) => <Leg key={k} p={p} h={0.26} />)}
  </group>);
}
function Table() {
  return (<>
    <mesh position={[0, 0.36, 0]} material={wood} castShadow receiveShadow><cylinderGeometry args={[0.5, 0.48, 0.05, 48]} /></mesh>
    {[0, 2.09, 4.19].map((a) => <mesh key={a} position={[Math.cos(a) * 0.32, 0.17, Math.sin(a) * 0.32]} rotation={[Math.sin(a) * 0.16, 0, -Math.cos(a) * 0.16]} material={wood} castShadow><cylinderGeometry args={[0.028, 0.02, 0.36, 8]} /></mesh>)}
    <mesh position={[0.12, 0.43, -0.05]} castShadow><cylinderGeometry args={[0.07, 0.055, 0.1, 20]} /><meshStandardMaterial color="#f3ede4" roughness={0.4} /></mesh>
    <Box s={[0.3, 0.035, 0.22]} m={cream} position={[-0.16, 0.4, 0.1]} rotation={[0, 0.4, 0]} r={0.01} /><Box s={[0.26, 0.03, 0.19]} m={fabric2} position={[-0.15, 0.432, 0.1]} rotation={[0, 0.2, 0]} r={0.01} />
  </>);
}
function Lamp({glow}) {
  const shade = useRef(), light = useRef();
  useFrame((st, dt) => { const e = glow(); shade.current.emissiveIntensity = damp(shade.current.emissiveIntensity, 0.15 + e * 2.2, 5, dt); light.current.intensity = damp(light.current.intensity, e * 5, 5, dt); });
  return (<>
    <mesh position={[0, 0.02, 0]} material={brass} castShadow><cylinderGeometry args={[0.17, 0.19, 0.04, 28]} /></mesh>
    <mesh position={[0, 0.8, 0]} material={brass} castShadow><cylinderGeometry args={[0.014, 0.014, 1.56, 8]} /></mesh>
    <mesh position={[0, 1.62, 0]} castShadow><cylinderGeometry args={[0.15, 0.27, 0.32, 32, 1, true]} /><meshStandardMaterial ref={shade} color="#f1e2c6" emissive="#ffb866" emissiveIntensity={0.15} side={THREE.DoubleSide} roughness={0.9} /></mesh>
    <pointLight ref={light} position={[0, 1.5, 0.1]} color="#ffb060" intensity={0} distance={7} decay={1.6} />
  </>);
}
function Plant() {
  const leaves = useMemo(() => Array.from({length: 9}, (_, k) => ({a: k * 2.4, h: 0.5 + (k % 4) * 0.17, r: 0.1 + (k % 3) * 0.07, s: 0.2 + (k % 3) * 0.05})), []);
  return (<>
    <mesh position={[0, 0.19, 0]} castShadow><cylinderGeometry args={[0.2, 0.15, 0.38, 24]} /><meshStandardMaterial color="#d8cbb8" roughness={0.8} /></mesh>
    {leaves.map((l, k) => <mesh key={k} position={[Math.cos(l.a) * l.r, l.h, Math.sin(l.a) * l.r]} rotation={[Math.sin(l.a) * 0.5, l.a, Math.cos(l.a) * 0.5]} scale={[l.s, l.s * 1.9, l.s * 0.5]} castShadow><icosahedronGeometry args={[1, 1]} /><meshStandardMaterial color={k % 2 ? '#4d6b46' : '#5f8052'} roughness={0.8} flatShading /></mesh>)}
  </>);
}

function Room() {
  const g = useRef(), spin = useRef(), win = useRef(), sun = useRef(), amb = useRef(), e = useRef(0), col = useMemo(() => new THREE.Color(), []);
  const tex = useMemo(() => {
    const mk = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
    return {
      floor: mk(512, 512, (x) => { for (let i = 0; i < 8; i++) { x.fillStyle = `hsl(28,${34 + (i * 37) % 9}%,${56 + (i * 53) % 9}%)`; x.fillRect(0, i * 64, 512, 64); x.fillStyle = 'rgba(60,35,15,.28)'; x.fillRect(0, i * 64, 512, 2); x.fillRect(((i * 197) % 400) + 40, i * 64, 2, 64); } }),
      rug: mk(512, 340, (x) => { x.fillStyle = '#e9dfd0'; x.fillRect(0, 0, 512, 340); x.strokeStyle = '#b9a98f'; x.lineWidth = 5; for (let i = 0; i < 9; i++) { x.beginPath(); x.arc(256, 380, 60 + i * 34, Math.PI, Math.PI * 2); x.stroke(); } x.lineWidth = 12; x.strokeStyle = '#2f4a3c'; x.strokeRect(14, 14, 484, 312); }),
      art: mk(400, 280, (x) => { x.fillStyle = '#f4ecdf'; x.fillRect(0, 0, 400, 280); x.fillStyle = '#c8963e'; x.beginPath(); x.arc(150, 150, 78, 0, 7); x.fill(); x.fillStyle = '#2f4a3c'; x.beginPath(); x.arc(250, 190, 96, Math.PI, 0); x.fill(); x.fillStyle = '#b0703f'; x.fillRect(60, 190, 290, 14); }),
    };
  }, []);
  usePoses(g, [
    {p: [-1.45, -0.78, 0], r: [0.5, 0, 0], s: 0.5, m: {p: [0, 0.42, 0], r: [0.46, 0, 0], s: 0.29}},
    {p: [-1.45, -0.84, 0], r: [0.56, 0, 0], s: 0.52, m: {p: [0, 0.42, 0], r: [0.5, 0, 0], s: 0.3}},
    {p: [-1.5, -0.78, 0], r: [0.42, 0, 0], s: 0.54, m: {p: [0, 0.5, 0], r: [0.4, 0, 0], s: 0.3}},
    {p: [-1.5, -0.76, 0], r: [0.5, 0, 0], s: 0.48, m: {p: [0, 0.95, 0], r: [0.46, 0, 0], s: 0.26}},
  ], () => ss(0.3, 1, sec('hero')) + ss(0.1, 0.5, sec('touch')) + ss(0.2, 0.7, sec('order')), 2.6);
  useFrame((st, dt) => {
    e.current = damp(e.current, S.eve ? 1 : 0, 2.6, dt); const n = e.current;
    spin.current.rotation.y = damp(spin.current.rotation.y, -0.72 + (S.yaw ?? 0) + S.mx * 0.14 + Math.sin(sec('build') * Math.PI) * 0.22, 4, dt);
    sun.current.intensity = lerp(2.6, 0.12, n); amb.current.intensity = lerp(0.55, 0.1, n); st.scene.environmentIntensity = lerp(0.6, 0.06, n);
    win.current.emissive.set(n > 0.5 ? '#1c2440' : '#dfeefa'); win.current.emissiveIntensity = lerp(1.1, 0.5, n);
    col.set(S.fab || '#66744f'); fabric.color.lerp(col, 1 - Math.exp(-5 * dt)); fabric2.color.copy(fabric.color).multiplyScalar(0.88);
  });
  const wall = <meshStandardMaterial color="#e6ddd0" roughness={0.95} />;
  return (
    <>
      <ambientLight ref={amb} intensity={0.55} color="#fff4e6" />
      <directionalLight ref={sun} position={[4, 7, 5]} intensity={2.6} color="#fff1dc" castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-4} shadow-camera-right={4} shadow-camera-top={5} shadow-camera-bottom={-3} shadow-bias={-0.0005} />
      <group ref={g}><group ref={spin}>
        <mesh position={[0, -0.06, 0]} receiveShadow><boxGeometry args={[4.4, 0.12, 4.4]} /><meshStandardMaterial map={tex.floor} roughness={0.7} /></mesh>
        <mesh position={[0, 1.3, -2.15]} receiveShadow><boxGeometry args={[4.4, 2.6, 0.1]} />{wall}</mesh>
        <mesh position={[-2.15, 1.3, 0]} receiveShadow><boxGeometry args={[0.1, 2.6, 4.4]} />{wall}</mesh>
        <mesh position={[0, 0.06, -2.09]} material={cream}><boxGeometry args={[4.3, 0.12, 0.03]} /></mesh><mesh position={[-2.09, 0.06, 0]} material={cream}><boxGeometry args={[0.03, 0.12, 4.3]} /></mesh>
        <group position={[-2.09, 1.45, 0.55]}>
          <mesh material={cream}><boxGeometry args={[0.04, 1.3, 1.5]} /></mesh>
          <mesh position={[0.025, 0, 0]}><boxGeometry args={[0.02, 1.16, 1.36]} /><meshStandardMaterial ref={win} color="#9db8cc" emissive="#dfeefa" emissiveIntensity={1.1} roughness={0.2} /></mesh>
          <mesh position={[0.04, 0, 0]} material={cream}><boxGeometry args={[0.02, 1.16, 0.04]} /></mesh><mesh position={[0.04, 0, 0]} material={cream}><boxGeometry args={[0.02, 0.04, 1.36]} /></mesh>
        </group>
        <Drop i={0} position={[0.15, 0, 0.25]}><mesh position={[0, 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[2.7, 1.8]} /><meshStandardMaterial map={tex.rug} roughness={1} /></mesh></Drop>
        <Drop i={1} position={[0.1, 0, -1.5]}><Sofa /></Drop>
        <Drop i={2} position={[0.1, 0, 0.1]}><Table /></Drop>
        <Drop i={3} position={[1.45, 0, 0.75]}><Chair /></Drop>
        <Drop i={4} position={[-1.7, 0, -1.6]}><Lamp glow={() => e.current} /></Drop>
        <Drop i={5} position={[1.72, 0, -1.62]}><Plant /></Drop>
        <Drop i={5} position={[0.1, 0, -2.08]}><group position={[0, 1.72, 0]}><mesh material={wood} castShadow><boxGeometry args={[1.16, 0.84, 0.04]} /></mesh><mesh position={[0, 0, 0.022]}><planeGeometry args={[1.04, 0.72]} /><meshStandardMaterial map={tex.art} roughness={0.9} /></mesh></group></Drop>
      </group></group>
    </>
  );
}

export default function Scene() {
  return (<><Studio warm="#ffe7c9" cool="#e9f0ff" intensity={0.8} /><Room /></>);
}
