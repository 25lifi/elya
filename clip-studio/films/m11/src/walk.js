// An invisible person: two feet, their steps, and where each shoe is at any moment. Toe = +z. One clock (tau) for the feet and the glass, so slow motion slows both.
import * as THREE from 'three';
import { pch } from './util.js';
const R = Math.PI / 180;
// rock: where the shoe stands when it is pitched by a about its toe (a > 0, heel up) or its heel (a < 0, toe up). HH = half height, B/K = ball and heel distance from the centre
export function place(o, x, y, z, a, yaw, roll, HH, B = .35, K = -.70) {
  const piv = a > 0 ? B : K, c = Math.cos(a), s = Math.sin(a), dy = HH, dz = -piv;                       // centre seen from the contact point
  const ry = dy * c - dz * s, rz = dy * s + dz * c + piv; o.position.set(x + rz * Math.sin(yaw), y + ry, z + rz * Math.cos(yaw)); o.rotation.set(a, yaw, roll, 'YXZ'); }
/* stands: [[t0, t1, x, y, z, yaw], …] = the foot is down from t0 to t1. Between two stands it swings. */
export function foot(stands, HH, opt = {}) {
  const lift = opt.lift ?? .34, hu = opt.heelUp ?? .15, hd = opt.heelDown ?? .10;
  return (t, o) => { let i = 0; while (i < stands.length - 1 && t >= stands[i + 1][0]) i++; const s = stands[i], n = stands[i + 1];
    if (!n || t < s[1]) { let a = 0; if (i > 0 && !s[6]) a = -20 * R * (1 - eo(P(t, s[0], hd))); if (n && !n[7]) a += 38 * R * sm(P(t, s[1] - hu, hu)); place(o, s[2], s[3], s[4], a, s[5], 0, HH); o.userData.down = 1; return; }
    const u = P(t, s[1], n[0] - s[1]), e = sm(u), h = n[7] ? 0 : 38 * R, a = u < .55 ? mix(h, 6 * R, sm(u / .55)) : mix(6 * R, n[6] ? 0 : -20 * R, sm((u - .55) / .45)), up = Math.sin(Math.PI * Math.pow(u, .86)) * (n[8] ?? lift);
    place(o, mix(s[2], n[2], e), mix(s[3], n[3], sm(cl(u * 1.15))) + up, mix(s[4], n[4], e), a, mix(s[5], n[5], e), 0, HH); o.userData.down = 0; }; }
