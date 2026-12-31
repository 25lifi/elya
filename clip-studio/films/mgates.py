"""The checks of a finished motion film (m01…), measured on the MP4 itself: python3 films/mgates.py m01 out/films/m01-final.mp4 [W H FPS]
file · decode · sound (loudness, peak) · picture (no black hole, no frozen stretch before the end card) · av (sound sits on its mix) · brand (words in the film's own files)"""
import os, re, runpy, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
import numpy as np
from core import checks, sound
from core.brand import Brand
n, mp4 = sys.argv[1:3]; W, H, F = (list(map(int, sys.argv[3:6])) + [1080, 1920, 60][len(sys.argv) - 3:]) if len(sys.argv) > 3 else (1080, 1920, 60)
wav = f'{ROOT}/out/films/' + ('clashi/' if os.environ.get('KIT') == 'clashi' else '') + f'{n}.wav'; dur = round(float(runpy.run_path(f'{ROOT}/films/{n}.cues.py')['DUR']), 3); js = open(next(p for p in (f'{ROOT}/films/{n}/film.js', f'{ROOT}/films/{n}/src/scene.js') if os.path.exists(p))).read() + open(f'{ROOT}/films/{n}/index.html').read()
def av():
    import soundfile as sf
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, dtype=np.float32); b, sr = sf.read(wav, always_2d=True, dtype='float32'); b = b.mean(1); m = min(len(a), len(b)); L = 1 << int(np.ceil(np.log2(2 * m)))
    x = np.fft.irfft(np.fft.rfft(a[:m], L) * np.conj(np.fft.rfft(b[:m], L)), L); return (int(np.argmax(np.concatenate([x[-4800:], x[:4800]]))) - 4800) / 48.0
G = {}; end = float(re.search(r'logo: ([\d.]+)', js)[1])
with ThreadPoolExecutor(3) as ex: d, l, h, o = ex.submit(checks.decode_ok, mp4), ex.submit(sound.loudness, mp4), ex.submit(checks.holes, mp4, dur, [(end, dur + .1)]), ex.submit(av); d, l, h, o = d.result(), l.result(), h.result(), o.result()
p = checks.probe(mp4); G['file'] = p['codec'] == 'h264' and (p['w'], p['h'], p['fps']) == (W, H, f'{F}/1') and p['frames'] == round(dur * F) and abs(p['dur'] - dur) < .06 and bool(p['audio']), f"{p['codec']} {p['w']}x{p['h']} {p['fps']} fps, {p['frames']} frames, {p['dur']:.2f} s, {p['audio']}, {p['bytes'] / 1e6:.1f} MB"
G['decode'] = not d, d or 'decodes to the end'; G['sound'] = abs(l['lufs'] + 14.5) <= 1.5 and l['peak'] <= -.5, f"{l['lufs']} LUFS, range {l['lra']}, peak {l['peak']} dB"; G['picture'] = not h, '; '.join(h) or 'no black hole, no frozen stretch'; G['av'] = abs(o) <= 15, f'sound sits {o:+.1f} ms from its mix'
B = Brand('elya'); words = [w for w in re.findall(r'[^<>\'"`]*[\u0600-\u06ff][^<>\'"`]*', js) if not w.strip().startswith('//')]; bad = [w.strip()[:60] for w in words if B.ban.search(w) or B.claims.search(w) or re.search(r'ريال|ر\.س|SAR', w)]; G['brand'] = not bad, '; '.join(bad) or f'{len(words)} written pieces, no banned name, claim or price'
for k, (ok, t) in G.items(): print(f"  {'ok  ' if ok else 'FAIL'} {k:8s} {t}")
sys.exit(0 if all(v[0] for v in G.values()) else 1)
