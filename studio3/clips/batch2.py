"""Élya clips, second batch: no music, interface sounds only, 60 fps, a visible pointer on every screen, one idea and one layout per clip.
usage: python3 clips/batch2.py            writes clips/n0*.json
Camera moves are written as shots around a target, so an orbit stays an orbit:
  shot(t0, t1, target, (azimuth°, elevation°, distance, fov), (…end…))   azimuth 0 = straight at the laptop screen, + = from the right"""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
E = {'lin': lambda u: u, 'out': lambda u: 1 - (1 - u) ** 3, 'sine': lambda u: -(math.cos(math.pi * u) - 1) / 2, 'inOut': lambda u: 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2}

def P(u, v, lift=0.0):
    """A point on the laptop's page: u, v from 0 to 1 (left to right, top to bottom); lift moves it off the glass towards the viewer."""
    a = (0.5 - v) * 1.873
    return [round((u - 0.5) * 3.33, 3), round(1.098 + a * 0.9397 + lift * 0.342, 3), round(-1.473 - a * 0.342 + lift * 0.94, 3)]

def PH(x, z, lift=0.0, v=0.5):
    """A point on the phone standing at (x, z): v from 0 (top of its screen) to 1."""
    return [x, round(0.81 + lift + (0.5 - v) * 1.56, 3), z]

def shot(t0, t1, tg0, a, b=None, tg1=None, ease='lin', cut=True, roll=(0, 0), step=0.2, drop=(0, 0)):
    """drop: how far down the frame the target sits (0 = centre, 0.15 = 15% of the height lower), start and end."""
    b = b or a; tg1 = tg1 or tg0; n = max(1, round((t1 - t0) / step)); keys = []
    for i in range(n + 1):
        u = E[ease](i / n); az, el, d, fov = [a[j] + (b[j] - a[j]) * u for j in range(4)]; tg = [tg0[j] + (tg1[j] - tg0[j]) * u for j in range(3)]
        az, el = math.radians(az), math.radians(el); dr = drop[0] + (drop[1] - drop[0]) * u
        pos = [tg[0] + d * math.sin(az) * math.cos(el), tg[1] + d * math.sin(el), tg[2] + d * math.cos(az) * math.cos(el)]
        look = [tg[0], tg[1] + dr * 2 * d * math.tan(math.radians(fov) / 2), tg[2]]
        keys.append([round(t0 + (t1 - t0) * i / n, 4)] + [round(v, 3) for v in pos + look] + [round(fov, 2), round(roll[0] + (roll[1] - roll[0]) * u, 4), 'cut' if (i == 0 and cut) else 'lin'])
    return keys

def where(key, pt):
    """Where a point of the room lands in the 1080x1920 frame for one camera key (to plan a framing before filming it)."""
    import numpy as np
    p, l, fov = np.array(key[1:4]), np.array(key[4:7]), key[7]; f = (l - p) / np.linalg.norm(l - p); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    v = np.array(pt) - p; z = v @ f; h = math.tan(math.radians(fov) / 2)
    return [round(540 + (v @ r) / (z * h * 9 / 16) * 540), round(960 - (v @ u) / (z * h) * 960)]

def frame(keys, name=''):
    """Print where the laptop screen and the phone sit at the start and end of a shot."""
    for k in (keys[0], keys[-1]):
        c = [where(k, P(u, v)) for u, v in ((0, 0), (1, 0), (0, 1), (1, 1))]
        print(f'  {name:10s} t={k[0]:5.2f}  screen x {min(x for x, _ in c)}..{max(x for x, _ in c)}  y {min(y for _, y in c)}..{max(y for _, y in c)}   bar top y {where(k, P(.5, -0.11))[1]}  front edge y {where(k, [0, 0.1, 1.15])[1]}')

def clip(name, dur, **k):
    s = {'name': name, 'w': 1080, 'h': 1920, 'fps': 60, 'dur': dur, 'music': None, **k}
    json.dump(s, open(os.path.join(H, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(name, dur, 's', len(s['cam']), 'camera keys', len(s.get('text', [])), 'captions')

L = '/studio3/cap/live/'
END_CTA = '<span>اطلب موقعك</span><small>الرابط في البايو</small>'

# ── n01 · «جرّب قبل تشتري» — the sofa: a product the visitor tries by clicking. Macro shots on the laptop, a phone, warm room. No voice.
#    laptop footage sofa-d from 0.85 s in: clicks at 0.45 navy · 1.45 pink · 2.35 grey · 3.25 black · 4.15 champagne · 7.35 navy; the sofa turns 5.15 → 10.65
#    phone footage sofa-m, 3 s behind the clip: the finger taps navy at 4.3
WARM = {'L': '#ffd9ae', 'LI': 0.9, 'R': '#fff1dc', 'RI': 0.7, 'key': '#ffe2c0', 'desk': '#0a0705', 'wall': '#a8672c', 'wallA': 0.2, 'spill': 'rgba(255,224,190,0.45)'}
clip('n01-try', 11.0, accent='#ecd6ae', shake=0.7, look=WARM,
     screens={'laptop': {'seq': L + 'sofa-d', 'fps': 60, 'from': -0.85, 'quiet': [[3.7, 5.2], [8.2, 11]]}, 'phone': {'seq': L + 'sofa-p', 'fps': 60, 'from': 3.0, 'quiet': [[5.2, 11]]}},
     show={'phone': [[0, 0], [3.7, 1, 'cut']]},
     cam=shot(0, 1.7, P(.27, .42), (-22, 16, 3.6, 28), (-14, 18, 3.1, 28), ease='out', cut=False)
       + shot(1.7, 3.7, P(.62, .55), (52, 20, 4.9, 30), (46, 20, 4.3, 30), drop=(-.07, -.07))
       + shot(3.7, 5.2, [1.9, 0.85, 1.3], (-6, 5, 5.6, 24), (4, 6, 5.0, 24), drop=(.02, .02))
       + shot(5.2, 8.2, P(.45, .5), (-34, 14, 9.0, 30), (22, 17, 8.4, 30), ease='sine', drop=(.13, .13))
       + shot(8.2, 11.0, [0.75, 1.0, 0], (3, 8, 12.5, 36), (6, 9, 13.6, 36), drop=(-.03, -.03)),
     phk=[[0, 1.9, 0, 1.3, -0.25, -0.1], [5.2, 2.6, 0, 0.45, -0.5, -0.08, 'cut'], [8.2, 2.15, 0, 1.05, -0.5, -0.08, 'cut']],
     text=[{'t': [0.08, 1.62], 'cls': 'head', 'pos': 't1', 'html': 'زبونك يبي يجرّب<br><b>قبل يشتري</b>', 'words': 0.085},
           {'t': [1.95, 3.6], 'cls': 'cap', 'pos': 'b0', 'html': '<span>يختار القماش بضغطة</span>', 'fx': 'pop', 'in': 0.25},
           {'t': [3.9, 5.1], 'cls': 'cap', 'pos': 't0', 'html': '<span>ومن جواله بعد</span>', 'fx': 'pop', 'in': 0.25},
           {'t': [5.45, 8.1], 'cls': 'line', 'pos': 't1', 'html': 'ويلفّها مثل ما يبي<br><b>وهو في بيته</b>', 'words': 0.09},
           {'t': [8.35, 11.0], 'cls': 'mark', 'pos': 't0', 'html': 'elyaweb', 'style': 'font-size:calc(80 * var(--u))', 'fx': 'blur', 'in': 0.5, 'out': 0.01, 'snd': ['glint', 0.5]},
           {'t': [8.55, 11.0], 'cls': 'head', 'pos': 't1', 'html': 'موقع يخلّي منتجك<br><b>يبيع نفسه</b>', 'words': 0.09, 'out': 0.01},
           {'t': [9.2, 11.0], 'cls': 'cta', 'pos': 'b1', 'html': END_CTA, 'fx': 'pop', 'in': 0.3, 'press': [10.3], 'out': 0.01}],
     ocur=[[9.4, 900, 1560], [10.25, 600, 1300, 'inOut'], [11.0, 604, 1304]], oclick=[10.3],
     sfx=[[5.25, 'wheel', 0.34, 0.5], [6.7, 'wheel', 0.28, 0.5]])

# ── n02 · «كم يكلّف موقعك؟» — the price calculator on a phone, alone on the desk. Finger taps, the estimate counts up. Violet room.
#    footage order-p at 1.12x: swipes 0.94–1.61 · 2.81–3.48 · 4.78–5.36 · 7.0–7.68; taps café 2.23 · business 4.11 (→1,999) · plus 5.98, 6.52 (→2,299) · menu 8.48 (→2,649) · search 9.46 (→2,949)
VIOLET = {'L': '#b9a2ff', 'LI': 1.0, 'R': '#ffd0e6', 'RI': 0.7, 'key': '#d5c8ff', 'desk': '#08060d', 'wall': '#6a45ad', 'wallA': 0.5, 'wallY': 2.4, 'spill': 'rgba(200,180,255,0.5)'}
T2 = [0, 0.93, 2.2]
clip('n02-price', 12.0, accent='#d9c7ff', shake=0.6, look=VIOLET,
     screens={'phone': {'seq': L + 'order-p', 'fps': 60, 'rate': 1.12, 'count': 780}},
     show={'laptop': [[0, 0]]},
     cam=shot(0, 1.75, T2, (-16, 6, 9.4, 24), (-5, 6, 7.4, 24), ease='out', cut=False, drop=(.06, .06))
       + shot(1.75, 3.6, T2, (17, 8, 5.9, 24), (10, 8, 5.6, 24), drop=(.015, .015))
       + shot(3.6, 5.0, T2, (-13, 5, 5.8, 24), (-10, 5, 5.6, 24), drop=(.015, .015))
       + shot(5.0, 6.9, T2, (-10, 5, 5.6, 24), (-7, 9, 3.1, 24), tg1=PH(0, 2.2, .12, .8), ease='inOut', cut=False, drop=(.015, 0))
       + shot(6.9, 10.0, T2, (15, 12, 5.9, 24), (5, 10, 5.6, 24), drop=(.015, .015))
       + shot(10.0, 12.0, T2, (-7, 6, 7.6, 24), (3, 6, 8.0, 24), drop=(.09, .09)),
     phk=[[0, 0, .12, 2.2, 0.95, -0.22], [0.95, 0, .12, 2.2, 0.1, -0.1, 'out'], [1.75, 0, .12, 2.2, 0.05, -0.1], [1.75, 0, .12, 2.2, -0.18, -0.1, 'cut'], [3.6, 0, .12, 2.2, -0.12, -0.1],
          [3.6, 0, .12, 2.2, 0.16, -0.1, 'cut'], [6.9, 0, .12, 2.2, 0.06, -0.1], [6.9, 0, .12, 2.2, -0.1, -0.1, 'cut'], [10.0, 0, .12, 2.2, -0.04, -0.1], [10.0, 0, .12, 2.2, 0.0, -0.1, 'cut'], [12.0, 0, .12, 2.2, 0.22, -0.1, 'sine']],
     text=[{'t': [0.08, 1.68], 'cls': 'kin s', 'pos': 't0', 'html': 'كم يكلّف<br>موقعك؟', 'fx': 'slam', 'in': 0.2},
           {'t': [0.75, 1.68], 'cls': 'sub', 'pos': 't2', 'html': 'احسبها بنفسك. <b>بدقيقة.</b>', 'words': 0.09, 'style': 'top:calc(450 * var(--u))'},
           {'t': [1.9, 3.5], 'cls': 'step', 'pos': 't0', 'html': '<i>01</i>اختر نشاطك', 'fx': 'right', 'in': 0.3},
           {'t': [3.75, 5.3], 'cls': 'step', 'pos': 't0', 'html': '<i>02</i>نوع الموقع', 'fx': 'right', 'in': 0.3},
           {'t': [5.7, 6.8], 'cls': 'cap', 'pos': 't1', 'html': '<span>السعر يتحدّث قدّامك</span>', 'fx': 'pop', 'in': 0.25, 'style': 'font-size:calc(50 * var(--u))'},
           {'t': [7.05, 9.9], 'cls': 'step', 'pos': 't0', 'html': '<i>03</i>زِد اللي تحتاجه', 'fx': 'right', 'in': 0.3},
           {'t': [10.15, 12.0], 'cls': 'head', 'pos': 't0', 'html': 'سعر واضح<br><b>بدون مفاجآت</b>', 'words': 0.1, 'out': 0.01},
           {'t': [10.8, 12.0], 'cls': 'cta', 'pos': 't2', 'html': '<span>احسب تكلفة موقعك</span><small>الرابط في البايو</small>', 'fx': 'pop', 'in': 0.3, 'press': [11.45], 'out': 0.01, 'style': 'top:calc(410 * var(--u))'}],
     ocur=[[10.9, 880, 900], [11.4, 590, 480, 'inOut'], [12.0, 594, 484]], oclick=[11.45],
     sfx=[[4.2, 'roll', 0.34, 0.5], [6.03, 'blip', 0.3, 0.5], [6.57, 'blip', 0.3, 0.5], [8.54, 'roll', 0.3, 0.5], [9.52, 'roll', 0.3, 0.5]])

# ── n03 · «عطرك فخم… وموقعه؟» — the perfume: slow and quiet, the lid opens on a dark room, gold light, serif type.
#    laptop footage perfume-d (held on its first clean frame until 1.5): clicks rose 2.33 · oud 3.53 · amber 4.73; at 5.3 it jumps ahead to where the cap lifts, rose again at 6.4
#    phone footage perfume-p, 7.1 s behind the clip: the finger taps rose at 8.5
GOLD = {'L': '#ffcf9a', 'LI': 1.0, 'R': '#ffe9c9', 'RI': 0.8, 'key': '#ffd9a8', 'desk': '#0a0704', 'wall': '#8a5a1c', 'wallA': 0.25, 'spill': 'rgba(255,214,160,0.5)'}
clip('n03-perfume', 12.4, accent='#e8c58c', shake=0.45, look=GOLD,
     screens={'laptop': {'seq': L + 'perfume-d', 'fps': 60, 'start': 40, 'from': 1.5, 'cuts': [[5.3, 350]], 'count': 740, 'quiet': [[8.1, 12.4]]}, 'phone': {'seq': L + 'perfume-p', 'fps': 60, 'from': 7.1, 'quiet': [[9.9, 12.4]]}},
     show={'phone': [[0, 0], [8.1, 1, 'cut']]},
     lid=[[0, 0.34], [0.25, 0.34], [1.6, 1.92, 'out']], expo=[[0, 0.3], [1.3, 1, 'out']],
     cam=shot(0, 2.0, P(.5, .5), (9, 5, 12.6, 30), (4, 7, 10.8, 30), ease='out', cut=False, drop=(.12, .12))
       + shot(2.0, 5.3, P(.5, .58), (-46, 18, 4.8, 30), (-38, 18, 4.1, 30), drop=(-.05, -.05))
       + shot(5.3, 8.1, P(.73, .45), (14, 14, 3.2, 28), (-8, 20, 2.5, 28), tg1=P(.73, .3), ease='sine')
       + shot(8.1, 9.9, [1.9, 0.85, 1.3], (10, 6, 5.3, 24), (2, 7, 4.9, 24), drop=(.02, .02))
       + shot(9.9, 12.4, [0.75, 1.0, 0], (-4, 8, 12.8, 36), (-8, 9, 13.8, 36), drop=(-.15, -.15)),
     phk=[[0, 1.9, 0, 1.3, -0.25, -0.1], [9.9, 2.15, 0, 1.05, -0.5, -0.08, 'cut']],
     text=[{'t': [0.1, 1.9], 'cls': 'serif', 'pos': 't1', 'html': 'عطرك فخم.', 'fx': 'blur', 'in': 0.5, 'snd': ['swell', 0.36]},
           {'t': [1.15, 1.9], 'cls': 'serif s', 'pos': 't1', 'html': '<b>وموقعه؟</b>', 'fx': 'blur', 'in': 0.4, 'style': 'top:calc(520 * var(--u))', 'snd': ['tick2', 0.3]},
           {'t': [2.45, 5.2], 'cls': 'line', 'pos': 'b0', 'html': 'زبونك يبدّل العطر <b>بضغطة</b>', 'words': 0.1},
           {'t': [5.6, 8.0], 'cls': 'line', 'pos': 't0', 'html': 'ويفتح القارورة <b>بتمريرة</b>', 'words': 0.1},
           {'t': [8.3, 9.8], 'cls': 'cap', 'pos': 't0', 'html': '<span>وعلى الجوال نفس الفخامة</span>', 'fx': 'pop', 'in': 0.25},
           {'t': [10.1, 12.4], 'cls': 'serif', 'pos': 'c0', 'html': 'منتجك فخم.', 'fx': 'blur', 'in': 0.5, 'out': 0.01, 'style': 'top:calc(1010 * var(--u))', 'snd': ['glint', 0.45]},
           {'t': [10.75, 12.4], 'cls': 'serif s', 'pos': 'c0', 'html': '<b>خلّ موقعه مثله.</b>', 'fx': 'blur', 'in': 0.45, 'out': 0.01, 'style': 'top:calc(1190 * var(--u))', 'snd': ['tick2', 0.3]},
           {'t': [11.2, 12.4], 'cls': 'mark', 'pos': 'c0', 'html': 'elyaweb<small>الرابط في البايو</small>', 'fx': 'rise', 'in': 0.4, 'out': 0.01, 'style': 'top:calc(1350 * var(--u));font-size:calc(64 * var(--u))', 'snd': False}],
     sfx=[[5.45, 'wheel', 0.3, 0.5], [7.0, 'wheel', 0.26, 0.5]])

# ── n04 · «مو صورة» — behind the scenes: the bottle is code. Editor typing with key sounds, cold night light, a typographic ending.
#    laptop: perfume-d from 2.17 s (the oud click lands at 0.53) → at 1.6 the editor types → at 7.6 back to the page while the cap lifts (click at 8.5)
NIGHT = {'L': '#9fc0ff', 'LI': 1.1, 'R': '#b9a6ff', 'RI': 0.8, 'key': '#bcd0ff', 'desk': '#05070c', 'wall': '#1c3a7a', 'wallA': 0.36, 'wallY': 3.0, 'spill': 'rgba(170,200,255,0.5)'}
clip('n04-code', 11.8, accent='#8ff0c8', shake=0.6, look=NIGHT,
     screens={'laptop': {'seq': L + 'editor-d60', 'fps': 60, 'cuts': [[0, 130, L + 'perfume-d'], [1.6, 0], [7.6, 510, L + 'perfume-d']], 'count': 770}},
     show={'phone': [[0, 0]]}, typing=[[1.62, 7.55, 12]],
     focus=[[9.4, 0], [10.0, 16, 'out']], fade=[[9.4, 0], [10.0, 0.5, 'out']],
     cam=shot(0, 1.6, P(.73, .45), (14, 14, 3.4, 28), (6, 16, 3.0, 28), ease='out', cut=False, drop=(.1, .1))
       + shot(1.6, 5.2, P(.26, .3), (-22, 8, 3.9, 30), (-13, 4, 3.5, 30), tg1=P(.26, .36), drop=(-.08, -.08))
       + shot(5.2, 7.6, P(.62, .45), (30, 10, 4.3, 30), (16, 12, 3.5, 30), tg1=P(.74, .42), ease='sine', drop=(-.1, -.1))
       + shot(7.6, 9.4, P(.5, .5), (-20, 12, 8.0, 30), (-10, 13, 7.5, 30), drop=(.1, .1))
       + shot(9.4, 11.8, P(.5, .5), (-10, 13, 7.5, 30), (-2, 13, 7.1, 30), drop=(.1, .1), cut=False),
     text=[{'t': [0.08, 1.52], 'cls': 'head', 'pos': 't1', 'html': 'هذي القارورة<br><b>مو صورة</b>', 'words': 0.09},
           {'t': [1.85, 5.1], 'cls': 'head', 'pos': 'c0', 'html': 'مكتوبة <b>سطر سطر</b>', 'words': 0.1, 'style': 'top:calc(1330 * var(--u))'},
           {'t': [5.45, 7.5], 'cls': 'cap', 'pos': 'b0', 'html': '<span>كل حركة فيها مبرمجة لك</span>', 'fx': 'pop', 'in': 0.25},
           {'t': [7.85, 9.3], 'cls': 'head', 'pos': 't1', 'html': 'عشان موقعك<br><b>ما يشبه أحد</b>', 'words': 0.09},
           {'t': [9.6, 11.8], 'cls': 'kin s', 'pos': 't2', 'html': 'مو قالب جاهز', 'fx': 'slam', 'in': 0.2, 'out': 0.01, 'style': 'top:calc(560 * var(--u))'},
           {'t': [10.25, 11.8], 'cls': 'head', 'pos': 'c0', 'html': '<b>موقع مبني لك أنت</b>', 'words': 0.1, 'out': 0.01, 'style': 'top:calc(740 * var(--u))'},
           {'t': [10.9, 11.8], 'cls': 'mark', 'pos': 'c0', 'html': 'elyaweb<small>الرابط في البايو</small>', 'fx': 'rise', 'in': 0.4, 'out': 0.01, 'style': 'top:calc(960 * var(--u));font-size:calc(70 * var(--u))', 'snd': ['glint', 0.45]}])

# ── n05 · «قبل / بعد» — the same shop, two sites. A hard flash between them, bright accent, stamps instead of captions.
#    laptop: the plain page until 2.5, then sofa-d from 0.83 s: clicks navy 2.97 · pink 3.97 · grey 4.87 · black 5.77 · champagne 6.67.  phone sofa-p 6.3 s behind: tap at 7.6
STEEL = {'L': '#dfe8ff', 'LI': 1.0, 'R': '#ffffff', 'RI': 0.7, 'key': '#e6ecff', 'desk': '#0a0a0c', 'wall': '#3a4152', 'wallA': 0.3, 'wallY': 3.0, 'spill': 'rgba(225,230,255,0.45)'}
clip('n05-before-after', 11.2, accent='#ffd166', shake=0.7, look=STEEL,
     screens={'laptop': {'seq': L + 'before-d60', 'fps': 60, 'count': 360, 'cuts': [[2.5, 50, L + 'sofa-d']], 'quiet': [[7.2, 11.2]]}, 'phone': {'seq': L + 'sofa-p', 'fps': 60, 'from': 6.3, 'quiet': [[8.8, 11.2]]}},
     show={'phone': [[0, 0], [7.2, 1, 'cut']]}, flash=[[2.5, 0.75]],
     cam=shot(0, 4.6, P(.5, .5), (-22, 9, 11.4, 30), (-6, 11, 9.4, 30), ease='sine', cut=False, drop=(.12, .12))
       + shot(4.6, 7.2, P(.62, .55), (52, 20, 4.9, 30), (44, 20, 4.2, 30), drop=(-.07, -.07))
       + shot(7.2, 8.8, [1.9, 0.85, 1.3], (12, 6, 5.4, 24), (4, 7, 5.0, 24), drop=(.02, .02))
       + shot(8.8, 11.2, [0.75, 1.0, 0], (4, 8, 12.5, 36), (-2, 9, 13.4, 36), drop=(-.03, -.03)),
     phk=[[0, 1.9, 0, 1.3, -0.25, -0.1], [8.8, 2.15, 0, 1.05, -0.5, -0.08, 'cut']],
     text=[{'t': [0.08, 2.45], 'cls': 'kin s', 'pos': 't0', 'html': 'موقعك كذا؟', 'fx': 'slam', 'in': 0.2, 'out': 0.05},
           {'t': [0.3, 2.45], 'cls': 'vs dark', 'pos': 't2', 'html': '<span>قبل</span>', 'fx': 'pop', 'in': 0.25, 'out': 0.05, 'style': 'top:calc(330 * var(--u))'},
           {'t': [2.55, 4.5], 'cls': 'kin s', 'pos': 't0', 'html': 'ولا <b>كذا؟</b>', 'fx': 'slam', 'in': 0.2},
           {'t': [2.7, 4.5], 'cls': 'vs', 'pos': 't2', 'html': '<span>بعد</span>', 'fx': 'pop', 'in': 0.25, 'style': 'top:calc(330 * var(--u))'},
           {'t': [4.85, 7.1], 'cls': 'cap', 'pos': 'b0', 'html': '<span>نفس المحل. نفس المنتج.</span>', 'fx': 'pop', 'in': 0.25},
           {'t': [7.4, 8.7], 'cls': 'cap', 'pos': 't0', 'html': '<span>وعلى الجوال بعد</span>', 'fx': 'pop', 'in': 0.25},
           {'t': [9.0, 11.2], 'cls': 'head', 'pos': 't1', 'html': 'الفرق؟ <b>الموقع.</b>', 'words': 0.12, 'out': 0.01, 'style': 'font-size:calc(96 * var(--u))'},
           {'t': [9.7, 11.2], 'cls': 'cta', 'pos': 'b1', 'html': END_CTA, 'fx': 'pop', 'in': 0.3, 'press': [10.55], 'out': 0.01},
           {'t': [0.4, 8.7], 'cls': 'eye ar', 'pos': 'b0', 'html': 'نموذج عرض بعلامة خيالية', 'fx': 'none', 'style': 'bottom:calc(300 * var(--u));font-size:calc(24 * var(--u));color:rgba(248,246,241,.5)', 'snd': False}],
     ocur=[[9.8, 900, 1560], [10.5, 600, 1300, 'inOut'], [11.2, 604, 1304]], oclick=[10.55])

# ── n06 · «عندك مشروع؟» — who Élya is, in three points. Opens on black with words alone, then the lid lifts. Numbered points, plum room.
#    laptop tour-d: hero from 2.2 · at 4.4 the sofa (click 4.8, 6.1) · at 9.2 the price rows · at 11.4 the closing section (the button is pressed at 12.3).  phone perfume-p: tap at 7.5
clip('n06-intro', 13.8, accent='#d6c4e5', shake=0.6, look=VIOLET,
     screens={'laptop': {'seq': L + 'tour-d', 'fps': 60, 'from': 2.2, 'count': 1520, 'cuts': [[4.4, 300], [9.2, 1200], [11.4, 1416]], 'quiet': [[6.9, 9.2]]}, 'phone': {'seq': L + 'perfume-p', 'fps': 60, 'from': 6.1, 'quiet': [[9.2, 13.8]]}},
     show={'phone': [[0, 0], [6.9, 1, 'cut'], [9.2, 0, 'cut']], 'laptop': [[0, 1], [6.9, 0, 'cut'], [9.2, 1, 'cut']]},
     fade=[[0, 1], [2.15, 1], [3.0, 0, 'out']], lid=[[0, 0.3], [2.1, 0.3], [3.3, 1.92, 'out']],
     cam=shot(0, 4.4, P(.5, .5), (-12, 6, 13.2, 30), (-4, 8, 10.6, 30), ease='sine', cut=False, drop=(.12, .12))
       + shot(4.4, 6.9, P(.5, .52), (-16, 20, 6.3, 30), (-6, 22, 5.8, 30), drop=(-.06, -.06))
       + shot(6.9, 9.2, [1.9, 0.85, 1.3], (-8, 5, 5.5, 24), (2, 6, 5.0, 24), drop=(.03, .03))
       + shot(9.2, 11.4, P(.27, .52), (-36, 12, 4.7, 30), (-26, 10, 4.3, 30), drop=(.13, .13))
       + shot(11.4, 13.8, P(.5, .5), (7, 8, 10.6, 30), (0, 8, 9.6, 30), drop=(.06, .06)),
     phk=[[0, 1.9, 0, 1.3, -0.25, -0.1]],
     text=[{'t': [0.08, 1.05], 'cls': 'kin', 'pos': 'mid', 'html': 'عندك<br>مشروع؟', 'fx': 'slam', 'in': 0.18, 'out': 0.08, 'style': 'margin-top:calc(-260 * var(--u))'},
           {'t': [1.1, 2.3], 'cls': 'kin', 'pos': 'mid', 'html': 'وما عندك<br><b>موقع؟</b>', 'fx': 'slam', 'in': 0.18, 'out': 0.25, 'style': 'margin-top:calc(-260 * var(--u))'},
           {'t': [3.0, 4.3], 'cls': 'head', 'pos': 't1', 'html': 'هنا <b>نبدأ</b>', 'fx': 'blur', 'in': 0.45, 'snd': ['swell', 0.34], 'style': 'font-size:calc(96 * var(--u))'},
           {'t': [4.6, 6.8], 'cls': 'step', 'pos': 'b0', 'html': '<i>01</i>مجسّم واقعي لمنتجك', 'fx': 'right', 'in': 0.3},
           {'t': [7.1, 9.1], 'cls': 'step', 'pos': 't0', 'html': '<i>02</i>يفتح بالجوال بلمسة', 'fx': 'right', 'in': 0.3},
           {'t': [9.4, 11.3], 'cls': 'step', 'pos': 't0', 'html': '<i>03</i>وسعر واضح من البداية', 'fx': 'right', 'in': 0.3},
           {'t': [11.6, 13.8], 'cls': 'mark', 'pos': 't0', 'html': 'elyaweb', 'fx': 'blur', 'in': 0.5, 'out': 0.01, 'style': 'font-size:calc(84 * var(--u))', 'snd': ['glint', 0.45]},
           {'t': [11.8, 13.8], 'cls': 'head', 'pos': 't1', 'html': 'مشروعك يستاهل<br><b>موقع يليق فيه</b>', 'words': 0.09, 'out': 0.01},
           {'t': [12.6, 13.8], 'cls': 'cap', 'pos': 'b0', 'html': '<span>اطلب موقعك · الرابط في البايو</span>', 'fx': 'pop', 'in': 0.25, 'out': 0.01}])
