// A sheet of glass that breaks where the foot goes through: Voronoi pieces, thrown out, falling on the desk, and flying back into place.
import * as THREE from 'three';
const clip = (poly, px, py, nx, ny) => { const out = [], d = poly.map(([x, y]) => (x - px) * nx + (y - py) * ny); for (let i = 0; i < poly.length; i++) { const j = (i + 1) % poly.length; if (d[i] <= 0) out.push(poly[i]); if ((d[i] < 0) !== (d[j] < 0) && d[i] !== d[j]) { const k = d[i] / (d[i] - d[j]); out.push([mix(poly[i][0], poly[j][0], k), mix(poly[i][1], poly[j][1], k)]); } } return out; };
export function shards(W, H, hx, hy, { floor, seed = 91, n = 150, reach = 1.7 }) {
  const R = rng(seed), pts = []; for (let i = 0; i < n; i++) { const r = Math.pow(R(), 1.55) * 3.1 + .03, a = R() * 6.2832; pts.push([hx + Math.cos(a) * r, hy + Math.sin(a) * r * 1.05]); }
  const ins = pts.filter(([x, y]) => Math.abs(x) < W / 2 + .1 && Math.abs(y) < H / 2 + .1), box = [[-W / 2, -H / 2], [W / 2, -H / 2], [W / 2, H / 2], [-W / 2, H / 2]], S = [];
  ins.forEach(([x, y], i) => { let p = box; for (let j = 0; j < ins.length && p.length; j++) if (j !== i) { const [a, b] = ins[j], dx = a - x, dy = b - y; p = clip(p, (x + a) / 2, (y + b) / 2, dx, dy); } if (p.length < 3) return; let A = 0, cx = 0, cy = 0; for (let k = 0; k < p.length; k++) { const [x0, y0] = p[k], [x1, y1] = p[(k + 1) % p.length], q = x0 * y1 - x1 * y0; A += q / 2; cx += (x0 + x1) * q; cy += (y0 + y1) * q; } if (Math.abs(A) < 1e-5) return; cx /= 6 * A; cy /= 6 * A; S.push({ p: p.map(([a, b]) => [a - cx, b - cy]), cx, cy, A: Math.abs(A) }); });
  S.forEach((s) => { const dx = s.cx - hx, dy = s.cy - hy, d = Math.hypot(dx, dy), k = Math.exp(-d * 1.05); s.d = d; s.stay = d > reach + .5 * (R() - .5); s.t0 = d * .045; if (s.stay) return;
    s.sim = toss([s.cx, s.cy, 0], [dx * (1.5 + 2.2 * k) + (R() - .5) * .9, dy * (1.2 + 2 * k) + 1.1 * k + (R() - .35) * .9, (1.0 + 6.2 * k) * (.6 + .8 * R())], [-dy * 3 + (R() - .5) * 7, dx * 3 + (R() - .5) * 7, (R() - .5) * 5], floor, Math.sqrt(s.A) * .5, [0, 0, 1]); });
  return S; }
const N = 240 * 4, dt = 1 / 240;
/* one thrown thing, once, at 240 steps a second: falls, bounces a little, comes to lie on its flat side (nrm) */
export function toss(p0, v, w, floor, rad, nrm) { const pos = [...p0], q = new THREE.Quaternion(), dq = new THREE.Quaternion(), ax = new THREE.Vector3(), P0 = new Float32Array(N * 7), flat = new THREE.Quaternion(), up = new THREE.Vector3(), nn = new THREE.Vector3(); v = [...v]; w = [...w];
  for (let i = 0; i < N; i++) { v[1] -= 9.2 * dt; const n1 = nn.set(...nrm).applyQuaternion(q), hgt = rad * Math.sqrt(Math.max(0, 1 - n1.y * n1.y)) + .014; for (let a = 0; a < 3; a++) pos[a] += v[a] * dt; if (pos[1] < floor + hgt) { pos[1] = floor + hgt; if (v[1] < 0) v[1] *= -.24; v[0] *= .965; v[2] *= .965; w[0] *= .93; w[1] *= .93; w[2] *= .93; up.set(0, Math.sign(n1.y) || 1, 0); flat.setFromUnitVectors(n1.clone(), up).multiply(q); q.slerp(flat, .045); }
    const L = Math.hypot(...w); if (L > 1e-4) { dq.setFromAxisAngle(ax.set(w[0] / L, w[1] / L, w[2] / L), L * dt); q.premultiply(dq); } P0.set([pos[0], pos[1], pos[2], q.x, q.y, q.z, q.w], i * 7); }
  return P0; }
const a = new THREE.Quaternion(), b = new THREE.Quaternion();
export function pose(sim, u, o) { u = cl(u * 240, 0, N - 1.001); const i = u | 0, f = u - i, q = sim, k = i * 7, m = k + 7; o.position.set(mix(q[k], q[m], f), mix(q[k + 1], q[m + 1], f), mix(q[k + 2], q[m + 2], f)); a.fromArray(q, k + 3); b.fromArray(q, m + 3); o.quaternion.copy(a.slerp(b, f)); }
