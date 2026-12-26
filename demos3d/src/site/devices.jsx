// Realistic devices for the Élya stage: a phone and a laptop built to real proportions, each playing a real recording
// of a site. Used by the home page hero and, rendered frame by frame, by the marketing clips.
// 1 unit ≈ 9 cm (the phone is 1.62 tall, the laptop 3.45 wide).
import {useMemo, useEffect, useState, useRef} from 'react';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RectAreaLightUniformsLib} from 'three/examples/jsm/lights/RectAreaLightUniformsLib.js';
import {reduced} from '@/kit/store.js';

let areaReady = false;

// rounded rectangle, as an outline and as a flat face with 0..1 texture coordinates
export function rr(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2, q = Math.PI / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -q, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, q);
  s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, q, q * 2); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, q * 2, q * 3);
  return s;
}
export function face(w, h, r) {
  const g = new THREE.ShapeGeometry(rr(w, h, r), 20), p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / w + 0.5, p.getY(i) / h + 0.5);
  return g;
}

// What a screen shows: a still frame first, the recording once it plays. Paused while its page element is off screen.
export function useScreen(still, video, anchor, {live = true} = {}) {
  const img = useMemo(() => { const t = new THREE.TextureLoader().load(still); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }, [still]);
  const [vid, setVid] = useState(null);
  useEffect(() => {
    if (!live || !video || reduced || navigator.connection?.saveData) return;
    const v = document.createElement('video'); v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto'; v.src = video;
    v.addEventListener('playing', () => { const t = new THREE.VideoTexture(v); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; setVid(t); }, {once: true});
    const el = anchor && document.querySelector(anchor); let seen = true;
    const io = new IntersectionObserver(([e]) => { seen = e.isIntersecting; seen ? v.play().catch(() => {}) : v.pause(); }); if (el) io.observe(el);
    const t = setTimeout(() => seen && v.play().catch(() => {}), 900);
    return () => { clearTimeout(t); io.disconnect(); v.pause(); v.removeAttribute('src'); v.load(); };
  }, [video, live]);
  return vid || img;
}

/* ── phone ─────────────────────────────────────────────────────────── */
export const PW = 0.78, PH = 1.62, PD = 0.082, PR = 0.128;
export function Phone({tex}) {
  const body = useMemo(() => { const bv = 0.014, d = PD - bv * 2;
    const g = new THREE.ExtrudeGeometry(rr(PW - bv * 2, PH - bv * 2, PR - bv), {depth: d, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 6, curveSegments: 28});
    g.translate(0, 0, -d / 2); return g; }, []);
  const glass = useMemo(() => face(PW - 0.02, PH - 0.02, PR - 0.01), []);
  const scr = useMemo(() => face(PW - 0.058, PH - 0.058, PR - 0.028), []);
  const isl = useMemo(() => face(0.215, 0.062, 0.031), []);
  const frame = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#56505c', metalness: 1, roughness: 0.3, envMapIntensity: 1.5}), []);
  const z = PD / 2;
  return (
    <group>
      <mesh geometry={body} material={frame} />
      <mesh geometry={glass} position-z={z + 0.0006}><meshPhysicalMaterial color="#020203" roughness={0.08} clearcoat={1} clearcoatRoughness={0.04} envMapIntensity={0.35} /></mesh>
      <mesh geometry={scr} position-z={z + 0.0012}><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
      <mesh geometry={scr} position-z={z + 0.0018}><meshPhysicalMaterial color="#000000" roughness={0.05} clearcoat={1} clearcoatRoughness={0.02} envMapIntensity={0.55} transparent blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>
      <mesh geometry={isl} position={[0, PH / 2 - 0.1, z + 0.0024]}><meshBasicMaterial color="#000000" /></mesh>
      <mesh position={[PW / 2, 0.24, 0]} material={frame}><boxGeometry args={[0.01, 0.21, 0.028]} /></mesh>
      <mesh position={[-PW / 2, 0.36, 0]} material={frame}><boxGeometry args={[0.01, 0.07, 0.028]} /></mesh>
      <mesh position={[-PW / 2, 0.2, 0]} material={frame}><boxGeometry args={[0.01, 0.12, 0.028]} /></mesh>
      <mesh position={[-PW / 2, 0.05, 0]} material={frame}><boxGeometry args={[0.01, 0.12, 0.028]} /></mesh>
    </group>
  );
}

/* ── laptop ────────────────────────────────────────────────────────── */
export const LW = 3.45, LD = 2.3, BH = 0.115, LT = 0.045;   // width, depth, base height, lid thickness
const LID = LD - 0.03, DW = LW - 0.12, DH = DW / 1.6, BAR = DH - DW * 9 / 16;   // lid depth, display, browser bar
const KW = 2.96, KZ = -0.36, PITCH = KW / 14.5, GAP = 0.024;                      // keyboard width, centre, key pitch
const ROWS = [
  {h: 0.105, k: Array(14).fill(14.5 / 14)},
  {h: 0.186, k: [...Array(13).fill(1), 1.5]},
  {h: 0.186, k: [1.5, ...Array(13).fill(1)]},
  {h: 0.186, k: [1.75, ...Array(11).fill(1), 1.75]},
  {h: 0.186, k: [2.25, ...Array(10).fill(1), 2.25]},
  {h: 0.186, k: [1, 1, 1, 1.25, 5, 1.25, 1, 1, 1, 1]},
];
const LEG = [null,
  ['ذ', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', '⌫'],
  ['⇥', 'ض', 'ص', 'ث', 'ق', 'ف', 'غ', 'ع', 'ه', 'خ', 'ح', 'ج', 'د', '\\'],
  ['⇪', 'ش', 'س', 'ي', 'ب', 'ل', 'ا', 'ت', 'ن', 'م', 'ك', 'ط', '⏎'],
  ['⇧', 'ئ', 'ء', 'ؤ', 'ر', 'لا', 'ى', 'ة', 'و', 'ز', 'ظ', '⇧'],
  ['fn', '⌃', '⌥', '⌘', '', '⌘', '⌥', '‹', '⌄', '›']];
function keys() {
  const depth = ROWS.reduce((a, r) => a + r.h, 0) + GAP * 5, parts = [], spots = []; let z = KZ - depth / 2;
  ROWS.forEach((row, ri) => {
    let x = -KW / 2;
    row.k.forEach((w, ki) => {
      const kw = w * PITCH - GAP, g = new RoundedBoxGeometry(kw, 0.02, row.h, 2, 0.008);
      g.translate(x + (w * PITCH) / 2, 0, z + row.h / 2); parts.push(g); spots.push({x: x + (w * PITCH) / 2, z: z + row.h / 2, t: LEG[ri]?.[ki] || ''});
      x += w * PITCH;
    });
    z += row.h + GAP;
  });
  return {geo: mergeGeometries(parts), spots, depth};
}
// The letters on the keys, lit from below like a backlit keyboard.
function legends(spots, depth) {
  const W = 2048, H = Math.round((W * depth) / KW), c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  const draw = () => { x.clearRect(0, 0, W, H); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `500 ${Math.round(W * 0.019)}px "Plex Arabic", system-ui, sans-serif`;
    for (const s of spots) if (s.t) x.fillText(s.t, ((s.x + KW / 2) / KW) * W, ((s.z - (KZ - depth / 2)) / depth) * H); };
  draw(); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; document.fonts?.ready.then(() => { draw(); t.needsUpdate = true; });
  return t;
}
// A slim browser bar above the page, as on a real screen.
function barTexture(label) {
  const c = document.createElement('canvas'); c.width = 1600; c.height = Math.round((1600 * BAR) / DW); const x = c.getContext('2d'), h = c.height;
  x.fillStyle = '#1b1a1e'; x.fillRect(0, 0, 1600, h);
  ['#5b5960', '#5b5960', '#5b5960'].forEach((f, i) => { x.fillStyle = f; x.beginPath(); x.arc(34 + i * 30, h / 2, 8, 0, 7); x.fill(); });
  x.fillStyle = '#2a292e'; x.beginPath(); x.roundRect(520, h * 0.2, 560, h * 0.6, h * 0.3); x.fill();
  x.fillStyle = '#a9a6ae'; x.font = `500 ${Math.round(h * 0.34)}px system-ui, sans-serif`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(label, 800, h / 2 + 1);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// `open` is the lid angle in radians from closed (about 1.9 is a working angle). Pass a ref to animate it.
export function Laptop({tex, lid, label = 'elyaweb', glow = 1, spill = 1}) {
  if (!areaReady) { RectAreaLightUniformsLib.init(); areaReady = true; }
  const metal = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#1e1f24', metalness: 1, roughness: 0.42, envMapIntensity: 0.34}), []);
  const base = useMemo(() => { const bv = 0.012, g = new THREE.ExtrudeGeometry(rr(LW - bv * 2, LD - bv * 2, 0.15), {depth: BH - bv * 2, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 5, curveSegments: 24});
    g.rotateX(-Math.PI / 2); g.translate(0, bv, 0); return g; }, []);
  const shell = useMemo(() => { const bv = 0.01, g = new THREE.ExtrudeGeometry(rr(LW - bv * 2, LID - bv * 2, 0.15), {depth: LT - bv * 2, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 5, curveSegments: 24});
    g.rotateX(-Math.PI / 2); g.translate(0, bv, LID / 2); return g; }, []);
  const K = useMemo(keys, []), leg = useMemo(() => legends(K.spots, K.depth), []), bar = useMemo(() => barTexture(label), [label]);
  const inner = (g) => { g.rotateX(Math.PI / 2); return g; };   // a face on the inside of the lid
  const bezel = useMemo(() => inner(face(LW - 0.03, LID - 0.03, 0.14)), []);
  const page = useMemo(() => inner(new THREE.PlaneGeometry(DW, DW * 9 / 16)), []);
  const top = useMemo(() => inner(new THREE.PlaneGeometry(DW, BAR)), []);
  const whole = useMemo(() => inner(face(DW, DH, 0.03)), []);
  const pad = useMemo(() => { const g = face(1.3, 0.76, 0.05); g.rotateX(-Math.PI / 2); return g; }, []);
  const well = useMemo(() => { const g = face(KW + 0.06, K.depth + 0.06, 0.05); g.rotateX(-Math.PI / 2); return g; }, []);
  const legG = useMemo(() => { const g = new THREE.PlaneGeometry(KW, K.depth); g.rotateX(-Math.PI / 2); return g; }, []);
  return (
    <group>
      <mesh geometry={base} material={metal} />
      <mesh geometry={well} position={[0, BH + 0.0006, KZ]}><meshStandardMaterial color="#050506" roughness={0.9} envMapIntensity={0.15} /></mesh>
      <mesh geometry={K.geo} position-y={BH + 0.004}><meshStandardMaterial color="#040405" roughness={0.55} metalness={0} envMapIntensity={0.35} /></mesh>
      <mesh geometry={legG} position={[0, BH + 0.0148, KZ]}><meshBasicMaterial map={leg} transparent opacity={0.62 * glow} color="#f3ecff" toneMapped={false} depthWrite={false} /></mesh>
      <mesh geometry={pad} position={[0, BH + 0.0008, LD / 2 - 0.5]}><meshPhysicalMaterial color="#1a1b20" metalness={1} roughness={0.28} envMapIntensity={0.55} /></mesh>
      <mesh position={[0, BH + 0.006, -LD / 2 + 0.03]} rotation-z={Math.PI / 2}><cylinderGeometry args={[0.03, 0.03, LW * 0.74, 20]} /><meshStandardMaterial color="#101012" roughness={0.5} metalness={0.6} /></mesh>
      <group ref={lid} position={[0, BH + 0.014, -LD / 2 + 0.03]} rotation-x={-1.9}>
        <mesh geometry={shell} material={metal} />
        <mesh geometry={bezel} position={[0, -0.0006, LID / 2]}><meshPhysicalMaterial color="#020203" roughness={0.1} clearcoat={1} clearcoatRoughness={0.05} envMapIntensity={0.3} /></mesh>
        <mesh geometry={page} position={[0, -0.0012, LID / 2 - BAR / 2]}><meshBasicMaterial map={tex} toneMapped={false} color={new THREE.Color(glow, glow, glow)} /></mesh>
        <mesh geometry={top} position={[0, -0.0012, LID / 2 + (DW * 9 / 16) / 2]}><meshBasicMaterial map={bar} toneMapped={false} color={new THREE.Color(glow, glow, glow)} /></mesh>
        <mesh geometry={whole} position={[0, -0.0018, LID / 2]}><meshPhysicalMaterial color="#000000" roughness={0.06} clearcoat={1} clearcoatRoughness={0.03} envMapIntensity={0.08} transparent blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>
        <rectAreaLight args={['#efe6ff', 0.75 * glow * spill, DW, DH]} position={[0, -0.01, LID / 2]} rotation-x={-Math.PI / 2} />
      </group>
    </group>
  );
}

// Soft shadow where an object meets the floor, and the pool of light a screen throws on the table.
export function useBlob(inner = 'rgba(0,0,0,.85)') {
  return useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
    g.addColorStop(0, inner); g.addColorStop(0.55, inner.replace(/[\d.]+\)$/, '0.28)')); g.addColorStop(1, inner.replace(/[\d.]+\)$/, '0)')); x.fillStyle = g; x.fillRect(0, 0, 256, 256);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, [inner]);
}
export function Blob({tex, size = [4, 3], add = false, opacity = 1, ...p}) {
  return <mesh rotation-x={-Math.PI / 2} {...p} renderOrder={-1}><planeGeometry args={size} /><meshBasicMaterial map={tex} transparent opacity={opacity} depthWrite={false} toneMapped={false} blending={add ? THREE.AdditiveBlending : THREE.NormalBlending} /></mesh>;
}
