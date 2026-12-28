// The computer: a tall metal display on a stand, its keyboard (each key a piece of its own) and a mouse. S = the window: centre of the screen, facing +z.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { rr, face, slab, canvas, tex } from './util.js';
export const DW = 2.9, DH = 3.5, YB = .78, CY = YB + DH / 2, KX = 0, KZ = 1.50, KTOP = .125;
const ROWS = [Array(14).fill(1), [1.5, ...Array(11).fill(1), 1.5], [1.75, ...Array(10).fill(1), 2.25], [2.25, ...Array(9).fill(1), 2.75], [1.25, 1.25, 1.25, 6, 1.25, 1.5, 1.5]];
const LEG = [['ذ', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', '⌫'], ['⇥', 'ض', 'ص', 'ث', 'ق', 'ف', 'غ', 'ع', 'ه', 'خ', 'ح', 'ج', 'د'], ['⇪', 'ش', 'س', 'ي', 'ب', 'ل', 'ا', 'ت', 'ن', 'م', 'ك', '⏎'], ['⇧', 'ئ', 'ء', 'ؤ', 'ر', 'لا', 'ى', 'ة', 'و', 'ز', '⇧'], ['⌃', '⌥', '⌘', '', '⌘', '‹', '›']];
export function computer() {
  const G = new THREE.Group(), T = new THREE.Group(); G.add(T); const add = (g, m, p, par = T) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.castShadow = o.receiveShadow = true; par.add(o); return o; };
  const n = 512, [c, x] = canvas(n, n), im = x.createImageData(n, n), R = rng(77); for (let i = 0; i < n * n; i++) { const v = 120 + R() * 34; im.data.set([v, v, v, 255], i * 4); } x.putImageData(im, 0, 0); const grain = tex(c, false); grain.wrapS = grain.wrapT = 1000; grain.repeat.set(4, 4);
  const metal = new THREE.MeshPhysicalMaterial({ color: '#c3c5ca', metalness: 1, roughness: .62, roughnessMap: grain, bumpMap: grain, bumpScale: .08 }), b = .05, OW = DW + b * 2, OH = DH + b * 2, th = .13;
  const S = new THREE.Group(); S.position.set(0, CY, 0); T.add(S);
  /* the shell with a real hole, the black border, the back */
  const sh = rr(OW + .02, OH + .02, .13); sh.holes.push(new THREE.Path(rr(DW, DH, .06).getPoints(20))); const rim = new THREE.ExtrudeGeometry(sh, { depth: th - .02, bevelEnabled: true, bevelThickness: .01, bevelSize: .01, bevelOffset: -.01, bevelSegments: 4, curveSegments: 24 }); add(rim, metal, [0, CY, -th + .004]);
  const bz = rr(OW - .012, OH - .012, .115); bz.holes.push(new THREE.Path(rr(DW, DH, .06).getPoints(20))); add(new THREE.ShapeGeometry(bz, 24), new THREE.MeshPhysicalMaterial({ color: '#050506', roughness: .14, clearcoat: 1, clearcoatRoughness: .05 }), [0, CY, .0145]).castShadow = false;
  const bk = add(face(OW, OH, .13), metal, [0, CY, -th - .002]); bk.rotation.y = Math.PI; bk.material = metal; add(new RoundedBoxGeometry(OW - .1, OH - .1, .02, 2, .008), metal, [0, CY, -th - .01]);
  /* stand */
  add(slab(1.55, 1.15, .10, .045, .010), metal, [0, 0, -.28], G); const nk = add(new RoundedBoxGeometry(.62, 2.3, .055, 4, .02), metal, [0, 1.12, -.52], G); nk.rotation.x = .10;
  /* keyboard */
  const KB = new THREE.Group(); KB.position.set(KX, 0, KZ); G.add(KB); const U = .150, GAP = .016, W = 14 * U, D = 5 * U; add(slab(W + .10, D + .10, .06, .085, .012), metal, [0, .012, 0], KB); const bed = add(face(W + .03, D + .03, .03), new THREE.MeshStandardMaterial({ color: '#17181b', roughness: .8 }), [0, .0985, 0], KB); bed.rotation.x = -Math.PI / 2; bed.castShadow = false;
  const AW = 2048, AH = Math.round(AW * D / W), [ac, q] = canvas(AW, AH); q.fillStyle = '#ecebe7'; q.fillRect(0, 0, AW, AH); q.fillStyle = '#26262a'; q.textAlign = 'center'; q.textBaseline = 'middle'; const KEYS = [], km = new THREE.MeshPhysicalMaterial({ roughness: .50, clearcoat: .15, clearcoatRoughness: .5 }), ka = km.clone(); ka.color.set('#e8b765');
  ROWS.forEach((row, r) => { let u = -W / 2; const tot = row.reduce((a, b) => a + b, 0), z = -D / 2 + U * (r + .5); row.forEach((w, i) => { const kw = w / tot * W, cx = u + kw / 2; u += kw; q.font = `500 ${LEG[r][i].length > 1 ? 46 : 58}px Alexandria`; q.fillText(LEG[r][i], (cx + W / 2) / W * AW, (z + D / 2) / D * AH + 4); const g = new RoundedBoxGeometry(kw - GAP, .062, U - GAP, 3, .016), p = g.attributes.position, nr = g.attributes.normal, uv = g.attributes.uv; for (let k = 0; k < p.count; k++) nr.getY(k) > .8 ? uv.setXY(k, (cx + p.getX(k) + W / 2) / W, 1 - (z + p.getZ(k) + D / 2) / D) : uv.setXY(k, .001, .001); const o = add(g, r === 2 && i === row.length - 1 ? ka : km, [cx, KTOP, z], KB); KEYS.push({ o, x: cx, y: KTOP, z, w: kw, d: U }); }); });
  km.map = tex(ac); ka.map = km.map;
  /* mouse */
  { const g = new THREE.SphereGeometry(1, 48, 32), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setXYZ(i, p.getX(i) * .175 * (1 - .10 * p.getZ(i)), y > 0 ? Math.pow(y, .8) * .115 : y * .012, p.getZ(i) * .29); } g.computeVertexNormals(); const m = add(g, new THREE.MeshPhysicalMaterial({ color: '#e6e4df', roughness: .34, clearcoat: .6, clearcoatRoughness: .2 }), [1.38, .014, KZ + .06], G); m.rotation.y = -.12; }
  return { G, T, S, KB, KEYS, metal };
}
