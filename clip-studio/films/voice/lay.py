"""A spoken recording on a clip: every spoken line is found in the recording, cut at its breaths and put on its scene. .venv/bin/python lay.py ID RECORDING CLIP.mp4 OUT.mp4 [KIT=clashi in the environment]
Lines are never stretched by more than 8 %; a line that is still too long for its scene is named, so the scene (or the line) can be changed instead."""
import json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get('STUDIO', '/home/user/clip-studio'); sys.path[:0] = [ROOT, ROOT + '/films']
import numpy as np, soundfile as sf
from core import align
_one = align._hear


def _hear(wav, script):
    """Listened to twice, with the script as a hint and without it: the hint sometimes makes the listener skip what it has already read. The reading closer to the script is kept."""
    import difflib; A = [align.norm_ar(w) for l in script for w in l.split() if align.norm_ar(w)]; best = max((_one(wav, h) for h in (script, [''])), key=lambda H: sum(m.size for m in difflib.SequenceMatcher(None, A, [align.norm_ar(w[0]) for w in H], autojunk=False).get_matching_blocks())); return best


align._hear = _hear


def pieces(rec, script, work):
    """[(line, its sound as 48 kHz stereo)…]"""
    r = align.lines(rec, [l[2].replace('…', ' ') for l in script], work + '/heard.json'); x, sr = sf.read(r['file'], always_2d=True); out = []
    for l, d in zip(script, r['lines']):
        a, b = d['src']; a, b = max(0, a - .03), b + .08; y = x[int(a * sr):int(b * sr)].copy(); n = int(.012 * sr); y[:n] *= np.linspace(0, 1, n)[:, None]; y[-4 * n:] *= np.linspace(1, 0, 4 * n)[:, None]; out.append([l, y, d['found']])
    return out, sr


if __name__ == '__main__':
    fid, rec, clip, dst = sys.argv[1:5]; S = json.load(open(HERE + '/scripts.json', encoding='utf-8'))[fid]; L = S['lines']; work = tempfile.mkdtemp(prefix='lay-', dir=ROOT + '/out/films'); P, sr = pieces(rec, L, work); args, notes = [], []
    for i, (l, y, found) in enumerate(P):
        room = (L[i + 1][0] if i + 1 < len(L) else S['end'] - .1) - l[0] - .05; d = len(y) / sr; k = min(1.08, max(1, d / room)); f = f'{work}/{i}.wav'; sf.write(f, y, sr)
        if k > 1.001: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-af', f'atempo={k:.4f}', f + '.t.wav'], check=True); os.replace(f + '.t.wav', f)
        notes.append(f"  {l[0]:5.2f}  {d:4.2f} s in {room:4.2f}  heard {found:.0%}{'  sped ' + format(k, '.2f') if k > 1.001 else ''}{'  TOO LONG' if d / room > 1.081 else ''}{'  CHECK' if found < .5 else ''}  {l[2]}"); args.append(f'{l[0]}={f}')
    print('\n'.join(notes)); wav = work + '/mix.wav'; subprocess.run([ROOT + '/.venv/bin/python', ROOT + '/films/mix.py', fid, wav, *args], cwd=ROOT, check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', clip, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'volume=-1dB,lowpass=f=17500', '-c:a', 'aac', '-b:a', '320k', '-shortest', '-movflags', '+faststart', dst], check=True); print(dst)
