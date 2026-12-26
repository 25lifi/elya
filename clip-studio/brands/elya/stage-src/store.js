// Élya 3D kit — shared store and math helpers (no CSS, no React).
// One mutable store (S) is written by scroll/pointer and read by the 3D scene, so React never re-renders per frame.
export const S = {p: 0, v: 0, mx: 0, my: 0, sec: {}, lenis: null};
const mq = (q) => typeof matchMedia !== 'undefined' && matchMedia(q).matches;
export const mobile = mq('(max-width: 820px)') || mq('(pointer: coarse)');
export const reduced = mq('(prefers-reduced-motion: reduce)');
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export const ss = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };   // 0→1 while x goes a→b
export const sec = (k) => S.sec[k] ?? 0;                                   // progress of a tracked section
export const bell = (a, b, x, f = 0.25) => ss(a, a + (b - a) * f, x) * (1 - ss(b - (b - a) * f, b, x)); // in-and-out window
