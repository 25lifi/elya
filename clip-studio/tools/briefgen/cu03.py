"""Writes briefs/elya/elya-cu03.json and draws its hanger and rail: «لو موقعك إنسان… وش بيلبس؟». Three demo phones hang from gold
hangers on a clothes rail (formal: the dental demo, casual: the burger demo, luxury: the jewellery demo). They slide in along the
rail and swing; the camera visits each in turn while its traits hang in the air, then pulls back to all three.
A hanger swings about its hook: each piece hung on it is turned by the same angle and its centre moved along the arc, so the
pendulum's keys are worked out here (keys at the swing's ends, where it stops, so the easing gives the right motion)."""
import json, math, os
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
DIR = '/home/user/clip-studio/footage/_idea3d/elya-cu03'
PW = 0.4                                     # phone width share
PHW, PHH = PW * W, PW * W * 1314 / 633       # phone size on the stage (bezel 633 × 1314)
HW, HH = PHW, 170                            # hanger: as wide as the phone, hook to bar
PIVY = 630                                   # the rail (the hooks' top) in stage px
XS = [-0.52, 0.0, 0.52]                      # dental, burger (the main phone), jewellery
D = 12.8
GOLD = (232, 197, 140)


def draw_assets():
    os.makedirs(DIR, exist_ok=True); S = 1.5
    w, h = round(HW * S), round(HH * S); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lw = round(5 * S)
    cx = w / 2; r = 26 * S; top = 6 * S
    d.arc([cx - r, top, cx + r, top + 2 * r], 180, 40, fill=GOLD + (255,), width=lw)                 # the hook over the rail
    d.line([(cx - r * 0.98, top + r), (cx - r * 0.2, top + 2 * r + 14 * S), (cx, 78 * S)], fill=GOLD + (255,), width=lw, joint='curve')
    d.ellipse([cx - 9 * S, 70 * S, cx + 9 * S, 88 * S], fill=GOLD + (255,))
    by = h - 10 * S
    d.line([(cx, 80 * S), (14 * S, by)], fill=GOLD + (255,), width=lw); d.line([(cx, 80 * S), (w - 14 * S, by)], fill=GOLD + (255,), width=lw)
    d.line([(14 * S, by), (w - 14 * S, by)], fill=GOLD + (255,), width=round(7 * S))
    for x in (14 * S, w - 14 * S): d.ellipse([x - 8 * S, by - 8 * S, x + 8 * S, by + 8 * S], fill=GOLD + (255,))
    glow = im.split()[3].filter(ImageFilter.GaussianBlur(10 * S)); halo = Image.new('RGBA', im.size, GOLD + (0,)); halo.putalpha(glow.point(lambda v: int(v * 0.45)))
    out = Image.new('RGBA', im.size); out.alpha_composite(halo); out.alpha_composite(im); out.save(os.path.join(DIR, 'hanger.png'))
    rw, rh = round(3400 * S), round(16 * S); rail = Image.new('RGBA', (rw, rh + round(30 * S)), (0, 0, 0, 0)); rd = ImageDraw.Draw(rail)
    y0 = round(15 * S); rd.rounded_rectangle([0, y0, rw, y0 + rh], radius=rh // 2, fill=(196, 160, 104, 255))
    rd.rounded_rectangle([0, y0 + 2, rw, y0 + rh * 0.45], radius=rh // 4, fill=(250, 226, 180, 255))       # the light along its top
    rail.save(os.path.join(DIR, 'rail.png'))


def swing(t0, a0, amp, T=1.3, tau=2.2, until=D):
    """Angle keys of a pendulum let go at t0 from a0, then swinging from amp: [(t, deg)] at the ends of each swing."""
    k = [(t0, a0)]; t, s, n = t0 + T / 4 + 0.15, 1, 0
    while t < until:
        k.append((round(t, 3), round(s * amp * math.exp(-(t - t0) / tau), 2))); t += T / 2; s = -s; n += 1
    return k


def hang(x, ang, slide):
    """Keys of a phone and of its hanger, both turned about the hook: [(t, dx, dy, z, rx, ry, rz)]."""
    dp = HH - 5 + PHH / 2; dh = HH / 2 - 5; P, Hk = [], []
    for t, a in ang:
        xo = x + slide(t); r = math.radians(a)
        px, py = xo * W - dp * math.sin(r), PIVY + dp * math.cos(r); hx, hy = xo * W - dh * math.sin(r), PIVY + dh * math.cos(r)
        P.append([t, round(px / W, 4), round((py - H / 2) / H, 4), 0, 0, 0, a]); Hk.append([t, round(hx / W, 4), round((hy - H / 2) / H, 4), -2, 0, 0, a, 1])
    return P, Hk


def slide(t):                               # all three come in along the rail from the right and stop at 0.6
    return 0.0 if t >= 0.6 else 1.05 * (1 - t / 0.6) ** 2


nudge = {0: 2.2, 1: 4.6, 2: 7.0}             # when the camera reaches a phone, it gets a small push
phones, hangers = [], []
for i, x in enumerate(XS):
    first = [(0.0, -9), (0.6, 0)] + swing(0.6, 0, 11 - 1.5 * i, until=nudge[i])
    ang = [a for a in first if a[0] < nudge[i]] + swing(nudge[i], 0, 5, until=D + 0.01)
    if ang[-1][0] < D: ang.append((D, 0))
    ang = sorted({round(t, 3): v for t, v in ang}.items())
    P, Hk = hang(x, ang, slide); phones.append(P); hangers.append(Hk)

recs = ['pers-dental', 'pers-burger', 'pers-jewelry']
wins = [{'phone': True, 'rec': [recs[i], 0.0], 'width': PW, 't': [0.0, D], 'keys': phones[i]} for i in (0, 2)]
chips = [{'name': 'rail', 'at': [0, (PIVY - 2 - H / 2) / H, 2, 0, 0, 0], 't': [0.0, D], 'keys': [[0, 0, round((PIVY + 12 - H / 2) / H, 4), 2, 0, 0, 0, 1], [D, 0, round((PIVY + 12 - H / 2) / H, 4), 2, 0, 0, 0, 1]],
          'fade': [[0, 100], [D, 100]]}]
for i in range(3): chips.append({'name': 'hanger', 'at': hangers[i][0][1:7], 't': [0.0, D], 'keys': hangers[i], 'fade': [[0, 100], [D, 100]]})
# the personality tags (gold) and two traits each, hung beside the phone the camera is on
TAGS = [('formal', 'رسمي'), ('casual', 'عفوي'), ('lux', 'فخم')]
TR = [[('t-clear', 'خط واضح'), ('t-calm', 'ألوان هادية')], [('t-bold', 'ألوان جريئة'), ('t-fast', 'حركة سريعة')], [('t-elegant', 'خط أنيق'), ('t-quiet', 'هدوء وفخامة')]]
for i, (n, _) in enumerate(TAGS):
    t0 = nudge[i] + 0.2; t1 = t0 + 2.15; x = XS[i]
    chips.append({'name': n, 'at': [x + 0.19, -0.05, -160, 0, -14, 6], 't': [t0, t1], 'from': [x + 0.19, -0.05, 400], 'sfx': 'glint'})
    chips.append({'name': TR[i][0][0], 'at': [x - 0.26, 0.15, -150, 0, 16, -3], 't': [round(t0 + 0.4, 2), t1], 'from': [x - 0.45, 0.15, 300], 'sfx': 'chip'})
    chips.append({'name': TR[i][1][0], 'at': [x + 0.25, 0.31, -150, 0, -16, 3], 't': [round(t0 + 0.75, 2), t1], 'from': [x + 0.45, 0.31, 300], 'sfx': 'chip'})
chips.append({'name': 'ex', 'at': [0.0, 0.47, -100, 0, 0, 0], 't': [9.6, D], 'from': [0.0, 0.55, 300]})

CY = 0.1
cam = [[0, 0, -0.02, 1.22], [0.6, 0, -0.02, 1.34], [1.9, 0, -0.02, 1.4]]
poi = [[0, 0, -0.02, 0], [1.9, 0, -0.02, 0]]
for i, x in enumerate(XS):
    t = nudge[i]; cam += [[t, x, CY, 0.95], [round(t + 2.2, 2), x, CY, 0.9]]; poi += [[t, x, CY, 0], [round(t + 2.2, 2), x, CY, 0]]
cam += [[9.75, 0, -0.02, 1.4], [D, 0, -0.02, 1.3]]; poi += [[9.75, 0, -0.02, 0], [D, 0, -0.02, 0]]

sfx = [[0.0, 'roll', -8], [0.58, 'tick', -8], [0.62, 'seat', -12]]
for i in range(3): sfx += [[round(nudge[i] - 0.4, 2), 'swish', -9], [nudge[i], 'tick', -11]]
sfx += [[9.4, 'swish', -8], [9.7, 'swell', -12]]
lines = [{'text': 'لو موقعك إنسان… <b>وش بيلبس؟</b>', 'at': 0.05, 'to': 2.15, 'zone': 'top', 'size': 140},
         {'text': 'رسمي… <b>لعيادة وشركة</b>', 'at': 2.25, 'to': 4.5, 'zone': 'top', 'size': 150},
         {'text': 'عفوي… <b>لبرجر وكافيه</b>', 'at': 4.65, 'to': 6.9, 'zone': 'top', 'size': 150},
         {'text': 'فخم… <b>لعطور ومجوهرات</b>', 'at': 7.05, 'to': 9.3, 'zone': 'top', 'size': 150},
         {'text': 'موقعك <b>أي واحد؟</b>', 'at': 9.45, 'to': 11.05, 'zone': 'top', 'size': 170},
         {'text': 'قلّي مشروعك… <b>وأقولك</b>', 'at': 11.15, 'to': 12.75, 'zone': 'top', 'size': 160}]
beat = {'card': 'phone3d', 'dur': D, 'cy': 0.5, 'site': [recs[1], 0.0], 'site_at': 0.0, 'phone_width': PW, 'phone': phones[1], 'wins': wins,
        'cam': cam, 'poi': poi, 'chips': chips, 'swipes': [2.6, 5.1, 7.6], 'blur': [[0.0, 0.45]],
        'orbs': [[-0.5, -0.3, 2600, 620, '#a76ddd', 30], [0.55, 0.15, 3200, 700, '#e8c58c', 16], [-0.2, 0.45, 2300, 480, '#7a3fa8', 30], [0.3, -0.42, 2000, 360, '#e8c58c', 12]],
        'assets': {'dir': DIR, 'colors': {'bg': '#14041c', 'card': '#22102e', 'accent': '#e8c58c', 'ink': '#f8f6f1', 'mute': '#5a4668', 'paper': '#fbf7f0', 'inkdark': '#1d0a2a'},
                   'chips': [{'name': n, 'text': s, 'style': 'gold'} for n, s in TAGS] + [{'name': n, 'text': s} for pair in TR for n, s in pair] + [{'name': 'ex', 'text': 'مثال'}]},
        'lines': lines, 'sfx': sfx}
brief = {'brand': 'elya', 'name': 'elya-cu03', 'w': W, 'h': H, 'fps': 60, 'trans': 0.22, 'grain': 0.1,
         'idea': 'v5-cu03 «لو موقعك إنسان… وش بيلبس؟»: ثلاث جوالات نماذج معلّقة على علّاقات ذهبية بستاند ملابس (رسمي: عيادة الأسنان، عفوي: البرجر، فخم: المجوهرات)، '
                 'تدخل وتتمرجح، والكاميرا تزور كل واحد وصفاته معلقة حوله، ثم ترجع تشوف الثلاثة. كل النماذج بعلامات خيالية. بدون موسيقى.',
         'beats': [beat, {'hero': 'e-logo', 'in': 'flash', 'end': {'hold': 3.0, 'name': False, 'zone': 0.6, 'text': 'اكتب مشروعك… <b>وأقولك ستايله</b>.'},
                          'sfx': [[0.15, 'rise', -6], [0.9, 'seat', -6]]}]}
json.dump(brief, open('/home/user/clip-studio/briefs/elya/elya-cu03.json', 'w'), ensure_ascii=False, indent=1)
draw_assets()
print('phone keys', len(phones[1]), 'first', phones[1][:3])
