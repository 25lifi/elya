"""The villa's plan as an architect's sheet (A2, ink on paper), drawn here: python3 plan_tex.py OUT.png"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFont
K = 4; W, H = 1190 * K, 842 * K; I = Image.new('RGB', (W, H), '#f3efe6'); d = ImageDraw.Draw(I); INK = '#26272c'; F = '/home/user/elya/site/demos/_fonts/'; random.seed(4)
import glob
ft = lambda s, b=False: ImageFont.truetype(FT[1 if b else 0], int(s * K), layout_engine=ImageFont.Layout.RAQM); al = [p for p in glob.glob('/usr/share/fonts/**/*', recursive=True) + glob.glob('/root/.fonts/**/*', recursive=True) + glob.glob('/root/.local/share/fonts/**/*', recursive=True) if 'lexandria' in p and p.endswith('.ttf')]; FT = [al[0], al[-1]]
L = lambda x0, y0, x1, y1, w=.8, c=INK: d.line([x0 * K, y0 * K, x1 * K, y1 * K], fill=c, width=max(1, int(w * K)))
R = lambda x0, y0, x1, y1, w=.8, c=INK, f=None: d.rectangle([x0 * K, y0 * K, x1 * K, y1 * K], outline=c, width=max(1, int(w * K)), fill=f)
def T(x, y, s, z=11, b=False, c=INK, a='mm'): d.text((x * K, y * K), s, font=ft(z, b), fill=c, anchor=a, direction='rtl', language='ar')
def wall(x0, y0, x1, y1): R(x0, y0, x1, y1, .6, INK, '#3a3b41')
def door(x, y, r, a): d.arc([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], a, a + 90, fill=INK, width=int(.6 * K)); q = math.radians(a); L(x, y, x + r * math.cos(q), y + r * math.sin(q), 1.1)
R(22, 22, 1168, 820, 1.4); R(28, 28, 1162, 814, .5); w = 9
# outer walls, inner walls
X0, Y0, X1, Y1 = 120, 110, 900, 690
for a in ((X0, Y0, X1, Y0 + w), (X0, Y1 - w, X1, Y1), (X0, Y0, X0 + w, Y1), (X1 - w, Y0, X1, Y1), (390, Y0, 390 + w, 330), (390, 400, 390 + w, 700 - w), (620, Y0, 620 + w, 210), (620, 280, 620 + w, 560), (620, 640, 620 + w, Y1), (X0, 330, 330, 330 + w), (X0, 520, 395, 520 + w), (629, 300, X1, 300 + w), (629, 470, 790, 470 + w), (860, 470, X1, 470 + w)): wall(*a)
for x, y, r, a in ((330, 334, 60, 0), (394, 334, 66, 90), (624, 214, 66, 90), (624, 564, 74, 90), (790, 474, 70, 0), (250, 524, 0, 0)): r and door(x, y, r, a)
for x in (190, 260, 470, 540, 700, 780): R(x - 26, Y0 - 1, x + 26, Y0 + w + 1, .6, INK, '#f3efe6'); L(x - 26, Y0 + w / 2, x + 26, Y0 + w / 2, .5)
for y in (180, 260, 420, 600): R(X1 - w - 1, y - 24, X1 + 1, y + 24, .6, INK, '#f3efe6'); L(X1 - w / 2, y - 24, X1 - w / 2, y + 24, .5)
# the hall: the pool, the paving, the screens on its left, the stairs, the court with the tree
for i in range(24): L(399 + i * 9.6, 121, 399 + i * 9.6, 540, .18, '#8a8a8a')
for i in range(44): L(399, 121 + i * 9.6, 620, 121 + i * 9.6, .18, '#8a8a8a')
R(478, 200, 542, 470, 1, INK, '#dfe6e6'); R(484, 206, 536, 464, .4)
for i in range(18): L(486, 214 + i * 14, 486 + random.uniform(16, 46), 214 + i * 14, .3, '#6b8088')
for y in (150, 225, 430): R(390 - 1, y, 390 + w + 1, y + 56, .6, INK, '#f3efe6'); [L(391, y + k * 5, 398, y + k * 5 + 5, .5) for k in range(11)]
for i in range(15): L(578, 330 + i * 11, 620, 330 + i * 11, .6)
L(599, 335, 599, 480, .6); L(599, 480, 594, 470, .6); L(599, 480, 604, 470, .6)
cx, cy = 510, 612
for i in range(40): a = i * math.tau / 40; r = random.uniform(34, 44); L(cx, cy, cx + r * math.cos(a), cy + r * math.sin(a), .35, '#5c6a55')
d.ellipse([(cx - 44) * K, (cy - 44) * K, (cx + 44) * K, (cy + 44) * K], outline='#5c6a55', width=int(.8 * K)); d.ellipse([(cx - 17) * K, (cy - 17) * K, (cx + 17) * K, (cy + 17) * K], outline=INK, width=int(.8 * K))
# rooms: tables, beds, kitchen
R(200, 180, 300, 250, .7); [R(x, y, x + 16, y + 14, .5) for x in (208, 242, 276) for y in (162, 254)]; R(150, 400, 240, 480, .7); R(150, 400, 180, 480, .4); R(700, 150, 800, 260, .7); R(705, 154, 745, 175, .4); R(755, 154, 795, 175, .4); R(660, 350, 860, 376, .7); [d.ellipse([(x - 6) * K, 357 * K, (x + 6) * K, 369 * K], outline=INK, width=int(.5 * K)) for x in (690, 712)]; R(700, 540, 840, 610, .7); R(170, 570, 330, 650, .7)
for x, y, s in ((510, 160, 'البهو'), (510, 548, 'الفناء'), (260, 300, 'المجلس'), (260, 370, 'المكتب'), (760, 285, 'الجناح'), (760, 420, 'المطبخ'), (770, 660, 'الطعام'), (250, 556, 'الضيوف')): T(x, y, s, 13)
# dimensions, axes, north, title
for y, xs in ((74, (X0, 394, 624, X1)), (56, (X0, X1))): L(xs[0], y, xs[-1], y, .5); [L(x - 4, y + 4, x + 4, y - 4, .9) for x in xs]; [L(x, y - 6, x, 104, .3, '#777') for x in xs]
for x, ys in ((84, (Y0, 334, 524, Y1)),): L(x, ys[0], x, ys[-1], .5); [L(x - 4, y + 4, x + 4, y - 4, .9) for y in ys]; [L(x - 6, y, 114, y, .3, '#777') for y in ys]
for x, s in (((X0 + 394) / 2, '7.40'), (509, '7.00'), ((624 + X1) / 2, '8.20')): d.text((x * K, 66 * K), s, font=ft(9), fill=INK, anchor='mm')
for i, x in enumerate((X0, 394, 624, X1)): d.ellipse([(x - 11) * K, 722 * K, (x + 11) * K, 744 * K], outline=INK, width=int(.7 * K)); d.text((x * K, 733 * K), 'ABCD'[i], font=ft(10), fill=INK, anchor='mm'); L(x, 700, x, 722, .4)
d.ellipse([1010 * K, 90 * K, 1090 * K, 170 * K], outline=INK, width=int(.8 * K)); d.polygon([(1050 * K, 96 * K), (1036 * K, 136 * K), (1050 * K, 128 * K), (1064 * K, 136 * K)], fill=INK); T(1050, 186, 'شمال', 10)
R(950, 560, 1150, 800, .8); [L(950, y, 1150, y, .5) for y in (640, 690, 745)]; T(1050, 600, 'سَنا', 34, True); T(1050, 665, 'فيلا البهو', 15); T(1050, 718, 'مسقط الدور الأرضي', 12); d.text((1050 * K, 772 * K), '1 : 100', font=ft(13), fill=INK, anchor='mm')
I.save(sys.argv[1])
