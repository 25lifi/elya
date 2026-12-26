"""The gates a film passes before it is handed over. Each one answers with a line of fact; a failed gate stops the delivery.
  frames    every frame is there and none is broken (a dark frame between two good ones)
  file      1080×1920, 60 fps, the planned length, H.264 + AAC 48 kHz, decodes to the end without an error
  sound     integrated loudness near the brand's target, true peak under the ceiling, no music track by design
  picture   no black hole and no frozen stretch that the plan does not explain
  reading   every written line stays long enough to be read
  sync      (with a voice) every written word arrives with its spoken twin
  av        the file's sound sits on its picture: no shift from the mix, the planned cuts are in the picture on their frame, no unexplained jump
  brand     no text names another brand, makes a banned claim or shows an unlisted number (core/brand.py)"""
import json, os, re, subprocess
import numpy as np
from .kit import plain, words, real

HOLD = 0.6      # the least a line's last word stays up after it has arrived


def frames_ok(d, n):
    from PIL import Image
    have = sorted(f for f in os.listdir(d) if re.fullmatch(r'f\d{5}\.jpg', f))
    if len(have) != n: return f'{len(have)} frames on disk, the film needs {n}', []
    m = []
    for f in have:
        im = Image.open(os.path.join(d, f)); im.draft('L', (135, 240)); m.append(np.asarray(im.convert('L'), dtype=np.float32).mean())
    m = np.array(m); bad = [i for i in range(2, n - 2) if m[i] < 0.6 * min(m[i - 1], m[i + 1]) or (m[i] < 0.6 * m[i - 2] and m[i] < 0.6 * m[i + 2] and abs(m[i - 2] - m[i + 2]) < 0.2 * m[i - 2])]
    return None, bad


def probe(mp4):
    r = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', mp4], capture_output=True, text=True).stdout)
    v = next(s for s in r['streams'] if s['codec_type'] == 'video'); a = next((s for s in r['streams'] if s['codec_type'] == 'audio'), None)
    return {'codec': v['codec_name'], 'w': v['width'], 'h': v['height'], 'fps': v['r_frame_rate'], 'frames': int(v.get('nb_frames', 0)), 'dur': float(r['format']['duration']), 'bytes': int(r['format']['size']),
            'audio': f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']}ch" if a else None}


def decode_ok(mp4):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-f', 'null', '-'], capture_output=True, text=True); return r.stderr.strip()[:300]


def holes(mp4, dur, allow=()):
    """Black stretches and frozen stretches found in the finished file, outside the windows the plan allows."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-vf', 'blackdetect=d=0.2:pix_th=0.06,freezedetect=n=0.002:d=1.2', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
    out = []
    for a, b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', r):
        a, b = float(a), float(b)
        if not any(x - 0.05 <= a and b <= y + 0.05 for x, y in allow): out.append(f'black {a:.2f}–{b:.2f}')
    st = [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', r)]; en = [float(x) for x in re.findall(r'freeze_end: ([\d.]+)', r)] + [dur]
    for a, b in zip(st, en):
        if not any(x - 0.05 <= a and b <= y + 0.05 for x, y in allow): out.append(f'frozen {a:.2f}–{b:.2f}')
    return out


def reading(spec):
    """Each written line against the time it needs.
    A line that appears at once: 0.7 s + 0.22 s a word after it has faded in (a callout pinned to a part: 0.6 s).
    A line that arrives word by word is read as it arrives: the same total counted from its first word, and its last word stays at least HOLD seconds."""
    out = []
    for x in spec.get('text', []):
        src = x.get('html') or x.get('text') or ''; n, tok = real(src), len(words(src))
        if not n or 'eye' in (x.get('cls') or ''): continue
        a, b = x['t'][0], min(x['t'][1], spec['dur']); need = 0.6 if x.get('pin') else 0.7 + 0.22 * n; name = plain(src)[:40]
        if x.get('wt') or x.get('words'):
            win = x.get('win', 0.22); last = (x['wt'][min(tok, len(x['wt'])) - 1] if x.get('wt') else (tok - 1) * x['words']) + win
            if b - a - win + 1e-6 < need: out.append(f'"{name}" is up for {b - a - win:.2f}s, needs {need:.2f}s')
            elif b - a - last + 1e-6 < HOLD: out.append(f'"{name}": its last word stays {b - a - last:.2f}s, needs {HOLD:.2f}s')
        elif b - a - x.get('in', 0.35) + 1e-6 < need: out.append(f'"{name}" is readable for {b - a - x.get("in", 0.35):.2f}s, needs {need:.2f}s')
    return out


def text_state(x, t):
    """What the stage draws of one written element at time t, as a comparable value (None while it is not shown)."""
    import math
    a, b = x['t']
    if t < a or t > b: return None
    cl = lambda v: min(1.0, max(0.0, v)); kin, kout = cl((t - a) / x.get('in', 0.35)), cl((b - t) / x.get('out', 0.22)); ws = None
    dip = max([math.sin((t - p) / 0.22 * math.pi) for p in x.get('press', []) if p <= t < p + 0.22] or [0.0])
    if x.get('words') or x.get('wt'):
        n = len(words(x.get('html', ''))); win = x.get('win', 0.22); kin = None
        ws = tuple(round(cl((t - a - (x['wt'][min(j, len(x['wt']) - 1)] if x.get('wt') else j * x['words'])) / win), 4) for j in range(n))
    ident = json.dumps({k: v for k, v in x.items() if k not in ('t', 'in', 'out', 'wt', 'words', 'win', 'press', 'snd')}, sort_keys=True, ensure_ascii=False)
    return (ident, None if kin is None else round(kin, 4), round(kout, 4), ws, round(dip, 4))


SOUND_ONLY = ('text', 'sfx', 'cuts', 'hear', 'typing')      # parts of a film spec that do not move anything but the written elements (text) or are only heard


def changed_frames(old, new):
    """Frames that must be shot again after a change: None = all of them (the picture itself changed), else the frames on which a written element looks different."""
    pic = lambda s: json.dumps({k: v for k, v in s.items() if k not in SOUND_ONLY}, sort_keys=True, ensure_ascii=False)
    if pic(json.loads(json.dumps(old))) != pic(json.loads(json.dumps(new))): return None
    N = round(new['dur'] * new['fps']); out = []
    for i in range(N):
        t = i / new['fps']; st = lambda s: sorted(repr(q) for q in (text_state(x, t) for x in s.get('text', [])) if q is not None)
        if st(old) != st(new): out.append(i)
    return out


def sync(spec, plan):
    """With a voice: how far each written word of a spoken line arrives from the moment it is heard (ms)."""
    from .kit import norm_ar
    spoken = {}
    for b in plan['beats']:
        for w, s, e in b['words']: spoken.setdefault(norm_ar(w), []).append(s)
    off = []
    for x in spec.get('text', []):
        if not x.get('wt'): continue
        for j, w in enumerate(words(x['html'])):
            t = x['t'][0] + x['wt'][min(j, len(x['wt']) - 1)]
            c = [s for s in spoken.get(norm_ar(w), []) if x['t'][0] - 1.0 <= s <= x['t'][1] + 1.0]      # the same word said in another line is not this one
            if c: off.append(min(abs(t - s) for s in c) * 1000)
    return {'words': len(off), 'median_ms': round(float(np.median(off)), 1), 'max_ms': round(float(np.max(off)), 1)} if off else None


def av(mp4, wav, spec):
    """Sound against picture, measured on the finished file (not on the plan):
    offset   how far the file's sound track sits from the mix it was made from (the encoder and the container must not shift it)
    cuts     how many of the planned cuts are really there in the picture, on their frame
    jumps    sudden changes of picture that nothing in the plan explains (a broken frame would show up here)"""
    import soundfile as sf
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, dtype=np.float32)
    b, sr = sf.read(wav, always_2d=True, dtype='float32'); b = b.mean(axis=1); n = min(len(a), len(b), 48000 * 30); L = 1 << int(np.ceil(np.log2(2 * n)))
    xc = np.fft.irfft(np.fft.rfft(a[:n], L) * np.conj(np.fft.rfft(b[:n], L)), L); lag = int(np.argmax(np.concatenate([xc[-4800:], xc[:4800]]))) - 4800
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-vf', "scale=270:480,select='gte(scene,0)',metadata=print:file=-", '-an', '-f', 'null', '-'], capture_output=True, text=True).stdout
    sc = dict(zip([float(x) for x in re.findall(r'pts_time:([\d.]+)', r)], [float(x) for x in re.findall(r'scene_score=([\d.]+)', r)])); fr = 1.0 / spec['fps']      # how much each frame differs from the one before
    covered = lambda c: any(abs(c - m['t0']) <= 0.03 or abs(c - m['t1']) <= 0.03 for m in spec.get('mg', []))      # a motion-graphics card hides the camera's cut into it and out of it: a dissolve on screen
    plan = [k[0] for k in spec['cam'][1:] if k[-1] == 'cut' and not covered(k[0])]      # every hard cut of the camera that the viewer sees, between scenes and inside them
    found = [c for c in plan if max([v for t, v in sc.items() if abs(t - c) <= fr + 0.002] or [0]) >= 0.1]
    known = plan + [f[0] for f in spec.get('flash', [])] + [c[0] for q in spec.get('screens', {}).values() for c in q.get('cuts', [])] + [x['t'][0] for x in spec.get('text', []) if x.get('fx') == 'slam'] \
        + [k[0] for name in ('fade', 'expo', 'moves') for k in spec.get(name, [])] + [k[0] for q in spec.get('show', {}).values() for k in q]
    odd = [round(t, 2) for t, v in sorted(sc.items()) if v >= 0.15 and not any(-0.03 <= t - k <= 0.36 for k in known)]      # a flash decays over 0.3 s
    return {'offset_ms': round(lag / 48.0, 1), 'cuts': len(plan), 'cuts_found': len(found), 'missed': [round(c, 2) for c in plan if c not in found], 'jumps': odd}


def sheet(mp4, out_jpg, dur, cols=7, rows=3, width=270):
    """A contact sheet of the finished file, to look the whole film over in one picture."""
    n = cols * rows; ts = [dur * (i + 0.5) / n for i in range(n)]; from PIL import Image, ImageDraw
    tiles = []
    for t in ts:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', '-vf', f'scale={width}:-2', '-f', 'image2pipe', '-c:v', 'mjpeg', '-q:v', '3', '-'], capture_output=True).stdout
        import io; im = Image.open(io.BytesIO(r)).convert('RGB'); ImageDraw.Draw(im).text((6, 4), f'{t:.1f}s', fill=(255, 255, 255)); tiles.append(im)
    w, h = tiles[0].size; S = Image.new('RGB', (w * cols, h * rows))
    for i, im in enumerate(tiles): S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(out_jpg, quality=88); return out_jpg
