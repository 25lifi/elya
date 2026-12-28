"""The engraved name as a soft-edged mask (white = cut away). python3 -I name_tex.py FONT OUT.png [NAME]"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
f, out = sys.argv[1:3]; name = sys.argv[3] if len(sys.argv) > 3 else 'نورة'; W, H = 2048, 512; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); F = ImageFont.truetype(f, 470); b = d.textbbox((0, 0), name, font=F, direction='rtl', language='ar')
d.text((W / 2 - (b[0] + b[2]) / 2, H / 2 - (b[1] + b[3]) / 2), name, font=F, fill=255, direction='rtl', language='ar'); x0, x1 = W / 2 - (b[2] - b[0]) / 2, W / 2 + (b[2] - b[0]) / 2
for x in (x0 - 120, x1 + 120): d.polygon([(x, H / 2 - 34), (x + 29, H / 2), (x, H / 2 + 34), (x - 29, H / 2)], fill=255)      # a small lozenge at each side
im.filter(ImageFilter.GaussianBlur(3)).save(out); print(b, x0 / W, x1 / W)
