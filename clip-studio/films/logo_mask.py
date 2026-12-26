import json
from PIL import Image, ImageDraw
G = json.load(open('/home/user/clip-studio/films/art/logo.json')); N = 6144; im = Image.new('L', (N, N), 0); d = ImageDraw.Draw(im); k = N * .84 / G['w']; ox = N * .08; oy = (N - G['h'] * k) / 2
for sh in G['shapes']:
    d.polygon([(ox + x * k, oy + y * k) for x, y in sh['pts']], fill=255)
    for h in sh['holes']: d.polygon([(ox + x * k, oy + y * k) for x, y in h], fill=0)
im = im.resize((2048, 2048), Image.LANCZOS); im.save('/home/user/clip-studio/films/art/logo-mask.png'); im.crop((100, 700, 1950, 1350)).resize((925, 325)).save('/tmp/mask.png')

# films/art/logo-mask.png was then split into ely | aw | eb, a third of the picture each (scale 1.05), so the slots of the cube fall between letters; the undivided one is logo-mask-plain.png
