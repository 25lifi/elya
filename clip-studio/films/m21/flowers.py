"""Roses that open, petal by petal: the shapes of m13's flowers (flower.js) as plain arrays. rose(q) → a Flower; at(open) gives its points for 0 (bud) … 1 (full)."""
import math, numpy as np
D2 = math.pi / 180; GA = 137.508 * D2
def rng(s):
    x = [s]
    def f(): x[0] = x[0] * 16807 % 2147483647; return x[0] / 2147483647
    return f
mx = lambda a, b, k: a + (b - a) * k
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
tip = lambda v, a, e: np.power(np.maximum(1 - np.power(np.maximum(v - a, 0) / (1 - a) * e, 2.6), 0), 1 / 2.1)
SHAPE = dict(petal=lambda v: mx(.20, 1, ss(0, .60, v)) * tip(v, .50, .93), leaf=lambda v: np.power(np.maximum(np.sin(np.pi * np.power(np.minimum(v, .995), .80)), 0), .85) + .015, sepal=lambda v: mx(.7, 1, ss(0, .25, v)) * (1 - ss(.2, 1.02, v)) + .02)
class Flower:
    def __init__(self, L):
        P, UV, A, T0, T1, B, F = [], [], [], [], [], [], []; n = 0
        for p in L:
            nu, nv = p['nu'], p['nv']; a, b = np.meshgrid(np.arange(nv + 1), np.arange(nu + 1), indexing='ij'); v0 = np.power(a / nv, .86).ravel(); u = (b / nu * 2 - 1).ravel(); v = v0 * (1 - p.get('drop', .26) * np.abs(u) ** 2.6) + p.get('tip', 0) * v0 * v0 * np.exp(-u * u * 26); k = len(u); o = np.ones(k)
            P.append(np.stack([u * p['W'] * SHAPE[p.get('shape', 'petal')](v0), v, o * p['s']], 1)); UV.append(np.stack([u, v0], 1)); A.append(np.tile([p['phi'], p['r0'], p['L'], p['seed']], (k, 1))); T0.append(np.tile([*(x * D2 for x in p['T0'][:3]), p['T0'][3]], (k, 1))); T1.append(np.tile([*(x * D2 for x in p['T1'][:3]), p['T1'][3]], (k, 1))); B.append(np.tile([p.get('spiral', 0), p.get('ruf', 0), p.get('kind', 0), p['W']], (k, 1)))
            q = (n + np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None]).ravel(); F.append(np.stack([q, q + 1, q + nu + 2, q + nu + 1], 1)); n += k
        self.p, self.uv, self.A, self.T0, self.T1, self.B, self.F = (np.concatenate(x) for x in (P, UV, A, T0, T1, B, F)); self.kind = self.B[:, 2]; self.s = self.p[:, 2]
    def at(self, op, seed=.3):
        X, V, s = self.p.T; ph, r0, L, sd0 = self.A.T; sp, ruf, kind, W = self.B.T; b = ss(0, 1, np.clip(op * 1.7 - (1 - s) * .7, 0, 1)); T = self.T0 + (self.T1 - self.T0) * b[:, None]; r, y, dv = r0.copy(), np.zeros_like(r0), V / 9
        th = lambda w: T[:, 0] + (T[:, 1] - T[:, 0]) * ss(0, .46, w) + T[:, 2] * ss(.52, 1, w) ** 2
        for i in range(9): h = th((i + .5) * dv); r += np.sin(h) * dv * L; y += np.cos(h) * dv * L
        h = th(V); Rc = np.maximum(np.abs(r), .03) * (1 - T[:, 3]) + .72 * L * T[:, 3]; a = np.clip(X * L / Rc, -2.9, 2.9); lat = Rc * np.sin(a); inw = Rc * (1 - np.cos(a)) - sp * X * L * 1.4; ed = ss(.45, 1.05, np.abs(X) / W); inw -= np.maximum(T[:, 2], 0) * .26 * L * W * ed * ed * ss(.25, .8, V) * 2
        sd = sd0 * 40 + seed * 17; inw += ruf * L * V ** 3 * (np.sin(X * 8 + sd) + .55 * np.sin(X * 15 + sd * 2.3)) * (.4 + .6 * b); r2 = r - np.cos(h) * inw; y2 = y + np.sin(h) * inw; c, z = np.cos(ph), np.sin(ph); return np.stack([r2 * c - lat * z, r2 * z + lat * c, y2], 1)
def rose(q=1., N=38, seed=5):
    R = rng(seed * 7919 + 3); L = []; j = lambda: R() - .5
    for i in range(N):
        s = (i / (N - 1)) ** .92; e = s ** 1.5; f = lambda a, b: float(ss(a, b, s))
        L.append(dict(phi=i * GA + j() * .35, r0=mx(.012, .075, s), L=mx(.70, 1.0, f(0, .75)) * (1 + j() * .07), W=mx(.30, .60, f(0, .8)) * (1 + j() * .10), seed=R(), s=s, spiral=mx(.16, .05, s), ruf=mx(.004, .030, e), tip=mx(0, .018, f(.5, 1)), drop=.10 + R() * .05, T0=[mx(22, 62, s), mx(-3, -11, s) + j() * 3, mx(2, 14, s), .04 + .10 * s], T1=[mx(24, 92, s), mx(-3, 50, e) + j() * 7, mx(5, 78, f(.18, 1)) + j() * 16, mx(.02, .82, f(.12, .95))], nu=round(10 * q), nv=round(14 * q)))
    L += [dict(phi=i / 5 * 6.283 + .3, r0=.03, L=.34, W=.10, seed=R(), s=1, kind=1, shape='sepal', drop=0, T0=[88, 28, 6, .7], T1=[96, 104, 28, .8], nu=4, nv=8) for i in range(5)]; return Flower(L)
def leaf(W=.27, bend=48, q=1.): return Flower([dict(phi=0, r0=0, L=1, W=W, seed=.4, s=1, kind=1, shape='leaf', drop=0, ruf=.02, T0=[6, 4, 4, .9], T1=[18, bend, 26, .75], nu=round(8 * q), nv=round(14 * q))])
