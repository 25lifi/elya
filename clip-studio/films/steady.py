"""Makes the light in a rendered film stand still. Every frame is a real render; its leftover shimmer (different in each frame) is averaged away with its neighbours, each neighbour first
moved to where its pixels are now (dense optical flow), and only where it agrees with the frame itself. No frame is invented and edges are not softened.
  steady(paths) yields the frames, float RGB 0..255, in order."""
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)


def _load(p): return cv2.imread(p, cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32)
def _gray(a): return cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), .8).clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)


def clean(ims, grays, c, sigma=7.0, reach=None):
    """Frame c out of the window `ims`, averaged with the others after moving them on to it."""
    me, h, w = ims[c], *ims[c].shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); tot = me.copy(); W = np.ones((h, w), np.float32); base = cv2.GaussianBlur(me, (0, 0), 1.6)
    for k in range(len(ims)):
        if k == c: continue
        fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST).calc(grays[c], grays[k], None); ot = cv2.remap(ims[k], xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        d = np.abs(cv2.GaussianBlur(ot, (0, 0), 1.6) - base).max(2); q = np.exp(-(d / sigma) ** 2) * np.exp(-(cv2.GaussianBlur(np.abs(ot - me).max(2), (0, 0), 1.0) / (3.2 * sigma)) ** 2) * (.9 if abs(k - c) == 1 else .75); tot += ot * q[..., None]; W += q
    return tot / W[..., None]


def steady(paths, r=2, jobs=4, sigma=7.0):
    n = len(paths); win = {}
    with ThreadPoolExecutor(jobs) as ex:
        def get(i):
            a = _load(paths[i]); return a, _gray(a)
        def one(i, fr): ks = [k for k in range(i - r, i + r + 1) if 0 <= k < n]; return clean([fr[k][0] for k in ks], [fr[k][1] for k in ks], ks.index(i), sigma)
        q = []; nxt = 0; fut = {}
        for i in range(n):
            while nxt < n and nxt <= i + jobs - 1:
                for k in range(max(0, nxt - r), min(n, nxt + r + 1)):
                    if k not in fut: fut[k] = ex.submit(get, k)
                fr = {k: fut[k].result() for k in range(max(0, nxt - r), min(n, nxt + r + 1))}; q.append(ex.submit(one, nxt, fr)); nxt += 1
            yield q.pop(0).result(); [fut.pop(k) for k in list(fut) if k < i - r]


if __name__ == '__main__':      # steady.py <frames folder> <fps> <sound> <out.mp4> <filters> -- <ffmpeg output options>
    import glob, subprocess, sys
    d, fps, wav, out, vf = sys.argv[1:6]; ps = sorted(glob.glob(d + '/f?????.png')); h, w = _load(ps[0]).shape[:2]; rng = np.random.default_rng(1); D = rng.random((h, w, 1), np.float32)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-framerate', fps, '-i', '-', '-i', wav, '-vf', vf, *sys.argv[7:], out], stdin=subprocess.PIPE)
    for i, a in enumerate(steady(ps, sigma=8.0)): p.stdin.write(np.clip(a + np.roll(D, (i * 37 % h, i * 91 % w), (0, 1)), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); sys.exit(p.wait())
