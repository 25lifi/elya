"""The two pictures of film 8's floor of phones (9 × 8 of them make one screen): a site's first screen, then the logo.  python3 films/art_mosaic.py"""
import json, os
from PIL import Image, ImageDraw, ImageFont
A = '/home/user/clip-studio/films/art/'; W, H = 2160, 3840
m = Image.open(A + 'ph/sweets.png').convert('RGB'); h_, r_ = m.crop((0, 122, 1170, 342)), m.crop((0, 482, 1170, 482 + 3940)); m = Image.new('RGB', (1170, 4160)); m.paste(h_, (0, 0)); m.paste(r_, (0, 220)); m.resize((W, int(m.height * W / m.width)), Image.LANCZOS).save(A + 'mosaic-site.png'); print(m.size)
g = Image.new('RGB', (W, H)); d = ImageDraw.Draw(g)
for y in range(H): u = y / H; d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * u) for a, b in zip((104, 58, 160), (46, 18, 84))))
G = json.load(open(A + 'logo.json')); S = 3; w = 1800; k = w * S / G['w']; l = Image.new('L', (w * S, int(G['h'] * k))); q = ImageDraw.Draw(l)
for s in G['shapes']:
    q.polygon([(x * k, y * k) for x, y in s['pts']], fill=255); [q.polygon([(x * k, y * k) for x, y in h], fill=0) for h in s['holes']]
l = l.resize((w, int(G['h'] * k / S)), Image.LANCZOS); y0 = 1480; g.paste((255, 214, 150), ((W - w) // 2, y0), l); f = ImageFont.truetype('/root/.local/share/fonts/alexandria/Alexandria[wght].ttf', 190); f.set_variation_by_axes([600]); d.text((W / 2, y0 + l.height + 230), '@elyaweb', font=f, fill=(255, 240, 226), anchor='mm'); g.save(A + 'mosaic-logo.png')
