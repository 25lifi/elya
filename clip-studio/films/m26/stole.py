"""The real stole: a sheet drawn along a path in the room (centimetres). out_of(t): it comes out of the laptop's glass, over the keys and on to us. At the end it lies beside the phone (way=SIDE).
Every function gives points (rows, columns, 3); rows run along the cloth, columns across it."""
import math, numpy as np
from film_t import T
s = np.sin; ss = lambda x, a=0., b=1.: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
def curve(P, n=1400):
    """A smooth curve through the points (Catmull–Rom), its lengths."""
    P = np.asarray(P, float); Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); o = []
    for i in range(1, len(Q) - 2):
        k = np.linspace(0, 1, n // (len(P) - 1), endpoint=False)[:, None]; a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3))
    q = np.concatenate(o + [P[-1:]]); return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]), q
WAVES = [(.80, 1.8, .055, .9, .3), (.52, 3.2, .085, 1.3, 1.9), (.25, 6.1, .13, 1.8, 4.1), (.10, 11.6, .21, 2.4, 2.2)]      # height, folds across, turn along (a cm), speed, phase
def sheet(cur, a, v, w, am, t, up, live=1., lay=1.):
    """a: place along the path of every point; v: 0…1 across; w: width there; am: how deep the folds; up: the side the folds stand on; lay=1: the cloth rests on something, folds only rise."""
    A, Q = cur; P = np.stack([np.interp(a, A, Q[:, i]) for i in range(3)], -1); e = .4; d = np.stack([np.interp(a + e, A, Q[:, i]) - np.interp(a - e, A, Q[:, i]) for i in range(3)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9
    side = np.cross(d, np.broadcast_to(up, d.shape)); side /= np.linalg.norm(side, axis=-1, keepdims=True) + 1e-9; n = np.cross(side, d)
    q = v + .06 * s(a * .13 - .55 * live * t + 1.) + .03 * s(a * .29 + v * 4 - .9 * live * t); lat = (v - .5) * w; z = 0 * a
    for h, f, tw, sp, p in WAVES:
        ph = 2 * math.pi * f * q + tw * 2.2 * a + 1.3 * s(a * tw * 1.4 - sp * .8 * live * t + p) - sp * live * t * .9 + p; m = h * am * (.62 + .38 * s(a * tw * 1.7 - t * .5 * live + p * 2 + v * 2)); z = z + m * (s(ph) + lay); lat = lat + .74 * m * np.cos(ph)
    ed = np.minimum(v, 1 - v); fl = np.exp(-ed * 15); z = z + .16 * am * fl * (s(a * .9 - 2.2 * live * t + v * 3) + lay); return P + side * lat[..., None] + n * z[..., None], z
OPEN = math.radians(104.); W = 32.; H = W * .66; TH = W * .022; UP = np.array([0., 0., 1.])
def lid(y, z): c, s_ = math.cos(-OPEN), math.sin(-OPEN); return np.array([0., H / 2 + y * c - z * s_, TH * 1.12 + y * s_ + z * c])
g0 = lid(-H * .43, 0); nrm = lid(-H * .43, -1) - g0      # where it comes out, and straight out of the glass
_p = lambda xs: curve([g0 - nrm * 1.4, g0 + nrm * 2.2 + UP * .4, g0 + nrm * 6.6 - UP * 1.0, [xs[0], -1.6, 3.4], [xs[1], -7.5, 1.25], [xs[2], -12.5, .9], [xs[3], -18., .25], [xs[4], -30., .2], [xs[5], -52., .2], [xs[5] - 1, -80., .2]])
OUT = _p([.4, .2, -.9, -2.2, -4.6, -8.]); SIDE = _p([1.0, 2.6, 4.0, 5.0, 5.6, 4.0]); LC = 104.      # towards the camera; at the end beside the phone
NV, NU = 170, 860
def out_of(t, way=None):
    u = t - T['C']; v, r = np.meshgrid(np.linspace(0, 1, NV), np.linspace(0, 1, NU)); front = 3.0 + 60. * (1 - (1 - np.clip(u / 1.75, 0, 1)) ** 2.3) + 1.6 * np.clip(u, 0, None); a = front - r * LC; a = a + 1.1 * s(v * 5 + 1) * np.exp(-r * 9)
    b = np.clip(a, 0, None); w = 9.5 + 6.2 * ss(b, 4, 26) + 1.2 * s(b * .14 - t * .8); am = .55 + .55 * ss(b, 0, 9) - .20 * ss(b, 26, 44); air = ss(b, 1, 6) * (1 - ss(b, 12, 20)); P, z = sheet(way or OUT, b, v, w, am, t, UP, 1., 1. - air * .9); P[..., 2] += air * .7 * s(b * .5 - t * 5.) ; P[..., 2] = np.maximum(P[..., 2], np.where(P[..., 1] > -H / 2 - .2, TH * 1.32, .05)); return P, np.where(a < 0, 0., 1.)
def faces(): i = np.arange(NU * NV).reshape(NU, NV); return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
