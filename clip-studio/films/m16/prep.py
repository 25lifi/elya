"""Packs the room for the film page: the lamp groups of each station in one file (shared-exponent colour) with the distances, and the sun's steps as pictures (square root of the light, ÷ 4).
clip-studio/.venv/bin/python -I prep.py ROOMDIR W H"""
import os, sys, glob
import cv2, numpy as np, OpenEXR
d, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); GR = ['room', 'lamp'] + [f's{i}' for i in range(12)]; rd = lambda p: next(iter(OpenEXR.File(p).channels().values())).pixels
def e5(c):
    m = np.maximum(c.max(2), 1e-9); e = np.clip(np.floor(np.log2(m)) + 16, 0, 31); s = 2. ** (e - 24); mm = np.floor(m / s + .5); e = np.where(mm >= 512, e + 1, e); s = 2. ** (e - 24); q = np.clip(np.floor(c / s[..., None] + .5), 0, 511).astype(np.uint32); return q[..., 0] | q[..., 1] << 9 | q[..., 2] << 18 | e.astype(np.uint32) << 27
clean = lambda c, m: np.minimum(np.maximum(np.nan_to_num(c[..., :3].astype(np.float32)), 0), m)
for k in 'abc':
    p = f'{d}/plate-{k}'
    if not os.path.exists(p + '/z.exr') or os.path.exists(f'{d}/{k}-{W}.bin'): continue
    o = open(f'{d}/{k}-{W}.bin', 'wb')
    for g in GR: c = cv2.resize(clean(rd(f'{p}/{g}.exr'), 40), (W, H), interpolation=cv2.INTER_AREA); o.write(e5(c)[::-1].tobytes()); print(k, g, np.round(c.mean((0, 1)), 4), c.max().round(2))
    z = rd(p + '/z.exr'); z = z if z.ndim == 2 else z[..., 0]; o.write(cv2.resize(z.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)[::-1].tobytes()); o.close(); print(k, 'z', z.min(), np.median(z))
os.makedirs(f'{d}/sun-{W}', exist_ok=True); n = 0
for f in sorted(glob.glob(f'{d}/sun/s*.exr')) + sorted(glob.glob(f'{d}/sun-c/s*.exr')):
    q = f'{d}/sun-{W}/' + ('c' if '/sun-c/' in f else '') + os.path.basename(f)[:-4] + '.jpg'
    if os.path.exists(q): continue
    c = clean(rd(f), 4); cv2.imwrite(q, np.round(np.sqrt(c[..., ::-1] / 4) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); n += 1
print('sun', n)
