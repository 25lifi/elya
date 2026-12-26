"""«نبض»: the pages, the four products and a small sheet of pages for the heart → films/m07/img + img.js (data addresses: a page opened from disk may not hand pictures to WebGL)"""
import cv2, numpy as np, base64, os
R = '/home/user/clip-studio/films/'; D = R + 'm07/img/'; W, H = 720, 1296; out = {}
def b64(p): return 'data:image/%s;base64,' % ('png' if p.endswith('png') else 'jpeg') + base64.b64encode(open(p, 'rb').read()).decode()
def page(n, src): a = cv2.imread(src); h = round(a.shape[1] * H / W); a = cv2.resize(a[:h], (W, H), interpolation=cv2.INTER_AREA); cv2.imwrite(D + n + '.jpg', a, [1, 92]); return a
P = ['cafe', 'restaurant', 'perfume', 'sweets', 'abaya', 'flowers', 'italian', 'jewelry', 'salon', 'tech', 'travel', 'estate', 'build']
A = {n: page(n, f'{R}m04/img/{n}.jpg') for n in P}
for n in P[:4]: out[n] = D + n + '.jpg'
# sheet: 4 x 4 small pages
s = np.zeros((4 * 468, 4 * 260, 3), 'uint8')
for i in range(16): s[(i // 4) * 468:(i // 4 + 1) * 468, (i % 4) * 260:(i % 4 + 1) * 260] = cv2.resize(A[P[i % 13]], (260, 468), interpolation=cv2.INTER_AREA)
cv2.imwrite(D + 'sheet.jpg', s, [1, 92]); out['sheet'] = D + 'sheet.jpg'
def cut(n, bgr, a, w):
    y, x = np.where(a > 12); y0, y1, x0, x1 = y.min(), y.max() + 1, x.min(), x.max() + 1; im = np.dstack([bgr, a])[y0:y1, x0:x1]; pm = im.astype('f4'); pm[..., :3] *= pm[..., 3:] / 255; k = w / im.shape[1]
    pm = cv2.resize(pm, (w, round(im.shape[0] * k)), interpolation=cv2.INTER_AREA); pm[..., :3] /= np.maximum(pm[..., 3:] / 255, 1e-3); im = np.clip(pm, 0, 255).astype('uint8'); cv2.imwrite(D + n + '.png', im); out[n] = D + n + '.png'; print(n, im.shape)
b = cv2.imread(R + 'm03/img/burger.png', -1); cut('burger', b[..., :3], b[..., 3], 900)
b = cv2.imread(R + 'm05/img/cut-dune.png', -1); cut('bottle', b[..., :3], b[..., 3], min(620, b.shape[1]))
c = cv2.imread(R + 'm02/img/cup.jpg'); print('cup', c.shape); k = 700 / c.shape[1]; c7 = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); m = np.full(c7.shape[:2], 2, 'uint8'); h, w = m.shape
cx, cy, rx, ry = [int(v * w) for v in (.487, .752, .405, .405)]; m[:] = 0; cv2.ellipse(m, (cx, cy), (rx + 14, ry + 14), 0, 0, 360, 3, -1); cv2.rectangle(m, (int(.80 * w), int(.43 * w)), (int(.995 * w), int(.66 * w)), 3, -1); cv2.ellipse(m, (cx, cy), (rx - 22, ry - 22), 0, 0, 360, 1, -1)
bg, fg = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(c7, m, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK); a = ((m == 1) | (m == 3)).astype('uint8') * 255; a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((7, 7), 'uint8')); n, l, st, _ = cv2.connectedComponentsWithStats(a); a = (l == 1 + st[1:, 4].argmax()).astype('uint8') * 255; a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), 'uint8')), (0, 0), 1.2); cut('cup', c7, a, 660)
q = cv2.imread(R + 'm01/img/bg-sweets.jpg'); print('sweets', q.shape); n = min(q.shape[:2]); q = cv2.resize(q[:n, :n], (760, 760), interpolation=cv2.INTER_AREA); yy, xx = np.mgrid[:760, :760]; r = np.hypot(xx - 379.5, yy - 379.5); a = np.clip(372 - r, 0, 1) * 255; ring = np.exp(-((r - 362) / 7) ** 2)[..., None]; q = q * (1 - .55 * np.clip((r - 250) / 110, 0, 1)[..., None] ** 2) * (1 - ring) + ring * np.array([96, 170, 232]); cut('choc', np.clip(q, 0, 255).astype('uint8'), a.astype('uint8'), 720)
open(R + 'm07/img.js', 'w').write('window.IMG = {' + ',\n'.join(f"{k}: '{b64(v)}'" for k, v in out.items()) + '};\n'); print(round(os.path.getsize(R + 'm07/img.js') / 1e6, 1), 'MB')
