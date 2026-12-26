"""Élya film stage: turn a rendered clip into a finished video.
usage: python3 finish.py clips/n01-sofa.json n01 OUT.mp4
Encodes cap/stage/<name>/ to <ep>/video.mp4, checks the brand rule, builds the sound timeline, then mixes.
A clip with "music": null ships without music. Its sounds are placed from the clip itself, so they always sit on the picture:
  camera cuts → a breath of air        captions → a tick per word, or a sound that suits how the caption arrives
  taps filmed on the screens → a mouse click (laptop) or a finger tap (phone), at the frame the button is pressed
  "typing": [[t0, t1, keysPerSecond]] → laptop keys      "oclick" → click on the end-card button      "sfx": extra cues by hand
A caption can choose its own sound with "snd": "name" or ["name", gain], or none with "snd": false."""
import json, os, random, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import brand_rules

def last(keys, t, default=1):
    v = default
    for k in keys or []:
        if t >= k[0]: v = k[1]
    return v

def screen_taps(s, dev, sc):
    """Taps filmed in the footage, moved onto the clip's clock: [[clipTime, desktop?]]"""
    fps, rate, out = sc.get('fps', 30), sc.get('rate', 1), []
    segs = [[-1e9, sc['seq'], sc.get('start', 0) - sc.get('from', 0) * fps * rate, 0]]      # [from clip time, folder, frame at clip time t0, t0]
    for c in sorted(sc.get('cuts', [])):
        segs.append([c[0], c[2] if len(c) > 2 else sc['seq'], (0 if len(c) > 2 else sc.get('start', 0)) + c[1], c[0]])
    for i, (t0, folder, f0, tz) in enumerate(segs):
        t1 = segs[i + 1][0] if i + 1 < len(segs) else s['dur']
        mf = os.path.join(H, '..', folder.lstrip('/'), 'meta.json')
        if not os.path.exists(mf): continue
        m = json.load(open(mf))
        for tp in m.get('taps', []):
            t = tz + (tp[0] * m['fps'] - f0) / (fps * rate)      # the footage frame of the press, found on the clip's clock
            if max(t0, 0) <= t < min(t1, s['dur']) and last(s.get('show', {}).get(dev), t) > 0.5 and not any(a <= t <= b for a, b in sc.get('quiet', [])):
                out.append([t, bool(m.get('desktop'))])
    return out

def cues(s):
    ev, rnd = [], random.Random(7)
    for i, k in enumerate([k for k in s['cam'][1:] if k[-1] == 'cut']):
        ev.append([max(0, k[0] - 0.13), 'whoosh1' if i % 2 == 0 else 'whoosh2', 0.4, 0.35 if i % 2 else 0.65])
    for x in s.get('text', []):
        snd, a = x.get('snd'), x['t'][0]
        if snd is False: continue
        if x.get('words') and snd is None:
            n = len(re.sub(r'<[^>]+>', ' ', x.get('html', '')).split())
            for j in range(n): ev.append([a + j * x['words'] + 0.03, f'tick{1 + (j * 2 + n) % 3}', 0.24 + 0.05 * (j == n - 1), 0.5])
            continue
        if snd is None: snd = {'slam': ['thud', 0.5], 'pop': ['pop2', 0.4], 'wipe': ['whoosh3', 0.3], 'blur': ['swell', 0.28]}.get(x.get('fx'), ['tick2', 0.26] if 'cap' not in x.get('cls', '') else ['pop2', 0.3])
        if isinstance(snd, str): snd = [snd, 0.4]
        ev.append([a + (0.0 if snd[0] in ('whoosh3', 'swell') else 0.03), snd[0], snd[1], 0.5])
    for dev, sc in (s.get('screens') or {}).items():
        for t, desk in screen_taps(s, dev, sc): ev.append([max(0, t - 0.012), 'click' if desk else 'tapf', 0.62 if desk else 0.7, 0.45 if desk else 0.58])
    for t0, t1, cps in s.get('typing', []):
        t = t0
        while t < t1:
            r = rnd.random(); ev.append([t, 'space' if r < 0.13 else 'enter' if r < 0.17 else f'key{rnd.randint(1, 6)}', rnd.uniform(0.2, 0.34), rnd.uniform(0.38, 0.62)])
            t += rnd.uniform(0.55, 1.5) / cps + (0.16 if rnd.random() < 0.08 else 0)
    for t in s.get('oclick', []): ev.append([max(0, t - 0.012), 'click', 0.7, 0.5])
    for f in s.get('flash', []): ev.append([f[0], 'hit', 0.3, 0.5])
    ev += [list(c) for c in s.get('sfx', [])]
    return sorted(ev)

if __name__ == '__main__':
    spec_file, ep, out = sys.argv[1:4]; s = json.load(open(os.path.join(H, spec_file), encoding='utf-8'))
    brand_rules.check(s, s['name']); fps = s.get('fps', 30); n = round(s['dur'] * fps)
    frames = os.path.join(H, 'cap/stage', s['name']); have = len([f for f in os.listdir(frames) if f.endswith('.jpg')])
    assert have == n, f'{s["name"]}: {have} frames on disk, the clip needs {n}'
    os.makedirs(os.path.join(H, ep), exist_ok=True)
    if '--audio' not in sys.argv:      # --audio: keep the encoded picture, redo only the sound
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{frames}/f%05d.jpg',
                        '-vf', 'scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', str(fps), os.path.join(H, ep, 'video.mp4')], check=True)
    music = s.get('music')
    tl = {'END': s['dur'], 'music': music, 'sfx': s['sfx'] if music else cues(s)}
    if 'voice_at' in s: tl['voice_at'] = s['voice_at']
    json.dump(tl, open(os.path.join(H, ep, 'timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    subprocess.run([sys.executable, os.path.join(H, 'mix.py'), ep, out], check=True)
