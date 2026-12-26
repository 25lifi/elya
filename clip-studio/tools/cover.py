"""A TikTok cover for a delivered film: one frame of the film, a soft dark band, and the cover words big inside the safe area.

  python3 tools/cover.py <film.mp4 | clean still .png> <seconds> "<line one>\\n<line two>" <out.jpg> [--brand elya] [--series qa|rl|sh|hr|tb|ab|s3|lw|zr]

Line two is drawn in the brand's accent colour. The words sit between 14 % and 42 % of the height, clear of TikTok's own buttons
(the right-hand column and the caption at the bottom). The frame is taken with FFmpeg; the words are shaped with Pillow (Raqm)."""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.expanduser('~/.local/share/fonts/alexandria/Alexandria[wght].ttf')


def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f


def fit(d, text, weight, size, width):
    """The largest size up to `size` at which the line fits `width`."""
    while size > 40:
        f = font(size, weight); x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f, direction='rtl', language='ar')
        if x1 - x0 <= width: return f, (x0, y0, x1, y1)
        size -= 4
    return f, d.textbbox((0, 0), text, font=f, direction='rtl', language='ar')


SERIES = {'qa': ('سؤال صاحب مشروع', '#e8c58c', '#14041c'), 'rl': ('شغل حقيقي', '#a76ddd', '#ffffff'),
          'sh': ('عرض', '#f8f6f1', '#14041c'), 'hr': ('يومياتي', '#f2b8cf', '#14041c'),
          'tb': ('طبقات', '#e8c58c', '#14041c'), 'ab': ('وش تختار؟', '#a76ddd', '#ffffff'), 's3': ('٣ ثواني', '#f8f6f1', '#14041c'),
          'lw': ('لو موقعك…', '#f2b8cf', '#14041c'), 'zr': ('من الصفر', '#f3dcae', '#14041c')}      # plan v6: one colour per series, the same place on every cover


def cover(mp4, t, words, out, brand='elya', series=None):
    b = json.load(open(os.path.join(ROOT, 'brands', brand, 'brand.json'), encoding='utf-8')); c = b['colors']
    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, 'f.png')
        if mp4.lower().endswith(('.png', '.jpg', '.jpeg')): png = mp4      # a clean still of the film (rendered without its lines): the time is not used
        else: subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', '-y', png], check=True)
        im = Image.open(png).convert('RGB').resize((1080, 1920)) if mp4.lower().endswith(('.png', '.jpg', '.jpeg')) else Image.open(png).convert('RGB')
    W, H = im.size
    # a soft dark band behind the words, strongest where they stand, fading to nothing below
    band = Image.new('L', (W, H), 0); g = ImageDraw.Draw(band)
    for y in range(int(0.52 * H)):
        a = 232 if y < 0.36 * H else int(232 * (1 - (y - 0.36 * H) / (0.16 * H)))
        g.line([(0, y), (W, y)], fill=max(0, a))
    im = Image.composite(Image.new('RGB', (W, H), c['navy']), im, band.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im); rows = words.split('\n')[:2]; y = int(0.16 * H); right = W - int(0.13 * W)      # clear of the right-hand buttons
    for i, row in enumerate(rows):
        f, (x0, y0, x1, y1) = fit(d, row, 'Bold' if i else 'Medium', 150 if i else 118, int(0.80 * W))
        x = right - (x1 - x0) - x0
        d.text((x, y - y0), row, font=f, fill=c['mint'] if i else c['ink'], direction='rtl', language='ar')
        y += (y1 - y0) + int(0.03 * H)
    if series:      # the series band: a pill above the words, so the profile grid reads as rows of series
        name, bg, fg = SERIES[series]; f = font(46, 'Bold'); x0, y0, x1, y1 = d.textbbox((0, 0), name, font=f, direction='rtl', language='ar')
        w, h = x1 - x0 + 64, 84; X1 = right; X0 = X1 - w; Y0 = int(0.095 * H)
        d.rounded_rectangle((X0, Y0, X1, Y0 + h), 42, fill=bg); d.text((X0 + 32 - x0, Y0 + (h - (y1 - y0)) / 2 - y0), name, font=f, fill=fg, direction='rtl', language='ar')
    im.save(out, quality=92)
    return out


if __name__ == '__main__':
    v = sys.argv[1:]; br = 'elya'
    if '--brand' in v: k = v.index('--brand'); br = v[k + 1]; v = v[:k] + v[k + 2:]
    se = None
    if '--series' in v: k = v.index('--series'); se = v[k + 1]; v = v[:k] + v[k + 2:]
    a = v
    if len(a) < 4: sys.exit(__doc__)
    print(cover(a[0], float(a[1]), a[2].replace('\\n', '\n'), a[3], br, se))
