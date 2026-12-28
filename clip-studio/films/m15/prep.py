"""Packs the room's plates for the film page: every lamp group of a station in one file (shared-exponent colour), and the distances. clip-studio/.venv/bin/python -I prep.py ROOMDIR W H"""
import os, sys
import cv2, numpy as np, OpenEXR
d, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); GR = ['room'] + [f's{i}' for i in range(12)] + ['p0', 'p1']; rd = lambda p: next(iter(OpenEXR.File(p).channels().values())).pixels
def e5(c):
    m = np.maximum(c.max(2), 1e-9); e = np.clip(np.floor(np.log2(m)) + 16, 0, 31); s = 2. ** (e - 24); mm = np.floor(m / s + .5); e = np.where(mm >= 512, e + 1, e); s = 2. ** (e - 24); q = np.clip(np.floor(c / s[..., None] + .5), 0, 511).astype(np.uint32); return q[..., 0] | q[..., 1] << 9 | q[..., 2] << 18 | e.astype(np.uint32) << 27
for k in 'abc':
    p = f'{d}/plate-{k}'
    if not os.path.exists(p + '/s11.exr'): continue
    o = open(f'{d}/{k}-{W}.bin', 'wb')
    for g in GR: c = np.maximum(np.nan_to_num(rd(f'{p}/{g}.exr')[..., :3].astype(np.float32)), 0); c = np.minimum(c, 40); c = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA); o.write(e5(c)[::-1].tobytes()); print(k, g, np.round(c.mean((0, 1)), 4), c.max().round(2))
    z = rd(p + '/z.exr'); z = z if z.ndim == 2 else z[..., 0]; o.write(cv2.resize(z.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)[::-1].tobytes()); o.close(); print(k, 'z', z.min(), np.median(z))
