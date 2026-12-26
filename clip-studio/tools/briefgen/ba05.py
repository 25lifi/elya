"""Writes briefs/elya/elya-ba05.json and draws its paper strip: «صفحة السلة الطويلة» (before/after).
Before: an imagined store's checkout that asks for everything (the elya repo's studio3/live/checkout-long, filmed as ck-long) is
scrolled and scrolled, ends on "step 1 of 6", then prints out of the phone like a never-ending receipt: the whole page as a
fan-folded paper strip whose pieces fold open one after another about their hinges, while the camera follows it down.
It folds back into the phone, the phone turns, and the same order is done in two steps in the sweets example «كاكاو»
(studio3/live/checkout-short, filmed as ck-short): the address from a map, the phone number already known, one tap to confirm.
A piece of the strip turned by rx = φ hangs along (0, cos φ, sin φ) from its hinge (y down, z away from the camera), so its centre
is the hinge plus half its length along that line; a fold is drawn with many keys and linear easing."""
import json, math, os, subprocess
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
DIR = '/home/user/clip-studio/footage/_idea3d/elya-ba05'
PROP = 'http://127.0.0.1:8814/studio3/live/checkout-long/'
PW = 0.52
F = 1.5 * PW * W / 633                       # stage px per css px of a 390-wide recording
SW = 436                                     # the strip's width on the stage (a little narrower than the screen, like a receipt)
NSEG, A = 4, 36                              # pieces of the fan fold, their tilt either way (deg)
PY = -0.2                                    # the phone's place while the strip hangs from it
HY = H / 2 + PY * H + 520                    # the hinge: just above the screen's lower edge, behind the phone
HZ = 8
T_IN = [3.95, 4.35, 4.75, 5.15]              # each piece folds open
T_BACK = 5.98                                # they fold back, last piece first
SA = 6.85                                    # the two-step checkout's phone turns in
D = 13.1


def strip():
    os.makedirs(DIR, exist_ok=True); shot = os.path.join(DIR, '_page.png')
    if not os.path.exists(shot):
        js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
              f"const p=await b.newPage({{viewport:{{width:390,height:786}},deviceScaleFactor:{SW * 1.5 / 390:.4f}}});"
              f"await p.goto('{PROP}',{{waitUntil:'networkidle'}});await p.waitForTimeout(400);"
              f"await p.screenshot({{path:'{shot}',fullPage:true}});await b.close()}})()")
        subprocess.run(['node', '-e', js], check=True, env=dict(os.environ, NO_PROXY='127.0.0.1'))
    im = Image.open(shot).convert('RGBA'); w, h = im.size; seg = h / NSEG
    for i in range(NSEG):
        p = im.crop((0, round(i * seg), w, round((i + 1) * seg))); pw, ph = p.size
        shade = Image.new('L', (pw, ph), 0); d = ImageDraw.Draw(shade)         # creases: darker towards each fold
        for y in range(ph):
            e = min(y, ph - 1 - y) / (ph * 0.14); d.line([(0, y), (pw, y)], fill=round(46 * max(0.0, 1 - e) ** 2 + (14 if i % 2 == 0 else 0)))
        dark = Image.new('RGBA', (pw, ph), (20, 6, 30, 255)); dark.putalpha(shade); p = Image.alpha_composite(p, dark)
        if i == NSEG - 1:                                                          # the receipt's torn end
            m = Image.new('L', (pw, ph), 255); md = ImageDraw.Draw(m); t = 14
            md.polygon([(0, ph)] + [(x, ph - (t if (x // t) % 2 else 0)) for x in range(0, pw + t, t)] + [(pw, ph)], fill=0); p.putalpha(m)
        p.save(os.path.join(DIR, f'seg{i}.png'))
    return w / 1.5, h / NSEG / 1.5            # a piece on the stage


def keys_for(i, P, L, th, phi0):
    """A piece's keys: hidden until it folds open from phi0 to th (with a small swing past), then back to phi0 at its turn."""
    half = L / 2
    def at(t, phi, sz=1.0):
        c = (0.0, P[1] + half * math.cos(math.radians(phi)), P[2] + half * math.sin(math.radians(phi)))
        return [round(t, 3), 0, round((c[1] - H / 2) / H, 5), round(c[2], 2), round(phi, 2), 0, 0, sz]
    t0, K = T_IN[i], []
    n = 9
    for k in range(n + 1):
        u = k / n; e = math.sin(u * math.pi / 2); K.append(at(t0 + 0.36 * u, phi0 + (th - phi0) * e))
    sgn = 1 if th > phi0 else -1
    K += [at(t0 + 0.46, th + 7 * sgn), at(t0 + 0.56, th - 3 * sgn), at(t0 + 0.66, th)]
    tb = T_BACK + 0.09 * (NSEG - 1 - i)
    K += [at(tb, th)] + [at(tb + 0.12 * k / 4, th + (phi0 - th) * k / 4) for k in range(1, 5)]
    fade = [[round(t0 - 0.02, 3), 0], [round(t0, 3), 100], [round(tb + 0.12, 3), 100], [round(tb + 0.14, 3), 0]]
    return K, fade, [round(t0 - 0.03, 3), round(tb + 0.16, 3)]


sw, L = strip()
P = [0.0, HY, HZ]; chips = []; hinge = [tuple(P)]
for i in range(NSEG):
    th = A if i % 2 == 0 else -A
    if i == 0: phi0 = 172.0
    elif th > 0: phi0 = 180 - A - 6.0                      # folded up behind the piece above it, swings open through "away"
    else: phi0 = 180 + A + 6.0; th = 360 - A               # folded up in front of it, swings open towards the camera
    K, fade, tt = keys_for(i, P, L, th, phi0)
    chips.append({'name': f'seg{i}', 'at': K[0][1:7], 't': tt, 'keys': K, 'fade': fade, 'ease': 'linear'})
    r = math.radians(th); P = [0.0, P[1] + L * math.cos(r), P[2] + L * math.sin(r)]; hinge.append(tuple(P))
mid = lambda i: round(((hinge[i][1] + hinge[i + 1][1]) / 2 - H / 2) / H, 3)

# the long checkout's phone: scrolled at an angle, then flat and high while the strip hangs from it, then it turns away
long_keys = [[0.0, 0, 0.06, 0, 10, -16, 3], [1.0, 0, 0.05, 0, 6, -9, 1.5], [2.0, 0, 0.04, 0, 3, -4, 0], [3.3, 0, 0.03, 0, 0, 2, 0],
             [3.85, 0, PY, 0, 0, 0, 0], [6.42, 0, PY, 0, 0, 0, 0], [6.6, 0, -0.04, 0, 0, 0, 0], [6.62, 0, -0.04, 0, 0, 0, 0], [6.86, 0, -0.04, 0, 0, 90, 0]]
wins = [{'phone': True, 'rec': ['ck-long', 0.0], 'width': PW, 't': [0.0, 6.9], 'keys': long_keys}]
phone = [[SA, 0, -0.04, 0, 0, -90, 0], [7.12, 0, -0.04, 0, 0, 0, 0], [9.0, 0, -0.04, 0, 2, -6, 1], [11.0, 0, -0.04, 0, 0, 5, -1], [D, 0, -0.04, 0, 2, -2, 0]]

# while the strip hangs, the camera swings to the left of it, so the fan fold is seen in depth (its point of interest stays on the strip)
cam = [[0.0, 0, 0.0, 0.92], [1.0, 0, 0.01, 0.9], [2.05, 0, 0.03, 0.9], [2.5, 0, 0.2, 0.64], [3.45, 0, 0.21, 0.6],
       [3.9, 0, -0.12, 1.25], [4.45, -0.3, 0.16, 1.4], [4.85, -0.45, 0.36, 1.5], [5.25, -0.5, 0.5, 1.6], [5.85, -0.3, 0.42, 1.85],
       [6.05, -0.2, 0.36, 1.8], [6.45, 0, -0.08, 1.2], [6.65, 0, -0.04, 1.12], [7.2, 0, -0.04, 1.12], [9.0, 0, -0.03, 1.06], [11.0, 0, -0.02, 1.0], [D, 0, -0.03, 1.08]]
poi = [[t, 0, y, 0] for t, x, y, _ in cam]

C = [('lsa', 'لسا؟', 'gold', 60),
     ('q-mail', 'تأكيد الإيميل؟', 'glass', 70), ('q-acct', 'حساب إلزامي؟', 'glass', 70), ('q-code', 'رمز تحقق؟', 'glass', 70), ('q-bday', 'تاريخ ميلادك؟!', 'glass', 70),
     ('two', 'خطوتين بس', 'gold', 48), ('map', 'موقعك من الخريطة', 'glass', 44), ('saved', 'جوالك محفوظ', 'glass', 44),
     ('noacct', 'بدون إنشاء حساب', 'glass', 44), ('done', 'تم الطلب', 'gold', 50, '✓'), ('ex', 'مثال', 'glass', 46)]
chips += [{'name': 'lsa', 'at': [0.3, -0.12, -160, 0, -14, 6], 't': [0.75, 2.15], 'from': [0.45, -0.12, 400], 'sfx': 'glint'}]
for i, (n, side) in enumerate([('q-mail', -1), ('q-acct', 1), ('q-code', -1), ('q-bday', 1)]):
    chips.append({'name': n, 'at': [0.3 * side, mid(i), -120, 0, 14 * side, -4 * side], 't': [round(T_IN[i] + 0.25, 2), T_BACK], 'from': [0.55 * side, mid(i), 200], 'sfx': 'chip'})
chips += [{'name': 'two', 'at': [0.3, -0.17, -150, 0, -14, 4], 't': [7.35, 9.15], 'from': [0.45, -0.17, 400], 'sfx': 'glint'},
          {'name': 'map', 'at': [-0.29, -0.06, -140, 0, 14, -3], 't': [7.7, 9.15], 'from': [-0.5, -0.06, 300], 'sfx': 'chip'},
          {'name': 'saved', 'at': [0.29, 0.14, -140, 0, -14, 3], 't': [8.0, 9.15], 'from': [0.5, 0.14, 300], 'sfx': 'chip'},
          {'name': 'noacct', 'at': [-0.22, 0.22, -150, 0, 14, -4], 't': [9.35, 10.9], 'from': [-0.45, 0.22, 300], 'sfx': 'chip'},
          {'name': 'done', 'at': [0.28, -0.2, -160, 0, -14, 4], 't': [11.5, D], 'from': [0.45, -0.2, 400], 'sfx': 'glint'},
          {'name': 'ex', 'at': [0.32, 0.38, -100, 0, 0, 0], 't': [7.2, D], 'from': [0.32, 0.48, 300]}]

sfx = [[1.96, 'tick', -10], [3.88, 'roll', -9]]
for t in T_IN: sfx += [[t, 'swish', -13], [round(t + 0.34, 2), 'tick', -12]]
sfx += [[5.95, 'swish', -6], [6.4, 'seat', -12], [6.62, 'swish', -8], [7.08, 'seat', -10], [11.42, 'shimmer', -10]]
lines = [{'text': 'صفحة دفع… <b>ما تخلص؟</b>', 'at': 0.05, 'to': 2.15, 'zone': 'top', 'size': 160},
         {'text': 'وهذي… <b>أول خطوة بس!</b>', 'at': 2.25, 'to': 4.05, 'zone': 'low', 'size': 160},
         {'text': 'كل خانة زيادة… <b>تعب للزبون</b>', 'at': 4.15, 'to': 6.25, 'zone': 'top', 'size': 150},
         {'text': 'نفس الطلب… <b>بخطوتين</b>', 'at': 7.0, 'to': 9.0, 'zone': 'top', 'size': 160},
         {'text': 'العنوان والجوال… <b>جاهزين</b>', 'at': 9.1, 'to': 10.9, 'zone': 'top', 'size': 150},
         {'text': 'وتأكيد… <b>بلمسة وحدة</b>', 'at': 11.0, 'to': 13.0, 'zone': 'top', 'size': 160}]
beat = {'card': 'phone3d', 'dur': D, 'cy': 0.5, 'site': ['ck-short', 0.0], 'site_at': SA, 'phone_width': PW, 'phone': phone, 'wins': wins,
        'cam': cam, 'poi': poi, 'scrim': 70, 'chips': chips, 'swipes': [0.08, 0.72, 1.32], 'taps': [8.4, 9.7, 10.7], 'blur': [[5.95, 6.45]],
        'orbs': [[-0.45, -0.3, 2600, 620, '#a76ddd', 30], [0.5, 0.35, 3200, 700, '#e8c58c', 16], [-0.25, 0.9, 2300, 520, '#7a3fa8', 30], [0.35, 1.3, 2600, 520, '#e8c58c', 12]],
        'assets': {'dir': DIR, 'colors': {'bg': '#14041c', 'card': '#22102e', 'accent': '#e8c58c', 'ink': '#f8f6f1', 'mute': '#5a4668', 'paper': '#fbf7f0', 'inkdark': '#1d0a2a'},
                   'chips': [dict({'name': c[0], 'text': c[1], 'style': c[2], 'size': c[3]}, **({'icon': c[4]} if len(c) > 4 else {})) for c in C]},
        'lines': lines, 'sfx': sfx}
brief = {'brand': 'elya', 'name': 'elya-ba05', 'w': W, 'h': H, 'fps': 60, 'trans': 0.22, 'grain': 0.1,
         'idea': 'v5-ba05 «صفحة السلة الطويلة» (قبل/بعد): صفحة دفع لمتجر تخيلي تطلب كل شي، تنسحب وتنسحب وتطلع «الخطوة الأولى من ست»، '
                 'ثم تطبع من الجوال مثل فاتورة ما تخلص (ورقة مطوية تنفتح بالـ3D). ترجع تنطوي، والجوال يلف لنفس الطلب بخطوتين بمثال «كاكاو»: '
                 'العنوان من الخريطة والجوال محفوظ وتأكيد بلمسة. كل شي مثال بعلامات خيالية. بدون موسيقى.',
         'beats': [beat, {'hero': 'e-logo', 'in': 'flash', 'end': {'hold': 3.0, 'name': False, 'zone': 0.6, 'text': 'صفحة الدفع عندك طويلة؟ <b>أقصّرها لك</b>.'},
                          'sfx': [[0.15, 'rise', -6], [0.9, 'seat', -6]]}]}
json.dump(brief, open('/home/user/clip-studio/briefs/elya/elya-ba05.json', 'w'), ensure_ascii=False, indent=1)
print('strip piece', round(sw), '×', round(L), 'hinges', [(round(y), round(z)) for _, y, z in hinge])
