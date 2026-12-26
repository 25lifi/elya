"""Writes the «محل ما يقفل» shot (brands/elya/shots/e-street.json) and its briefs (briefs/elya/elya-street[-preview].json) from one
timeline, so the camera, the sign, the shutter, the door, the text and every sound agree.

    0.0   3 a.m., rain, a low camera glides along a street of shuttered shops («مغلق»), the asphalt mirroring the lamps
    3.35  one sign lights letter by letter from the right (sparks, a hum): «كاكاو»
    4.55  its shutter rolls up on a window that is the shop's site; «مفتوح» strikes in violet
    5.6   the camera pushes in and through the page into a corridor of the shop's products, gold lines on a mirror floor
    8.75  a gold door at the end («تفضّل») swings open on light; the camera goes into it → flash → the logo

    python3 tools/street_shot.py
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, DUR = 30, 10.3
SIGN_ON = [3.35, 3.58, 3.82, 4.02, 4.24]; SIGN_CUT = [0.33, 0.425, 0.54, 0.64, 1.0]       # each step lights the sign up to this far from the right
ROLL, NEON, PAGE_FADE, DOOR, FLOOD, DOOR_Y = [4.55, 5.55], 5.4, [6.05, 6.35], [8.75, 9.55], [8.85, 9.6], 13.2
CARDS = [{"img": f"c{1 + k % 6}", "y": 1.9 + 1.32 * k, "side": -1 if k % 2 == 0 else 1} for k in range(8)]

# the camera: (t, position, target, lens), joined by a spline whose knots are the times (so speed carries through each key)
KEYS = [(0.0, (6.6, -3.0, 0.32), (3.2, 0.0, 1.45), 26), (1.6, (4.3, -3.3, 0.42), (1.0, 0.0, 1.6), 27), (3.1, (1.3, -3.6, 0.5), (0.0, 0.0, 2.3), 28),
        (4.4, (0.45, -3.4, 0.62), (0.0, 0.0, 2.55), 28), (5.6, (0.0, -2.3, 1.35), (0.0, 0.55, 1.5), 30), (6.2, (0.0, -0.1, 1.5), (0.0, 3.0, 1.5), 30),
        (8.7, (0.0, 10.2, 1.45), (0.0, 14.0, 1.4), 30), (9.6, (0.0, 11.4, 1.42), (0.0, 14.5, 1.4), 30), (10.3, (0.0, 13.0, 1.4), (0.0, 15.0, 1.4), 32)]


def cr(ts, ps, t):
    """Catmull-Rom through values ps at knots ts (non-uniform), evaluated at t."""
    k = max(i for i in range(len(ts) - 1) if ts[i] <= t) if t < ts[-1] else len(ts) - 2
    t0, t1 = ts[k], ts[k + 1]; p0, p1 = ps[k], ps[k + 1]
    m0 = [(b - a) / (t1 - ts[k - 1]) * (t1 - t0) for a, b in zip(ps[k - 1], p1)] if k > 0 else [b - a for a, b in zip(p0, p1)]
    m1 = [(b - a) / (ts[k + 2] - t0) * (t1 - t0) for a, b in zip(p0, ps[k + 2])] if k + 2 < len(ts) else [b - a for a, b in zip(p0, p1)]
    if k == 0: m0 = [0.0] * len(p0)
    u = (t - t0) / (t1 - t0); h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return [h00 * a + h10 * c + h01 * b + h11 * d for a, b, c, d in zip(p0, p1, m0, m1)]


TS = [k[0] for k in KEYS]
def pose(t): return cr(TS, [k[1] for k in KEYS], t), cr(TS, [k[2] for k in KEYS], t), cr(TS, [[k[3]] for k in KEYS], t)[0]


cam, foc = [], []
for f in range(round(DUR * FPS) + 1):
    t = f / FPS; p, tg, lens = pose(t); v = [a - b for a, b in zip(p, tg)]; d = math.sqrt(sum(x * x for x in v))
    cam.append([round(t, 4), round(math.degrees(math.atan2(v[0], -v[1])), 3), round(math.degrees(math.asin(v[2] / d)), 3), round(d, 4)] + [round(x, 4) for x in tg] + [round(lens, 2)])
    fp = tg if t < 5.9 else [0.0, max(p[1] + 1.6, min(DOOR_Y, tg[1])), 1.42]
    foc.append([round(t, 4)] + [round(x, 4) for x in fp])
ypos = lambda t: pose(t)[0][1]
passes = []          # when the camera passes each product card in the corridor
for c in CARDS:
    f = next((f for f in range(1, round(DUR * FPS)) if ypos((f - 1) / FPS) < c['y'] - 0.3 <= ypos(f / FPS)), None)
    if f: passes.append((round(f / FPS, 2), c['side']))

shot = {"kit": "street", "fps": FPS, "dur": DUR, "w": 1080, "h": 1920, "scale": 100, "samples": 14, "noise": 0.05, "format": "png", "opaque": True,
        "world": 0.06, "bounces": 6, "diffuse": 2, "glossy": 4, "transparent": 12, "denoise": "HIGH", "preview_fps": 15, "preview_samples": 5,
        "backdrop": {"center": "#150c26", "edge": "#030208", "dir": [0, 1, 0.5], "from": -0.3, "power": 1.0},
        "look": {"mint": "#e8c58c", "blue": "#a76ddd", "navy": "#0b0816", "gold": "#e8c58c", "violet": "#a76ddd"},
        "art": os.path.join(ROOT, "brands/elya/art/street"), "sign_on": SIGN_ON, "sign_cut": SIGN_CUT, "roll": ROLL, "neon": NEON, "page_fade": PAGE_FADE,
        "cards": CARDS, "door": DOOR, "flood": FLOOD, "door_y": DOOR_Y, "rain": {"n": 4000, "speed": 7.0},
        "cam": {"keys": cam, "ease": 0.0, "fstop": 2.8, "blur": 0.45, "focus": foc}}
json.dump(shot, open(os.path.join(ROOT, 'brands', 'elya', 'shots', 'e-street.json'), 'w'))

sfx = [[0.0, 'rain', -9, 0], [0.0, 'sub', -9, 0]]
sfx += [[t, 'spark', -6 if i == 0 else -9, 0.1] for i, t in enumerate(SIGN_ON)] + [[SIGN_ON[0] + 0.05, 'hum', -16, 0], [SIGN_ON[-1] + 0.4, 'hum', -18, 0]]
sfx += [[ROLL[0] - 0.05, 'whirr', -4, 0], [ROLL[1] - 0.02, 'thud', -8, 0], [NEON, 'spark', -13, 0.4], [NEON + 0.06, 'blip', -15, 0.4],
        [5.65, 'rise', -10, 0], [6.28, 'swish', -5, 0], [6.33, 'glint', -9, 0]]
sfx += [[t, 'swish', -12, 0.55 * s] for t, s in passes if t < DOOR[0] - 0.1]
sfx += [[DOOR[0], 'door', -3, 0], [FLOOD[0], 'swell', -8, 0], [FLOOD[0] + 0.35, 'shimmer', -10, 0]]
sfx.sort(key=lambda x: x[0])
beats = [{"hero": "e-street", "glow": 0.28, "glow_above": 80,
          "lines": [{"text": "الساعة ٣ الفجر…", "at": 0.3, "to": 1.95, "zone": 0.115, "size": 110},
                    {"text": "كل المحلات <b>قافلة</b>…", "at": 2.0, "to": 3.62, "zone": 0.115, "size": 104},
                    {"text": "إلا <b>محل واحد</b>.", "at": SIGN_ON[2], "to": 5.5, "zone": 0.115, "size": 130, "fx": "slam"},
                    {"text": "موقعك… <b>ما يقفل</b>.", "at": 6.75, "to": 8.6, "zone": 0.115, "size": 120}],
          "sfx": sfx},
         {"hero": "e-logo", "in": "flash", "end": {"hold": 2.6, "name": False, "zone": 0.6, "text": "محلك مفتوح… <b>وأنت نايم</b>."},
          "sfx": [[0.1, "rise", -8], [0.5, "logo", -6], [0.9, "seat", -7]]}]
for nm, prev in (('elya-street', False), ('elya-street-preview', True)):
    br = {"name": nm, "brand": "elya", "w": 1080, "h": 1920, "fps": 60, "trans": 0.22, "grain": 0.08,
          "idea": "«محل ما يقفل»: شارع محلات مقفلة الساعة ٣ الفجر تحت المطر، لوحة وحدة تنور حرف حرف «كاكاو» (علامة خيالية)، الشتر يرتفع على واجهة هي موقع المحل، الكاميرا تدخل الصفحة لممر منتجات ينتهي بباب ذهبي «تفضّل» ينفتح على نور، ثم شعار elyaweb. بدون موسيقى.",
          "beats": beats}
    if prev: br["preview"] = True
    json.dump(br, open(os.path.join(ROOT, 'briefs', 'elya', nm + '.json'), 'w'), ensure_ascii=False, indent=1)
print('card passes', passes)
