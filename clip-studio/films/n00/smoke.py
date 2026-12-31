"""Incense smoke as streak sheets: a few thin curves glow at the embers, every moment they let go a line of smoke, the air carries and folds the lines. Dense where the sheet is seen edge on, a veil where it opens.
python smoke.py PLATE.png OUT.png [SECONDS 5.4]"""
import sys, numpy as np, cv2
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
CAM = dict(p=(-5.5, -58, 21.), t=(.3, 0, 20.2), lens=37)
def field(seed, n=48, k=2.2):      # a curl of smooth noise, periodic: air that turns without piling up
    r = np.random.default_rng(seed); A = [gaussian_filter(r.standard_normal((n,) * 3), k, mode='wrap') for _ in range(3)]; d = lambda a, i: (np.roll(a, -1, i) - np.roll(a, 1, i)) / 2
    F = np.stack([d(A[2], 1) - d(A[1], 2), d(A[0], 2) - d(A[2], 0), d(A[1], 0) - d(A[0], 1)]); return (F / F.std()).astype('f4')
F1, F2, F3 = field(3), field(9), field(12, k=1.8)
def look(F, P, cell, off): q = (P / cell + off) % F.shape[1]; return np.stack([map_coordinates(F[i], q, order=1, mode='grid-wrap') for i in range(3)])
ss = lambda a, b, v: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1))
AMP = [float(v) for v in (sys.argv[5].split(',') if len(sys.argv) > 5 else '5.2,3.4,4.0,8.4'.split(','))]
def sheet(src, T, rng, ns=150, rate=170, sub=2):
    """src: centre and radius of the glowing curve. Returns positions [3, times, ns] at T and their age."""
    nt = int(T * rate); s = np.linspace(0, 1, ns); a0 = rng.uniform(0, 6); arc = 3.6; ph = rng.uniform(0, 6, 4); P = np.zeros((3, nt, ns), 'f4'); dt = 1 / rate
    for i in range(nt):
        t = i * dt; w = .16 * np.sin(2.1 * t + ph[0]); a = a0 + arc * s + .5 * np.sin(1.1 * t + ph[1]); P[:, i] = np.stack([src[0] + src[3] * np.cos(a) + w, src[1] + src[3] * .5 * np.sin(a), src[2] + .12 * np.sin(3 * a)])
        if i % sub: continue
        q = P[:, :i + 1]; age = (t - np.arange(i + 1) * dt)[:, None]; hgt = q[2] - src[2]; g = ss(2.5, 13, hgt) + .04; off = lambda v: np.array([0, t * .3, -t * v]).reshape(3, 1, 1)
        V = look(F1, q, 1.15, off(3.)) * AMP[0] * g + look(F2, q, .52, off(6.)) * AMP[1] * g * ss(3, 14, hgt) + look(F3, q, 3.2, off(1.2)) * AMP[2] * ss(1, 10, hgt)
        V[2] = V[2] * .8 + AMP[3] * (1 - .42 * ss(8, 34, hgt)); V[1] -= 4.4 * ss(.5, 5, hgt) * (1 - .55 * ss(14, 30, hgt)); V[0] += .9 * np.sin(.9 * t) * ss(2, 9, hgt); q += V * dt * np.minimum(sub, i - np.arange(i + 1))[:, None]
    return P, (T - np.arange(nt) * dt)
def one(s, T, seed, ns, rate): return sheet(s, T, np.random.default_rng(seed), ns=ns, rate=rate)
def splat(sheets, W, H, M=5_000_000, seed=1):
    f = np.array(CAM['t'], float) - CAM['p']; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); D = np.zeros((4, H * W)); rg = np.random.default_rng(seed)
    for P, age, src, mass in sheets:
        nt, ns = P.shape[1:]; A = [cv2.resize(P[i], (ns * 3, nt * 3), interpolation=cv2.INTER_CUBIC) for i in range(3)]; n = 3000; m = M // n; row = np.sort(rg.random((m, n)).astype('f4'), 1) * 0 + rg.random((m, n)).astype('f4'); e = rg.random((m, n)).astype('f4')
        Q = np.stack([cv2.remap(a, e * (ns * 3 - 1), row * (nt * 3 - 1), cv2.INTER_LINEAR) if a.shape[0] < 32000 else None for a in A]); a = age[0] * (1 - row); d = Q - np.array(CAM['p'], 'f4').reshape(3, 1, 1); z = np.tensordot(f, d, 1); k = CAM['lens'] / 36 * H
        x = W / 2 + np.tensordot(r, d, 1) / z * k; y = H / 2 - np.tensordot(u, d, 1) / z * k; h = Q[2] - src[2]; edge = ss(0, .14, e) * ss(1, .86, e); w = mass * edge * np.exp(-a / 7) * ss(0, .12, a) * (W * H) / M * .028
        page = np.exp(-np.abs(Q[1]) / 9) * ss(38, 12, Q[2]); em = np.exp(-h / 1.5); moon = ss(14, 36, Q[2])
        C = (w, w * (.10 + 1.0 * page + 2.4 * em + .62 * moon), w * (.075 + .60 * page + .75 * em + .58 * moon), w * (.07 + .36 * page + .18 * em + .66 * moon)); x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - x0, y - y0
        for dx, dy, b in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            X, Y = x0 + dx, y0 + dy; ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); i = (Y * W + X)[ok]
            for c in range(4): D[c] += np.bincount(i, (C[c] * b)[ok], minlength=H * W)
    return D.reshape(4, H, W)
def over(plate, D, gain=.62, thick=.5):
    lin = np.where(plate <= .04045, plate / 12.92, ((plate + .055) / 1.055) ** 2.4); d = D[0] * gain; soft = lambda a: a + .35 * gaussian_filter(a, 3) + .25 * gaussian_filter(a, 14); d = soft(d); C = np.stack([soft(D[c] * gain) for c in (3, 2, 1)], -1); a = 1 - np.exp(-d); C = C / np.maximum(d, 1e-6)[..., None] * a[..., None]
    o = lin * (1 - thick * a[..., None]) + C * .62; o = np.where(o <= .0031308, o * 12.92, 1.055 * np.maximum(o, 1e-9) ** (1 / 2.4) - .055); return np.clip(o, 0, 1)
if __name__ == '__main__':
    pl = cv2.imread(sys.argv[1]).astype('f4') / 255; T = float(sys.argv[3]) if len(sys.argv) > 3 else 6.4; H, W = pl.shape[:2]; rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 21); q = .72 if W > 700 else .6
    S = [(-2.1, -.4, 17.5, .40, .9), (-.7, -.5, 17.6, .7, 1.1), (.5, -.4, 17.5, .36, .9), (1.5, -.3, 17.5, .9, .9), (2.4, -.3, 17.5, .5, .7)]
    from multiprocessing import Pool; seeds = rng.integers(0, 1 << 30, len(S))
    with Pool(3) as po: sh = [(*r, s, s[4]) for r, s in zip(po.starmap(one, [(s, T, int(k), int(150 * q), int(170 * q)) for s, k in zip(S, seeds)]), S)]
    D = splat(sh, W, H, 6_000_000 if W > 700 else 3_000_000); print('density', np.percentile(D[0][D[0] > .01], [50, 90, 99]), D[0].max()); cv2.imwrite(sys.argv[2], (over(pl, D, .5) * 255).round().astype('u1'))
