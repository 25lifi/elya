"""Solid icons for the service tiles: drawn as SVG, turned into outlines. python3-with-cv2 icons.py OUT.json   → {name: [{pts, holes}…]} in a box of 1 × 1, y up"""
import sys, json, subprocess, tempfile, os
import cv2, numpy as np
B = 'M12.6 10.9C9.6 8.6 8.7 3.2 12.2 2.1C16.6 .9 18.6 6.2 14 11.2Z'
I = {
 'fan': ''.join(f'<path transform="rotate({a} 12 12)" d="M11.2 11.6C8.2 8.8 8.4 3.0 12 2.2C16.8 1.4 18.4 6.6 13.4 11.4Z"/>' for a in (0, 120, 240)) + '<circle cx="12" cy="12" r="2.3"/>',
 'bulb': '<path d="M12 1.6a7.4 7.4 0 0 0-4.3 13.4c.9.7 1.3 1.4 1.3 2.4h6c0-1 .4-1.7 1.3-2.4A7.4 7.4 0 0 0 12 1.6Z"/><rect x="8.9" y="18.3" width="6.2" height="1.7" rx=".85"/><rect x="9.8" y="20.9" width="4.4" height="1.6" rx=".8"/>',
 'tap': '<path d="M2 8.6h12.2a6.4 6.4 0 0 1 6.4 6.4v1.8h-5V15.4a1.8 1.8 0 0 0-1.8-1.8H2Z"/><path d="M5.2 2.6h8.4a1.2 1.2 0 0 1 0 2.4h-2.9v2.8H8.1V5H5.2a1.2 1.2 0 0 1 0-2.4Z"/><path d="M18.1 18.2c1.3 1.6 1.9 2.4 1.9 3.2a1.9 1.9 0 0 1-3.8 0c0-.8.6-1.6 1.9-3.2Z"/>',
 'fridge': '<path fill-rule="evenodd" d="M7.4 1.8h9.2a2 2 0 0 1 2 2V8.6H5.4V3.8a2 2 0 0 1 2-2ZM8 4.2v2.6h1.5V4.2Z"/><path fill-rule="evenodd" d="M5.4 9.9h13.2v10.3a2 2 0 0 1-2 2H7.4a2 2 0 0 1-2-2ZM8 12v4.4h1.5V12Z"/>',
 'socket': '<path fill-rule="evenodd" d="M5.4 2h13.2A3.4 3.4 0 0 1 22 5.4v13.2a3.4 3.4 0 0 1-3.4 3.4H5.4A3.4 3.4 0 0 1 2 18.6V5.4A3.4 3.4 0 0 1 5.4 2ZM10.8 6v4h2.4V6ZM6 13.4v2.3h4v-2.3ZM14 13.4v2.3h4v-2.3Z"/>',
 'flame': '<path fill-rule="evenodd" d="M12.8 1.6c.5 3.6 6.4 6.2 6.4 12.2A7.3 7.3 0 0 1 12 21.9a7.3 7.3 0 0 1-7.2-8.1c.2-2.6 1.500-4.300 2.900-5.700.2 1.600.9 2.600 1.800 3.100C9.300 7.600 10.500 4 12.800 1.600ZM12.200 13.200c-1.900 1.900-2.900 2.900-2.900 4.500a2.800 2.800 0 0 0 5.600 0c0-1.600-.9-2.700-2.700-4.500Z"/>'}
d = tempfile.mkdtemp(); js = d + '/s.cjs'
open(js, 'w').write("const {chromium}=require('playwright');(async()=>{const I=" + json.dumps(I) + ";const b=await chromium.launch(),p=await b.newPage({viewport:{width:1200,height:1200}});for(const n in I){await p.setContent(`<style>*{margin:0}body{background:#fff}svg{display:block}</style><svg width=1200 height=1200 viewBox='0 0 24 24'>${I[n]}</svg>`);await p.screenshot({path:'" + d + "/'+n+'.png'})}await b.close()})()"); subprocess.run(['node', js], check=True)
o = {}
for n in I:
    g = 255 - cv2.imread(f'{d}/{n}.png', 0); g = cv2.GaussianBlur(g, (0, 0), 2); c, h = cv2.findContours((g > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); L = []; m = {}
    def P(q): q = q[:, 0].astype(float); k = 9; q = np.stack([np.convolve(np.r_[q[-k:, i], q[:, i], q[:k, i]], np.hanning(k + 2)[1:-1] / np.hanning(k + 2)[1:-1].sum(), 'same')[k:-k] for i in (0, 1)], 1)[::5]; return [[round(x / 1200 - .5, 5), round(.5 - y / 1200, 5)] for x, y in q]
    for i, q in enumerate(c):
        if h[0][i][3] < 0 and len(q) > 40: m[i] = len(L); L.append(dict(pts=P(q), holes=[]))
    for i, q in enumerate(c):
        if h[0][i][3] >= 0 and len(q) > 40: L[m[h[0][i][3]]]['holes'].append(P(q))
    o[n] = L; print(n, len(L), [len(s['holes']) for s in L])
json.dump(o, open(sys.argv[1], 'w')); subprocess.run(['rm', '-r', d])
s = np.full((300, 1800), 255, np.uint8)
for k, n in enumerate(o):
    for q in o[n]: cv2.fillPoly(s, [np.int32([[k * 300 + 150 + x * 270, 150 - y * 270] for x, y in l]) for l in [q['pts'], *q['holes']]], 40)
cv2.imwrite(sys.argv[1].replace('.json', '.png'), s)
