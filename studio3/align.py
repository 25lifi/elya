"""Align the real voiceover with the script: Whisper word timestamps -> per-word / per-line timings (ep/timing.json).
usage: python align.py ep01   (reads ep01/voice.wav and ep01/script.json)"""
import json, re, sys, os, difflib
import numpy as np, soundfile as sf, librosa
from transformers import pipeline

ep = sys.argv[1]; P = os.path.join(os.path.dirname(os.path.abspath(__file__)), ep)
script = json.load(open(f'{P}/script.json', encoding='utf-8'))
a, sr = sf.read(f'{P}/voice.wav', dtype='float32'); a = a if a.ndim == 1 else a.mean(1)
a16 = librosa.resample(a, orig_sr=sr, target_sr=16000)
asr = pipeline('automatic-speech-recognition', model='openai/whisper-medium', device='cpu', chunk_length_s=30)
r = asr({'raw': a16, 'sampling_rate': 16000}, return_timestamps='word', generate_kwargs={'language': 'arabic', 'task': 'transcribe'})
heard = [(c['text'].strip(), c['timestamp'][0], c['timestamp'][1]) for c in r['chunks'] if c['text'].strip()]
print('heard:', ' '.join(w for w, _, _ in heard))

def norm(s):
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي')
    return re.sub(r'[^\u0621-\u064Aa-zA-Z0-9]', '', s).lower()

sw = [(li, w) for li, l in enumerate(script['lines']) for w in l['text'].split()]
A = [norm(w) for _, w in sw]; B = [norm(w) for w, _, _ in heard]
times = [None] * len(sw)
for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
    tag, i1, i2, j1, j2 = blk
    if tag == 'equal':
        for k in range(i2 - i1): times[i1 + k] = (heard[j1 + k][1], heard[j1 + k][2])
    elif tag == 'replace' and j2 > j1:   # spread the heard span over the script words
        s, e = heard[j1][1], heard[j2 - 1][2]; n = i2 - i1
        for k in range(n): times[i1 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
# fill gaps by interpolation
for i in range(len(times)):
    if times[i] is None:
        prev = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0.0)
        nxt = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), prev + 0.4)
        times[i] = (prev, max(prev + 0.1, nxt))
lines = []
for li, l in enumerate(script['lines']):
    ws = [{'w': w, 's': round(times[k][0], 3), 'e': round(max(times[k][1] or times[k][0] + .2, times[k][0] + .1), 3)} for k, (lj, w) in enumerate(sw) if lj == li]
    lines.append({'i': li, 's': ws[0]['s'], 'e': ws[-1]['e'], 'words': ws})
matched = sum(1 for b in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks() for _ in range(b.size))
json.dump(lines, open(f'{P}/timing.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'matched {matched}/{len(A)} words')
for l in lines: print(f"{l['s']:6.2f}-{l['e']:6.2f}", ' '.join(w['w'] for w in l['words']))
