"""Writes the «اسمك يصير مدينة» shot (brands/elya/shots/e-city.json) and its briefs (briefs/elya/elya-city[-preview].json) from one
timeline, so the camera, the letters, the blocks, the text and every sound agree.

    0.0   night; the camera skims the gold roofs of a strange city, right to left, canyons of lit windows dropping away beneath it
    2.3   it climbs, swings out and looks down: the city is a word, «موقعك» (slam: «موقعك… عنوانك.»)
    5.0   the letters sink into the mirror floor one by one; a page's floor plan lights up where they stood
    6.15  each block of the page is outlined in gold and rises as a building, its roof showing its part of the page («حجر حجر»)
    7.95  the page's button rises highest, in gold; the camera dives down to it; it is pressed (10.0), a ring of light runs out → flash → logo

    python3 tools/city_shot.py
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'brands', 'elya', 'art', 'city')
FPS, DUR = 30, 10.6
WORD_W = 12.0
W = json.load(open(os.path.join(ART, 'word.json'))); KW = WORD_W / W['w']
X = lambda x: (x - W['w'] / 2) * KW; Y = lambda y: (y - W['h'] / 2) * KW
SHAPES = [{'pts': [(X(x), Y(y)) for x, y in s['pts']], 'holes': [[(X(x), Y(y)) for x, y in h] for h in s['holes']]} for s in W['shapes']]
AREA = lambda c: abs(0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])))
# heights: the big joined shapes stand 2.2, the dots of the ق taller, the ك's small stroke lower
SPAN = lambda s: max(p[0] for p in s['pts']) - min(p[0] for p in s['pts'])
HEIGHT = [2.2 if SPAN(s) > 3.0 else (2.7 if SPAN(s) < 0.6 else 1.5) for s in SHAPES]
ORDER = sorted(range(len(SHAPES)), key=lambda i: -max(p[0] for p in SHAPES[i]['pts']))     # right to left, the way it reads
DRAW = {i: [round(3.35 + 0.12 * r, 2), round(3.35 + 0.12 * r + 0.6, 2)] for r, i in enumerate(ORDER)}      # the roofs' gold outlines written on, right to left
SINK = {i: [round(5.0 + 0.16 * r, 2), round(5.0 + 0.16 * r + 0.5, 2)] for r, i in enumerate(ORDER)}
PLAN = [5.5, 6.2]
BLOCKS = [('nav', 0.22, 0, [6.15, 6.4], [6.35, 6.75]), ('hero', 0.85, 22, [6.35, 6.6], [6.55, 7.0]), ('title', 0.4, 22, [6.6, 6.85], [6.8, 7.2]),
          ('c1', 0.55, 18, [6.85, 7.05], [7.0, 7.4]), ('c2', 0.7, 18, [7.0, 7.2], [7.15, 7.55]), ('c3', 0.62, 18, [7.15, 7.35], [7.3, 7.7]),
          ('c4', 0.78, 18, [7.3, 7.5], [7.45, 7.85]), ('btn', 1.6, 29, [7.7, 8.0], [7.95, 8.6])]
PRESS = 10.0
K = 0.012                                   # m per css px of the page (450 × 975 → 5.4 × 11.7)
BOX = json.load(open(os.path.join(ART, 'boxes.json')))['boxes']
bx, by, bw, bh = BOX['btn']; BTN = ((bx + bw / 2 - 225) * K, (487.5 - (by + bh / 2)) * K)

# the camera: (t, position, target, lens), joined by a spline whose knots are the times
KEYS = [(0.0, (4.4, -2.6, 0.35), (3.4, 0.0, 1.9), 18), (0.7, (3.7, -2.25, 2.05), (2.3, 0.4, 2.95), 19), (1.35, (2.4, -0.9, 3.1), (-1.0, 0.0, 2.2), 20),
        (2.3, (-3.6, -0.5, 3.05), (-7.6, 0.0, 1.85), 21), (3.1, (-8.0, -4.8, 6.4), (-2.0, 0.0, 0.8), 22), (3.9, (-0.6, -9.4, 12.4), (0.0, 0.2, 0.4), 23),
        (4.9, (0.0, -9.8, 12.8), (0.0, 0.4, 0.3), 23), (6.1, (0.0, -6.4, 12.6), (0.0, 0.2, 0.0), 27), (7.0, (0.0, -7.6, 11.2), (0.0, -0.2, 0.0), 30), (8.6, (0.6, -8.6, 9.6), (0.0, -0.8, 0.3), 30),
        (9.5, (1.0, -10.4, 4.7), (BTN[0], BTN[1] + 0.6, 0.9), 30), (10.3, (0.8, -10.0, 4.1), (BTN[0], BTN[1] + 0.2, 1.0), 32), (10.6, (0.7, -9.8, 3.9), (BTN[0], BTN[1] + 0.2, 1.0), 32)]


def cr(ts, ps, t):
    """Catmull-Rom through values ps at knots ts (non-uniform), evaluated at t."""
    k = max(i for i in range(len(ts) - 1) if ts[i] <= t) if t < ts[-1] else len(ts) - 2
    t0, t1 = ts[k], ts[k + 1]; p0, p1 = ps[k], ps[k + 1]
    m0 = [(b - a) / (t1 - ts[k - 1]) * (t1 - t0) for a, b in zip(ps[k - 1], p1)] if k > 0 else [b - a for a, b in zip(p0, p1)]
    m1 = [(b - a) / (ts[k + 2] - t0) * (t1 - t0) for a, b in zip(p0, ps[k + 2])] if k + 2 < len(ts) else [0.0] * len(p0)
    u = (t - t0) / (t1 - t0); h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return [h00 * a + h10 * c + h01 * b + h11 * d for a, b, c, d in zip(p0, p1, m0, m1)]


TS = [k[0] for k in KEYS]
def pose(t): return cr(TS, [k[1] for k in KEYS], t), cr(TS, [k[2] for k in KEYS], t), cr(TS, [[k[3]] for k in KEYS], t)[0]


def inside(p, c):
    r = False
    for a, b in zip(c, c[1:] + c[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: r = not r
    return r


def over(p):
    """The shape the point stands over (index), or None."""
    for i, s in enumerate(SHAPES):
        if inside(p, s['pts']) and not any(inside(p, h) for h in s['holes']): return i
    return None


cam, foc, edges, prev = [], [], [], None
for f in range(round(DUR * FPS) + 1):
    t = f / FPS; p, tg, lens = pose(t); v = [a - b for a, b in zip(p, tg)]; d = math.sqrt(sum(x * x for x in v))
    cam.append([round(t, 4), round(math.degrees(math.atan2(v[0], -v[1])), 3), round(math.degrees(math.asin(v[2] / d)), 3), round(d, 4)] + [round(x, 4) for x in tg] + [round(lens, 2)])
    fp = tg if t > 3.4 else [p[0] + (tg[0] - p[0]) * 0.55, p[1] + (tg[1] - p[1]) * 0.55, p[2] + (tg[2] - p[2]) * 0.55]
    foc.append([round(t, 4)] + [round(x, 4) for x in fp])
    if t < 3.0:
        o = over(p[:2])
        if o is not None and p[2] < HEIGHT[o] + 0.12: print(f'!! camera inside letter {o} at {t:.2f}s (z {p[2]:.2f})')
        if prev is not None and (o is None) != (prev is None) and o is None: edges.append(round(t, 2))     # leaves a roof: the canyon opens beneath
        prev = o if f else o
    for name, h, _, _, rise in BLOCKS:      # the dive must stay clear of the blocks
        x0, y0, w0, h0 = BOX[name]; cx, cy = (x0 + w0 / 2 - 225) * K, (487.5 - (y0 + h0 / 2)) * K
        if t >= rise[1] and abs(p[0] - cx) < w0 * K / 2 + 0.1 and abs(p[1] - cy) < h0 * K / 2 + 0.1 and p[2] < h + 0.15: print(f'!! camera inside block {name} at {t:.2f}s')
dots = [i for i in range(len(SHAPES)) if HEIGHT[i] == 2.7]
dot_t = []
for i in dots:      # when the camera passes beside each dot tower
    cx = sum(q[0] for q in SHAPES[i]['pts']) / len(SHAPES[i]['pts']); f = next((f for f in range(1, round(3.0 * FPS)) if pose((f - 1) / FPS)[0][0] > cx >= pose(f / FPS)[0][0]), None)
    if f: dot_t.append(round(f / FPS, 2))

letters = [{"h": HEIGHT[i], "sink": SINK[i]} for i in range(len(SHAPES))]
blocks = [{"name": n, "h": h, "r": r, "draw": dr, "rise": ri} | ({"gold": True, "press": PRESS, "press_d": 0.32} if n == 'btn' else {}) for n, h, r, dr, ri in BLOCKS]
shot = {"kit": "city", "fps": FPS, "dur": DUR, "w": 1080, "h": 1920, "scale": 100, "samples": 14, "noise": 0.05, "format": "png", "opaque": True,
        "world": 0.05, "bounces": 6, "diffuse": 2, "glossy": 4, "transparent": 8, "denoise": "HIGH", "preview_fps": 15, "preview_samples": 5,
        "backdrop": {"center": "#2a0f3e", "edge": "#030108", "dir": [0, 1, 0.12], "from": -0.25, "power": 1.0, "glossy": True},
        "look": {"mint": "#e8c58c", "blue": "#a76ddd", "navy": "#14041c", "gold": "#e8c58c", "violet": "#a76ddd"},
        "art": ART, "word_w": WORD_W, "letters": letters, "page_k": K, "plan": PLAN, "blocks": blocks,
        "ring": {"at": PRESS, "r": 10.0, "dur": 1.0, "peak": 5.0}, "skyline": {"n": 70, "r0": 17.0, "r1": 48.0, "seed": 7, "city": {"lit_from": 0.93, "violet_from": 0.98, "win_power": 1.0, "line_power": 0.0}},
        "city": {"floor_h": 0.1, "line_w": 0.006, "win_w": 0.085, "mortar": 0.028, "lit_from": 0.8, "violet_from": 0.95, "win_power": 1.0, "line_power": 0.9, "roof": "#7a5a32", "roof_rough": 0.2, "roof_glow": 0.035, "roof_glow_keys": [[0, 0.035], [3.4, 0.035], [4.15, 0.42], [5.0, 0.3]]}, "key": 70.0, "rim_light": 90.0, "moon": 0.12,
        "cam": {"keys": cam, "ease": 0.0, "fstop": 3.2, "blur": 0.5, "focus": foc}}
json.dump(shot, open(os.path.join(ROOT, 'brands', 'elya', 'shots', 'e-city.json'), 'w'))

sfx = [[0.0, 'sub', -6, 0], [0.0, 'hum', -19, 0], [0.05, 'swish', -8, 0]]
sfx += [[t, 'swish', -12 if j % 2 else -10, (-0.4 if j % 2 else 0.4)] for j, t in enumerate(edges) if 0.3 < t < 2.4]
sfx += [[t, 'swish', -8, 0.6] for t in dot_t]
sfx += [[0.05, 'rise', -12, 0], [1.3, 'swish', -8, -0.3], [2.35, 'rise', -9, 0], [3.2, 'swell', -11, 0], [DRAW[ORDER[0]][0], 'shimmer', -9, 0], [DRAW[ORDER[0]][0] + 0.05, 'stitch', -12, 0], [3.95, 'glint', -9, 0], [4.0, 'sub', -8, 0]]
sfx += [[SINK[ORDER[0]][0] - 0.05, 'roll', -14, 0]] + [[SINK[i][1] - 0.04, 'thud', -10 - 1.5 * (r % 2), max(-0.6, min(0.6, X(sum(p for p, _ in W['shapes'][i]['pts']) / len(W['shapes'][i]['pts'])) / 10))] for r, i in enumerate(ORDER)]
sfx += [[PLAN[0], 'shimmer', -12, 0], [PLAN[0] + 0.1, 'hum', -21, 0]]
for n, h, r, dr, ri in BLOCKS:
    sfx += [[dr[0], 'stitch', -15, 0], [ri[0], 'swish', -18, 0]]
    sfx += [[round(ri[0] + (ri[1] - ri[0]) * 0.62, 2), 'thud', -9 if n == 'btn' else -12, 0]] if n != 'btn' else [[ri[0], 'rise', -8, 0], [ri[1] - 0.05, 'glint', -8, 0], [ri[1] - 0.25, 'thud', -9, 0]]
sfx += [[8.75, 'swish', -7, 0], [9.4, 'swish', -12, 0.2], [PRESS, 'click', -4, 0], [PRESS + 0.02, 'thud', -6, 0], [PRESS + 0.02, 'sub', -7, 0], [PRESS + 0.05, 'shimmer', -9, 0], [10.35, 'swell', -8, 0]]
sfx.sort(key=lambda x: x[0])
beats = [{"hero": "e-city", "glow": 0.3, "glow_above": 80,
          "lines": [{"text": "كل مبنى هنا… <b>حرف</b>.", "at": 0.45, "to": 2.35, "zone": 0.115, "size": 104},
                    {"text": "<b>موقعك</b>… عنوانك.", "at": 4.0, "to": 5.75, "zone": 0.13, "size": 140, "fx": "slam"},
                    {"text": "نبنيه لك… <b>حجر حجر</b>.", "at": 6.85, "to": 8.7, "zone": 0.1, "size": 104}],
          "sfx": sfx},
         {"hero": "e-logo", "in": "flash", "end": {"hold": 2.6, "name": False, "zone": 0.6, "text": "خل زبونك <b>يلقاك</b>."},
          "sfx": [[0.1, "rise", -8], [0.5, "logo", -6], [0.9, "seat", -7]]}]
for nm, prev in (('elya-city', False), ('elya-city-preview', True)):
    br = {"name": nm, "brand": "elya", "w": 1080, "h": 1920, "fps": 60, "trans": 0.22, "grain": 0.08,
          "idea": "«اسمك يصير مدينة»: الكاميرا تطير فوق أسطح مدينة ذهبية بالليل، تطلع وتكتشف إن المدينة كلمة «موقعك»؛ الحروف تنزل بالأرض ومخطط صفحة (بتلة، علامة خيالية) ينور مكانها، وكل جزء من الصفحة يطلع مبنى، زر الصفحة يطلع أعلى مبنى ذهبي وينضغط، ثم شعار elyaweb. بدون موسيقى.",
          "beats": beats}
    if prev: br["preview"] = True
    json.dump(br, open(os.path.join(ROOT, 'briefs', 'elya', nm + '.json'), 'w'), ensure_ascii=False, indent=1)
print('heights', HEIGHT, 'order', ORDER, 'edges', edges, 'dots', dot_t, 'btn', [round(v, 2) for v in BTN])
