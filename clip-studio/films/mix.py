"""A film's sound, from its cue sheet films/fNN.cues.py (CUES = [[time, sound, dB, pan -1..1, {opts}]…], DUR): real effects, never music.
  sound   an id of Earshot's catalogue (`.venv/bin/earshot sounds`, MIT, CC0 recordings) or "own/<name>" (our synthesis in brands/elya/sfx/own)
  opts    at: 'onset' (default) | 'peak' | 'end' | 'start' (which moment of the sound sits on the time) · rate: speed and pitch · cut: seconds kept · fade: seconds of tail
          warm: overtones for deep hits (small speakers) · lp / hp: filter Hz · verb: 0..1 room · pan2: pan at the end (it travels)
  voice   [[time, file]…]: laid over, the effects step back under it
Usage: .venv/bin/python films/mix.py f01 out.wav   → prints loudness and the measured time of every cue"""
import hashlib, importlib.util, json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
sys.path.insert(0, '/home/user/clip-studio')
from core.sound import _read, _points, _limit, _true_peak, loudness, SR
ROOT = '/home/user/clip-studio'; CACHE = os.path.join(ROOT, 'films/sfx'); os.makedirs(CACHE, exist_ok=True); LUFS, CEIL = -14.0, 0.82


def fetch(ids):
    need = [i for i in ids if not i.startswith(('own/', 'c/')) and not os.path.exists(os.path.join(CACHE, i.replace('/', '-') + '.wav'))]
    if need:
        sp = os.path.join(CACHE, f'_spec{os.getpid()}.json'); json.dump({'format': 'wav', 'sounds': [{'name': i.replace('/', '-').split('#')[0] + ('#' + i.split('#')[1] if '#' in i else ''), 'sound': i.split('#')[0], **({'seed': int(i.split('#')[1])} if '#' in i else {})} for i in need]}, open(sp, 'w'))
        r = subprocess.run([os.path.join(ROOT, '.venv/bin/earshot'), 'make', '--spec', sp, '-o', CACHE], capture_output=True, text=True)
        if r.returncode: raise SystemExit((r.stdout + r.stderr)[-1500:])
    return {i: _read(os.path.join(ROOT, 'assets/clashi', i[2:] + '.wav') if i.startswith('c/') else os.path.join(ROOT, 'brands/elya/sfx', i + '.wav') if i.startswith('own/') else os.path.join(CACHE, i.replace('/', '-') + '.wav')) for i in ids}


def room(n=int(1.6 * SR), seed=4):
    r = np.random.default_rng(seed); t = np.arange(n) / SR; x = r.standard_normal((n, 2)) * np.exp(-t * 4.6)[:, None]; x[:int(.012 * SR)] = 0; x = sosfilt(butter(2, [180, 6500], 'band', fs=SR, output='sos'), x, axis=0); return x / np.sqrt((x ** 2).sum(0))


def render(name, out, voice=None):
    global LUFS
    sp = importlib.util.spec_from_file_location('c', os.path.join(ROOT, 'films', name + '.cues.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); LUFS = getattr(m, 'LUFS', -14.0)      # a film may ask for more air between its hits
    cues = [list(c) + [0, 0, {}][len(c) - 2:] if len(c) < 5 else list(c) for c in m.CUES]
    if os.environ.get('KIT') == 'clashi': sys.path.insert(0, os.path.join(ROOT, 'films')); from swap import swap; cues = swap(cues, name) + [list(c) for c in getattr(m, 'PACK', [])]
    bank = fetch(sorted({c[1] for c in cues})); n = int(m.DUR * SR); bed = np.zeros((n + 4 * SR, 2)); wet = np.zeros_like(bed); log = []
    for t, s, db, pan, o in cues:
        x = bank[s].copy(); x /= np.abs(x).max() or 1
        if o.get('rate', 1) != 1: r = o['rate']; k = np.arange(0, len(x) - 1, r); x = np.stack([np.interp(k, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        if o.get('warm'): k = o['warm']; y = np.tanh(k * x) / np.tanh(k); x = .5 * x + .5 * y; x /= np.abs(x).max() or 1
        for k, kind in (('lp', 'low'), ('hp', 'high')):
            if o.get(k): x = sosfilt(butter(2, o[k], kind, fs=SR, output='sos'), x, axis=0)
        on, pk = _points(x); a = o.get('at', 'onset'); sync = {'onset': on, 'peak': pk, 'start': 0, 'end': len(x) - 1}[a]
        if o.get('cut'): x = x[:sync + int(o['cut'] * SR)] if a != 'end' else x[max(0, len(x) - int(o['cut'] * SR)):]; sync = min(sync, len(x) - 1)
        f = min(len(x), int(o.get('fade', .03) * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; f = min(len(x), 96); x[:f] *= np.linspace(0, 1, f)[:, None]
        p = np.linspace(pan, o.get('pan2', pan), len(x)); th = (p + 1) * np.pi / 4; mono = x.mean(1); w = .55; x = np.stack([(w * mono + (1 - w) * x[:, 0]) * np.cos(th), (w * mono + (1 - w) * x[:, 1]) * np.sin(th)], 1) * 1.414 * 10 ** (db / 20)
        i = int(round(t * SR)) - sync
        if i < 0: x = x[-i:]; i = 0
        x = x[:len(bed) - i]; bed[i:i + len(x)] += x; wet[i:i + len(x)] += x * o.get('verb', .12); log.append([round(t, 3), s, db])
    R = room(); bed += np.stack([fftconvolve(wet[:, c], R[:, c])[:len(bed)] for c in (0, 1)], 1) * .5; bed = bed[:n]; bed = np.tanh(bed * 1.1) / 1.1; mix = bed
    if voice:
        vx = np.zeros_like(bed)
        for t, f in voice: v = _read(f); i = int(t * SR); v = v[:n - i]; vx[i:i + len(v)] += v
        tmp = out + '.v.wav'; sf.write(tmp, vx, SR); vx *= 10 ** ((getattr(m, 'VOICE', -15) - loudness(tmp)['lufs']) / 20); os.remove(tmp)
        from scipy.ndimage import maximum_filter1d, uniform_filter1d
        env = maximum_filter1d(np.abs(vx).max(1), int(SR * .08)); bed *= (10 ** (getattr(m, 'DUCK', -6.0) * uniform_filter1d((env > .02).astype(float), int(SR * .22)) / 20))[:, None]; mix = bed + vx
    tmp = out + '.pre.wav'; sf.write(tmp, mix, SR); g = 10 ** (min(20, LUFS - loudness(tmp)['lufs']) / 20); ceil = getattr(m, 'CEIL', CEIL); y = _limit(mix * g, ceil)
    for _ in range(4):
        sf.write(tmp, y, SR); d = LUFS - loudness(tmp)['lufs']
        if d < .3: break
        g *= 10 ** (min(3, d) / 20); y = _limit(mix * g, ceil)
    os.remove(tmp); fo = int(.15 * SR); y[-fo:] *= np.linspace(1, 0, fo)[:, None]; sf.write(out, y.astype(np.float32), SR); L = loudness(out); print(f"{name}: {len(cues)} cues, {len(bank)} sounds, {L['lufs']} LUFS, range {L['lra']}, peak {L['peak']} dB"); json.dump(log, open(out + '.json', 'w')); return L


if __name__ == '__main__':
    v = [[float(a.split('=')[0]), a.split('=')[1]] for a in sys.argv[3:]]; render(sys.argv[1], sys.argv[2], v or None)
