"""Turn an episode's takes (EP/takes.json) into filming specs for live.js, timed against the episode's timeline.
A time is seconds from the start of the take's scene, or "w:LINE:WORD[+dt]" = when that word is spoken.
usage: python takes.py ep06            -> writes live/<name>.json for every take and prints the commands"""
import json, os, re, sys
ep = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(f'{H}/{ep}/timeline.json', encoding='utf-8'))
def word(li, w):
    for x in TL['lines'][li]['words']:
        if w in re.sub(r'[،.,؟?!…]', '', x['w']): return x['s']
    raise SystemExit(f'word not found: {w} @ line {li}')
def T(v, t0):
    if isinstance(v, (int, float)): return v
    m = re.match(r'^w:(\d+):([^+\-]+)([+\-][\d.]+)?$', v); return round(word(int(m[1]), m[2]) + float(m[3] or 0) - t0, 3)
os.makedirs(f'{H}/live', exist_ok=True)
for k in json.load(open(f'{H}/{ep}/takes.json', encoding='utf-8')):
    if k.get('scene'): t0, t1 = TL['scenes'][k['scene']]
    else: t0, t1 = k['from'] if isinstance(k.get('from'), (int, float)) else T(k['from'], 0), 0
    dur = k.get('dur') or round(t1 - t0 + 0.8 + k.get('extra', 1.0), 2)
    s = {x: k[x] for x in ('name', 'url', 'w', 'h', 'dpr', 'fps', 'pre', 'wait', 'css', 'inner', 'desktop', 'ptr') if x in k}; s['dur'] = dur
    for key in ('scroll', 'taps'):
        if key in k: s[key] = [[max(0, T(r[0], t0))] + r[1:] for r in k[key]]
    if 'drags' in k: s['drags'] = [{**d, 't0': T(d['t0'], t0), 't1': T(d['t1'], t0)} for d in k['drags']]
    json.dump(s, open(f'{H}/live/{k["name"]}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'node live.js live/{k["name"]}.json   # {dur}s')
