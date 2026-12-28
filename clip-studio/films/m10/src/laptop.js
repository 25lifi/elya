// The laptop: real proportions (3.45 wide = 31 cm), separate keys that go down under a wheel, a screen that is a window, not a picture.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export const LW = 3.45, LD = 2.3, BH = .115, LT = .045, LID = LD - .03, DW = LW - .13, DH = DW / 1.6, CHIN = .062, OPEN = -1.83, HINGE = new THREE.Vector3(0, BH + .014, -LD / 2 + .03);
const KW = 2.96, KZ = -.36, PITCH = KW / 14.5, GAP = .024, H = [.105, .186, .186, .186, .186, .186];
const K = [Array(14).fill(14.5 / 14), [...Array(13).fill(1), 1.5], [1.5, ...Array(13).fill(1)], [1.75, ...Array(11).fill(1), 1.75], [2.25, ...Array(10).fill(1), 2.25], [1, 1, 1, 1.25, 5, 1.25, 1, 1, 1, 1]];
const LEG = [['esc', ...Array(13).fill('')], ['ذ', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', '⌫'], ['⇥', 'ض', 'ص', 'ث', 'ق', 'ف', 'غ', 'ع', 'ه', 'خ', 'ح', 'ج', 'د', '\\'], ['⇪', 'ش', 'س', 'ي', 'ب', 'ل', 'ا', 'ت', 'ن', 'م', 'ك', 'ط', '⏎'], ['⇧', 'ئ', 'ء', 'ؤ', 'ر', 'لا', 'ى', 'ة', 'و', 'ز', 'ظ', '⇧'], ['fn', '⌃', '⌥', '⌘', '', '⌘', '⌥', '‹', '⌄', '›']];
export const rr = (w, h, r) => { const s = new THREE.Shape(), x = -w / 2, y = -h / 2, q = Math.PI / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -q, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, q); s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, q, q * 2); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, q * 2, q * 3); return s; };
export const face = (w, h, r) => { const g = new THREE.ShapeGeometry(rr(w, h, r), 20), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / w + .5, p.getY(i) / h + .5); return g; };
const slab = (w, d, r, h, bv) => { const g = new THREE.ExtrudeGeometry(rr(w - bv * 2, d - bv * 2, r), { depth: h - bv * 2, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 5, curveSegments: 24 }); g.rotateX(-Math.PI / 2); g.translate(0, bv, 0); return g; };
// the soft dark patch a car leaves under itself: x, z, heading, strength
export const under = { value: new THREE.Vector4(0, 0, 0, 0) };
export const grounded = (m, more) => { m.onBeforeCompile = (s) => { more && more(s); s.uniforms.uUn = under; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWq;').replace('#include <project_vertex>', '#include <project_vertex>\nvWq=(modelMatrix*vec4(transformed,1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uUn;varying vec3 vWq;').replace('#include <opaque_fragment>', `vec2 uq=vWq.xz-uUn.xy;float uc=cos(uUn.z),us=sin(uUn.z);uq=vec2(uc*uq.x-us*uq.y,us*uq.x+uc*uq.y);float ud=length(max(abs(uq-vec2(0.,.13))-vec2(.50,.98),0.));float ua=uUn.w*smoothstep(.42,-.12,ud)*step(vWq.y,.16);outgoingLight*=1.-.93*ua;
#include <opaque_fragment>`); }; return m; };
export const KEYS = []; export const press = { value: null };
export function laptop() {
  const G = new THREE.Group(), add = (g, m, y = 0, z = 0, p = G) => { const o = new THREE.Mesh(g, m); o.position.set(0, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  // brushed grain for the metal
  const n = 512, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), im = x.createImageData(n, n), R = rng(77); for (let i = 0; i < n * n; i++) { const v = 118 + R() * 34; im.data.set([v, v, v, 255], i * 4); } x.putImageData(im, 0, 0); const grain = new THREE.CanvasTexture(c); grain.wrapS = grain.wrapT = 1000; grain.repeat.set(3, 3); grain.anisotropy = 8;
  const metal = grounded(new THREE.MeshPhysicalMaterial({ color: '#4a4d55', metalness: 1, roughness: .74, roughnessMap: grain, bumpMap: grain, bumpScale: .10 }));
  add(slab(LW, LD, .15, BH, .012), metal);
  const depth = H.reduce((a, b) => a + b, 0) + GAP * 5, flat = (g) => { g.rotateX(-Math.PI / 2); return g; };
  add(flat(face(KW + .06, depth + .06, .05)), new THREE.MeshStandardMaterial({ color: '#040405', roughness: .9 }), BH + .0006, KZ).castShadow = false;
  add(flat(face(1.34, .78, .05)), grounded(new THREE.MeshPhysicalMaterial({ color: '#3f4249', metalness: 1, roughness: .40 })), BH + .0008, LD / 2 - .5).castShadow = false;
  // keys: one mesh, each key knows its number; its letter sits on its top face
  const W = 2048, HH = Math.round(W * depth / KW), a = document.createElement('canvas'); a.width = W; a.height = HH; const q = a.getContext('2d'); q.fillStyle = '#000'; q.fillRect(0, 0, W, HH); q.fillStyle = '#fff'; q.textAlign = 'center'; q.textBaseline = 'middle'; q.font = '500 40px Alexandria';
  const parts = []; let z = KZ - depth / 2; K.forEach((row, ri) => { let u = -KW / 2; row.forEach((w, ki) => { const cx = u + w * PITCH / 2, cz = z + H[ri] / 2, kw = w * PITCH - GAP, g = new RoundedBoxGeometry(kw, .024, H[ri], 3, .009); const p = g.attributes.position, uv = g.attributes.uv, nr = g.attributes.normal, id = new Float32Array(p.count).fill(KEYS.length); for (let i = 0; i < p.count; i++) nr.getY(i) > .9 ? uv.setXY(i, (cx + p.getX(i) + KW / 2) / KW, 1 - (cz + p.getZ(i) - KZ + depth / 2) / depth) : uv.setXY(i, 0, 0); g.setAttribute('aId', new THREE.BufferAttribute(id, 1)); g.translate(cx, 0, cz); parts.push(g); KEYS.push({ x: cx, z: cz, w: kw, d: H[ri] }); if (LEG[ri][ki]) { if (LEG[ri][ki].length > 2) q.font = '500 26px Alexandria'; q.fillText(LEG[ri][ki], (cx + KW / 2) / KW * W, (cz - KZ + depth / 2) / depth * HH + 3); q.font = '500 40px Alexandria'; } u += w * PITCH; }); z += H[ri] + GAP; });
  const leg = new THREE.CanvasTexture(a); leg.colorSpace = THREE.SRGBColorSpace; leg.anisotropy = 16; press.value = new Float32Array(KEYS.length);
  const km = new THREE.MeshPhysicalMaterial({ color: '#09090b', roughness: .56, metalness: 0, clearcoat: .25, clearcoatRoughness: .5, emissive: '#cfc4ff', emissiveMap: leg, emissiveIntensity: .8 });
  const mv = (s) => { s.uniforms.uP = press; s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute float aId;uniform float uP[${KEYS.length}];varying float vP;`).replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=uP[int(aId+.5)];transformed.y-=.017*vP;'); };
  grounded(km, (s) => { mv(s); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vP;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance*=1.+2.6*vP;'); });
  const keys = add(mergeGeometries(parts), km, BH + .012);
  const hg = new THREE.CylinderGeometry(.028, .028, LW * .76, 24); hg.rotateZ(Math.PI / 2); add(hg, new THREE.MeshStandardMaterial({ color: '#17171a', roughness: .45, metalness: .8 }), BH + .004, -LD / 2 + .03);
  // the lid: a shell, a black glass border with a real hole, and the frame of the window (S)
  const lid = new THREE.Group(); lid.position.copy(HINGE); lid.rotation.x = OPEN; G.add(lid);
  const S = new THREE.Group(); S.position.set(0, -.001, CHIN + DH / 2); S.rotation.x = Math.PI / 2; lid.add(S);
  const sh = rr(LW, LID, .15), hole = new THREE.Path(rr(DW, DH, .035).getPoints(20).map((p) => new THREE.Vector2(p.x, p.y + CHIN + DH / 2 - LID / 2))); sh.holes.push(hole);
  const rim = new THREE.ExtrudeGeometry(sh, { depth: LT, bevelEnabled: false, curveSegments: 24 }); rim.rotateX(Math.PI / 2); rim.translate(0, LT, LID / 2); const r = add(rim, metal, 0, 0, lid);
  const bz = new THREE.ShapeGeometry(sh, 24); bz.rotateX(Math.PI / 2); bz.translate(0, -.0008, LID / 2); const bezel = add(bz, new THREE.MeshPhysicalMaterial({ color: '#030304', roughness: .12, clearcoat: 1, clearcoatRoughness: .04, side: 2 }), 0, 0, lid); bezel.castShadow = false;
  const cam = add((() => { const g = new THREE.CircleGeometry(.012, 24); g.rotateX(Math.PI / 2); return g; })(), new THREE.MeshPhysicalMaterial({ color: '#0a0c18', roughness: .05, clearcoat: 1 }), -.0014, CHIN + DH + (LID - CHIN - DH) / 2, lid); cam.castShadow = false;
  const back = add((() => { const g = face(LW - .02, LID - .02, .14); g.rotateX(-Math.PI / 2); return g; })(), metal, LT + .0005, LID / 2, lid); back.castShadow = false; back.name = 'back';
  return { G, lid, S, keys, km, metal };
}
