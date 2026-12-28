"""Everything the clip loads, as one tex.js: the café's light (with a window and two strips added to it), its blurred view behind the table, the wood, the logo.
Usage: python prep.py comfy_cafe_2k.hdr   (Poly Haven, CC0)"""
import base64, os, sys
import cv2, numpy as np
D = os.path.dirname(os.path.realpath(__file__)) + '/'; A = os.environ.get('TEX', '/home/user/clip-studio/assets/tex'); b = lambda x: base64.b64encode(x).decode()
a = cv2.imread(sys.argv[1], -1).astype(np.float32); H, W = a.shape[:2]; a /= np.percentile(a, 85)
def view(yaw, pitch, fov, w, h):
    f = .5 * h / np.tan(np.radians(fov / 2)); x, y = np.meshgrid(np.arange(w) - w / 2 + .5, np.arange(h) - h / 2 + .5); d = np.stack([x, -y, np.full_like(x, f)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); p = np.radians(pitch)
    d = np.stack([d[..., 0], d[..., 1] * np.cos(p) + d[..., 2] * np.sin(p), -d[..., 1] * np.sin(p) + d[..., 2] * np.cos(p)], -1); u = (np.arctan2(d[..., 0], d[..., 2]) + np.radians(yaw)) / (2 * np.pi); v = np.arccos(np.clip(d[..., 1], -1, 1)) / np.pi
    return cv2.remap(a, ((u % 1) * W).astype(np.float32), (v * H).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
# behind the table: the brick wall and its lamps, out of focus the way a lens does it (discs, in linear light)
v = view(212, 6, 62, 1100, 1500); k = np.zeros((85, 85), np.float32); cv2.circle(k, (42, 42), 41, 1, -1, cv2.LINE_AA); v = cv2.filter2D(np.minimum(v, 60), -1, k / k.sum(), borderType=cv2.BORDER_REFLECT)
v = v * .155 * np.array([.52, .80, 1.18]); v = v * (2.51 * v + .03) / (v * (2.43 * v + .59) + .14); bg = (np.clip(v, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
# the light on everything: the café turned so that the wall is behind the table, a tall window on the left, a strip on the right, one low behind
e = np.roll(cv2.resize(a, (1024, 512), interpolation=cv2.INTER_AREA), int(1024 * (.25 - .589)), 1) * .55 * np.array([.70, .90, 1.12], np.float32)
def card(az, el, w, h, col, bars=0):  # az: degrees from straight behind the table, + to the right
    x = ((np.arange(1024) + .5) / 1024 - .25) * 360; x = (x - az + 180) % 360 - 180; y = 90 - (np.arange(512) + .5) / 512 * 180 - el; X, Y = np.meshgrid(x, y); m = 1 / (1 + np.exp(-(w / 2 - abs(X)) * 1.6)) / (1 + np.exp(-(h / 2 - abs(Y)) * 1.6))
    if bars: m = m * (1 - np.exp(-(((X + w / 2) % (w / 2)) - 0) ** 2 / 1.2)) * (1 - np.exp(-(((Y + h / 2) % (h / 3))) ** 2 / 1.2))
    e[...] = e * (1 - m[..., None]) + m[..., None] * np.array(col, np.float32)[::-1]
card(-118, 32, 46, 52, (15, 13.2, 11), 1); card(98, 24, 12, 66, (7, 6.6, 6.4)); card(22, 40, 40, 13, (8, 6.6, 5)); card(180, 72, 70, 20, (3.2, 3, 2.8))
env = cv2.imencode('.hdr', e.astype(np.float32))[1].tobytes()
W_ = 'wood_table_001'; w = {k: b(cv2.imencode('.jpg', cv2.resize(cv2.imread(f'{A}/{W_}/{k}.jpg'), (1536, 1536), interpolation=cv2.INTER_AREA), [1, 90])[1].tobytes()) for k in ('diff', 'rough', 'nor')}
J = lambda s: 'data:image/jpeg;base64,' + s
open(D + 'tex.js', 'w').write('window.TEX={env:"' + b(env) + '",bg:"' + J(b(cv2.imencode('.jpg', bg, [1, 93])[1].tobytes())) + '",wood:{' + ','.join(f'{k}:"{J(v)}"' for k, v in w.items()) + '}};window.LOGO="data:image/svg+xml;base64,' + b(open(D + 'img/logo.svg', 'rb').read()) + '";'); print(os.path.getsize(D + 'tex.js'))
