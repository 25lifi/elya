// The computer: a thick, soft-cornered body with a real opening, a brass dial, sound slots; and its keyboard, every key a piece of its own. S = the window, facing +z.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { rr, face, slab, canvas, tex, C } from './util.js';
export const DW = 2.86, DH = 3.06, YB = .94, CY = YB + DH / 2, KZ = 1.66, U = .19, KTOP = .20, KH = .10;
const ROWS = [Array(14).fill(1), [1.5, ...Array(11).fill(1), 1.5], [1.75, ...Array(10).fill(1), 2.25], [2.25, ...Array(9).fill(1), 2.75], [1.25, 1.25, 1.25, 6, 1.25, 1.5, 1.5]];
const LEG = [['ذ', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩', '٠', '-', '=', '⌫'], ['⇥', 'ض', 'ص', 'ث', 'ق', 'ف', 'غ', 'ع', 'ه', 'خ', 'ح', 'ج', 'د'], ['⇪', 'ش', 'س', 'ي', 'ب', 'ل', 'ا', 'ت', 'ن', 'م', 'ك', '⏎'], ['⇧', 'ئ', 'ء', 'ؤ', 'ر', 'لا', 'ى', 'ة', 'و', 'ز', '⇧'], ['⌃', '⌥', '⌘', '', '⌘', '‹', '›']];
export function computer() {
  const G = new THREE.Group(), add = (g, m, p, par = G) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.castShadow = o.receiveShadow = true; par.add(o); return o; };
  const body = new THREE.MeshStandardMaterial({ color: '#d79c98', roughness: .34 }), dark = new THREE.MeshStandardMaterial({ color: '#2b0f14', roughness: .7 }), brass = new THREE.MeshPhysicalMaterial({ color: '#e0b36a', metalness: 1, roughness: .26 }), blk = new THREE.MeshPhysicalMaterial({ color: '#0b0507', roughness: .12, clearcoat: 1, clearcoatRoughness: .05 });
  const OW = DW + .46, CH = .62, OH = DH + .24 + CH, bv = .085, oy = YB + DH + .24 - OH / 2, dy = CY - oy;
  const S = new THREE.Group(); S.position.set(0, CY, 0); G.add(S);
  /* front frame with a soft edge outside and inside */
  const sh = rr(OW - bv * 2, OH - bv * 2, .30), ho = rr(DW + .05 + bv * 2, DH + .05 + bv * 2, .16).getPoints(24).map((p) => new THREE.Vector2(p.x, p.y + dy)); sh.holes.push(new THREE.Path(ho)); add(new THREE.ExtrudeGeometry(sh, { depth: .42, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 8, curveSegments: 28 }), body, [0, oy, -.42 + .02]);
  /* the black border of the glass, a step behind the frame */
  const bz = rr(DW + .12, DH + .12, .11); bz.holes.push(new THREE.Path(rr(DW, DH, .07).getPoints(24))); add(new THREE.ShapeGeometry(bz, 24), blk, [0, CY, .004]).castShadow = false;
  add(new RoundedBoxGeometry(OW - .1, OH - .1, .5, 5, .22), body, [0, oy, -.62]); add(new RoundedBoxGeometry(OW - .9, OH - 1.0, .5, 5, .24), body, [0, oy, -.98]);
  add(new RoundedBoxGeometry(2.3, .34, 1.15, 5, .10), body, [0, .15, -.42]); add(new RoundedBoxGeometry(2.5, .05, 1.35, 4, .024), brass, [0, .025, -.42]);
  /* chin: slots, dial, the maker's name */
  const cy = YB - .02 - CH / 2 - .02, z = .108; for (let i = 0; i < 9; i++) { const s = new THREE.Mesh(face(.028, .20, .014), dark); s.position.set(-1.22 + i * .062, cy, z); G.add(s); }
  const dial = new THREE.Group(); dial.position.set(1.12, cy, z); G.add(dial); { const c = new THREE.CylinderGeometry(.125, .135, .11, 64, 1); c.rotateX(Math.PI / 2); add(c, brass, [0, 0, .05], dial); const r = new THREE.TorusGeometry(.125, .012, 12, 64); add(r, brass, [0, 0, .105], dial); const n = add(new RoundedBoxGeometry(.016, .07, .008, 2, .003), dark, [0, .066, .106], dial); n.castShadow = false; const k = new THREE.Mesh(new THREE.RingGeometry(.134, .160, 64), dark); k.position.z = .001; dial.add(k); }
  const led = new THREE.Mesh(new THREE.CircleGeometry(.018, 24), new THREE.MeshBasicMaterial({ color: C('#ffb27a', 2.2) })); led.position.set(.84, cy, z); G.add(led);
  /* keyboard */
  const KB = new THREE.Group(); KB.position.set(0, 0, KZ); G.add(KB); const W = 14 * U, D = 5 * U; { const g = slab(W + .17, D + .17, .09, .15, .03); add(g, body, [0, .0, 0], KB); const bed = add(face(W + .03, D + .03, .05), dark, [0, .1515, 0], KB); bed.rotation.x = -Math.PI / 2; bed.castShadow = false; }
  const AW = 2048, AH = Math.round(AW * D / W), mk = (bg, fg) => { const [c, q] = canvas(AW, AH); q.fillStyle = bg; q.fillRect(0, 0, AW, AH); q.fillStyle = fg; q.textAlign = 'center'; q.textBaseline = 'middle'; ROWS.forEach((row, r) => { let u = -W / 2; const tot = row.reduce((a, b) => a + b, 0), kz = -D / 2 + U * (r + .5); row.forEach((w, i) => { const kw = w / tot * W, cx = u + kw / 2; u += kw; q.font = `600 ${LEG[r][i].length > 1 ? 44 : 56}px Alexandria`; q.fillText(LEG[r][i], (cx + W / 2) / W * AW, (kz + D / 2) / D * AH + 2); }); }); return new THREE.MeshStandardMaterial({ map: tex(c), roughness: .44 }); };
  const M = { a: mk('#f6e3da', '#7a2233'), b: mk('#e5aaa1', '#6b1a2a'), c: mk('#b0203a', '#ffe9dc') }, KEYS = [];
  const cap = (w, d) => { const g = new RoundedBoxGeometry(w, KH, d, 4, .020), p = g.attributes.position; for (let k = 0; k < p.count; k++) { const h = (p.getY(k) + KH / 2) / KH, i = .024 * h; p.setX(k, p.getX(k) * (1 - i * 2 / w)); p.setZ(k, p.getZ(k) * (1 - i * 2 / d) - .004 * h); } g.computeVertexNormals(); return g; };
  ROWS.forEach((row, r) => { let u = -W / 2; const tot = row.reduce((a, b) => a + b, 0), kz = -D / 2 + U * (r + .5); row.forEach((w, i) => { const kw = w / tot * W, cx = u + kw / 2; u += kw; const g = cap(kw - .012, U - .012), p = g.attributes.position, nr = g.attributes.normal, uv = g.attributes.uv; for (let k = 0; k < p.count; k++) nr.getY(k) > .75 ? uv.setXY(k, (cx + p.getX(k) * 1.12 + W / 2) / W, 1 - (kz + p.getZ(k) * 1.12 + D / 2) / D) : uv.setXY(k, .0008, .0008); const m = r === 2 && i === row.length - 1 ? M.c : (row.length > 8 && (i === 0 || i === row.length - 1)) || (r === 4 && i !== 3) ? M.b : M.a; const o = add(g, m, [cx, KTOP, kz], KB); KEYS.push({ o, x: cx, y: KTOP, z: kz, w: kw, d: U, r, i }); }); });
  return { G, S, KB, KEYS, body, brass, dark, dial };
}
