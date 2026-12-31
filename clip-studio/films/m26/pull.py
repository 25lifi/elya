"""The old page is a sheet of thin cloth on the glass: a tug at its lower edge, it slides down off the screen, gathers into pleats and goes out over the keys, past us.
Drawn by hand, not simulated: every row of the page travels along one path (down the glass, round its foot, up over the keys, out), and what it loses in width it gains in folds.
Centimetres, in the laptop's own space (its root). python pull.py OUT.npz [NX]   → v (frames at 60, points, 3), g (how much each point is still lit by the screen), f, uv"""
import sys, math, numpy as np
from film_t import T
W = 32.; H = W * .66; TH = W * .022; OPEN = math.radians(104.); sw = W * .955; sh = sw / 1.6
ss = lambda x, a=0., b=1.: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
def lid(x, y, z):      # a point of the lid (y from the hinge, z out of the glass) in the root's space
    c, s = math.cos(-OPEN), math.sin(-OPEN); return x, H / 2 + y * c - z * s, TH * 1.12 + y * s + z * c
_, y0, z0 = lid(0, -(H / 2 - sh / 2 + sh - 0) + 0 * H, -.06)
# the glass, from its top edge to its foot, then the way out: (y, z) of the middle of the cloth
top = np.array(lid(0, -(H / 2 + sh / 2), -.06)[1:]); foot = np.array(lid(0, -(H / 2 - sh / 2), -.06)[1:]); dn = (foot - top) / np.linalg.norm(foot - top)
bez = [foot, foot + dn * 1.2, foot + np.array([-5.5, 1.0]), foot + np.array([-15., 9.0]), foot + np.array([-34., 15.5]), foot + np.array([-66., 13.])]
def path():
    k = np.linspace(0, 1, 900)[:, None]; n = len(bez) - 1; p = sum(math.comb(n, i) * (1 - k) ** (n - i) * k ** i * b for i, b in enumerate(bez)); q = np.concatenate([np.linspace(top - dn * 2, foot, 400)[:-1], p]); a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]) - 2; return a, q
A, Q = path(); SIDE = lambda a: -2.5 * ss(a, sh, sh + 52) ** 1.2
def frame(t, X, Y):
    """X −1…1 across, Y 0 (top) … 1 (foot)."""
    u = t - T['pull']; tug = .55 * ss(u, 0, .10) - .25 * ss(u, .12, .24); p = tug + 84. * np.clip((u - .20) / .98, 0, 1.4) ** 1.95; hx = .16
    d = np.abs(X - hx); lag = (1 - np.exp(-d * 1.5)) * (1.9 * ss(u, .0, .22) + 4.2 * ss(u, .22, .62)) * (.35 + .65 * Y)      # the corners come after the hand
    a = Y * sh + np.maximum(p - lag, 0) * (1 - 0 * Y); off = np.maximum(a - sh, 0)
    ahead = p + sh - a                                              # how far behind the hand this row is
    q = 1 - (1 - .40) * np.exp(-np.maximum(ahead, 0) / 15.) * ss(p, 1.5, 16) - .20 * ss(off, 0, 14) - .05 * ss(a, sh - 7, sh) * ss(p, .5, 6); q = np.clip(q, .24, 1)
    y = np.interp(a, A, Q[:, 0]); z = np.interp(a, A, Q[:, 1]); e = .25; ty = np.interp(a + e, A, Q[:, 0]) - np.interp(a - e, A, Q[:, 0]); tz = np.interp(a + e, A, Q[:, 1]) - np.interp(a - e, A, Q[:, 1]); l = np.hypot(ty, tz) + 1e-6; ty, tz = ty / l, tz / l; ny, nz = tz, -ty; s = np.sign(-ny); s[s == 0] = 1; ny, nz = ny * s, nz * s
    N = 8.5; warp = X + .10 * np.sin(X * 4.1 + 1.3) + .05 * np.sin(X * 9.3 - .4) + .035 * np.sin(Y * 5 + X * 2 - u * 6); L = sw * q / N; am = L / math.pi * np.sqrt(np.clip(1 / q ** 1.1 - 1, 0, None)); am = np.minimum(am, 2.0) * (.75 + .35 * np.sin(X * 7.7 + 2)); ph = math.pi * N * warp
    fold = am * np.sin(ph); roll = -.22 * am * np.sin(2 * ph)        # the folds lean over a little, like thin cloth
    fl = ss(off, 3, 22); flap = (1.25 * np.sin(a * .20 - u * 17 + X * 1.4) + .55 * np.sin(a * .43 - u * 26 - X * 2.6)) * fl * (.55 + .6 * (1 - Y))
    glass = 1 - ss(off, -2.5, 1.5); wr = .16 * glass * ss(p, .3, 5) * np.maximum(np.sin((X - hx) * 21 / (.35 + 1.3 * (1 - Y)) + 1.2 * np.sin(Y * 4)), -.2) * np.exp(-(1 - Y) * 1.2)      # creases that run to the hand
    out = fold + am * (1.04 - .9 * ss(off, 12, 34)) + flap + np.abs(wr) + .02; cx = SIDE(a) + hx * sw / 2 * (1 - q); x = X * sw / 2 * q + roll + cx + .9 * fl * np.sin(a * .11 - u * 9)
    g = 1 - ss(off, -1.0, 7.0); return np.stack([x, y + ny * out, z + nz * out], -1), g, p
if __name__ == '__main__':
    NX = int(sys.argv[2]) if len(sys.argv) > 2 else 260; NY = round(NX * .62); X, Y = np.meshgrid(np.linspace(-1, 1, NX), np.linspace(0, 1, NY)); X, Y = X.ravel(), Y.ravel(); i = np.arange(NX * NY).reshape(NY, NX); F = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
    n0 = int(round(T['pull'] * 60)); V, G = [], []
    for k in range(84): v, g, p = frame(T['pull'] + k / 60, X, Y); V.append(v); G.append(g)
    V = np.array(V, np.float32); print('frames', len(V), 'the last row is', V[-1, :, 1].max().round(1), 'the page has left the glass at', next((k / 60 for k in range(84) if (V[k, :NX, 1].max() < foot[0] - 1)), None)); np.savez_compressed(sys.argv[1], v=V, g=np.array(G, np.float32), f=F, uv=np.stack([(X + 1) / 2, 1 - Y], -1).astype(np.float32), n0=n0)
