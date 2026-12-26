// The worlds of the Élya home page: one realistic product per business type, each pinned while the scroll turns,
// opens or changes it. Every world keeps its own palette and its own giant word behind the product.
import {useMemo, useRef} from 'react';
import {useFrame, useLoader} from '@react-three/fiber';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {S, mobile, damp, clamp, ss, bell} from '@/kit/store.js';
import {useBlob, Blob} from './devices.jsx';

// Where a page element sits, in world units at z = 0 (same rule as scene.jsx).
export function anchorOf(el, st) {
  if (!el) return null;
  const r = el.getBoundingClientRect(), size = st.size, vp = st.viewport;
  if (r.bottom < -80 || r.top > size.height + 80 || r.width < 2) return null;
  const u = vp.width / size.width;
  return {x: (r.left + r.width / 2 - size.width / 2) * u, y: -(r.top + r.height / 2 - size.height / 2) * u, w: r.width * u, h: r.height * u};
}
const progressOf = (el) => { if (!el) return 0; const r = el.getBoundingClientRect(); return clamp(-r.top / Math.max(1, r.height - innerHeight), 0, 1); };
const q = (s) => document.querySelector(s);

// A giant outlined word that drifts behind the product as the page scrolls.
function Word({text, font = '500 400px Cormorant, Georgia, serif', color = 'rgba(214,196,229,.5)', w = 7, at = [0, 0.9, -1.6], drift = 1.2, p, cx}) {
  const m = useRef();
  const tex = useMemo(() => { const c = document.createElement('canvas'); c.width = 2048; c.height = 600; const x = c.getContext('2d');
    const draw = () => { x.clearRect(0, 0, 2048, 600); x.font = font; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineWidth = 3; x.strokeStyle = color; x.strokeText(text, 1024, 310); };
    draw(); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; document.fonts?.ready.then(() => { draw(); t.needsUpdate = true; }); return t; }, [text]);
  useFrame(() => { if (m.current) m.current.position.x = (cx ? cx() : 0) + at[0] + (0.5 - p()) * drift * 2; });   // cx: keeps the word centred on the screen, not on the object
  return <mesh ref={m} position={at} renderOrder={-2}><planeGeometry args={[w, (w * 600) / 2048]} /><meshBasicMaterial map={tex} transparent depthWrite={false} toneMapped={false} /></mesh>;
}

/* ── furniture: a velvet sofa that turns; the swatches on the page change its fabric ─────────────── */
const FABRIC = {
  champagne: {c: [0.075, 0.06, 0.04], s: [0, 0, 0], sh: [0.9, 0.7, 0.6], sr: 0.6},
  navy: {c: [0.01, 0.01, 0.01], s: [0.1, 0.34, 1], sh: [0.05, 0.17, 0.5], sr: 0.6},
  gray: {c: [0.25, 0.25, 0.225], s: [0, 0, 0], sh: [0.85, 0.9, 1], sr: 1},
  black: {c: [0.01, 0.01, 0.01], s: [0.12, 0.12, 0.13], sh: [0.12, 0.12, 0.13], sr: 0.3},
  pink: {c: [0.76, 0.53, 0.54], s: [1, 0.9, 0.9], sh: [1, 0.9, 0.9], sr: 0.85},
};
export function Sofa() {
  const box = useMemo(() => q('[data-3d="sofa"]'), []), sec = useMemo(() => q('[data-world="dar"]'), []), g = useRef(), turn = useRef(), off = useRef(0);
  const {scene} = useLoader(GLTFLoader, '/assets/3d/sofa/sofa.gltf');   // plain files: no decoder, nothing the content policy has to allow
  const fab = useMemo(() => {
    let m = null; const b = new THREE.Box3().setFromObject(scene), c = b.getCenter(new THREE.Vector3());
    scene.position.set(-c.x, -b.min.y, -c.z);
    scene.traverse((o) => { if (o.isMesh && /fabric/i.test(o.name)) { o.material = o.material.clone(); m = o.material; m.sheen = 1; } });
    return m;
  }, [scene]);
  const shadow = useBlob('rgba(0,0,0,0.9)'), pool = useBlob('rgba(255,232,206,0.5)'), col = useMemo(() => new THREE.Color(), []);
  useFrame((st, dt) => {
    const o = g.current, a = anchorOf(box, st); if (!o) return;
    o.visible = !!a; if (!a) return;
    const p = progressOf(sec), fit = Math.min(a.w / 3.7, a.h / 2.1), near = bell(0.36, 0.74, p, 0.4);
    o.position.set(a.x, a.y - 0.62 * fit, 0); o.scale.setScalar(damp(o.scale.x, fit * (1 + 0.2 * near), 5, dt)); off.current = -a.x / Math.max(0.01, o.scale.x);
    const r = turn.current;
    r.rotation.y = damp(r.rotation.y, -0.62 + p * 5.2 + S.mx * 0.12, 5, dt);
    r.rotation.x = damp(r.rotation.x, 0.2 + 0.1 * near - S.my * 0.04, 5, dt);
    const f = FABRIC[S.sofa] || FABRIC.champagne, e = 1 - Math.exp(-4 * dt);
    if (fab) { fab.color.lerp(col.setRGB(...f.c), e); fab.specularColor.lerp(col.setRGB(...f.s), e); fab.sheenColor.lerp(col.setRGB(...f.sh), e); fab.sheenRoughness = damp(fab.sheenRoughness, f.sr, 4, dt); }
  });
  return (
    <group ref={g} visible={false}>
      <Word text="VELVET" p={() => progressOf(sec)} at={[0, 1.5, -1.8]} w={mobile ? 4.4 : 5} color="rgba(232,208,180,.5)" drift={0.3} />
      <group ref={turn} rotation={[0.2, -0.62, 0]}>
        <Blob tex={pool} size={[7.5, 5]} position={[0, 0.002, 0.2]} add opacity={0.2} />
        <Blob tex={shadow} size={[4.4, 2.3]} position={[0, 0.004, 0]} />
        <primitive object={scene} scale={3.3 / 2.19} />
      </group>
    </group>
  );
}

/* ── perfume: heavy glass, amber liquid, a polished cap that lifts off as the page scrolls ───────── */
function label() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512; const x = c.getContext('2d');
  const draw = () => { x.clearRect(0, 0, 512, 512); x.fillStyle = '#e9cf9a'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.font = '500 104px Cormorant, Georgia, serif'; x.fillText('ATHAR', 256, 220); x.fillRect(206, 300, 100, 2);
    x.font = '500 34px Cormorant, Georgia, serif'; x.fillText('EAU DE PARFUM', 256, 350); x.fillText('50 ml', 256, 400); };
  draw(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; document.fonts?.ready.then(() => { draw(); t.needsUpdate = true; }); return t;
}
// Flat faces mirror one patch of the room and read as plastic. Leaning the normals outward a little, as on a hand-polished
// bottle, turns that flat patch into a soft moving gradient.
function dome(g, k = 0.3) {
  const p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3(); g.computeBoundingBox();
  const h = g.boundingBox.getSize(new THREE.Vector3()).multiplyScalar(0.5);
  for (let i = 0; i < n.count; i++) {
    const x = n.getX(i), y = n.getY(i), z = n.getZ(i);
    v.set(x + (k * p.getX(i) / h.x) * (1 - Math.abs(x)), y + (k * p.getY(i) / h.y) * (1 - Math.abs(y)), z + (k * p.getZ(i) / h.z) * (1 - Math.abs(z))).normalize(); n.setXYZ(i, v.x, v.y, v.z);
  }
  return g;
}
// Glass has to refract something. The canvas is see-through, so behind the bottle there is nothing for it to bend, and
// three.js then fills in a milky white. This dark plate is drawn only into the pass the glass samples from (never to
// the screen), so the bottle refracts the same dark amber stage the page shows behind it.
function Backdrop() {
  const tex = useMemo(() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 34, 2, 32, 32, 36);
    g.addColorStop(0, '#2c1a07'); g.addColorStop(1, '#0c0704'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, []);
  const mat = useMemo(() => new THREE.MeshBasicMaterial({map: tex, toneMapped: false, depthWrite: false}), [tex]);
  return <mesh position={[0, 0.9, -0.9]} material={mat} renderOrder={-3} onBeforeRender={(r) => { mat.colorWrite = r.getRenderTarget() !== null; }}><planeGeometry args={[6, 5]} /></mesh>;
}
const SCENT = {amber: ['#a4520f', '#c9701c'], rose: ['#a23a52', '#d8607c'], oud: ['#4a1e0c', '#8a3c16']};
// Light passing through the liquid: brighter in the middle, deeper toward the base.
function glow() {
  const c = document.createElement('canvas'); c.width = 128; c.height = 128; const x = c.getContext('2d');
  let g = x.createRadialGradient(64, 54, 4, 64, 60, 86); g.addColorStop(0, '#fff'); g.addColorStop(0.5, '#a8a8a8'); g.addColorStop(1, '#1c1c1c'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  g = x.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.55)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}
export function Perfume() {
  const box = useMemo(() => q('[data-3d="perfume"]'), []), sec = useMemo(() => q('[data-world="athar"]'), []), g = useRef(), turn = useRef(), cap = useRef(), off = useRef(0);
  const W = 0.92, H = 1.2, Dp = 0.44;
  const glassG = useMemo(() => dome(new RoundedBoxGeometry(W, H, Dp, 8, 0.085)), []);
  const liquidG = useMemo(() => new RoundedBoxGeometry(W - 0.14, H - 0.36, Dp - 0.14, 6, 0.05), []);
  const capG = useMemo(() => dome(new RoundedBoxGeometry(0.46, 0.4, 0.4, 6, 0.045), 0.22), []);
  const gold = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#e3bf7a', metalness: 1, roughness: 0.14, envMapIntensity: 1.5}), []);
  const glass = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#ffffff', metalness: 0, roughness: 0.02, transmission: 1, ior: 1.5, thickness: 0.4, attenuationColor: '#fff4e2', attenuationDistance: 3, envMapIntensity: 0.85}), []);
  const liquid = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#a4520f', metalness: 0, roughness: 0.12, emissive: '#c9701c', emissiveMap: glow(), emissiveIntensity: 0.75, envMapIntensity: 0.25}), []);
  const lab = useMemo(label, []), shadow = useBlob('rgba(0,0,0,0.9)'), pool = useBlob('rgba(255,196,120,0.5)'), col = useMemo(() => new THREE.Color(), []);
  useFrame((st, dt) => {
    const o = g.current, a = anchorOf(box, st); if (!o) return;
    o.visible = !!a; if (!a) return;
    const p = progressOf(sec), t = st.clock.elapsedTime, fit = Math.min(a.w / 2.6, a.h / (mobile ? 3.4 : 2.95)), lift = ss(0.3, 0.62, p), back = ss(0.82, 0.98, p);
    o.position.set(a.x, a.y - 0.9 * fit, 0); o.scale.setScalar(damp(o.scale.x, fit * (1 + 0.12 * bell(0.2, 0.9, p, 0.4)), 5, dt)); off.current = -a.x / Math.max(0.01, o.scale.x);
    const r = turn.current;
    r.rotation.y = damp(r.rotation.y, -0.55 + p * 1.5 + S.mx * 0.22 + Math.sin(t * 0.4) * 0.03, 5, dt);
    r.rotation.x = damp(r.rotation.x, 0.1 - S.my * 0.05, 5, dt);
    const c = cap.current, up = lift * (1 - back);
    c.position.y = damp(c.position.y, H + 0.3 + up * (mobile ? 0.3 : 0.4), 6, dt); c.position.x = damp(c.position.x, up * 0.22, 6, dt);
    c.rotation.z = damp(c.rotation.z, -up * 0.32, 6, dt); c.rotation.y = damp(c.rotation.y, up * 0.9, 6, dt);
    const sn = SCENT[S.scent] || SCENT.amber, e = 1 - Math.exp(-4 * dt);
    liquid.color.lerp(col.set(sn[0]), e); liquid.emissive.lerp(col.set(sn[1]), e); liquid.emissiveIntensity = 0.75 + 0.1 * Math.sin(t * 0.9);
  });
  return (
    <group ref={g} visible={false}>
      <Word text="ATHAR" p={() => progressOf(sec)} at={[0, 1.05, -1.8]} w={mobile ? 4.2 : 4.4} color="rgba(233,207,154,.42)" drift={-0.3} />
      <Backdrop />
      <group ref={turn} rotation={[0.1, -0.55, 0]}>
        <Blob tex={pool} size={[5, 3.4]} position={[0, 0.002, 0.1]} add opacity={0.26} />
        <Blob tex={shadow} size={[1.9, 1.1]} position={[0, 0.004, 0]} />
        <mesh geometry={liquidG} material={liquid} position-y={0.14 + (H - 0.36) / 2} />
        <mesh geometry={glassG} material={glass} position-y={H / 2} />
        <mesh position={[0, H / 2 + 0.02, Dp / 2 + 0.002]}><planeGeometry args={[0.5, 0.5]} /><meshBasicMaterial map={lab} transparent depthWrite={false} toneMapped={false} /></mesh>
        <mesh material={gold} position-y={H + 0.04}><cylinderGeometry args={[0.17, 0.19, 0.08, 40]} /></mesh>
        <mesh material={gold} position-y={H + 0.12}><cylinderGeometry args={[0.07, 0.07, 0.1, 28]} /></mesh>
        <mesh position-y={H + 0.185}><cylinderGeometry args={[0.085, 0.085, 0.05, 28]} /><meshStandardMaterial color="#0d0d0f" roughness={0.35} metalness={0.4} /></mesh>
        <group ref={cap} position-y={H + 0.3}><mesh geometry={capG} material={gold} /></group>
      </group>
    </group>
  );
}
