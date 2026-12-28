// How the car moves: where it is, which way it points, how each wheel stands on screen floor, keys, metal and table, and how the body rocks on its springs.
import * as THREE from 'three';
import { LD, BH, KEYS, press } from './laptop.js';
export const SC = .55;
export const pch = (K) => { const n = K.length, x = K.map((k) => k[0]), D = K[0].length - 1, m = [...Array(D)].map((_, d) => { const y = K.map((k) => k[d + 1]), h = [], s = []; for (let i = 0; i < n - 1; i++) { h.push(x[i + 1] - x[i]); s.push((y[i + 1] - y[i]) / h[i]); } const g = [K[0].v0 ? K[0].v0[d] : 0]; for (let i = 1; i < n - 1; i++) g.push(s[i - 1] * s[i] <= 0 ? 0 : 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / s[i - 1] + (h[i] + 2 * h[i - 1]) / s[i])); g.push(0); return { y, g }; });
  return (t) => { let i = 0; while (i < n - 2 && t >= x[i + 1]) i++; const h = x[i + 1] - x[i], u = cl((t - x[i]) / h), a = 1 - u; return m.map(({ y, g }) => y[i] * (1 + 2 * u) * a * a + h * g[i] * u * a * a + y[i + 1] * u * u * (3 - 2 * u) - h * g[i + 1] * a * u * u); }; };
export function drive(T, FLOOR, planeZ, wheels) {
  const Z0 = -3.1, pos = pch([[T.go, 0, Z0], [T.go + .42, 0, -2.66], [T.go + .86, 0, -1.72], [T.go + 1.36, 0, -.92], [T.go + 1.80, 0, .30], [T.go + 2.24, .02, 1.82], [T.go + 2.70, .22, 2.88], [T.go + 3.2, .18, 3.42], [T.stop, .02, 3.55]]);
  const head = pch([[T.go + 1.95, 0], [T.go + 2.36, .26], [T.go + 2.82, -.44], [T.go + 3.26, -.98], [T.stop + .1, -1.08]]);
  // one slow turn on the stand: eases in, steady, eases out
  function lin(k) { const a = .12, b = .18, v = 1 / (1 - a / 2 - b / 2); return 2 * Math.PI * (k < a ? v * k * k / (2 * a) : k < 1 - b ? v * (k - a / 2) : 1 - v * (1 - k) ** 2 / (2 * b)); }
  const at = (t) => { const [x, z] = pos(Math.max(t, T.go)); return { x, z, h: t < T.go ? lin(cl((t - T.turn) / (T.face - T.turn))) : head(t)[0] }; };
  const DECK = LD / 2, ground = (x, z) => z < planeZ - .02 ? FLOOR : z < DECK - .02 ? (z > -.98 && z < .29 && Math.abs(x) < 1.5 ? BH + .024 : BH) : z < DECK + .02 ? mix(BH, 0, (z - DECK + .02) / .04) : 0;
  const N = 240, L = Math.ceil(T.end * N) + 2, A = { y: new Float32Array(L), p: new Float32Array(L), r: new Float32Array(L), roll: new Float32Array(L), steer: new Float32Array(L), w: new Float32Array(L * 4) };
  let y = FLOOR, vy = 0, pt = 0, vp = 0, r = 0, vr = 0, dist = 0, lv = 0, wy = [FLOOR, FLOOR, FLOOR, FLOOR], pr = null, lh = 0; const w2 = (2 * Math.PI * 2.9) ** 2, d2 = 2 * .30 * 2 * Math.PI * 2.9, dt = 1 / N;
  for (let i = 0; i < L; i++) { const t = i / N, s = at(t), f = [Math.sin(s.h), Math.cos(s.h)], g = wheels.map((w) => ground(s.x + f[1] * w[0] + f[0] * w[1], s.z - f[0] * w[0] + f[1] * w[1])); g.forEach((v, k) => { wy[k] += (v - wy[k]) * (v > wy[k] ? .55 : .20); A.w[i * 4 + k] = wy[k]; });
    let v = 0, vl = 0; if (pr) { const dx = (s.x - pr.x) * N, dz = (s.z - pr.z) * N; v = dx * f[0] + dz * f[1]; vl = dx * f[1] - dz * f[0]; } if (t < T.go) v = 0; const acc = (v - lv) * N; lv = v; dist += v * dt; const om = pr && t > T.go ? (s.h - pr.h) * N : 0; pr = s;
    const hf = (wy[0] + wy[1]) / 2, hr = (wy[2] + wy[3]) / 2, hl = (wy[0] + wy[2]) / 2, hh = (wy[1] + wy[3]) / 2, rev = t > T.rev && t < T.go ? .010 * Math.sin((t - T.rev) * 34) * Math.exp(-(t - T.rev) * 5) : 0;
    const tp = -(hf - hr) / 1.48 - cl(acc, -14, 14) * .0030 + rev, tr = (hl - hh) / 1.2 - cl(om * v, -9, 9) * .0070, ty = (hf + hr) / 2;
    vy += ((ty - y) * w2 - vy * d2) * dt; y += vy * dt; vp += ((tp - pt) * w2 - vp * d2) * dt; pt += vp * dt; vr += ((tr - r) * w2 - vr * d2) * dt; r += vr * dt; lh += (cl(om * .30 - vl * .10, -.5, .5) - lh) * .06;
    A.y[i] = y; A.p[i] = pt; A.r[i] = r; A.roll[i] = dist / (.36 * SC); A.steer[i] = lh; }
  const S = (a, t) => { const u = cl(t * N, 0, L - 2), i = Math.floor(u); return mix(a[i], a[i + 1], u - i); };
  const keysDown = (t) => { const s = at(t), f = [Math.sin(s.h), Math.cos(s.h)]; press.value.fill(0); if (t < T.go) return; for (const back of [0, .03, .06, .09, .12]) { const u = at(t - back); for (const w of wheels) { const X = u.x + f[1] * w[0] + f[0] * w[1], Z = u.z - f[0] * w[0] + f[1] * w[1]; KEYS.forEach((k, i) => { const dx = Math.max(0, Math.abs(X - k.x) - k.w / 2 - .055), dz = Math.max(0, Math.abs(Z - k.z) - k.d / 2 - .01); const p = Math.max(0, 1 - dx * 40) * Math.max(0, 1 - dz * 22) * (1 - back / .15); if (p > press.value[i]) press.value[i] = p; }); } } };
  const hits = []; { let last = new Float32Array(KEYS.length); for (let i = 0; i < L; i += 2) { const t = i / N; keysDown(t); press.value.forEach((p, k) => { if (p > .5 && last[k] <= .5) hits.push([+t.toFixed(3), +KEYS[k].x.toFixed(2)]); }); last = press.value.slice(); } }
  return { at, keysDown, hits, y: (t) => S(A.y, t), p: (t) => S(A.p, t), r: (t) => S(A.r, t), roll: (t) => S(A.roll, t), steer: (t) => S(A.steer, t), wheel: (t, k) => { const u = cl(t * N, 0, L - 2), i = Math.floor(u); return mix(A.w[i * 4 + k], A.w[i * 4 + 4 + k], u - i); }, pos, ground };
}
