#!/usr/bin/env python3
"""Natural TikTok-format clips: a real phone screen fills the frame, with TikTok-style written lines, quick punch zooms, whip
transitions between recordings, a small «مثال» tag and the brand's end card. No music: the brand's sound kit only.
The recordings come from studio3/live.js at 360x640 css and dpr 3 (1080x1920 frames, 60 fps) in footage/<brand>/<rec>/.

  python3 tools/natural.py briefs/elya/<name>.json            the clip, its mix and the gates; deliver/<name>-1080-60fps.mp4 when all pass
  python3 tools/natural.py briefs/elya/<name>.json --look 2,6 stills only (out/<brand>/<name>/_look/t<sec>.png)

A brief: {"brand", "name", "dur",
  "shots": [{"rec": "qa01-pdf", "at": 0.0, "src": 0.0, "zoom": [[t, scale, cx, cy], ...]}]   a shot runs until the next one's "at";
           t is clip time; cx, cy the point (0..1 of the screen) that stays in the middle; a slow drift keeps every shot alive
  "whip": 0.28                                   length of the whip pan at every change of shot (0 = a hard cut; a shot with "cut": true starts on a hard cut)
  "text": [{"t": [a, b], "text": "line\\nline", "style": "hook" | "chip" | "note", "y": 0.2, "size": 104, "gold": [1]}]
           gold: the line numbers drawn in the brand's accent; a chip gets a tick; a note is small, on a dark pill
  "end": {"t": 12.6, "text": ["line", "line"], "handle": "@elyaweb"}
  "sfx": [[t, role, db]]}                        roles of brands/<brand>/kit.json"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from core.brand import Brand
from core import checks, sound

W, H, FPS = 1080, 1920, 60
FONT = os.path.expanduser('~/.local/share/fonts/alexandria/Alexandria[wght].ttf')
ACCENT = {'elya': '#e8c58c'}; NAVY = {'elya': (20, 4, 28)}


def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([weight])
    except Exception: pass
    return f


ease = lambda u: 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
back = lambda u: 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2      # out-back: a small overshoot, settles at 1
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))


def text_img(lines, size, weight, gold, accent, stroke, fill='#ffffff', maxw=900, dirn='rtl'):
    """One written element as an RGBA picture, lines centred, shaped right to left."""
    d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
    while True:
        f = font(size, weight); boxes = [d0.textbbox((0, 0), ln, font=f, direction=dirn, language='ar', stroke_width=stroke) for ln in lines]
        if max(b[2] - b[0] for b in boxes) <= maxw or size < 40: break
        size -= 4
    lh = int(size * 1.32); w = max(b[2] - b[0] for b in boxes) + 2 * stroke + 40; h = lh * len(lines) + 2 * stroke + 30
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (ln, b) in enumerate(zip(lines, boxes)):
        x = (w - (b[2] - b[0])) / 2 - b[0]; y = 15 + i * lh - b[1] + (lh - (b[3] - b[1])) / 2
        d.text((x, y), ln, font=f, fill=accent if (i + 1) in gold else fill, direction=dirn, language='ar', stroke_width=stroke, stroke_fill='#000000')
    if stroke:      # a soft shadow under the outlined words, as TikTok draws them
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.55))
        base = Image.new('RGBA', (w, h + 8), (0, 0, 0, 0)); base.alpha_composite(sh, (0, 8)); base.alpha_composite(im, (0, 0)); im = base
    return im


def chip_img(text, accent):
    f = font(54, 700); d0 = ImageDraw.Draw(Image.new('L', (8, 8))); b = d0.textbbox((0, 0), text, font=f, direction='rtl', language='ar')
    tw, th = b[2] - b[0], b[3] - b[1]; pad, dot = 34, 58; w = tw + 2 * pad + dot + 18; h = 104
    im = Image.new('RGBA', (w + 20, h + 24), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 18, w + 10, h + 18), 52, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 10, h + 10), 52, fill='#ffffff')
    cx, cy = w + 10 - pad - dot / 2 + 6, 10 + h / 2; d.ellipse((cx - dot / 2, cy - dot / 2, cx + dot / 2, cy + dot / 2), fill='#1fb860')
    d.line([(cx - 14, cy + 1), (cx - 4, cy + 11), (cx + 15, cy - 11)], fill='#ffffff', width=8, joint='curve')
    d.text((10 + pad - b[0], 10 + (h - th) / 2 - b[1]), text, font=f, fill='#14041c', direction='rtl', language='ar')
    return im


def note_img(text):
    f = font(36, 500); d0 = ImageDraw.Draw(Image.new('L', (8, 8))); b = d0.textbbox((0, 0), text, font=f, direction='rtl', language='ar')
    w, h = b[2] - b[0] + 56, 72; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 36, fill=(10, 4, 16, 170)); d.text((28 - b[0], (h - (b[3] - b[1])) / 2 - b[1]), text, font=f, fill=(255, 255, 255, 225), direction='rtl', language='ar')
    return im


def logo_img(brand, width):
    p = os.path.join(ROOT, 'brands', brand, 'art', 'logo.json')
    if not os.path.exists(p): return None
    L = json.load(open(p)); k = 4; s = width * k / L['w']; im = Image.new('RGBA', (int(L['w'] * s), int(L['h'] * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for sh in L['shapes']:
        d.polygon([(x * s, y * s) for x, y in sh['pts']], fill=L['colors'][sh['color']])
        for hole in sh.get('holes') or []: d.polygon([(x * s, y * s) for x, y in hole], fill=(0, 0, 0, 0))
    return im.resize((width, int(L['h'] * width / L['w'])), Image.LANCZOS)


class Clip:
    def __init__(self, spec):
        self.s = spec; self.brand = spec['brand']; self.D = spec['dur']; acc = ACCENT.get(self.brand, '#ffd84d')
        self.foot = os.path.join(ROOT, 'footage', self.brand)
        sh = sorted(spec['shots'], key=lambda x: x['at']); self.shots = sh
        for i, x in enumerate(sh):
            x['end'] = sh[i + 1]['at'] if i + 1 < len(sh) else self.D
            x['dir'] = os.path.join(self.foot, x['rec']); x['n'] = len([f for f in os.listdir(x['dir']) if f.startswith('f') and f.endswith('.jpg')])
            x.setdefault('zoom', []); x['zoom'] = sorted(x['zoom']) or [[x['at'], 1, .5, .5]]
        self.whip = spec.get('whip', 0.28)
        self.items = []
        for x in spec.get('text', []):
            st = x.get('style', 'hook')
            if st == 'chip': im = chip_img(x['text'], acc)
            elif st == 'note': im = note_img(x['text'])
            else: im = text_img(x['text'].split('\n'), x.get('size', 104), x.get('weight', 800), x.get('gold', []), acc, x.get('stroke', 9))
            self.items.append((x, st, im))
        e = spec.get('end')
        if e:
            self.end_lines = text_img(e['text'], 96, 800, [2], acc, 0, maxw=920); self.logo = logo_img(self.brand, 520)
            self.handle = text_img([e.get('handle', '')], 58, 600, [1], acc, 0, dirn='ltr') if e.get('handle') else None
        self.cache = {}

    def rec(self, shot, t):
        i = int(round((t - shot['at'] + shot.get('src', 0)) * FPS * shot.get('rate', 1)))
        i = min(max(0, i), shot['n'] - 1); p = os.path.join(shot['dir'], f'f{i:05d}.jpg')
        im = Image.open(p).convert('RGB')
        if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
        # the camera: zoom keys (eased), plus a slow drift so no shot ever stands still
        K = shot['zoom']; s, cx, cy = K[0][1:4]
        if t >= K[0][0]:
            s, cx, cy = K[-1][1:4]
            for a, b in zip(K, K[1:]):
                if a[0] <= t <= b[0]:
                    u = ease((t - a[0]) / max(1e-6, b[0] - a[0])); s, cx, cy = [a[j] + (b[j] - a[j]) * u for j in (1, 2, 3)]; break
        s *= 1 + 0.03 * clamp((t - shot['at']) / max(0.5, shot['end'] - shot['at']))
        if s > 1.0005:
            cw, ch = W / s, H / s; x0 = clamp(cx * W - cw / 2, 0, W - cw); y0 = clamp(cy * H - ch / 2, 0, H - ch)
            im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        return im

    def base(self, t):
        cur = max([x for x in self.shots if x['at'] <= t + 1e-9], key=lambda x: x['at'])
        i = self.shots.index(cur); hw = self.whip / 2
        prev = self.shots[i - 1] if i else None; nxt = self.shots[i + 1] if i + 1 < len(self.shots) else None
        if self.whip and nxt and not nxt.get('cut') and t > nxt['at'] - hw: return self.pan(cur, nxt, t, (t - (nxt['at'] - hw)) / self.whip)
        if self.whip and prev and not cur.get('cut') and t < cur['at'] + hw: return self.pan(prev, cur, t, (t - (cur['at'] - hw)) / self.whip)
        return self.rec(cur, t)

    def pan(self, a, b, t, u):
        """A whip pan: the old screen flies out to the left as the new one comes in, smeared along the move."""
        u = clamp(u); e = ease(u); A = np.asarray(self.rec(a, t)); B = np.asarray(self.rec(b, t)); off = int(e * W)
        canvas = np.empty_like(A); canvas[:, :W - off] = A[:, off:]; canvas[:, W - off:] = B[:, :off]
        blur = int(math.sin(math.pi * u) * 70)
        if blur > 2:
            acc = np.zeros(canvas.shape, np.float32)
            for k in range(-3, 4): acc += np.roll(canvas, k * blur // 3, axis=1)
            canvas = (acc / 7).astype(np.uint8)
        return Image.fromarray(canvas)

    def frame(self, t):
        im = self.base(t).convert('RGBA'); e = self.s.get('end')
        if e and t >= e['t']:
            u = ease(clamp((t - e['t']) / 0.45)); blur = im.filter(ImageFilter.GaussianBlur(4 + 22 * u)) if u > 0.02 else im
            tint = Image.new('RGBA', im.size, NAVY.get(self.brand, (0, 0, 0)) + (int(185 * u),)); im = Image.alpha_composite(blur, tint)
        for x, st, ti in self.items:
            a, b = x['t']
            if not (a <= t <= b): continue
            kin, kout = clamp((t - a) / (0.22 if st != 'note' else 0.3)), clamp((b - t) / 0.16)
            sc = (back(kin) if st == 'hook' else 1.0) * (0.96 + 0.04 * kout); al = min(kin * 1.6, kout, 1.0)
            dy = (1 - ease(kin)) * 60 if st == 'chip' else 0
            self.put(im, ti, x.get('x', 0.5), x.get('y', 0.2), sc, al, dy)
        if e and t >= e['t'] + 0.25:
            k = clamp((t - e['t'] - 0.25) / 0.4)
            if self.logo: self.put(im, self.logo, .5, .36, 0.9 + 0.1 * back(k), k)
            k2 = clamp((t - e['t'] - 0.45) / 0.3); self.put(im, self.end_lines, .5, .55, back(k2), min(1, k2 * 1.5))
            if self.handle: k3 = clamp((t - e['t'] - 0.75) / 0.3); self.put(im, self.handle, .5, .68, 1, k3, (1 - ease(k3)) * 30)
        return im.convert('RGB')

    @staticmethod
    def put(im, ti, x, y, sc, al, dy=0):
        if al <= 0: return
        t2 = ti if abs(sc - 1) < 1e-3 else ti.resize((max(1, int(ti.width * sc)), max(1, int(ti.height * sc))), Image.BICUBIC)
        if al < 1: t2 = t2.copy(); t2.putalpha(t2.getchannel('A').point(lambda v: int(v * al)))
        im.alpha_composite(t2, (int(x * W - t2.width / 2), int(y * H - t2.height / 2 + dy)))


def mix(spec, out_wav):
    import soundfile as sf
    br = Brand(spec['brand']); kit = sound.load_kit(br, log=lambda *a: None); snd = br.p['sound']; n = int(spec['dur'] * sound.SR); bed = np.zeros((n + sound.SR, 2)); count = {}
    for t, role, db in spec.get('sfx', []):
        k = kit[role]; i = count.get(role, 0); count[role] = i + 1; x, sync = k['takes'][i % len(k['takes'])]; at = int(round(t * sound.SR)) - sync
        if at < 0: x = x[-at:]; at = 0
        x = x[:len(bed) - at]; bed[at:at + len(x)] += x * 10 ** ((k['db'] + db) / 20)
    bed = np.tanh(bed[:n] * 1.05) / 1.05; tmp = out_wav + '.pre.wav'; sf.write(tmp, bed.astype(np.float32), sound.SR); m = sound.loudness(tmp)
    gain = 10 ** (min(14.0, snd['lufs'] - m['lufs']) / 20); out = sound._limit(bed * gain, snd['ceiling'])
    for _ in range(3):
        sf.write(tmp, out.astype(np.float32), sound.SR); short = snd['lufs'] - sound.loudness(tmp)['lufs']
        if short < 0.3: break
        gain *= 10 ** (min(3.0, short) / 20); out = sound._limit(bed * gain, snd['ceiling'])
    os.remove(tmp); fo = int(sound.SR * 0.2); out[-fo:] *= np.linspace(1, 0, fo)[:, None]; sf.write(out_wav, out.astype(np.float32), sound.SR)
    return {'cues': len(spec.get('sfx', [])), **sound.loudness(out_wav)}


def main(a):
    spec = json.load(open(a[0], encoding='utf-8')); br = Brand(spec['brand']); notes = br.check(spec, a[0])
    out = os.path.join(ROOT, 'out', spec['brand'], spec['name']); os.makedirs(out, exist_ok=True); clip = Clip(spec)
    if '--look' in a:
        d = os.path.join(out, '_look'); os.makedirs(d, exist_ok=True)
        for t in [float(v) for v in a[a.index('--look') + 1].split(',')]: clip.frame(t).save(os.path.join(d, f't{t:.3f}.png')); print(os.path.join(d, f't{t:.3f}.png'))
        return
    N = round(spec['dur'] * FPS); wav = os.path.join(out, spec['name'] + '.wav'); mp4 = os.path.join(out, spec['name'] + '.mp4')
    m = mix(spec, wav); print(f"  mix: {m['cues']} cues, {m['lufs']:.1f} LUFS, true peak {m['tp']:.1f} dB" if 'tp' in m else f'  mix: {m}')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                           '-movflags', '+faststart', '-shortest', mp4], stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(clip.frame(i / FPS).tobytes())
        if i % 120 == 0: print(f'  frame {i} / {N}', flush=True)
    ff.stdin.close(); ff.wait()
    # the gates
    gates = {}; p = checks.probe(mp4)
    gates['file'] = (p['w'], p['h'], p['fps']) == (W, H, f'{FPS}/1') and abs(p['dur'] - spec['dur']) < 0.1 and p['codec'] == 'h264' and bool(p['audio']), f"{p['w']}x{p['h']} {p['fps']} {p['dur']:.2f}s {p['codec']} {p['audio']}"
    err = checks.decode_ok(mp4); gates['decode'] = not err, err or 'decodes to the end'
    L = sound.loudness(wav); tgt = br.p['sound']; gates['sound'] = abs(L['lufs'] - tgt['lufs']) <= 1.5, f"{L['lufs']:.1f} LUFS (target {tgt['lufs']}), no music"
    e = spec.get('end'); allow = [(e['t'], spec['dur'])] if e else []
    h = checks.holes(mp4, spec['dur'], allow); gates['picture'] = not h, '; '.join(h) or 'no black or frozen stretch'
    txt = [dict(t=x['t'], text=x['text'].replace('\n', ' '), **({'pin': 1} if x.get('style') == 'chip' else {})) for x in spec.get('text', []) if x.get('style') != 'note']
    if e: txt.append({'t': [e['t'] + 0.45, spec['dur']], 'text': ' '.join(e['text'])})
    r = checks.reading({'text': txt, 'dur': spec['dur']}); gates['reading'] = not r, '; '.join(r) or f'{len(txt)} lines readable'
    known = [s[0] for s in spec.get('sfx', [])] + [x['at'] for x in clip.shots] + [z[0] for x in clip.shots for z in x['zoom']] + spec.get('moves', [])
    v = checks.av(mp4, wav, {'fps': FPS, 'cam': [[0, 'x']], 'moves': [[k] for k in known]})
    gates['av'] = abs(v['offset_ms']) <= 25 and not v['jumps'], f"offset {v['offset_ms']} ms, unexplained jumps {v['jumps']}"
    gates['brand'] = True, 'guard passed' + (f" (needs a look: {notes})" if notes else '')
    ok = all(g[0] for g in gates.values())
    for k, (g, msg) in gates.items(): print(f'  {k:8s} {"OK  " if g else "FAIL"} {msg}')
    checks.sheet(mp4, os.path.join(out, 'sheet.jpg'), spec['dur'])
    json.dump({'gates': {k: [g, m_] for k, (g, m_) in gates.items()}, 'mix': m}, open(os.path.join(out, 'report.json'), 'w'), ensure_ascii=False, indent=1)
    if ok:
        dst = os.path.join(ROOT, 'deliver', spec['name'] + '-1080-60fps.mp4'); subprocess.run(['cp', mp4, dst], check=True); print('READY', dst)
    else: print('NOT DELIVERED: a gate failed'); sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1:])
