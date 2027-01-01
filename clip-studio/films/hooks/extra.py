"""What the lens adds before the finish: light shafts that leave the shut lid (slam), the eye's blink at each camera flash (case): .venv/bin/python extra.py slam|case IN OUT [pictures…]"""
import os, sys, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
K, A, B = sys.argv[1:4]; os.makedirs(B, exist_ok=True); L = [f for f in sorted(os.listdir(A)) if f.endswith('.png') and len(f) == 10 and (len(sys.argv) < 5 or str(int(f[1:6])) in sys.argv[4:])]; cv2.setNumThreads(1)
e = lambda t, t0, d: np.exp(-(t - t0) * d) if t >= t0 else 0.
def slam(x, t):
    k = .25 * sum(a * e(t, b, 4) for b, a in ((2.05, .5), (2.55, .8), (3.0, 1.), (3.35, 1.2))) + .35 * np.clip((t - 2.55) / 1.1, 0, 1) if t < 3.75 else .85 * e(t, 3.75, 3.2)
    if k < .01: return x
    h, w = x.shape[:2]; q = cv2.resize(np.clip(x - .42, 0, 2), (w // 2, h // 2), interpolation=cv2.INTER_AREA); q = q.mean(2) * np.clip((np.arange(h // 2) / (h / 2) - .40) / .08, 0, 1)[:, None].astype(np.float32); m = q; s = m.sum()
    if s < 1: return x
    cx = w / 4 * .5 + .5 * (m.sum(0) * np.arange(w // 2)).sum() / s; cy = (m.sum(1) * np.arange(h // 2)).sum() / s - h * .03; r = q
    for z in (1.012, 1.025, 1.05, 1.10, 1.20, 1.38): M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]); r = .5 * r + .5 * cv2.warpAffine(r, M, (w // 2, h // 2))
    return x + cv2.resize(cv2.GaussianBlur(r, (0, 0), 2), (w, h))[..., None] * k * np.array([.66, .70, .95], np.float32)
def case(x, t): k = max(e(t, b, 15) for b in (1.42, 2.52, 4.32)); return x * (1 + .5 * k) + .05 * k
def one(f): t = (int(f[1:6]) - 1) / 60; x = (cv2.imread(f'{A}/{f}').astype(np.float32) / 255) ** 2.2; y = globals()[K](x, t); cv2.imwrite(f'{B}/{f}', (np.clip(y, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8))
with ThreadPoolExecutor(4) as p: list(p.map(one, L))
print(K, len(L), 'pictures')
