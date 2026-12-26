"""Writes briefs/elya/elya-bz03.json and prepares its pieces: «بطاقة منتج من مربع فاضي» (build from zero).
An empty white card falls onto a table (seen from above and in front) with a thud. Its layers fall onto it one by one and stay
floating above it, an exploded view the camera circles: picture, name, the price's place (no number), button, the heart. They
press down into one card, the card stands up and gets its shadow, a tap adds it to the basket (its button turns green), and seven
more cards of the same shop fly in around it into a grid: a shop. All from the fictional sweets example «كاكاو»
(the elya repo's studio3/live/prodcard, cut into layers with tools/snap_parts.cjs).
Every piece is posed by one function of time (the card's tilt, each layer's height above it, the lift after the tap), sampled
every 0.05 s and keyed linearly, so the layers stay glued to the card while it stands up. A layer at (ox, oy) on the card and h
above it, on a card turned rx = θ, sits at the card's centre + (ox, oy cos θ + h sin θ, oy sin θ − h cos θ)."""
import json, math, os, shutil, subprocess
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
DIR = '/home/user/clip-studio/footage/_idea3d/elya-bz03'
SNAP = os.path.join(DIR, '_snap')
PROP = 'http://127.0.0.1:8814/studio3/live/prodcard/'
DPR = 2.8                                     # card png px per css px; chips are drawn at 1.5 × the stage
K = DPR / 1.5                                 # stage px per css px
CY = 0.05
D = 12.8
TILT = -58                                    # the card lying on the table
OTHERS = ['cake', 'cup', 'mac', 'cookie', 'donut', 'bark', 'chunks']


def snap():
    env = dict(os.environ, NO_PROXY='127.0.0.1')
    run = lambda q, out, ids: subprocess.run(['node', '/home/user/clip-studio/tools/snap_parts.cjs', PROP + q, os.path.join(SNAP, out), str(DPR), ids], check=True, env=env, stdout=subprocess.DEVNULL)
    if not os.path.exists(os.path.join(SNAP, 'truffle', 'parts.json')):
        run('?p=truffle', 'truffle', 'img,fav,name,price,btn'); run('?p=truffle&added=1', 'added', 'btn')
        for p in OTHERS: run('?p=' + p, p, 'img')
    os.makedirs(DIR, exist_ok=True)
    shutil.copy(os.path.join(SNAP, 'truffle', 'card-base.png'), os.path.join(DIR, 'base.png'))
    for p in ('img', 'fav', 'name', 'price', 'btn'): shutil.copy(os.path.join(SNAP, 'truffle', f'part-{p}.png'), os.path.join(DIR, f'p-{p}.png'))
    shutil.copy(os.path.join(SNAP, 'added', 'part-btn.png'), os.path.join(DIR, 'p-added.png'))
    for p in OTHERS: shutil.copy(os.path.join(SNAP, p, 'card.png'), os.path.join(DIR, f'c-{p}.png'))
    for p in ('img', 'fav', 'name', 'price', 'btn'):      # its shadow on the card while it floats: its own shape, soft
        a = Image.open(os.path.join(DIR, f'p-{p}.png')).getchannel('A'); pad = 60; m = Image.new('L', (a.size[0] + 2 * pad, a.size[1] + 2 * pad), 0); m.paste(a, (pad, pad))
        m = m.filter(ImageFilter.GaussianBlur(22)).point(lambda v: round(v * 0.5)); im = Image.new('RGBA', m.size, (40, 14, 30, 0)); im.putalpha(m); im.save(os.path.join(DIR, f'sh-{p}.png'))
    cw, ch = Image.open(os.path.join(DIR, 'base.png')).size
    sh = Image.new('L', (cw + 240, ch + 240), 0); ImageDraw.Draw(sh).rounded_rectangle([120, 120, 120 + cw, 120 + ch], 80, fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(46)); im = Image.new('RGBA', sh.size, (6, 0, 10, 0)); im.putalpha(sh); im.save(os.path.join(DIR, 'shadow.png'))
    hd = os.path.join(SNAP, 'header.png')
    if not os.path.exists(hd):      # the real example's header (its ribbon, name and menu): the shop's top
        js = ("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:%s});"
              "await p.goto('http://127.0.0.1:8765/demos/sweets/?hq=1#/shop/all',{waitUntil:'networkidle'});await p.addStyleTag({content:'.kit-fab{display:none!important}'});"
              "await p.waitForTimeout(2500);await p.screenshot({path:'%s',clip:{x:0,y:0,width:390,height:160}});await b.close()})()") % (DPR, hd)
        subprocess.run(['node', '-e', js], check=True, env=env, cwd='/home/user/clip-studio')
    hi = Image.open(hd).convert('RGBA'); m = Image.new('L', hi.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, hi.size[0] - 1, hi.size[1] + 80], 60, fill=255)
    hi.putalpha(m); hi.save(os.path.join(DIR, 'header.png'))
    t = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(t); d.ellipse([20, 20, 220, 220], outline=(255, 255, 255, 230), width=10)
    d.ellipse([80, 80, 160, 160], fill=(255, 255, 255, 120)); t.save(os.path.join(DIR, 'touch.png'))
    return json.load(open(os.path.join(SNAP, 'truffle', 'parts.json')))['parts'], (cw / 1.5, ch / 1.5)


def ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def out3(u): u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 3
def in2(u): u = min(1.0, max(0.0, u)); return u * u
def lerp(a, b, u): return a + (b - a) * u


parts, (CW, CHH) = snap()
GAPX, GAPY = 40, 44
COLX = (CW + GAPX) / 2                        # the shop's two columns: the card goes to the right one (first in Arabic), at its own row
ROW = CHH + GAPY
T_UP, T_TAP, T_MOVE = 5.95, 7.9, 8.95


def theta(t):                                 # the card's tilt: lying, then standing up
    return lerp(TILT, 0, ease((t - T_UP) / 0.9))


def lift(t):                                  # the card's own z: pressed by the tap, then lifted, then back into the shop's plane
    if t < T_TAP: return lerp(0, -60, ease((t - T_UP) / 0.9))
    if t < T_TAP + 0.08: return lerp(-60, -40, (t - T_TAP) / 0.08)
    if t < T_MOVE: return lerp(-40, -150, out3((t - T_TAP - 0.08) / 0.3))
    return -150


def shift(t):                                 # the card slides to its place in the shop
    return COLX * ease((t - T_MOVE) / 0.55)


LAY = [('img', 2.1, 60), ('name', 2.9, 130), ('price', 3.85, 200), ('btn', 4.55, 255), ('fav', 5.0, 290)]       # layer, when it falls, its height
COLL = {n: 5.55 + 0.07 * (len(LAY) - 1 - i) for i, (n, _, _) in enumerate(LAY)}                                  # it presses down (top layer first)


def height(n, t):
    t0, h = next((tt, hh) for nn, tt, hh in LAY if nn == n); i = [x[0] for x in LAY].index(n); h0 = 2.0 * (i + 1)
    if t < t0 + 0.4: return h + 900 * (1 - out3((t - t0) / 0.4))
    return lerp(h, h0, in2((t - COLL[n]) / 0.26))


def pose(ox, oy, h, t, extra=0.0):
    th = math.radians(theta(t)); y = oy * math.cos(th) + h * math.sin(th); z = oy * math.sin(th) - h * math.cos(th) + lift(t)
    return [round((ox + shift(t)) / W, 4), round(CY + (y + extra) / H, 4), round(z, 1), round(theta(t), 2), 0, 0]


def sample(fn, t0, t1, step=0.05, at=()):
    ts = sorted({round(t0 + k * step, 3) for k in range(int((t1 - t0) / step) + 1)} | {round(t1, 3)} | {round(x, 3) for x in at if t0 <= x <= t1})
    return [[t] + fn(t) for t in ts]


KEYT = (0.42, 0.53, 0.64, T_UP, T_UP + 0.9, T_TAP, T_TAP + 0.08, T_TAP + 0.38, T_MOVE, T_MOVE + 0.55)
chips = []


def base_pose(t):                             # the empty card falls onto the table, along its own normal, and bounces once
    if t < 0.42:      # from above the frame, already in sight at the first frame
        u = in2(t / 0.42); r = pose(0, 0, 0, 0.42)
        return [round(lerp(0.05, r[0], u), 4), round(lerp(CY - 0.42, r[1], u), 4), round(lerp(-120, r[2], u), 1), round(lerp(-24, TILT, u), 2), 0, round(lerp(13, 0, u), 2), 1]
    b = -26 * math.sin(min(1.0, (t - 0.42) / 0.22) * math.pi) if t < 0.64 else 0.0
    return pose(0, 0, -b, t) + [1]


chips.append({'name': 'base', 'at': base_pose(0)[:6], 't': [0.0, D], 'keys': sample(base_pose, 0.0, D, at=KEYT), 'ease': 'linear', 'fade': [[0, 100], [D, 100]], 'sound': False})
for n, t0, _ in LAY:
    ox, oy = parts[n][0] * K, parts[n][1] * K
    fn = (lambda ox, oy, n: lambda t: pose(ox, oy, height(n, t), t) + [1])(ox, oy, n)
    chips.append({'name': f'p-{n}', 'at': fn(t0)[:6], 't': [round(t0 - 0.03, 2), D], 'keys': sample(fn, t0, D, at=KEYT + (t0 + 0.4, COLL[n], COLL[n] + 0.26)), 'ease': 'linear',
                  'fade': [[round(t0 - 0.02, 2), 0], [t0, 100], [D, 100]], 'sound': False})
fr = lambda t: pose(0, 0, -4, t) + [round(1 + 4.2 * out3((t - 0.42) / 0.45), 3)]      # the landing: a ring runs out over the table
chips.append({'name': 'touch', 'at': fr(0.42)[:6], 't': [0.42, 0.9], 'keys': sample(fr, 0.42, 0.9, step=0.04), 'ease': 'linear', 'sound': False, 'fade': [[0.42, 0], [0.45, 75], [0.9, 0]]})
ft = lambda t: pose(0, 18, -14, t) + [1.04]
chips.append({'name': 'shadow', 'at': ft(0.4)[:6], 't': [0.36, 6.5], 'keys': sample(ft, 0.36, 6.5, step=0.1, at=KEYT), 'ease': 'linear', 'sound': False,
              'fade': [[0.36, 0], [0.46, 70], [T_UP, 70], [T_UP + 0.4, 0]]})
for n, t0, _ in LAY:
    ox, oy = parts[n][0] * K, parts[n][1] * K
    fn = (lambda ox, oy: lambda t: pose(ox, oy, 1.0, t) + [1])(ox, oy)
    chips.append({'name': f'sh-{n}', 'at': fn(t0)[:6], 't': [t0 + 0.2, COLL[n] + 0.3], 'keys': sample(fn, t0 + 0.2, COLL[n] + 0.3, step=0.1), 'ease': 'linear', 'sound': False,
                  'fade': [[t0 + 0.2, 0], [t0 + 0.42, 100], [COLL[n] + 0.05, 100], [COLL[n] + 0.26, 0]]})
bx, by = parts['btn'][0] * K, parts['btn'][1] * K      # the button after the tap, and the touch
fa = lambda t: pose(bx, by, 9.0, t) + [1]
chips.append({'name': 'p-added', 'at': fa(T_TAP + 0.1)[:6], 't': [T_TAP + 0.08, D], 'keys': sample(fa, T_TAP + 0.08, D, at=KEYT), 'ease': 'linear',
              'fade': [[T_TAP + 0.09, 0], [T_TAP + 0.2, 100], [D, 100]], 'sound': False})
tp = pose(bx, by, 0, T_TAP)
chips.append({'name': 'touch', 'at': tp[:2] + [tp[2] - 120, 0, 0, 0], 't': [T_TAP - 0.08, T_TAP + 0.4], 'sound': False,
              'keys': [[T_TAP - 0.08] + tp[:2] + [tp[2] - 120, 0, 0, 0, 0.35], [T_TAP + 0.4] + tp[:2] + [tp[2] - 120, 0, 0, 0, 1.5]],
              'fade': [[T_TAP - 0.08, 0], [T_TAP, 100], [T_TAP + 0.4, 0]]})
fs = lambda t: [round(shift(t) / W + 0.012, 4), round(CY + 0.022, 4), round(lift(t) + 140, 1), 0, 0, 0, 1.06]       # its shadow, once it stands
chips.append({'name': 'shadow', 'at': fs(6.6)[:6], 't': [6.55, D], 'keys': sample(fs, 6.6, D, step=0.1, at=KEYT), 'ease': 'linear', 'sound': False,
              'fade': [[6.6, 0], [7.0, 85], [T_TAP + 0.08, 85], [T_TAP + 0.4, 60], [D, 60]]})
# the shop: the example's real header, then two columns of cards; seven more fly in, the camera scrolls down the page
HDR_S = (2 * CW + GAPX) / (390 * DPR / 1.5)
hh = 160 * DPR / 1.5 * HDR_S
hy = -CHH / 2 - GAPY - hh / 2
chips.append({'name': 'header', 'at': [0, round(CY + hy / H, 4), -150, 0, 0, 0], 't': [9.1, D], 'scale': round(HDR_S, 3), 'sound': False,
              'keys': [[9.1, 0, round(CY + (hy - 700) / H, 4), -700, -25, 0, 0], [9.55, 0, round(CY + hy / H, 4), -150, 0, 0, 0], [D, 0, round(CY + hy / H, 4), -150, 0, 0, 0]],
              'fade': [[9.09, 0], [9.2, 100], [D, 100]]})
slots = [(-1, 0), (1, 1), (-1, 1), (1, 2), (-1, 2), (1, 3), (-1, 3)]
T_IN = []
for k, (p, (c, r)) in enumerate(zip(OTHERS, slots)):
    t0 = round(9.3 + 0.12 * k, 2); x, y = c * COLX / W, CY + r * ROW / H; side = 1 if c > 0 else -1; T_IN.append(t0)
    st = [round(x + side * 0.55, 4), round(y + 0.12, 4), -900 + 200 * (k % 3), 18, -35 * side, 12 * side]
    chips.append({'name': f'c-{p}', 'at': [round(x, 4), round(y, 4), -150, 0, 0, 0], 't': [t0, D], 'sound': False,
                  'keys': [[t0] + st + [1], [round(t0 + 0.5, 2), round(x, 4), round(y, 4), -150, 0, 0, 0, 1], [D, round(x, 4), round(y, 4), -150, 0, 0, 0, 1]],
                  'fade': [[t0 - 0.01, 0], [t0 + 0.06, 100], [D, 100]]})
chips.append({'name': 'ex', 'at': [0.3, 0.37, -100, 0, 0, 0], 't': [0.6, 8.9], 'from': [0.3, 0.45, 300], 'sound': False})

shake = [[0.42, 0, -0.054, 1.08], [0.47, 0.004, -0.066, 1.08], [0.53, -0.003, -0.058, 1.08], [0.6, 0, -0.06, 1.08]]
cam = [[0.0, 0.02, -0.05, 1.12]] + shake + [[2.0, -0.36, -0.1, 1.02], [3.6, 0.06, -0.13, 0.98], [5.2, 0.38, -0.1, 0.98], [5.9, 0.2, -0.08, 1.0],
       [6.9, 0, 0.02, 0.97], [8.9, -0.03, 0.04, 0.95], [9.7, 0, CY + 0.06, 1.42], [11.0, 0, CY + 0.4, 1.42], [D, 0, CY + 0.76, 1.42]]
poi = [[t, dx, dy, 0] if t <= 0.6 or t > 8.9 else [t, 0, CY, 0] for t, dx, dy, _ in cam]      # the build: the camera swings round the card; the shop: it scrolls straight

sfx = [[0.02, 'swish', -10], [0.42, 'thud', -4], [0.58, 'seat', -13]]
for n, t0, _ in LAY: sfx.append([round(t0 + 0.36, 2), 'chip', -8])
for n, tc in COLL.items(): sfx.append([round(tc + 0.26, 2), 'tick', -12])
sfx += [[T_UP, 'swish', -9], [T_UP + 0.9, 'seat', -11], [T_TAP + 0.1, 'glint', -9], [T_MOVE, 'swish', -9], [9.1, 'swish', -10]]
for t0 in T_IN: sfx.append([round(t0 + 0.47, 2), 'tick', -13])
sfx += [[11.0, 'swish', -12], [12.1, 'swell', -12]]
lines = [{'text': 'مربع فاضي… <b>وش يصير؟</b>', 'at': 0.05, 'to': 1.95, 'zone': 'top', 'size': 160},
         {'text': 'صورة… <b>واسم</b>', 'at': 2.1, 'to': 3.7, 'zone': 'top', 'size': 170},
         {'text': 'مكان السعر… <b>وزر</b>', 'at': 3.8, 'to': 5.45, 'zone': 'top', 'size': 170},
         {'text': 'ظل… <b>وحركة باللمس</b>', 'at': 5.6, 'to': 8.9, 'zone': 'top', 'size': 160},
         {'text': 'وكررها… <b>لكل منتجاتك</b>', 'at': 9.05, 'to': 10.95, 'zone': 'low', 'size': 160},
         {'text': 'وصار عندك… <b>متجر</b>', 'at': 11.05, 'to': 12.7, 'zone': 'low', 'size': 170}]
beat = {'card': 'phone3d', 'dur': D, 'cy': 0.5, 'cam': cam, 'poi': poi, 'scrim': 70, 'chips': chips, 'taps': [T_TAP], 'moves': [0.42],
        'orbs': [[-0.45, -0.3, 2600, 620, '#a76ddd', 30], [0.5, 0.3, 3200, 700, '#e8c58c', 16], [-0.2, 0.5, 2300, 480, '#7a3fa8', 30], [0.3, -0.45, 2000, 360, '#e8c58c', 12],
                 [0.4, 1.2, 2600, 620, '#a76ddd', 26], [-0.4, 1.6, 3000, 560, '#e8c58c', 12]],
        'assets': {'dir': DIR, 'colors': {'bg': '#14041c', 'card': '#22102e', 'accent': '#e8c58c', 'ink': '#f8f6f1', 'mute': '#5a4668', 'paper': '#fbf7f0', 'inkdark': '#1d0a2a'},
                   'chips': [{'name': 'ex', 'text': 'مثال', 'style': 'glass', 'size': 46}]},
        'lines': lines, 'sfx': sfx}
brief = {'brand': 'elya', 'name': 'elya-bz03', 'w': W, 'h': H, 'fps': 60, 'trans': 0.22, 'grain': 0.1,
         'idea': 'v5-bz03 «بطاقة منتج من مربع فاضي»: مربع أبيض فاضي يطيح على طاولة بصوت، وطبقاته تنزل عليه وحدة وحدة وتبقى طايرة فوقه (صورة، اسم، مكان السعر بدون رقم، زر، قلب) '
                 'والكاميرا تلف حولها، ثم تنضغط لبطاقة وحدة تقوم وتاخذ ظلها، ضغطة تضيفها للسلة، وتمشي لمكانها بصفحة متجر: هيدر المثال وسبع بطاقات تطير لأماكنها والكاميرا تنزل مع الصفحة. '
                 'من مثال «كاكاو» الخيالي. بدون موسيقى.',
         'beats': [beat, {'hero': 'e-logo', 'in': 'flash', 'end': {'hold': 3.0, 'name': False, 'zone': 0.6, 'text': 'منتجاتك تستاهل <b>بطاقة كذا</b>.'},
                          'sfx': [[0.15, 'rise', -6], [0.9, 'seat', -6]]}]}
json.dump(brief, open('/home/user/clip-studio/briefs/elya/elya-bz03.json', 'w'), ensure_ascii=False, indent=1)
print('card', round(CW), '×', round(CHH), 'header scale', round(HDR_S, 3), 'keys per layer', len(chips[1]['keys']))
