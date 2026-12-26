"""Élya studio v3 — timeline for short episodes (comp3.html?ep=EP): scenes cut on the beat just before their line, word-timed cues.
usage: python build3.py ep03      (uses EP/timing.json from align.py once the real voice exists, otherwise a natural-pace estimate)
EP/script.json: {fmt, music, lines:[{tag,text}], scenes:[[key, first_line]], cues:[[line, word, sfx, gain, dt]], tail}"""
import json, sys, os, re
ep = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); P = f'{H}/{ep}'
S = json.load(open(f'{P}/script.json', encoding='utf-8'))
import brand_rules; brand_rules.check(S, ep + '/script.json')
beat = json.load(open(f'{H}/music/elyaweb-{S["music"]}.json'))['beat']
real = os.path.exists(f'{P}/timing.json')
if real:
    L = json.load(open(f'{P}/timing.json', encoding='utf-8'))
else:  # Jumana's measured pace on ep01: ~0.072 s per character, short pauses between lines
    L, t = [], 0.25
    for i, l in enumerate(S['lines']):
        ws = l['text'].split(); tot = sum(len(w) for w in ws); d = 0.35 + len(l['text']) * 0.072; cur, words = t, []
        for w in ws: wd = d * len(w) / tot; words.append({'w': w, 's': round(cur, 3), 'e': round(cur + wd, 3)}); cur += wd
        L.append({'i': i, 's': round(t, 3), 'e': round(t + d, 3), 'words': words})
        t += d + (0.5 if re.search(r'[.؟?!]$', l['text']) else 0.32) + l.get('pause', 0)
def snap(s):
    c = [round(s / beat + k) * beat for k in (-1, 0)]; ok = [x for x in c if s - 0.45 <= x <= s - 0.05]
    return round(max(ok) if ok else s - 0.2, 3)
keys = S['scenes']; starts = [0.0] + [snap(L[li]['s']) for _, li in keys[1:]]
END = round(L[-1]['e'] + S.get('tail', 1.8), 3)
scenes = {k: [starts[i], starts[i + 1] if i + 1 < len(keys) else END] for i, (k, _) in enumerate(keys)}
def W(li, word):
    for w in L[li]['words']:
        if word in re.sub(r'[،.,؟?!…]', '', w['w']): return w['s']
    raise SystemExit(f'cue word not found: {word} @ line {li}')
sfx = [[0.0, 'hit', 0.4]] + [[s - 0.18, 'swish', 0.3] for s in starts[1:]] + [[W(li, w) + dt, n, g] for li, w, n, g, dt in S.get('cues', [])]
json.dump({'END': END, 'fmt': S.get('fmt', ''), 'lines': L, 'scenes': scenes, 'chapters': [], 'sfx': sorted(sfx), 'music': S['music']},
          open(f'{P}/timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(f'{P}/voice-text.txt', 'w', encoding='utf-8').write('\n'.join((l.get('tag', '') + ' ' + l['text']).strip() for l in S['lines']) + '\n')
print(ep, 'END', END, {k: v[0] for k, v in scenes.items()}, 'real voice' if real else 'estimated timing')
