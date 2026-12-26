"""Writes the «الخيط الذهبي» shot (brands/elya/shots/e-thread.json) and its brief (briefs/elya/elya-thread[-preview].json) from one
timeline, so the needle, the camera, the text and every sound agree.

    0.00  close on a chat message in the dark; the needle of light shoots in past the camera and pierces it (0.45)
    0.5   the camera rides behind the needle through a business card, a map pin, the menu, the photo (a pierce every 0.85 s)
    4.7   the needle stops with a flare: CUT to the whole thread strung with the five pieces, snaking into the dark
    5.2   the thread snaps taut (the pluck), reels in; each piece flies along it and lands in its place on one page
    7.05  a gold thread draws the page's frame; the button (the chat message) is pressed
    8.35  the thread climbs from the page and writes the logo above it, which fills with gold

    python3 tools/thread_shot.py
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, DUR = 30, 12.6
YP = 10.6                                   # where the page stands (it faces the camera, -Y)
K = 0.9 / 450                               # scene units per css px of the page
E = (0.0, YP, (975 / 2 - 955) * K)          # the page's button: where the thread ends

C = [(1.75, -4.8, 0.45), (0.75, -1.0, -0.55), (-1.05, 1.2, -0.35), (1.15, 3.4, 0.25), (-1.1, 5.6, 0.85), (0.95, 7.8, 1.2), (0.4, 9.3, 0.2), E]   # a zigzag that, seen from the reveal camera, converges on the page
PIECES = ['bubble', 'card', 'pin', 'menu', 'hero']          # in the order the needle goes through them (C[1]…C[5])
TP, T_END = [0.45, 1.3, 2.15, 3.0, 3.85], 4.7               # the pierces, and when the needle stops
CUT = 4.25                                  # the wide shot comes in before the needle stops: it finishes its run in the open
TIGHT, REEL = [5.2, 5.5], [5.55, 6.3]
FLY = {n: [round(5.6 + 0.08 * r, 2), round(6.5 + 0.12 * r, 2)] for r, n in enumerate(['hero', 'menu', 'pin', 'card', 'bubble'])}
PAGE_IN, FRAME, PRESS, LINK, WRITE, FILL = [5.0, 5.9], [7.05, 7.75], 7.95, [8.35, 8.75], [8.7, 10.2], [10.1, 10.55]
LOGO_W = 1.45; LH = LOGO_W * 1006 / 3209; ZL = 975 * K / 2 + 0.42 + LH / 2


def catmull(P, n=48):
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(n):
            u = j / n; out.append(tuple(0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(P[-1]); return out


def sub(a, b): return [x - y for x, y in zip(a, b)]
def add(a, b): return [x + y for x, y in zip(a, b)]
def mul(a, s): return [x * s for x in a]
def norm(a): return math.sqrt(sum(x * x for x in a))
def lerp(a, b, u): return [x + (y - x) * u for x, y in zip(a, b)]
def ss(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def sss(u): u = max(0.0, min(1.0, u)); return u * u * u * (u * (6 * u - 15) + 10)


path = catmull(C); cum = [0.0]
for a, b in zip(path, path[1:]): cum.append(cum[-1] + norm(sub(b, a)))
tot = cum[-1]
s_piece = [cum[path.index(C[i])] / tot for i in range(1, 6)]


def at(s):
    d = max(0.0, min(1.0, s)) * tot; i = max(j for j in range(len(cum) - 1) if cum[j] <= d) if d < tot else len(cum) - 2
    u = (d - cum[i]) / max(1e-9, cum[i + 1] - cum[i]); return lerp(path[i], path[i + 1], u), sub(path[i + 1], path[i])


# the needle's progress: through each piece on its beat, fast from the start, settling at the end (a monotone cubic)
XS, YS = [0.0] + TP + [T_END], [0.0] + s_piece + [1.0]
H = [b - a for a, b in zip(XS, XS[1:])]; Dd = [(YS[k + 1] - YS[k]) / H[k] for k in range(len(H))]
M = [Dd[0] * 1.6] + [0.0 if Dd[k - 1] * Dd[k] <= 0 else (3 * H[k] + 3 * H[k - 1]) / ((2 * H[k] + H[k - 1]) / Dd[k - 1] + (H[k] + 2 * H[k - 1]) / Dd[k]) for k in range(1, len(H))] + [0.0]


def s_of(t):
    if t <= 0: return 0.0
    if t >= T_END: return 1.0
    k = max(i for i in range(len(H)) if XS[i] <= t); h = H[k]; u = (t - XS[k]) / h
    return (2 * u ** 3 - 3 * u ** 2 + 1) * YS[k] + (u ** 3 - 2 * u ** 2 + u) * h * M[k] + (-2 * u ** 3 + 3 * u ** 2) * YS[k + 1] + (u ** 3 - u ** 2) * h * M[k + 1]


LAG = 1.5; OFF = [0.9, 0.0, 0.42]
B1 = list(C[1])
OPEN = (add(B1, [-0.25, -2.6, 0.2]), add(B1, [-0.05, 0.0, -0.03]), 40.0)
REVEAL = (([0.15, -5.4, 2.5], [0.0, 4.5, -0.1], 26.0), ([0.0, -4.8, 2.2], [0.0, 4.5, -0.1], 26.0))
PAGE = ([0.0, YP - 3.9, 0.05], [0.0, YP, -0.05], 50.0)
END = ([0.0, YP - 4.75, 0.55], [0.0, YP, 0.44], 50.0)


def mix(a, b, w): return tuple(lerp(x, y, w) if isinstance(x, list) else x + (y - x) * w for x, y in zip(a, b))


def cam_at(t):
    """(position, target, lens) of the camera at t."""
    if t < CUT:
        o = mix(OPEN, (add(OPEN[0], [-0.08, 0.35, -0.03]), OPEN[1], 40.0), ss(t / 0.6))
        s = s_of(t); n, d = at(s); d = mul(d, 1 / max(1e-9, norm(d)))
        back, _ = at(s - LAG / tot) if s - LAG / tot > 0 else (sub(n, mul(d, LAG)), None)
        follow = (add(back, OFF), add(n, mul(d, 0.6)), 28.0)
        return mix(o, follow, ss((t - 0.4) / 0.75))
    pose = mix(REVEAL[0], REVEAL[1], ss((t - CUT) / 0.95))
    pose = mix(pose, PAGE, sss((t - 5.6) / 1.35))
    return mix(pose, END, ss((t - 8.3) / 1.9))


def keys():
    out, sm = [], None
    for f in range(round(DUR * FPS) + 1):
        t = f / FPS; p, tg, lens = cam_at(t)
        if sm is None or f == round(CUT * FPS): sm = [p, tg]          # a little weight, so the camera never jerks on the path's bends; none across the cut
        a = 1 - math.exp(-1 / FPS / 0.1); sm = [lerp(sm[0], p, a), lerp(sm[1], tg, a)]; p, tg = sm
        v = sub(p, tg); dist = norm(v); el = math.degrees(math.asin(v[2] / dist)); az = math.degrees(math.atan2(v[0], -v[1]))
        out.append([round(t, 4), round(az, 3), round(el, 3), round(dist, 4), round(tg[0], 4), round(tg[1], 4), round(tg[2], 4), round(lens, 2)])
    return out


def focus():
    out = []
    for f in range(round(DUR * FPS) + 1):
        t = f / FPS
        if t < CUT: p = lerp(B1, at(s_of(t))[0], ss((t - 0.35) / 0.25))
        else:
            near = at(s_piece[1])[0]; pg = [0.0, YP, 0.0]; lg = [0.0, YP, 0.5]
            p = lerp(lerp(near, pg, ss((t - 5.6) / 1.2)), lg, ss((t - 8.4) / 1.6))
        out.append([round(t, 4)] + [round(x, 4) for x in p])
    return out


CK = keys()
cpos = lambda f: [CK[f][4] + CK[f][3] * math.sin(math.radians(CK[f][1])) * math.cos(math.radians(CK[f][2])), CK[f][5] - CK[f][3] * math.cos(math.radians(CK[f][1])) * math.cos(math.radians(CK[f][2]))]
pass_t = []          # when the camera goes past each piece (its y crosses the piece's)
for i in range(5):
    y = C[i + 1][1]; f = next((f for f in range(1, round(CUT * FPS)) if cpos(f - 1)[1] < y <= cpos(f)[1]), None); pass_t.append(round(f / FPS, 2) if f else None)

rot = {'bubble': [98, -10, 14], 'card': [82, 12, -16], 'pin': [30, 20, 25], 'menu': [97, -8, 10], 'hero': [84, 6, -12]}
scl = {'bubble': 1.5, 'card': 1.3, 'pin': 3.0, 'menu': 1.15, 'hero': 1.15}
shot = {"kit": "thread", "fps": FPS, "dur": DUR, "w": 1080, "h": 1920, "scale": 100, "samples": 12, "noise": 0.05, "format": "png", "opaque": True,
        "world": 0.08, "bounces": 6, "diffuse": 2, "glossy": 4, "transparent": 16, "denoise": "HIGH", "preview_fps": 15, "preview_samples": 4,
        "hdri": "assets/hdri/studio_small_09_2k.hdr", "hdri_power": 0.32, "hdri_turn": 30,
        "backdrop": {"center": "#1d0631", "edge": "#020006", "dir": [0.1, 1, 0.3], "from": -0.3, "power": 1.0},
        "look": {"mint": "#e8c58c", "blue": "#a76ddd", "navy": "#14041c", "gold": "#e8c58c", "violet": "#a76ddd"},
        "art": "brands/elya/art/thread", "logo": "brands/elya/art/logo.json", "logo_w": LOGO_W,
        "path": [[round(x, 4) for x in p] for p in path], "s": [[round(f / FPS, 4), round(s_of(f / FPS), 5)] for f in range(0, round(DUR * FPS) + 1)],
        "pieces": [{"name": n, "s": round(s, 5), "rot": rot[n], "rot_end": [62, 0, 12] if n == 'pin' else [90, 0, 0], "scale": scl[n], "fly": FLY[n]} for n, s in zip(PIECES, s_piece)],
        "tight": TIGHT, "reel": REEL, "needle_off": REEL[1], "flare": T_END - 0.06, "page": {"y": YP, "in": PAGE_IN}, "frame": FRAME, "press": PRESS, "link": LINK, "write": WRITE, "fill": FILL,
        "cam": {"keys": CK, "ease": 0.0, "fstop": 2.4, "blur": 0.45, "focus": focus(), "cuts": [CUT]}, "anchors": {"btn": list(E)}}
for k in ('art', 'logo', 'hdri'): shot[k] = os.path.join(ROOT, shot[k]) if not shot[k].startswith('/') else shot[k]
json.dump(shot, open(os.path.join(ROOT, 'brands', 'elya', 'shots', 'e-thread.json'), 'w'))

# the sounds, each on the moment it belongs to
sfx = [[0.0, 'sub', -5, 0], [0.0, 'zip', -1, 0]]
for i, t in enumerate(TP):
    sfx += [[round(t - 0.01, 3), 'stitch', -3 if i == 0 else -5, [0.15, -0.3, 0.3, -0.25, 0.2][i]]]
    if pass_t[i] and pass_t[i] < CUT - 0.15: sfx += [[pass_t[i], 'swish', -12, 0.5 if i % 2 == 0 else -0.5]]
sfx += [[TP[0] + 0.02, 'glint', -8, 0], [T_END - 0.08, 'glint', -6, 0], [CUT, 'cut', -4, 0], [CUT, 'sub', -7, 0],
        [TIGHT[1] - 0.7, 'pluck', -2, 0], [REEL[0], 'swish', -9, 0], [5.62, 'zip', -9, 0]]
for n in ['hero', 'menu', 'pin', 'card', 'bubble']:
    a, b = FLY[n]; sfx += [[round(b - 0.02, 2), 'seat', -10, 0], [round(b, 2), 'click', -12, 0]]
sfx += [[6.0, 'swell', -10, 0], [FRAME[0], 'shimmer', -8, 0], [PRESS, 'tap', -3, 0], [PRESS + 0.04, 'blip', -12, 0],
        [LINK[0], 'rise', -9, 0], [WRITE[0], 'shimmer', -9, 0], [WRITE[0] + 0.45, 'roll', -16, 0], [FILL[0] + 0.03, 'logo', -4, 0], [FILL[1] - 0.1, 'glint', -6, 0]]
sfx.sort(key=lambda x: x[0])
beat = {"hero": "e-thread", "glow": 0.3, "glow_above": 80,
        "lines": [{"text": "كل شي عن مشروعك…", "at": 0.6, "to": 2.5, "zone": 0.115, "size": 104},
                  {"text": "<b>مبعثر</b>؟", "at": 2.6, "to": 4.6, "zone": 0.13, "size": 150, "fx": "slam"},
                  {"text": "في <b>رابط واحد</b>.", "at": 6.9, "to": 8.55, "zone": 0.085, "size": 104}],
        "sfx": sfx, "end": {"hold": 2.6, "name": False, "zone": 0.86, "text": "مشروعك كله… <b>بمكان واحد</b>."}}
for nm, prev in (('elya-thread', False), ('elya-thread-preview', True)):
    br = {"name": nm, "brand": "elya", "w": 1080, "h": 1920, "fps": 60, "trans": 0.22, "grain": 0.07,
          "idea": "«الخيط الذهبي»: إبرة من نور تخيط قطع مشروع مبعثرة بالظلام (رسالة واتساب، كرت عمل، دبوس خريطة، المنيو، الصورة)، الخيط ينشد وكل قطعة تطير لمكانها في صفحة وحدة، خيط ذهبي يرسم إطار الصفحة ويكتب شعار elyaweb. بدون موسيقى.",
          "beats": [beat]}
    if prev: br["preview"] = True
    json.dump(br, open(os.path.join(ROOT, 'briefs', 'elya', nm + '.json'), 'w'), ensure_ascii=False, indent=1)
print('pierce', TP, 'pass', pass_t, 'path len', round(tot, 2), 's', [round(x, 3) for x in s_piece])
