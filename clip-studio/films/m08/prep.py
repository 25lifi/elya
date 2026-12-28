"""«أوضح؟»: every picture as a focus stack (sharp + four real lens blurs: round discs, in linear light, so bright points open into circles) → films/m08/img.js
Each level is one JPEG twice as wide: colour (times its cover) on the left, cover on the right. usage: python films/m08/prep.py FOLDER_OF_SHOTS (from shoot.cjs)"""
import base64, os, sys
import cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; S = sys.argv[1] + '/'; PAD = 150; out = {}
LV = [(1, 0), (2, 8), (3, 22), (6, 52), (8, 115)]                        # (made smaller by, radius in px of the full size)
def disc(r): n = int(np.ceil(r)) * 2 + 3; y, x = np.mgrid[:n, :n] - n // 2; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype('f4'); return k / k.sum()
def stack(name, im, w, crop=None, boost=1.2, q=90):
    if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, 'uint8')])
    if crop: im = im[crop[0]:crop[1]]
    k = w / im.shape[1]; f = im.astype('f4') / 255; f[..., :3] = f[..., :3] ** 2.2 * f[..., 3:]; f = cv2.resize(f, (w, round(im.shape[0] * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); f = cv2.copyMakeBorder(np.clip(f, 0, 1), PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); h, W = f.shape[:2]; L = []
    for s, r in LV:
        g = f if s == 1 else cv2.resize(f, (W // s, h // s), interpolation=cv2.INTER_AREA)
        if r: c = g[..., :3]; m = c.max(2, keepdims=True); g = np.dstack([c * (1 + boost * np.clip((m - .55) / .45, 0, 1) ** 2), g[..., 3:]]).astype('f4'); g = cv2.filter2D(g, -1, disc(r / s), borderType=cv2.BORDER_CONSTANT)
        a = np.clip(g[..., 3:], 0, 1); c = np.clip(g[..., :3], 0, 1) ** (1 / 2.2); j = np.hstack([c, np.repeat(a, 3, 2)]); L.append('data:image/jpeg;base64,' + base64.b64encode(cv2.imencode('.jpg', (j * 255 + .5).astype('uint8'), [1, q if s == 1 else 93, 13, 444 if False else 0][:2])[1]).decode())
    out[name] = dict(w=w, h=h - 2 * PAD, pad=PAD, l=L); print(name, W, h, round(sum(map(len, L)) / 1e6, 2), 'MB')
rd = lambda p: cv2.imread(p, -1)
stack('chart', rd(S + 'chart.png'), 1000, boost=.25); stack('logo', rd(S + 'logo.png'), 1000, boost=.6, q=95)
for n in ('salon', 'build', 'travel'): stack(n, rd(S + n + '.png')[..., :3], 1080, (0, 2300), boost=.7)
stack('restaurant', cv2.imread(R + 'm04/img/restaurant.jpg'), 1080, boost=1.6); stack('tpl', cv2.imread(R + 'm04/img/tpl.jpg'), 1080, boost=.2)
stack('burger', rd(R + 'm03/img/burger.png'), 1240, boost=1.6, q=93)
import json; open(R + 'm08/img.js', 'w').write('window.IMG = ' + json.dumps(out) + ';\n'); print(round(os.path.getsize(R + 'm08/img.js') / 1e6, 1), 'MB')
