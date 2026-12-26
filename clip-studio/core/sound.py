"""Sound for a film: effects placed from the film itself (so they sit on the picture), an optional voice, never music.

  kit     brands/<id>/kit.json names a sound for every role. Roles with "sound" are rendered once by Earshot (open source, MIT; its learned sounds
          come from CC0 recordings) into brands/<id>/sfx/kit/; roles with "file" are the brand's own recordings or synthesis.
          Each take is measured, so it can be placed by its onset, its loudest moment, or its start.
  cues    camera cuts → air · words arriving → a soft key or tick · chips, callouts, end-card parts → their own small sound
          clicks and finger taps filmed on the screens → on the frame of the press · what the scenes say happens (machines, lids, shields)
  mix     effects bus → ducked under the voice while it speaks → look-ahead limiter → loudness target → 48 kHz stereo WAV"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from .brand import ROOT
from .kit import words

SR = 48000
EARSHOT = os.path.join(ROOT, '.venv', 'bin', 'earshot')


def _stereo(x):
    x = np.asarray(x, dtype=np.float64); x = x[:, None] if x.ndim == 1 else x
    return np.repeat(x, 2, axis=1) if x.shape[1] == 1 else x[:, :2]


def _read(path):
    x, sr = sf.read(path, always_2d=True)
    if sr != SR:
        import soxr; x = soxr.resample(x, sr, SR)
    return _stereo(x)


def _points(x):
    """Onset (first moment within 20 dB of the peak) and the loudest 5 ms of a take, in samples."""
    m = np.abs(x).max(axis=1); pk = m.max() or 1.0; on = int(np.argmax(m >= 0.1 * pk)); w = int(SR * 0.005)
    e = np.convolve(m ** 2, np.ones(w) / w, mode='same'); return on, int(np.argmax(e))


def _files(out_dir, role, r):
    name = role.replace('.', '-'); n = r.get('n', 1)
    if 'sound' in r: return [os.path.join(out_dir, f'{name}_{i + 1}.wav') for i in range(n)]                      # Earshot's kit bank (fitted CC0 recordings, designed film sounds)
    return [os.path.join(out_dir, f'{name}_{i + 1}.wav') for i in range(n)] if n > 1 else [os.path.join(out_dir, f'{name}.wav')]      # Earshot's catalogue (earshot make)


def load_kit(brand, log=print):
    """Render what is missing, then read every take: {role: {'db', 'takes': [(samples, sync_index)]}}
    A role names its sound one of three ways: "sound" = an id of Earshot's kit bank · "make" = an id of Earshot's catalogue · "file" = the brand's own WAV(s) in sfx/."""
    kf = os.path.join(brand.dir, 'kit.json'); kit = json.load(open(kf, encoding='utf-8')); out_dir = os.path.join(brand.dir, 'sfx', 'kit'); os.makedirs(out_dir, exist_ok=True)
    lock_f = os.path.join(out_dir, 'lock.json'); lock = json.load(open(lock_f)) if os.path.exists(lock_f) else {}
    bank, made = {}, []
    for role, r in kit['roles'].items():
        if 'file' in r: continue
        sig = json.dumps({k: r.get(k) for k in ('sound', 'make', 'n', 'dur', 'pitch', 'seed')}, sort_keys=True)
        if lock.get(role) == sig and all(os.path.exists(x) for x in _files(out_dir, role, r)): continue
        lock[role] = sig
        if 'sound' in r: bank[role] = {'sound': r['sound'], 'takes': r.get('n', 1), 'align': 'peak' if r.get('align') == 'peak' else 'onset', 'level_db': 0.0}
        else: made.append({'name': role.replace('.', '-'), 'sound': r['make'], **{k: r[k] for k in ('n', 'dur', 'pitch', 'seed') if k in r}})
    if bank or made:
        if not os.path.exists(EARSHOT): raise SystemExit('Earshot is not installed in .venv (pip install "earshot @ git+https://github.com/Leonxlnx/earshot")')
        if bank:
            kp = os.path.join(out_dir, '_bank.json'); json.dump({'kit': 1, 'name': brand.id, 'sr': SR, 'roles': bank}, open(kp, 'w'))
            r = subprocess.run([EARSHOT, 'kit', 'render', kp, '--out', out_dir], capture_output=True, text=True)
            if r.returncode: raise SystemExit('earshot kit failed:\n' + (r.stdout + r.stderr)[-1500:])
        if made:
            sp = os.path.join(out_dir, '_spec.json'); json.dump({'format': 'wav', 'sounds': made}, open(sp, 'w'))
            r = subprocess.run([EARSHOT, 'make', '--spec', sp, '-o', out_dir], capture_output=True, text=True)
            if r.returncode: raise SystemExit('earshot make failed:\n' + (r.stdout + r.stderr)[-1500:])
        log(f'  sound kit: Earshot rendered {len(bank) + len(made)} roles'); json.dump(lock, open(lock_f, 'w'), indent=1)
    res = {}
    for role, r in kit['roles'].items():
        files = [os.path.join(brand.dir, 'sfx', x) for x in (r['file'] if isinstance(r['file'], list) else [r['file']])] if 'file' in r else _files(out_dir, role, r); takes = []
        for x_ in files:
            x = _read(x_)
            if r.get('norm', 'file' not in r): x = x / (np.abs(x).max() or 1.0)
            on, pk = _points(x); takes.append((x, {'onset': on, 'peak': pk, 'start': 0}[r.get('align', 'start')]))
        res[role] = {'db': r.get('db', 0.0), 'takes': takes}
    return res


def screen_taps(spec):
    """Clicks and finger taps filmed in the footage, moved onto the film's clock: [[time, 'click'|'tap']] (only while the scene lets that screen be heard)."""
    out = []
    for dev, sc in (spec.get('screens') or {}).items():
        cuts = sorted(sc.get('cuts', []), key=lambda c: c[0])
        for i, c in enumerate(cuts):
            t0, f0, folder, rate = c[0], c[1], c[2] or sc['seq'], (c[4] if len(c) > 4 and c[4] else 1.0); t1 = cuts[i + 1][0] if i + 1 < len(cuts) else spec['dur']
            mf = os.path.join(ROOT, folder.lstrip('/'), 'meta.json')
            if not os.path.exists(mf): continue
            m = json.load(open(mf))
            for tp in m.get('taps', []):
                t = t0 + (tp[0] * m['fps'] - f0) / (sc.get('fps', 60) * rate)
                if t0 <= t < t1 and any(a <= t < b for a, b in spec.get('hear', {}).get(dev, [])): out.append([round(t, 3), 'click' if m.get('desktop') else 'tap'])
    return sorted(out)


def cues(spec, brand, narrated=False):
    """Every sound of the film: [[time, role, dB, pan 0..1]]"""
    S = brand.scenes(); roles = getattr(S, 'SOUNDS', {}); snd = brand.p['sound']; ev = []
    for i, t in enumerate(spec.get('cuts', [])): ev.append([t, 'cut', 0.0, 0.35 if i % 2 else 0.65])
    wrole, wdb = snd['word'][0], snd['word'][1] - (7.0 if narrated else 0.0)
    for x in spec.get('text', []):
        a = x['t'][0]
        if x.get('snd') is False: continue
        if isinstance(x.get('snd'), list): ev.append([a + 0.02, x['snd'][0], x['snd'][1], 0.5]); continue
        if x.get('pin'): ev.append([a + 0.05, roles.get('pin', 'pin'), 0.0, 0.5]); continue
        cls = ((x.get('cls') or '').split() or [''])[0]
        if x.get('words') or x.get('wt'):
            n = len(words(x.get('html', '')))
            for j in range(n):
                tj = a + (x['wt'][min(j, len(x['wt']) - 1)] if x.get('wt') else j * x['words']) + 0.03
                ev.append([tj, wrole, wdb + (1.5 if j == n - 1 else 0.0), 0.42 + 0.16 * (j % 2)])
            continue
        role = roles.get(cls) or roles.get('fx:' + x.get('fx', '')) or roles.get('*')
        if role: ev.append([a + 0.03, role, 0.0, 0.5])
    for t, kind in screen_taps(spec): ev.append([t, kind, 0.0, 0.45 if kind == 'click' else 0.58])
    rnd = np.random.default_rng(7)
    for t0, t1, cps in spec.get('typing', []):
        t = t0
        while t < t1:
            r = rnd.random(); ev.append([t, 'key.space' if r < 0.13 else 'key.return' if r < 0.17 else 'key', float(rnd.uniform(-3, 1)), float(rnd.uniform(0.38, 0.62))])
            t += float(rnd.uniform(0.55, 1.5)) / cps + (0.16 if rnd.random() < 0.08 else 0)
    for t in spec.get('oclick', []): ev.append([t, 'click', 0.0, 0.5])
    ev += [list(c) for c in spec.get('sfx', [])]
    return sorted(ev, key=lambda e: e[0])


def _true_peak(x):
    """The peak between the samples as well (4x oversampled): what a player's converter will really put out."""
    from scipy.signal import resample_poly
    y = np.abs(resample_poly(x, 4, 1, axis=0)).max(axis=1); return np.maximum(y[:len(x) * 4].reshape(len(x), 4).max(axis=1), np.abs(x).max(axis=1))


def _limit(x, ceil):
    """Look-ahead true-peak limiter (10 ms): the loudest hits are held under the ceiling, between the samples too; nothing is clipped."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    w = int(SR * 0.010)
    for _ in range(3):
        g = np.minimum(1.0, ceil / np.maximum(_true_peak(x), 1e-9)); g = uniform_filter1d(minimum_filter1d(g, size=2 * w + 1, mode='nearest'), size=w, mode='nearest'); x = x * g[:, None]
        if g.min() > 0.999: break
    return x


def loudness(path):
    """Integrated loudness (LUFS), loudness range and true peak (dBFS) of a file, measured by ffmpeg's EBU R128 meter."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = r[r.rfind('Summary:'):]; f = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', tail).group(1).replace('-inf', '-99'))
    return {'lufs': f('I'), 'lra': f('LRA'), 'peak': f('Peak')}


def mix(spec, brand, out_wav, voice=None, narrated=False, log=print):
    """voice: None or {'file': wav, 'lines': [{'at': film time, 'src': [s0, s1]}…]}: the recording, cut into its lines and put where the plan says."""
    kit = load_kit(brand, log); snd = brand.p['sound']; D = spec['dur']; n = int(D * SR); bed = np.zeros((n + SR, 2)); ev = cues(spec, brand, narrated or bool(voice)); used, missing, count = {}, set(), {}
    for t, role, db, pan in ev:
        k = kit.get(role)
        if not k: missing.add(role); continue
        i = count.get(role, 0); count[role] = i + 1; x, sync = k['takes'][i % len(k['takes'])]
        g = 10 ** ((k['db'] + db) / 20) * np.array([2 * (1 - pan), 2 * pan]).clip(0, 1.4); at = int(round(t * SR)) - sync
        if at < 0: x = x[-at:]; at = 0
        x = x[:len(bed) - at]; bed[at:at + len(x)] += x * g; used[role] = used.get(role, 0) + 1
    if missing: raise SystemExit(f'[{brand.id}] the sound kit has no role for: {", ".join(sorted(missing))} (brands/{brand.id}/kit.json)')
    bed = bed[:n]; bed = np.tanh(bed * 1.05) / 1.05
    vox = None
    if voice:
        v = _read(voice['file']); vox = np.zeros((n, 2)); fd = int(SR * 0.012)
        for ln in voice['lines']:
            s0, s1 = max(0, int((ln['src'][0] - 0.06) * SR)), min(len(v), int((ln['src'][1] + 0.12) * SR)); seg = v[s0:s1].copy(); k = min(fd, len(seg) // 2)
            seg[:k] *= np.linspace(0, 1, k)[:, None]; seg[-k:] *= np.linspace(1, 0, k)[:, None]; at = max(0, int((ln['at'] - 0.06) * SR)); seg = seg[:n - at]; vox[at:at + len(seg)] += seg
        tmp = out_wav + '.voice.wav'; sf.write(tmp, vox.astype(np.float32), SR); lv = loudness(tmp)['lufs']; os.remove(tmp); vox *= 10 ** ((snd.get('voice_lufs', -17.0) - lv) / 20)
        # the effects step back while the voice speaks, and come back between the lines
        from scipy.ndimage import maximum_filter1d, uniform_filter1d
        env = maximum_filter1d(np.abs(vox).max(axis=1), size=int(SR * 0.08)); on = uniform_filter1d((env > 0.02).astype(float), size=int(SR * 0.22)); bed *= (10 ** (snd['voice_duck_db'] * on / 20))[:, None]
    # loudness: effects alone are brought to the target; with a voice the whole mix is
    tmp = out_wav + '.pre.wav'; pre = bed + (vox if vox is not None else 0); sf.write(tmp, pre.astype(np.float32), SR); m = loudness(tmp); os.remove(tmp)
    gain = 10 ** (min(12.0, snd['lufs'] - m['lufs']) / 20); out = _limit(pre * gain, snd['ceiling'])
    for _ in range(3):      # the limiter takes the tops off sharp sounds, which lowers the loudness a little: the gain is trimmed until the target is met
        sf.write(tmp, out.astype(np.float32), SR); short = snd['lufs'] - loudness(tmp)['lufs']; os.remove(tmp)
        if short < 0.3: break
        gain *= 10 ** (min(3.0, short) / 20); out = _limit(pre * gain, snd['ceiling'])
    fo = int(SR * 0.25); out[-fo:] *= np.linspace(1, 0, fo)[:, None]; assert _true_peak(out).max() <= snd['ceiling'] * 1.01
    sf.write(out_wav, out.astype(np.float32), SR); json.dump(ev, open(os.path.splitext(out_wav)[0] + '.cues.json', 'w'), ensure_ascii=False)
    return {'cues': len(ev), 'roles': used, 'pre_lufs': m['lufs'], 'gain_db': round(20 * np.log10(gain), 1), **loudness(out_wav)}
