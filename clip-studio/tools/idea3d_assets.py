"""The flat pieces of the "idea → site" 3D film, drawn with Pillow (Arabic shaped with Raqm) as transparent PNGs, so EffectCraft
only has to place them in depth, light them and move the camera:
  prompt/fNNNNN.png   the request box: a title, the idea typed letter by letter with a caret, then the send button pressed (60 fps)
  plan/fNNNNN.png     the plan panel: a title with a turning mark, then each line ticked in turn (60 fps)
  card-*.png          idea cards: photos, colours, type, a voice note, a logo sketch
  page-*.png          finished demo pages with rounded corners, for the fan at the end
  bezel.png           a phone body with a transparent screen, laid over the site recording
usage: python3 -I tools/idea3d_assets.py <brief.json>   (reads each "story3d" or "phone3d" beat's "assets" block; writes into its "dir")
  chip-name.png       floating labels ("chips": [{"name", "text", "style": glass|gold|muted, "strike", "icon"}])"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = os.path.expanduser('~/.local/share/fonts/alexandria/Alexandria[wght].ttf')
S = 1.5                                     # drawn at 1.5× the film's pixels, so the camera can come close


def font(size, weight='Regular'):
    f = ImageFont.truetype(FONT, round(size * S))
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f


def rgba(h, a=255):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def rtext(d, xr, y, text, f, fill):
    """Right-aligned Arabic (or mixed) text; returns its width."""
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f, direction='rtl', language='ar')
    d.text((xr - (x1 - x0) - x0, y - y0), text, font=f, fill=fill, direction='rtl', language='ar'); return x1 - x0


def panel(w, h, r, fill, stroke, sw=2, shadow=True):
    """A glass card: soft shadow, filled body, a fine rim. Sizes in film px."""
    W, H, R, pad = round(w * S), round(h * S), round(r * S), round(60 * S)
    im = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 18 * S, pad + W, pad + H + 18 * S), R, fill=(5, 0, 9, 170))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(26 * S)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((pad, pad, pad + W, pad + H), R, fill=fill, outline=stroke, width=max(1, round(sw * S)))
    return im, d, pad


def photo_card(src, w, h, cap, C, out):
    im, d, p = panel(w, h, 34, rgba(C['card']), rgba(C['ink'], 40))
    ph = Image.open(src).convert('RGB'); W, H = round((w - 24) * S), round((h - 24 - 74) * S)
    k = max(W / ph.width, H / ph.height); ph = ph.resize((math.ceil(ph.width * k), math.ceil(ph.height * k)), Image.LANCZOS)
    ph = ph.crop(((ph.width - W) // 2, (ph.height - H) // 2, (ph.width - W) // 2 + W, (ph.height - H) // 2 + H))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W, H), round(24 * S), fill=255); im.paste(ph, (p + round(12 * S), p + round(12 * S)), m)
    rtext(d, p + round((w - 26) * S), p + round((h - 62) * S), cap, font(30, 'Medium'), rgba(C['ink'], 230)); im.save(out)


def palette_card(sw, C, out, title):
    w, h = 470, 300; im, d, p = panel(w, h, 34, rgba(C['card']), rgba(C['ink'], 40))
    rtext(d, p + round((w - 30) * S), p + round(26 * S), title, font(32, 'Medium'), rgba(C['ink'], 235))
    for i, c in enumerate(sw):
        cx = p + round((w - 80 - i * 104) * S); cy = p + round(160 * S); r = round(40 * S)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba(c), outline=rgba(C['ink'], 70), width=round(2 * S))
        f = font(19, 'Regular'); t = c.upper(); tw = d.textlength(t, font=f); d.text((cx - tw / 2, cy + r + 16 * S), t, font=f, fill=rgba(C['ink'], 150))
    im.save(out)


def type_card(C, out, title, sample):
    w, h = 420, 330; im, d, p = panel(w, h, 34, rgba(C['card']), rgba(C['ink'], 40))
    rtext(d, p + round((w - 30) * S), p + round(26 * S), title, font(32, 'Medium'), rgba(C['ink'], 235))
    rtext(d, p + round((w - 34) * S), p + round(92 * S), sample, font(118, 'Bold'), rgba(C['accent']))
    f = font(24, 'Regular'); d.text((p + 32 * S, p + (h - 58) * S), 'Alexandria', font=f, fill=rgba(C['ink'], 150)); im.save(out)


def voice_card(C, out, title):
    w, h = 520, 190; im, d, p = panel(w, h, 95, rgba(C['card']), rgba(C['ink'], 40))
    rtext(d, p + round((w - 34) * S), p + round(24 * S), title, font(28, 'Medium'), rgba(C['ink'], 220))
    cx, cy, r = p + round((w - 70) * S), p + round(118 * S), round(34 * S)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba(C['accent']))
    d.polygon([(cx - 10 * S, cy - 16 * S), (cx - 10 * S, cy + 16 * S), (cx + 16 * S, cy)], fill=rgba(C['bg']))
    for i in range(30):
        x = cx - r - (22 + i * 13) * S; a = 0.25 + 0.75 * abs(math.sin(i * 1.7) * math.sin(i * 0.43 + 1))
        hh = (10 + 46 * a) * S; d.rounded_rectangle((x - 3.5 * S, cy - hh / 2, x + 3.5 * S, cy + hh / 2), round(3 * S), fill=rgba(C['ink'], 200 if i < 12 else 90))
    im.save(out)


def logo_card(C, out, title, name):
    w, h = 380, 330; im, d, p = panel(w, h, 34, rgba(C['paper']), rgba(C['ink'], 40))
    rtext(d, p + round((w - 30) * S), p + round(26 * S), title, font(30, 'Medium'), rgba(C['inkdark'], 200))
    f = font(104, 'Bold'); x0, y0, x1, y1 = d.textbbox((0, 0), name, font=f, direction='rtl', language='ar')
    d.text((p + (w * S - (x1 - x0)) / 2 - x0, p + 120 * S - y0), name, font=f, fill=rgba(C['blue']), direction='rtl', language='ar')
    cx, cy = p + w * S / 2, p + 268 * S; d.ellipse((cx - 70 * S, cy - 6 * S, cx + 70 * S, cy + 6 * S), fill=rgba(C['sun'])); im.save(out)


def page_card(src, out, C, w=390):
    ph = Image.open(src).convert('RGB'); k = w * S / ph.width; ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
    W, H, R, pad = ph.width, ph.height, round(40 * S), round(50 * S)
    im = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 16 * S, pad + W, pad + H + 16 * S), R, fill=(5, 0, 9, 180)); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(22 * S)))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W - 1, H - 1), R, fill=255); im.paste(ph, (pad, pad), m)
    ImageDraw.Draw(im).rounded_rectangle((pad, pad, pad + W - 1, pad + H - 1), R, outline=rgba(C['ink'], 50), width=round(2 * S)); im.save(out)


def chip(C, out, text, style='glass', strike=False, icon=None, size=46):
    """A floating label: a glass pill with words (and an icon drawn from DejaVu), optionally struck through in the accent."""
    f = font(size, 'Medium'); probe = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    x0, y0, x1, y1 = probe.textbbox((0, 0), text, font=f, direction='rtl', language='ar'); tw = (x1 - x0) / S
    fi = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', round(size * 1.15 * S)) if icon else None
    iw = (probe.textlength(icon, font=fi) / S + 22) if icon else 0
    w, h = tw + iw + 2 * 0.9 * size, 2.0 * size
    fill, rim, ink = {'glass': (rgba(C['card'], 235), rgba(C['ink'], 70), rgba(C['ink'])), 'gold': (rgba(C['accent']), rgba(C['accent']), rgba(C['bg'])),
                      'muted': (rgba(C['card'], 200), rgba(C['ink'], 40), rgba(C['ink'], 140))}[style]
    im, d, p = panel(w, h, h / 2, fill, rim, sw=2)
    xr = p + (w - 0.9 * size) * S; rtext(d, xr, p + (h * S - (y1 - y0)) / 2, text, f, ink)
    if icon: d.text((p + 0.9 * size * S, p + (h - size * 1.3) / 2 * S), icon, font=fi, fill=rgba(C['accent']) if style != 'gold' else ink)
    if strike: d.line([(p + 0.5 * size * S, p + h * S * 0.78), (p + (w - 0.5 * size) * S, p + h * S * 0.22)], fill=rgba('#ff5d73'), width=round(7 * S))
    im.save(out)


def prompt_seq(C, A, d_out, fps=60):
    """The request box. A: {"title", "idea", "type_from", "type_to", "press", "dur"} (seconds of the sequence)."""
    os.makedirs(d_out, exist_ok=True); w, h = 940, 360; idea = A['idea']; n = round(A.get('dur', 2.2) * fps)
    base, _, p = panel(w, h, 46, rgba(C['card'], 240), rgba(C['accent'], 110), sw=2.5)
    d = ImageDraw.Draw(base); fx = font(40, 'Medium')
    star = p + round((w - 46) * S); sy = p + round(48 * S)
    d.text((star - 14 * S, sy - 22 * S), '✦', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', round(34 * S)), fill=rgba(C['accent']))
    rtext(d, star - round(34 * S), sy - round(20 * S), A['title'], fx, rgba(C['ink'], 200))
    for i, t in enumerate(A.get('chips', [])):
        f = font(28, 'Regular'); tw = d.textbbox((0, 0), t, font=f, direction='rtl', language='ar'); cw = tw[2] - tw[0] + 48 * S
        xr = A.setdefault('_xr', p + round((w - 34) * S)); A['_xr'] = xr - cw - 14 * S; y = p + round((h - 78) * S)
        d.rounded_rectangle((xr - cw, y, xr, y + 56 * S), round(28 * S), outline=rgba(C['ink'], 60), width=round(2 * S)); rtext(d, xr - 22 * S, y + 11 * S, t, f, rgba(C['ink'], 170))
    fi = next(f for f in (font(z, 'Regular') for z in range(54, 30, -2)) if ImageDraw.Draw(base).textlength(idea, font=f, direction='rtl', language='ar') < (w - 120) * S); t0, t1, tp = A.get('type_from', 0.3), A.get('type_to', 1.5), A.get('press', 1.65)
    for k in range(n):
        t = k / fps; im = base.copy(); dd = ImageDraw.Draw(im); m = 0 if t < t0 else min(len(idea), math.ceil((t - t0) / (t1 - t0) * len(idea)))
        shown = idea[:m]; xr = p + round((w - 40) * S); y = p + round(118 * S)
        tw = rtext(dd, xr, y, shown, fi, rgba(C['ink'])) if shown else 0
        if (t < t1 + 0.05) or int(t * 2.2) % 2 == 0: dd.rectangle((xr - tw - 12 * S, y - 2 * S, xr - tw - 7 * S, y + 62 * S), fill=rgba(C['accent']))
        bx, by, r = p + round(66 * S), p + round((h - 60) * S), round(38 * S)
        pr = 1.0 - 0.14 * max(0.0, 1 - abs(t - tp) / 0.09) if t > tp - 0.1 else 1.0
        rr = r * pr; lit = t >= tp
        dd.ellipse((bx - rr, by - rr, bx + rr, by + rr), fill=rgba(C['accent'] if (m >= len(idea) or lit) else C['mute']))
        dd.line([(bx, by + 14 * S * pr), (bx, by - 14 * S * pr)], fill=rgba(C['bg']), width=round(5 * S)); dd.line([(bx - 11 * S * pr, by - 3 * S * pr), (bx, by - 14 * S * pr), (bx + 11 * S * pr, by - 3 * S * pr)], fill=rgba(C['bg']), width=round(5 * S), joint='curve')
        if lit and t < tp + 0.35:
            g = (t - tp) / 0.35; R = r * (1 + 1.6 * g); dd.ellipse((bx - R, by - R, bx + R, by + R), outline=rgba(C['accent'], round(200 * (1 - g))), width=round(4 * S))
        im.save(os.path.join(d_out, f'f{k:05d}.png'))
    return n


def plan_seq(C, A, d_out, fps=60):
    """The plan: a title and lines that get their tick one after another. A: {"title", "items": [...], "at": [...], "dur", "thumbs": [png…]}."""
    os.makedirs(d_out, exist_ok=True); items = A['items']; w = 840; row = 104; h = 150 + row * len(items) + (170 if A.get('thumbs') else 40); n = round(A.get('dur', 2.6) * fps)
    base, _, p = panel(w, h, 46, rgba(C['card'], 240), rgba(C['accent'], 90), sw=2.5); d = ImageDraw.Draw(base)
    rtext(d, p + round((w - 96) * S), p + round(44 * S), A['title'], font(42, 'Bold'), rgba(C['ink']))
    if A.get('thumbs'):
        for i, tp_ in enumerate(A['thumbs'][:5]):
            th = Image.open(tp_).convert('RGBA'); k = 118 * S / th.height; th = th.resize((max(1, round(th.width * k)), round(118 * S)), Image.LANCZOS)
            base.alpha_composite(th, (p + round((w - 40) * S) - (i + 1) * round(150 * S), p + round((h - 150) * S)))
    fi = font(38, 'Medium'); ats = A.get('at', [0.35 + 0.34 * i for i in range(len(items))])
    for k in range(n):
        t = k / fps; im = base.copy(); dd = ImageDraw.Draw(im)
        sx, sy = p + round((w - 56) * S), p + round(70 * S); a = t * 4.2      # the turning mark beside the title
        for j in range(6):
            q = a + j * math.pi / 3; dd.line([(sx + 8 * S * math.cos(q), sy + 8 * S * math.sin(q)), (sx + 22 * S * math.cos(q), sy + 22 * S * math.sin(q))], fill=rgba(C['accent'], 255 - j * 30), width=round(5 * S))
        for i, it in enumerate(items):
            y = p + round((146 + row * i) * S); on = t >= ats[i]; g = min(1.0, max(0.0, (t - ats[i]) / 0.18)); cx, cy, r = p + round((w - 60) * S), y + round(34 * S), round(24 * S)
            if on:
                rr = r * (1 + 0.25 * math.sin(math.pi * g)); dd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=rgba(C['accent']))
                dd.line([(cx - 11 * S, cy + 1 * S), (cx - 3 * S, cy + 9 * S), (cx + 12 * S, cy - 9 * S)], fill=rgba(C['bg']), width=round(5 * S), joint='curve')
            else: dd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=rgba(C['ink'], 80), width=round(3 * S))
            rtext(dd, cx - round(50 * S), y + round(12 * S), it, fi, rgba(C['ink'], 255 if on else 120))
        im.save(os.path.join(d_out, f'f{k:05d}.png'))
    return n


def bezel(C, out, sw=390, sh=844, r=58, rim=16):
    W, H, R, B = round((sw + 2 * rim) * S), round((sh + 2 * rim) * S), round((r + rim) * S), round(rim * S)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), R, fill=rgba('#0b0610'), outline=rgba(C['accent'], 120), width=round(3 * S))
    d.rounded_rectangle((round(4 * S), round(4 * S), W - 1 - round(4 * S), H - 1 - round(4 * S)), R - round(4 * S), outline=rgba(C['ink'], 40), width=round(2 * S))
    hole = Image.new('L', (W, H), 0); ImageDraw.Draw(hole).rounded_rectangle((B, B, W - 1 - B, H - 1 - B), round(r * S), fill=255)
    im.putalpha(Image.composite(Image.new('L', (W, H), 0), im.getchannel('A'), hole)); im.save(out)


def main(brief):
    b = json.load(open(brief, encoding='utf-8'))
    for q in b['beats']:
        if q.get('card') in ('story3d', 'phone3d') and q.get('assets'): draw(q['assets'])


def sunglare(out, at=(0.85, 0.1), w=1080, h=1920, warm=(1.0, 0.96, 0.86)):
    """Strong sunlight for a Screen layer: a hot core, a wide halo that still covers the middle of the frame, a few soft lens ghosts
    on the line through the centre. On black (Screen adds light, black adds none)."""
    import numpy as np
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); sx, sy = at[0] * w, at[1] * h
    r = np.hypot(xx - sx, yy - sy)
    v = 1.0 * np.exp(-(r / 210) ** 2) + 0.45 * np.exp(-(r / 650) ** 2) + 0.45 * np.exp(-(r / 1500) ** 2) + 0.04
    for k, (f, rad, a) in enumerate(((0.55, 90, 0.10), (1.15, 150, 0.07), (1.45, 60, 0.12))):      # ghosts: centre - f·(sun - centre)
        gx, gy = w / 2 - (f - 1) * (sx - w / 2) if f > 1 else sx + f * (w / 2 - sx) * 2, h / 2 - (f - 1) * (sy - h / 2) if f > 1 else sy + f * (h / 2 - sy) * 2
        v += a * np.exp(-(np.hypot(xx - gx, yy - gy) / rad) ** 4)
    top = np.clip((yy / h - 0.12) / 0.12, 0, 1) * 0.75 + 0.25; v = v * top      # the band of the written lines stays dark enough to read on
    v = np.clip(v, 0, 1)
    rgb = np.stack([v * warm[0], v * warm[1], v * warm[2]], -1)
    Image.fromarray((rgb * 255).astype('uint8'), 'RGB').save(out)


def sheen(out, sw=390, sh=844, r=58, rim=16, haze=0.42, band=0.3):
    """Sun on the phone's glass: a white veil (haze) with a brighter diagonal band, only inside the screen; for the phone's own comp."""
    import numpy as np
    W, H, B = round((sw + 2 * rim) * S), round((sh + 2 * rim) * S), round(rim * S)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = (xx / W - (1 - yy / H)) / 0.35      # the band runs from top right to bottom left
    a = haze + band * np.exp(-(u - 0.15) ** 2 * 3) + 0.12 * np.exp(-(u + 0.9) ** 2 * 20)
    hole = Image.new('L', (W, H), 0); ImageDraw.Draw(hole).rounded_rectangle((B, B, W - 1 - B, H - 1 - B), round(r * S), fill=255)
    A = (np.clip(a, 0, 1) * np.asarray(hole, dtype=np.float32)).astype('uint8')
    im = Image.new('RGBA', (W, H), (255, 252, 244, 0)); im.putalpha(Image.fromarray(A, 'L')); im.save(out)


def draw(A):
    o = A['dir']; os.makedirs(o, exist_ok=True); C = A['colors']
    for c in A.get('chips', []): chip(C, os.path.join(o, c['name'] + '.png'), c['text'], c.get('style', 'glass'), c.get('strike', False), c.get('icon'), c.get('size', 46))
    bezel(C, os.path.join(o, 'bezel.png'))
    if A.get('glare'): sunglare(os.path.join(o, 'glare.png'), **{k: v for k, v in A['glare'].items() if k in ('at',)}); sheen(os.path.join(o, 'sheen.png'), **{k: v for k, v in A['glare'].items() if k in ('haze', 'band')})
    if 'prompt' not in A: print('assets in', o); return
    print('prompt', prompt_seq(C, A['prompt'], os.path.join(o, 'prompt')))
    for c in A['cards']:
        out = os.path.join(o, c['name'] + '.png')
        if c['kind'] == 'photo': photo_card(c['src'], c.get('w', 400), c.get('h', 520), c['cap'], C, out)
        elif c['kind'] == 'palette': palette_card(c['colors'], C, out, c['cap'])
        elif c['kind'] == 'type': type_card(C, out, c['cap'], c['sample'])
        elif c['kind'] == 'voice': voice_card(C, out, c['cap'])
        elif c['kind'] == 'logo': logo_card(C, out, c['cap'], c['text'])
    A['plan']['thumbs'] = [os.path.join(o, c['name'] + '.png') for c in A['cards'] if c['kind'] == 'photo']
    print('plan', plan_seq(C, A['plan'], os.path.join(o, 'plan')))
    for i, src in enumerate(A['pages']): page_card(src, os.path.join(o, f'page-{i}.png'), C)
    print('assets in', o)


if __name__ == '__main__':
    main(sys.argv[1])
