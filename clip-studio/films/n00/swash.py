"""Shallow water over a desk (centimetres): it comes in through the laptop's screen, runs over the keyboard, falls off the base and spreads. Finite volumes, HLL, wet and dry.
python swash.py OUT.npz [SECONDS] → h, foam, u, v at the end, and the ground"""
import sys, numpy as np
G = 981.; D = .25; X0, X1, Y0, Y1 = -46., 46., -56., 11.2; nx, ny = int((X1 - X0) / D), int((Y1 - Y0) / D); x = X0 + D * (np.arange(nx) + .5); y = Y0 + D * (np.arange(ny) + .5); X, Y = np.meshgrid(x, y)
W, H, T = 34., 22.44, .80
ss = lambda a, b, v: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1))
b = T * ss(W / 2 + .35, W / 2 - .15, np.abs(X)) * ss(-H / 2 - .35, -H / 2 + .15, Y); b += .02 * np.sin(X * .31 + 1) * np.sin(Y * .23)
def step(h, hu, hv, b, dt):
    out = []
    for ax, (qn, qt) in ((1, (hu, hv)), (0, (hv, hu))):
        f = lambda a: np.moveaxis(a, ax, 1); hh, n_, t_, bb = f(h), f(qn), f(qt), f(b); hp = np.pad(hh, ((0, 0), (1, 1)), 'edge'); bp = np.pad(bb, ((0, 0), (1, 1)), 'edge'); un = np.pad(np.where(hh > 1e-3, n_ / np.maximum(hh, 1e-3), 0), ((0, 0), (1, 1)), 'edge'); ut = np.pad(np.where(hh > 1e-3, t_ / np.maximum(hh, 1e-3), 0), ((0, 0), (1, 1)), 'edge')
        bm = np.maximum(bp[:, :-1], bp[:, 1:]); hl = np.maximum(hp[:, :-1] + bp[:, :-1] - bm, 0); hr = np.maximum(hp[:, 1:] + bp[:, 1:] - bm, 0); ul, ur, tl, tr = un[:, :-1], un[:, 1:], ut[:, :-1], ut[:, 1:]; cl, cr = np.sqrt(G * hl), np.sqrt(G * hr)
        sl = np.minimum(np.minimum(ul - cl, ur - cr), 0); sr = np.maximum(np.maximum(ul + cl, ur + cr), 0); d = np.maximum(sr - sl, 1e-9)
        Fl = (hl * ul, hl * ul * ul + .5 * G * hl * hl); Fr = (hr * ur, hr * ur * ur + .5 * G * hr * hr); f0 = (sr * Fl[0] - sl * Fr[0] + sl * sr * (hr - hl)) / d; f1 = (sr * Fl[1] - sl * Fr[1] + sl * sr * (hr * ur - hl * ul)) / d; f2 = np.where(f0 > 0, f0 * tl, f0 * tr)
        k = dt / D; g = lambda a: np.moveaxis(a, 1, ax); out.append((g(-k * (f0[:, 1:] - f0[:, :-1])), g(-k * (f1[:, 1:] - f1[:, :-1]) + k * .5 * G * (hr[:, :-1] ** 2 - hl[:, 1:] ** 2) * 1.), g(-k * (f2[:, 1:] - f2[:, :-1]))))
    (a0, an, at), (c0, cn, ct) = out; return h + a0 + c0, hu + an + ct, hv + at + cn
def run(sec, pulse):
    from scipy.ndimage import map_coordinates, gaussian_filter
    h = np.zeros_like(X); hu, hv, foam = h.copy(), h.copy(), h.copy(); t = 0.; op = np.abs(x) < 16.1; rng = np.random.default_rng(4); NO = sum(k * (lambda a: a / a.std())(gaussian_filter(rng.standard_normal((900, nx)), (s * 1.6, s), mode='wrap')) for k, s in ((.55, 14), (.32, 6), (.2, 2.6)))      # the sea that arrives: x across, 60 cm a second along
    while t < sec:
        c = np.sqrt(G * h) + np.sqrt((hu ** 2 + hv ** 2)) / np.maximum(h, .02); dt = min(.42 * D / max(c.max(), 40), .006)
        a = pulse(t); n0 = NO[int(t * 240) % 900]; w = np.clip(1 + .34 * n0, .25, 2.2); h[-3:, op] = np.maximum((a[0] * w)[op], .02); hv[-3:, op] = -(a[1] * (.8 + .2 * w))[op] * h[-3:, op]; hu[-3:, op] = (9 * NO[(int(t * 240) + 400) % 900])[op] * h[-3:, op]; foam[-3:, op] = np.clip(.25 + .75 * n0, 0, 1.4)[op]
        h2, hu, hv = step(h, hu, hv, b, dt); h2 = np.maximum(h2, 0); fr = 1 / (1 + dt * (1.1 + .05 * np.sqrt(hu ** 2 + hv ** 2) / np.maximum(h2, .06) ** 1.6 * .12)); hu *= fr; hv *= fr; dry = h2 < 2e-3; hu[dry] = 0; hv[dry] = 0; h = h2
        h[:2] = h[2]; hv[:2] = np.minimum(hv[2], 0); u, v = hu / np.maximum(h, .02), hv / np.maximum(h, .02)
        gy, gx = np.gradient(h + b, D); gr = np.hypot(gx, gy) * (h > .03); br = np.clip((gr - .30) / .6, 0, 1) * (np.hypot(u, v) > 12) + .55 * np.clip((.16 - h) / .16, 0, 1) * np.clip(np.hypot(u, v) / 60 - .5, 0, 1) * (h > .006)
        jy, jx = np.mgrid[0:ny, 0:nx]; foam = map_coordinates(foam, [jy - v * dt / D, jx - u * dt / D], order=1, mode='nearest'); foam = np.clip(foam * (1 - 1.1 * dt) + 9. * dt * br, 0, 1.6) * (h > 1e-3); t += dt
    return h, foam, u, v
if __name__ == '__main__':
    sec = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
    P = lambda t: (1.25 + 2.6 * np.exp(-((t - .16) / .13) ** 2) + 2.1 * np.exp(-((t - .92) / .14) ** 2) + 1.7 * np.exp(-((t - 1.62) / .15) ** 2), 26 + 58 * np.exp(-((t - .16) / .15) ** 2) + 46 * np.exp(-((t - .92) / .15) ** 2) + 40 * np.exp(-((t - 1.62) / .15) ** 2))
    h, f, u, v = run(sec, P); np.savez_compressed(sys.argv[1], h=h.astype('f4'), f=f.astype('f4'), u=u.astype('f4'), v=v.astype('f4'), b=b.astype('f4'), x=x, y=y); print(h.max(), f.max(), (h > .02).mean(), np.abs(v).max())
