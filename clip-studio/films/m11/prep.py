"""«خطوة»: concrete for the desk and the wall (Poly Haven, CC0) → tex.js; the shoe (Materials Variants Shoe, © Shopify, CC BY 4.0) → shoe.js   usage: python films/m11/prep.py MaterialsVariantsShoe.glb diffuseMidnight.jpg"""
import base64, os, sys
import cv2
D = os.path.dirname(os.path.abspath(__file__)) + '/'; W = '/home/user/clip-studio/assets/tex/'; b = lambda x: base64.b64encode(x).decode()
j = lambda i, k, q, n: 'data:image/jpeg;base64,' + b(cv2.imencode('.jpg', cv2.resize(cv2.imread(f'{W}{i}/{k}.jpg'), (n, n), interpolation=cv2.INTER_AREA), [1, q])[1].tobytes())
open(D + 'tex.js', 'w').write('window.TEX=' + repr({'floor': {k: j('concrete_floor_worn_001', k, 90, 1536) for k in ('diff', 'nor', 'rough')}, 'wall': {'diff': j('concrete_wall_008', 'diff', 90, 1536)}}) + ';window.LOGO="data:image/svg+xml;base64,' + b(open(D + 'img/logo.svg', 'rb').read()) + '";')
if len(sys.argv) > 2:  # a fourth colour of our own: the blue coat turned to violet, its stripes to gold
    import numpy as np
    im = cv2.imread(sys.argv[2]); im[596:736, 540:652] = np.median(im[740:764, 540:652].reshape(-1, 3), 0); h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32); blue = (h[..., 1] > 90) & (h[..., 0] > 88) & (h[..., 0] < 125); dark = blue & (h[..., 2] < 92)
    h[..., 0][blue] = 136; h[..., 1][blue] *= .66; h[..., 2][blue] = np.clip(h[..., 2][blue] * 1.02, 0, 255); h[..., 0][dark] = 17; h[..., 1][dark] = 150; h[..., 2][dark] = np.clip(h[..., 2][dark] * 3.0 + 20, 0, 232)
    o = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR); open(D + 'violet.js', 'w').write('window.VIOLET="data:image/jpeg;base64,' + b(cv2.imencode('.jpg', o, [1, 92])[1].tobytes()) + '";')
if len(sys.argv) > 1:  # the maker's own marks come off: the word pressed into the side of the sole, the sign on the heel
    import json, struct
    import numpy as np
    B = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', B[12:16])[0]; g = json.loads(B[20:20 + n]); raw = bytearray(B[20 + n + 8:]); MARKS = [((1708, 728, 1852, 1034), (0, -308)), ((540, 596, 652, 736), None)]
    for im in g['images']:
        v = g['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); a = cv2.imdecode(np.frombuffer(bytes(raw[o:o + v['byteLength']]), np.uint8), 1).astype(np.float32); src = a.copy()
        for (x0, y0, x1, y1), sh in MARKS:
            m = np.zeros(a.shape[:2], np.float32); cv2.rectangle(m, (x0 + 14, y0 + 14), (x1 - 14, y1 - 14), 1, -1); m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
            fill = np.roll(src, (-sh[1], -sh[0]), (0, 1)) if sh else np.broadcast_to(np.median(src[y1:y1 + 24, x0:x1].reshape(-1, 3), 0), src.shape); a = a * (1 - m) + fill * m
        j = cv2.imencode('.jpg', a.clip(0, 255).astype(np.uint8), [1, 93])[1].tobytes(); cv2.imwrite(sys.argv[3] + '/' + im['name'], a[560:1100, 500:1900] if len(sys.argv) > 3 else a) if len(sys.argv) > 3 else 0
        while len(raw) % 4: raw.append(0)
        g['bufferViews'].append({'buffer': 0, 'byteOffset': len(raw), 'byteLength': len(j)}); im['bufferView'] = len(g['bufferViews']) - 1; im['mimeType'] = 'image/jpeg'; raw += j
    while len(raw) % 4: raw.append(0)
    g['buffers'][0]['byteLength'] = len(raw); J = json.dumps(g).encode(); J += b' ' * (-len(J) % 4); G = struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(raw)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(raw), b'BIN\0') + bytes(raw)
    open(D + 'shoe.js', 'w').write('window.SHOE="' + b(G) + '";')
