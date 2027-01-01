"""The fogged glass of «محد يشوفني» as page pictures: a finger writes from the inside, drops run, a hand wipes it all. Needs media/ui (ui.cjs) and media/ui/fruit-cut.png (the fruit, drawn by open3.py --film cut).
.venv/bin/python fog.py [k,k,…] → media/fogseq/sNNNN.jpg (two numbers a picture, 30 a second) + media/ui/fog.json (the light it gives)"""
import os, sys, json, cv2, numpy as np
from scipy.ndimage import label, gaussian_filter
import subprocess
def skeletonize(m):      # scikit-image lives in the 3D environment
    a, b = '/tmp/_sk_in.npy', '/tmp/_sk_out.npy'; np.save(a, m); subprocess.run(['/home/user/clip-studio/.venv3d/bin/python', '-c', f'import numpy as np;from skimage.morphology import skeletonize as s;np.save({b!r},s(np.load({a!r})))'], check=True); return np.load(b)
H_ = os.path.dirname(os.path.abspath(__file__)); U = H_ + '/media/ui/'; O = H_ + '/media/fogseq/'; os.makedirs(O, exist_ok=True); w, h = 1600, 1000; N = 195; rng = np.random.default_rng(4); cv2.setNumThreads(4)
T = json.load(open(H_ + '/media/t-fog.json'))
def strokes(f):
    """The word's middle lines in the order a finger draws them: (when 0..1, where) along every joined piece from the right, its dots afterwards."""
    a = cv2.imread(f, 0) < 128; lab, n = label(a, np.ones((3, 3))); SK = skeletonize(a); P = []
    for i in range(1, n + 1):
        m = lab == i; ys, xs = np.nonzero(m); sk = SK & m; y, x = np.nonzero(sk); dot = len(xs) < 4200; P.append([xs.max(), dot, np.stack([x, y], 1), xs.min()])
    big = sorted([p for p in P if not p[1]], key=lambda p: -p[0]); small = [p for p in P if p[1]]; seq = []
    for b in big: seq.append(b); mine = sorted([s for s in small if s[3] >= b[3] - 30 and s not in seq and not any(s is q for q in seq)], key=lambda p: -p[0]); seq += mine
    seq += [s for s in small if not any(s is q for q in seq)]; out = []; c = 0.
    for p in seq:
        q = p[2]; s = np.argmax(q[:, 0] - .3 * q[:, 1]); d = np.full(len(q), 1e9); d[s] = 0; idx = {tuple(k): i for i, k in enumerate(q)}; todo = [s]      # distance along the line from its right end
        while todo:
            nx = []
            for i in todo:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        j = idx.get((q[i, 0] + dx, q[i, 1] + dy))
                        if j is not None and d[j] > d[i] + np.hypot(dx, dy) + 1e-6: d[j] = d[i] + np.hypot(dx, dy); nx.append(j)
            todo = nx
        d[d > 1e8] = d[d < 1e8].max(); L = max(d.max(), 30.); out.append((q, c + d, L)); c += L + 46.      # lifting the finger takes time
    return [(q, d / c) for q, d, _ in out]
def noise(s, seed): g = np.random.default_rng(seed).standard_normal((h, w)); g = gaussian_filter(g, s); return (g / g.std()).astype(np.float32)
page = cv2.imread(U + 'fruit.png').astype(np.float32); cut = cv2.imread(U + 'fruit-cut.png', -1).astype(np.float32) if os.path.exists(U + 'fruit-cut.png') else None; bare = page.copy()
if cut is not None: a = cut[..., 3:] / 255; sh = cv2.GaussianBlur(np.roll(a[..., 0], 34, 0), (0, 0), 30)[..., None]; page = page * (1 - .42 * sh); page = page * (1 - a) + cut[..., :3] * a
page /= 255; bare /= 255; bl = cv2.GaussianBlur(page, (0, 0), 42); low = noise(70, 1); mid = noise(16, 2); fine = noise(1.1, 3); grain = noise(2.4, 5)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); edge = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / 120; edge = np.clip(edge, 0, 1)
cold = np.array([.50, .40, .32], np.float32)      # b, g, r
fog0 = (.52 * cold + .27 * bl * np.array([.98, .80, .72], np.float32)) * (1 + .05 * low + .010 * mid + .010 * grain + .030 * fine + .10 * np.clip(fine - 1.9, 0, 2))[..., None]; fog0 = np.clip(fog0, 0, 1)
rr = np.hypot((xx - 800) / 1000, (yy - 520) / 800)[..., None]; C3 = [np.array(c, np.float32)[::-1] / 255 for c in ((255, 243, 230), (255, 217, 189), (240, 164, 131))]; plain = np.where(rr < .52, C3[0] + (C3[1] - C3[0]) * rr / .52, C3[1] + (C3[2] - C3[1]) * np.clip((rr - .52) / .48, 0, 1)); glow = .30 * cv2.GaussianBlur(page, (0, 0), 16) + .70 * plain; glow = glow * np.array([.74, .96, 1.14], np.float32)      # a wet line is no window: it lets the light through, not the picture
W1, W2 = strokes(U + 'w1.png'), strokes(U + 'w2.png'); warp = noise(60, 8) * 5, noise(60, 9) * 5; thick = np.clip(noise(26, 21), -1.3, 1.3); R = 13
def put(wet, S, u0, u1):
    for q, d in S:
        for (x, y) in q[(d >= u0) & (d < u1)][::2]: cv2.circle(wet, (int(x + warp[0][y, x]), int(y + warp[1][y, x])), int(round(R + 2.6 * thick[y, x])), 1., -1, cv2.LINE_AA)
# drops that run from the lowest points of the letters
ends = []
for S, a, b in ((W1, T['w1'], T['w1e']), (W2, T['w2'], T['w2e'])):
    for q, d in S:
        if len(q) < 46 or q[:, 1].max() < 260: continue      # a dot stays a dot
        k = np.argmax(q[:, 1]); ends.append((q[k, 0] + rng.normal(0, 4), q[k, 1] + 14, a + (b - a) * d[k] + .15 + .5 * rng.random(), rng.uniform(30, 420) if rng.random() < .55 else 1., rng.uniform(.6, 1.3), rng.uniform(3., 4.6)))
    for _ in range(3 if S is W2 else 0): q, d = max(S, key=lambda z: len(z[0]) * rng.uniform(.6, 1)); k = rng.choice(np.nonzero(q[:, 1] > np.percentile(q[:, 1], 80))[0]); ends.append((q[k, 0], q[k, 1] + 10, a + (b - a) * d[k] + .1 + .5 * rng.random(), rng.uniform(60, 330), rng.uniform(.7, 1.3), rng.uniform(4, 6.5)))
ends = [e if e[1] > 520 else (*e[:3], min(e[3], 96), *e[4:]) for e in ends]      # the first line's drops stop above the second line
def fall(t, e): x, y, t0, L, D, r = e; u = np.clip((t - t0) / (D * 1.6), 0, 1); u = u + .05 * np.sin(u * 19); return y + L * np.clip(u, 0, 1) ** 1.25 if t > t0 else None
beads = [(rng.uniform(0, w), rng.uniform(0, h), 1.2 + 3.6 * rng.random() ** 3) for _ in range(620)]      # what a hand leaves behind
wipe = np.array([(1700, 120), (1180, 250), (420, 210), (-60, 330), (120, 520), (900, 470), (1660, 560), (1540, 790), (760, 730), (-120, 900)], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(wipe, axis=0).T))]; WP = np.stack([np.interp(np.linspace(0, s[-1], 700), s, wipe[:, i]) for i in (0, 1)], 1); WP = np.stack([gaussian_filter(WP[:, i], 22) for i in (0, 1)], 1)
only = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else range(N); light = []; wet = np.zeros((h, w), np.float32); swept = np.zeros((h, w), np.float32); tl = -1.
for k in range(N):
    t = k / 30 + 1 / 60
    for S, a, b in ((W1, T['w1'], T['w1e']), (W2, T['w2'], T['w2e'])):
        u = lambda x: np.clip((x - a) / (b - a), -1e-6, 1.001)
        if t > a and tl < b: put(wet, S, u(tl) if tl > a else -1, u(t))
    hb = np.zeros((h, w), np.float32); heads = []
    for e in ends:
        y = fall(t, e)
        if y is None: continue
        x = e[0] + 3 * np.sin(y / 37); cv2.line(wet, (int(e[0]), int(e[1] - 10)), (int(x), int(y)), 1., int(e[5] * 1.9), cv2.LINE_AA); heads.append((x, y, e[5]))
    u0, u1 = [np.clip((x - T['wipe']) / (T['wiped'] - T['wipe']), 0, 1) for x in (tl, t)]; f = lambda u: u * u * (3 - 2 * u)
    if u1 > 0:
        for p in WP[int(f(u0) * 699):int(f(u1) * 699) + 1]: cv2.circle(swept, (int(p[0]), int(p[1])), 158, 1., -1, cv2.LINE_AA)
    tl = t
    if k not in only and only is not range(N) and len(sys.argv) > 1: continue
    sw = cv2.GaussianBlur(swept, (0, 0), 7); streak = np.clip(gaussian_filter(np.random.default_rng(12).standard_normal((h, w)), (1.2, 90)) * 9, -1, 1).astype(np.float32); sw = np.clip(sw * (1.06 + .10 * streak), 0, 1); c = cv2.GaussianBlur(wet, (0, 0), 4.2); c = np.clip((c - .20 - .025 * fine - .045 * grain) / .50, 0, 1); dry = np.clip((t - T['wiped']) / .9, 0, 1); c = c.astype(np.float32); C = np.clip(np.maximum(c, sw), 0, 1); C = C * np.clip(1 - (.05 + .06 * np.clip(grain + .9 * mid, -1, 2)) * (1 - sw), 0, 1); C = np.maximum(C, dry * (1 - .55 * (1 - edge)))
    # water: a thin bulge at the strokes' edges, round drops
    Hm = (cv2.GaussianBlur(c, (0, 0), 5) * (1 - cv2.GaussianBlur(c, (0, 0), 5)) * 4) * (1 - sw) * (.05 + .16 * np.clip(.4 + .6 * mid, 0, 1.4))
    for x, y, r in heads: cv2.ellipse(hb, (int(x), int(y)), (int(r * 1.15), int(r * 1.6)), 0, 0, 360, 1., -1, cv2.LINE_AA)
    bd = np.zeros((h, w), np.float32)
    if u1 > 0:
        for x, y, r in beads:
            if swept[min(h - 1, int(y)), min(w - 1, int(x))] > .5: cv2.circle(bd, (int(x), int(y)), int(round(r)), 1., -1, cv2.LINE_AA)
        bd *= 1 - .75 * dry
    dr = cv2.GaussianBlur(np.maximum(hb * (1 - sw), bd), (0, 0), 2.0); Hm = (Hm + 1.15 * dr).astype(np.float32); gx, gy = cv2.Sobel(Hm, cv2.CV_32F, 1, 0, ksize=3) / 4, cv2.Sobel(Hm, cv2.CV_32F, 0, 1, ksize=3) / 4
    v = np.float32(np.clip((t - T['out'] - .13) / .17, 0, 1)); src = page * (1 - v) + bare * v      # the picture of the fruit stays until the real one has pushed through it
    see = cv2.remap(src, xx - 95 * gx, yy - 95 * gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); spec = np.clip(-(gx * .5 + gy * .85) * 9 - .25, 0, 1) ** 2; dark = np.clip((gx * .5 + gy * .85) * 3.2, 0, .5)
    C = C.astype(np.float32); m_ = np.clip(sw + dry, 0, 1)[..., None]; see = see * m_ + glow * (1 - m_); x = fog0 * (1 - C[..., None]) + see * (1.04 * C[..., None]); x = x * (1 - dark[..., None] * (1 - .3 * C[..., None])) + spec[..., None] * np.array([.80, .84, .86], np.float32) * .55; x = np.clip(x, 0, 1)
    light.append([k, *[float(v) for v in (x[::8, ::8, ::-1] ** 2.2).mean((0, 1))]])
    f_ = lambda n: f'{O}s{n:04d}.jpg'; cv2.imwrite(f_(2 * k + 1), (x * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite(f_(2 * k + 2), (x * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
if len(sys.argv) < 2: json.dump([l[1:] for l in light], open(U + 'fog.json', 'w'))
print(len(light), 'pages')
