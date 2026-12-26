"""Writes briefs/elya/elya-is03.json: the salon business card lands, splits into layers, and each piece flies into its place
on the salon demo in the phone. Numbers are worked out here so the timing and the landing spots can be tuned in one place."""
import json, math, os, sys

W, H = 1080, 1920
PW = 0.52                                   # phone width share
F = 1.5 * PW * W / 633                      # clip px per css px of the recording (bezel 633 px wide, screen 585)
PY = 0.03                                   # phone centre dy
CARD_DY = 0.05
# the card's pieces: cut from the elya repo's studio3/live/bizcard page (served on :8814) with
#   node tools/snap_parts.cjs http://127.0.0.1:8814/studio3/live/bizcard/ <dir> 2.25 logo,dots,svc,wa
# then copied into the brief's assets dir as card.png, cardbase.png (card-base.png) and p-<id>.png; their places are kept beside this file
parts = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'is03-parts.json')))['parts']


def site(x, y):                             # a css point of the recording → dx, dy of the world
    return round((x - 195) * F / W, 4), round(PY + (y - 422) * F / H, 4)


def stack(p):                               # where a piece sits on the card (scale 1: a css px of the card is 1.5 px)
    ox, oy = parts[p][:2]
    return round(ox * 1.5 / W, 4), round(CARD_DY + oy * 1.5 / H, 4)


SA = 3.1                                    # the phone flips in
# piece: explode depth, lift start, departure, target css point, target css width, chip
P = [('logo', -950, 1.95, 3.55, (325, 135), 112),
     ('dots', -700, 2.00, 4.50, (77, 135), 120),
     ('svc', -450, 2.05, 5.75, (195, 452), 300),
     ('wa', -220, 2.10, 7.35, (195, 379), 250)]
chips = []
card = {'name': 'card', 'at': [0, CARD_DY, 0, 0, 0, 0], 't': [0.0, 1.97],
        'keys': [[0.0, 0.08, -0.03, 800, 30, -36, -20, 1], [0.48, 0, CARD_DY, 0, 7, -9, -4, 1], [0.68, 0, CARD_DY, -28, -3, 3, 1, 1],
                 [0.95, 0, CARD_DY, 0, 0, 0, 0, 1], [1.95, 0, CARD_DY, 0, 0, 0, 0, 1]],
        'fade': [[0.0, 100], [1.95, 100], [1.97, 0]]}
base = {'name': 'cardbase', 'at': [0, CARD_DY, 0, 0, 0, 0], 't': [1.95, 3.6],
        'keys': [[1.95, 0, CARD_DY, 0, 0, 0, 0, 1], [3.05, 0, CARD_DY, 0, 0, 0, 0, 1], [3.5, -1.3, CARD_DY, 300, 0, 0, 0, 1]],
        'fade': [[1.95, 100], [3.6, 100]]}
chips += [card, base]
for name, ez, lift, dep, tgt, tw, in P:
    sx, sy = stack(name); tx, ty = site(*tgt); cw = parts[name][2]
    s = round(tw * F / (cw * 1.5), 3); land = round(dep + 0.62, 3)
    mx, my = round(tx - 0.28, 4), round(ty + 0.06, 4)
    keys = [[1.95, sx, sy, 0, 0, 0, 0, 1], [lift, sx, sy, 0, 0, 0, 0, 1], [lift + 0.5, sx, sy, ez, 0, 0, 0, 1], [3.05, sx, sy, ez, 0, 0, 0, 1],
            [3.5, sx - 1.3, sy, ez + 300, 0, 0, 0, 1], [dep, sx - 1.3, sy, ez + 300, 0, 0, 0, 1],
            [round(dep + 0.3, 3), mx, my, -380, 8, 32, -10, round((1 + s) / 2, 3)], [land, tx, ty, -40, 0, 0, 0, round(s * 1.12, 3)],
            [round(land + 0.12, 3), tx, ty, -8, 0, 0, 0, s], [round(land + 0.32, 3), tx, ty, -4, 0, 0, 0, s]]
    chips.append({'name': 'p-' + name, 'at': [sx, sy, 0, 0, 0, 0], 't': [1.95, round(land + 0.32, 3)], 'keys': keys,
                  'fade': [[1.95, 100], [round(land + 0.12, 3), 100], [round(land + 0.3, 3), 0]]})
    print(name, 'stack', sx, sy, 'target', tx, ty, 'scale', s, 'land', land)
# labels in the air
chips += [{'name': 'hdr', 'at': [0.31, -0.15, -140, 0, -16, 3], 't': [4.2, 5.2], 'from': [0.5, -0.15, 300], 'sfx': 'chip'},
          {'name': 'btn', 'at': [-0.31, -0.15, -140, 0, 16, -3], 't': [5.15, 6.15], 'from': [-0.5, -0.15, 300], 'sfx': 'chip'},
          {'name': 'svcp', 'at': [0.27, 0.2, -140, 0, -16, 3], 't': [6.4, 7.5], 'from': [0.5, 0.2, 300], 'sfx': 'chip'},
          {'name': 'book', 'at': [-0.26, 0.2, -140, 0, 16, -3], 't': [8.0, 9.3], 'from': [-0.5, 0.2, 300], 'sfx': 'glint'},
          {'name': 'ex', 'at': [0.27, 0.33, -90, 0, -16, 3], 't': [9.45, 12.9], 'from': [0.45, 0.33, 300]}]

# the camera: lands on the card, orbits the split layers, swings back to the phone, small trucks toward each landing
cam = [[0, 0, CARD_DY, -1180], [0.48, 0, CARD_DY, -1120], [1.95, 0, CARD_DY, -1050]]
poi = [[0, 0, CARD_DY, 0], [1.95, 0, CARD_DY, 0]]
R, PZ = 1600, -450
for t, a in ((2.55, -36), (3.02, -44)):
    r = math.radians(a); cam.append([t, round(R * math.sin(r) / W, 4), CARD_DY + 0.07, round(PZ - R * math.cos(r))]); poi.append([t, 0, CARD_DY, PZ])
cam += [[3.5, 0, PY, -1050], [4.15, 0.03, PY - 0.03, -990], [5.15, -0.03, PY - 0.03, -990], [6.35, 0, PY + 0.01, -1010], [7.95, 0, PY, -1010],
        [9.2, 0, PY, -1050], [13.0, 0.02, PY - 0.04, -960]]
poi += [[3.5, 0, PY, 0], [4.15, 0.03, PY - 0.03, 0], [5.15, -0.03, PY - 0.03, 0], [6.35, 0, PY + 0.01, 0], [7.95, 0, PY, 0], [9.2, 0, PY, 0], [13.0, 0, PY - 0.04, 0]]
phone = [[SA, 0.4, PY, 300, 0, -90, 0], [3.5, 0, PY, 0, 0, 0, 0], [9.2, 0, PY, 0, 0, 0, 0], [10.1, 0, PY, 0, 3, -8, -1], [13.0, 0, PY, 0, 2, 6, 0]]

sfx = [[0.0, 'swish', -5], [0.46, 'seat', -6], [0.5, 'tap', -9], [1.88, 'rise', -10], [1.95, 'chip', -9], [2.0, 'chip', -10], [2.05, 'chip', -10], [2.1, 'chip', -10],
       [2.5, 'swish', -12], [3.04, 'swish', -4], [3.45, 'seat', -9]]
for name, ez, lift, dep, tgt, tw in P: sfx += [[dep, 'swish', -10], [round(dep + 0.62, 3), 'glint', -9]]
sfx += [[9.3, 'swell', -12]]
lines = [{'text': 'كرتك فيه <b>نص موقعك</b>', 'at': 0.05, 'to': 1.9, 'zone': 'top', 'size': 165},
         {'text': 'كل جزء… <b>له مكان</b>', 'at': 2.0, 'to': 3.85, 'zone': 'top', 'size': 150},
         {'text': 'الشعار والألوان… <b>هوية الموقع</b>', 'at': 3.95, 'to': 5.75, 'zone': 'top', 'size': 140},
         {'text': 'الخدمات… <b>صفحة كاملة</b>', 'at': 5.85, 'to': 7.45, 'zone': 'top', 'size': 150},
         {'text': 'والواتساب… <b>حجز مباشر</b>', 'at': 7.55, 'to': 9.25, 'zone': 'top', 'size': 150},
         {'text': 'والباقي… <b>أبنيه لك</b>', 'at': 9.35, 'to': 11.0, 'zone': 'top', 'size': 150},
         {'text': 'من كرت… <b>لموقع كامل</b>', 'at': 11.1, 'to': 12.9, 'zone': 'top', 'size': 160}]
beat = {'card': 'phone3d', 'dur': 13.0, 'moves': [11.4], 'cy': 0.5, 'site': ['is-salon', 0.0], 'site_at': SA, 'phone_width': PW, 'cam_px': True,
        'cam': cam, 'poi': poi, 'phone': phone, 'chips': chips, 'taps': [11.4], 'swipes': [5.7, 7.3, 9.2], 'blur': [[0.0, 0.35], [3.02, 3.48]],
        'assets': {'dir': '/home/user/clip-studio/footage/_idea3d/elya-is03',
                   'colors': {'bg': '#14041c', 'card': '#22102e', 'accent': '#e8c58c', 'ink': '#f8f6f1', 'mute': '#5a4668', 'paper': '#fbf7f0', 'inkdark': '#1d0a2a'},
                   'chips': [{'name': 'hdr', 'text': 'الهيدر'}, {'name': 'btn', 'text': 'الأزرار'}, {'name': 'svcp', 'text': 'صفحة الخدمات'},
                             {'name': 'book', 'text': 'حجز بخطوات', 'icon': '✓', 'style': 'gold'}, {'name': 'ex', 'text': 'مثال'}]},
        'lines': lines, 'sfx': sfx}
brief = {'brand': 'elya', 'name': 'elya-is03', 'w': W, 'h': H, 'fps': 60, 'trans': 0.22, 'grain': 0.1,
         'idea': 'v5-is03 «كرت عمل ← موقع كامل»: كرت عمل لصالون خيالي (مَيْس، نموذج elyaweb) يطيح ويستقر، ينفصل لطبقات بالعمق (الشعار، الألوان، الخدمات، الواتساب)، '
                 'والكاميرا تلف حولها، ثم كل قطعة تطير وتستقر مكانها بالموقع على الجوال: الهيدر، الأزرار، صفحة الخدمات، خطوات الحجز. بدون موسيقى.',
         'beats': [beat, {'hero': 'e-logo', 'in': 'flash', 'end': {'hold': 3.0, 'name': False, 'zone': 0.6, 'text': 'كرتك جاهز؟ <b>موقعك بعده</b>.'},
                          'sfx': [[0.15, 'rise', -6], [0.9, 'seat', -6]]}]}
json.dump(brief, open('/home/user/clip-studio/briefs/elya/elya-is03.json', 'w'), ensure_ascii=False, indent=1)
print('F', round(F, 4))
