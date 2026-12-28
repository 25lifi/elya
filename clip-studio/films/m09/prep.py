"""«أي دور؟»: pages (sharp + two lens blurs), products (sharp + one), the brick wall, the paper → films/m09/img.js   usage: python films/m09/prep.py FOLDER_OF_SHOTS"""
import base64, json, os, sys
import cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; S = sys.argv[1] + '/'; W = '/home/user/clip-studio/'; out = {}
def disc(r): n = int(np.ceil(r)) * 2 + 3; y, x = np.mgrid[:n, :n] - n // 2; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype('f4'); return k / k.sum()
def blur(f, s, r): g = cv2.resize(f, (f.shape[1] // s, f.shape[0] // s), interpolation=cv2.INTER_AREA); return cv2.filter2D(g, -1, disc(r / s), borderType=cv2.BORDER_REPLICATE if f.shape[2] == 3 else cv2.BORDER_CONSTANT)
def j(a, q=92): return 'data:image/jpeg;base64,' + base64.b64encode(cv2.imencode('.jpg', (np.clip(a, 0, 1) * 255 + .5).astype('uint8'), [1, q])[1]).decode()
def page(n, p): a = cv2.imread(p)[..., :3]; a = cv2.resize(a[:round(a.shape[1] * 1.8)], (1080, 1944), interpolation=cv2.INTER_AREA); f = (a.astype('f4') / 255) ** 2.2; out[n] = [j(np.clip(x, 0, 1) ** (1 / 2.2), q) for x, q in ((f, 91), (blur(f, 2, 12), 92), (blur(f, 6, 90), 94))]
def cut(n, p, w):
    a = cv2.imread(p, -1); f = a.astype('f4') / 255; f[..., :3] = f[..., :3] ** 2.2 * f[..., 3:]; f = cv2.resize(f, (w, round(a.shape[0] * w / a.shape[1])), interpolation=cv2.INTER_AREA); m = 60; f = cv2.copyMakeBorder(f, m, m, m, m, cv2.BORDER_CONSTANT, value=(0,) * 4)
    out[n] = dict(r=f.shape[0] / f.shape[1], l=[j(np.hstack([np.clip(x[..., :3], 0, 1) ** (1 / 2.2), np.repeat(np.clip(x[..., 3:], 0, 1), 3, 2)]), 92) for x in (f, blur(f, 2, 22))])
for n in ('cafe', 'perfume', 'sweets', 'abaya'): page(n, W + f'films/art/ph/{n}.png')
page('last', S + 'last.png'); cut('cup', R + 'm07/img/cup.png', 900); cut('bottle', R + 'm07/img/bottle.png', 620); cut('choc', R + 'm07/img/choc.png', 800); cut('paper', S + 'paper.png', 900); cut('card', S + 'card.png', 960)
for k in ('diff', 'nor'): out['brick_' + k] = j(cv2.resize(cv2.imread(W + f'assets/tex/red_brick_03/{k}.jpg'), (1400, 1400), interpolation=cv2.INTER_AREA).astype('f4') / 255, 90)
open(R + 'm09/img.js', 'w').write('window.IMG = ' + json.dumps(out) + ';\n'); print(round(os.path.getsize(R + 'm09/img.js') / 1e6, 1), 'MB')
