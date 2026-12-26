"""Élya studio v3 — episode timeline builder.
Reads ep/script.json (+ ep/timing.json word timings from the real voice when it exists) and the music beat grid,
and writes ep/timeline.json for comp.html, with scene cuts snapped to the beat and an SFX cue list.
usage: python build.py ep01 [music-style]"""
import json, sys, os

ep = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); P = f'{H}/{ep}'
script = json.load(open(f'{P}/script.json', encoding='utf-8'))
import brand_rules; brand_rules.check(script, ep + '/script.json')
music = sys.argv[2] if len(sys.argv) > 2 else 'nudisco'
grid = json.load(open(f'{H}/music/elyaweb-{music}.json'))
beat = grid['beat']

# ---- line timings: real (from the voice alignment) or estimated
if os.path.exists(f'{P}/timing.json'):
    lines = json.load(open(f'{P}/timing.json', encoding='utf-8'))
else:
    lines, t = [], 0.35
    for i, l in enumerate(script['lines']):
        ws = l['text'].split(); total = sum(len(w) for w in ws); d = 0.35 + len(l['text']) * 0.068
        cur, words = t, []
        for w in ws:
            wd = d * len(w) / total; words.append({'w': w, 's': round(cur, 3), 'e': round(cur + wd, 3)}); cur += wd
        lines.append({'i': i, 's': round(t, 3), 'e': round(t + d, 3), 'words': words}); t += d + 0.32

def snap(s):
    """visual cut slightly before the line, on a beat when one is close"""
    cands = [round(s / beat + k) * beat for k in (-1, 0)]
    ok = [c for c in cands if s - 0.38 <= c <= s + 0.02]
    return round(max(ok) if ok else s - 0.15, 3)

L = lines
def W(li, word, d=0.0):
    """start time of the first word in line li that contains `word` (animations land on the spoken word)"""
    for w in L[li]['words']:
        if word in w['w']: return round(w['s'] + d, 3)
    raise KeyError(word)
S = {'hook': 0.0, 'site': snap(L[1]['s']), 'hero': snap(L[2]['s']), 'menu': snap(L[3]['s']), 'res': snap(L[4]['s']),
     'dev': snap(L[5]['s']), 'cta': snap(L[6]['s'])}
END = round(L[6]['e'] + 1.9, 3)
heads = [
    {'lines': ['ليش ناس تحجز', 'قبل ما تشوف المطعم؟'], 'accent': ['تحجز'], 't0': -0.6, 't1': S['site']},
    {'lines': ['موقع مطعم', 'صممناه في إيليا'], 'accent': ['إيليا'], 't0': S['site'], 't1': S['hero']},
    {'num': '01', 'lines': ['أول انطباع'], 't0': S['hero'], 't1': S['menu']},
    {'num': '02', 'lines': ['منيو واضح'], 't0': S['menu'], 't1': S['res']},
    {'num': '03', 'lines': ['الحجز بضغطة'], 't0': S['res'], 't1': S['dev']},
    {'num': '04', 'lines': ['جوال وكمبيوتر'], 't0': S['dev'], 't1': S['cta']},
]
steps = [{'label': f'0{i} / 04', 't0': S[k], 't1': S[n]} for i, (k, n) in enumerate([('hero', 'menu'), ('menu', 'res'), ('res', 'dev'), ('dev', 'cta')], 1)]
r = S['res']; tap_day, tap_time, tap_ok = W(4, 'اليوم', 0.1), W(4, 'والوقت', 0.1), W(4, 'وخلاص', 0.05)
pages = [
    {'img': 'home', 't0': 0, 'scroll': [[0, 0], [S['site'] + 0.2, 0], [S['hero'] - 0.1, 1350, 'inOut'], [S['hero'] + 0.6, 380, 'inOut']]},
    {'img': 'menu', 't0': S['menu'], 'scroll': [[S['menu'], 0], [W(3, 'مقس'), 0], [W(3, 'والأسعار', 0.1), 250, 'inOut']]},
    {'img': 'reserve', 't0': S['res'], 'scroll': [[S['res'], 0], [S['res'] + 0.55, 380, 'inOut'], [tap_time + 0.2, 380], [tap_ok - 0.45, 820, 'inOut']]},
    {'img': 'home', 't0': S['dev'], 'scroll': [[S['dev'], 0], [S['cta'], 600, 'inOut']]},
]
k = 510 / 390
def pct(x, y, sy):  # page css px -> % of the phone box (for zoom origin)
    return round((x * k + 18) / 546 * 100, 1), round(((y - sy) * k + 18) / 1134 * 100, 1)
zooms = [
    dict(zip(['ox', 'oy'], pct(297, 925, 380)), k=1.32, t0=W(2, 'وزر', -0.35), t1=S['menu'] - 0.35),
    dict(zip(['ox', 'oy'], pct(195, 541, 250)), k=1.22, t0=W(3, 'والأسعار', 0.2), t1=S['res'] - 0.3),
    dict(zip(['ox', 'oy'], pct(200, 740, 380)), k=1.25, t0=S['res'] + 0.5, t1=tap_time + 0.4),
]
taps = [{'x': 297, 'y': 624, 't': tap_day}, {'x': 236, 'y': 859, 't': tap_time}, {'x': 304, 'y': 1399, 't': tap_ok}]
hls = [{'x': 224, 'y': 899, 'w': 146, 'h': 52, 't0': W(2, 'وزر'), 't1': S['menu'] - 0.3},
       {'x': 20, 'y': 459, 'w': 350, 'h': 164, 't0': W(3, 'واضحة'), 't1': S['res'] - 0.25}]
chips = [
    {'text': 'زر الحجز قدامك', 'side': 'left', 'x': 52, 'y': 1310, 't0': W(2, 'قدامك', -0.1), 't1': S['menu'] - 0.2},
    {'text': 'مقسّم بالأقسام', 'side': 'right', 'x': 46, 'y': 830, 't0': W(3, 'مقس', -0.05), 't1': S['res'] - 0.2},
    {'text': 'الأسعار واضحة', 'side': 'left', 'x': 46, 'y': 1070, 't0': W(3, 'والأسعار', -0.05), 't1': S['res'] - 0.2},
    {'text': 'بدون <s>PDF</s>', 'side': 'right', 'x': 70, 'y': 1330, 'dark': True, 'dot': False, 't0': W(3, 'PDF', -0.05), 't1': S['res'] - 0.2},
    {'text': 'تم الحجز ✓', 'side': 'left', 'x': 60, 'y': 1240, 'dark': True, 'dot': False, 't0': tap_ok + 0.05, 't1': S['dev'] - 0.05},
]
cuts = [S[x] for x in ('site', 'hero', 'menu', 'res', 'dev')]
sfx = [[0.0, 'hit', 0.8]] + [[c - 0.12, 'swish', 0.55] for c in cuts] + [[c['t0'], 'pop', 0.45] for c in chips] + \
      [[t['t'], 'tap', 0.6] for t in taps] + [[h['t0'], 'tick', 0.35] for h in hls] + [[S['cta'] - 0.7, 'rise', 0.5], [S['cta'], 'hit', 0.7], [W(6, 'واتساب', -0.1), 'pop', 0.5]]
out = {'END': END, 'S': S, 'waT': W(6, 'واتساب', -0.1), 'lines': L, 'heads': heads, 'steps': steps, 'pages': pages, 'zooms': zooms, 'taps': taps, 'hls': hls, 'chips': chips,
       'cuts': cuts, 'sfx': sorted(sfx), 'music': music, 'cta': 'تبون موقع زي كذا<br><span class="a">لمشروعكم؟</span>',
       'assets': {n: f'/studio3/cap/italian/phone-{n}.png' for n in ('home', 'menu', 'reserve')} | {'desk': '/studio3/cap/italian/desk-home.png'}}
json.dump(out, open(f'{P}/timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('timeline', END, 's', {k: round(v, 2) for k, v in S.items()}, 'real voice' if os.path.exists(f'{P}/timing.json') else 'estimated timing')
