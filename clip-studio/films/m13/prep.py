"""Everything the clip loads, as one tex.js: a plaster surface made even (its own colour taken out, so the scene tints it) and the logo.
Usage: python prep.py   (texture: Poly Haven plastered_wall_04, CC0, fetched by clip-studio/tools/get_tex.py)"""
import base64, os
import cv2, numpy as np
D = os.path.dirname(os.path.realpath(__file__)) + '/'; A = os.environ.get('TEX', '/home/user/clip-studio/assets/tex') + '/plastered_wall_04/'; b = lambda x: base64.b64encode(x).decode()
j = lambda im, q=88: 'data:image/jpeg;base64,' + b(cv2.imencode('.jpg', im, [1, q])[1].tobytes()); rd = lambda k: cv2.resize(cv2.imread(A + k + '.jpg'), (1024, 1024), interpolation=cv2.INTER_AREA)
g = rd('diff').astype(np.float32).mean(2); g = g / cv2.GaussianBlur(np.tile(g, (3, 3)), (0, 0), 160)[1024:2048, 1024:2048]; g = np.clip(205 * (1 + (g - 1) * .9), 0, 255).astype(np.uint8)
open(D + 'tex.js', 'w').write('window.TEX={p:"' + j(g) + '",n:"' + j(rd('nor'), 92) + '",r:"' + j(rd('rough')) + '"};window.LOGO="data:image/svg+xml;base64,' + b(open(D + 'img/logo.svg', 'rb').read()) + '";'); print(os.path.getsize(D + 'tex.js'))
