"""Legends of the laptop's keys, Arabic and Latin, white on black, one cell per key as keys.json lists them. python3 -I keys_tex.py OUTDIR FONT"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
out, F = sys.argv[1:3]; P = 1000; W, H = .2760, .1005; u = .0190; g = .0
R = [[('esc', 1.45)] + [('', 1.0)] * 12 + [('', 1.0)], [('`', 1), ('1 ١', 1), ('2 ٢', 1), ('3 ٣', 1), ('4 ٤', 1), ('5 ٥', 1), ('6 ٦', 1), ('7 ٧', 1), ('8 ٨', 1), ('9 ٩', 1), ('0 ٠', 1), ('-', 1), ('=', 1), ('⌫', 1.5)],
     [('⇥', 1.5), ('Q ض', 1), ('W ص', 1), ('E ث', 1), ('R ق', 1), ('T ف', 1), ('Y غ', 1), ('U ع', 1), ('I ه', 1), ('O خ', 1), ('P ح', 1), ('[ ج', 1), ('] د', 1), ('\\', 1)], [('⇪', 1.8), ('A ش', 1), ('S س', 1), ('D ي', 1), ('F ب', 1), ('G ل', 1), ('H ا', 1), ('J ت', 1), ('K ن', 1), ('L م', 1), ('; ك', 1), ("' ط", 1), ('⏎', 1.8)],
     [('⇧', 2.35), ('Z ئ', 1), ('X ء', 1), ('C ؤ', 1), ('V ر', 1), ('B لا', 1), ('N ى', 1), ('M ة', 1), (', و', 1), ('. ز', 1), ('/ ظ', 1), ('⇧', 2.35)], [('fn', 1), ('⌃', 1), ('⌥', 1), ('⌘', 1.25), ('', 5.2), ('⌘', 1.25), ('⌥', 1), ('‹', 1), ('⌃⌄', 1), ('›', 1)]]
hs = [.0105] + [.0180] * 5; K = []; y = 0; S = 12000; im = Image.new('L', (int(W * S), int(H * S)), 0); d = ImageDraw.Draw(im); f1 = ImageFont.truetype(F, 62); f2 = ImageFont.truetype(F, 50); f3 = ImageFont.truetype(F, 44)
for f in (f1, f2, f3): f.set_variation_by_axes([400])
for r, h in zip(R, hs):
    tot = sum(w for _, w in r); x = 0
    for s, w in r:
        kw = W * w / tot; K.append([x, y, kw, h]); cx, cy = (x + kw / 2) * S, (y + h / 2) * S; a = s.split(' ')
        if len(a) == 2: d.text((cx - 38, cy - 34), a[0], font=f2, fill=255, anchor='mm'); d.text((cx + 34, cy + 28), a[1], font=f1, fill=255, anchor='mm')
        elif s: d.text((cx, cy), s, font=f3 if h < .015 or len(s) > 1 else f1, fill=255, anchor='mm')
        x += kw
    y += h
im.save(out + '/keys.png'); json.dump(dict(W=W, H=H, K=K), open(out + '/keys.json', 'w')); print(im.size, len(K), y)
