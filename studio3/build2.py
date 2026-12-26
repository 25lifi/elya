"""Élya studio v3 — timeline for the long-form intro (comp2.html): scenes from line groups, cuts on the beat, chapters, soft SFX.
usage: python build2.py ep02 [music-style]"""
import json, sys, os
ep = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); P = f'{H}/{ep}'
script = json.load(open(f'{P}/script.json', encoding='utf-8'))
import brand_rules; brand_rules.check(script, ep + '/script.json')
music = sys.argv[2] if len(sys.argv) > 2 else 'aurora'
beat = json.load(open(f'{H}/music/elyaweb-{music}.json'))['beat']
if os.path.exists(f'{P}/timing.json'):
    L = json.load(open(f'{P}/timing.json', encoding='utf-8'))
else:  # calm, unhurried estimate until the real voice arrives
    L, t = [], 0.6
    for i, l in enumerate(script['lines']):
        ws = l['text'].split(); tot = sum(len(w) for w in ws); d = 0.45 + len(l['text']) * 0.075; cur, words = t, []
        for w in ws: wd = d * len(w) / tot; words.append({'w': w, 's': round(cur, 3), 'e': round(cur + wd, 3)}); cur += wd
        L.append({'i': i, 's': round(t, 3), 'e': round(t + d, 3), 'words': words}); t += d + (0.7 if l['text'].endswith('.') else 0.35)
def snap(s):
    c = [round(s / beat + k) * beat for k in (-1, 0)]; ok = [x for x in c if s - 0.5 <= x <= s - 0.05]
    return round(max(ok) if ok else s - 0.25, 3)
groups = [('A', 0, 'الفكرة'), ('B', 2, 'البداية'), ('C', 3, 'التجربة'), ('D', 5, 'التصميم'), ('E', 7, 'التفاصيل'), ('F', 9, 'الإحساس'),
          ('G', 11, 'المشاريع'), ('H', 14, 'القصة'), ('I', 15, 'عالمي'), ('J', 18, 'خلف الكواليس'), ('K', 19, 'الحكاية')]
starts = [0.0] + [snap(L[g[1]]['s']) for g in groups[1:]]
END = round(L[-1]['e'] + 3.2, 3)
scenes = {g[0]: [starts[i], starts[i + 1] if i + 1 < len(groups) else END] for i, g in enumerate(groups)}
chapters = [{'t': starts[i] + 0.3, 'label': f'{i + 1:02d} · {g[2]}'} for i, g in enumerate(groups)]
sfx = [[0.0, 'hit', 0.35]] + [[s - 0.2, 'swish', 0.3] for s in starts[1:]]
def W(li, word):
    for w in L[li]['words']:
        if word in w['w']: return w['s']
sfx += [[W(2, 'إيل'), 'shimmer', 0.35], [W(19, 'إيل'), 'shimmer', 0.35], [W(9, 'يتفاعل') + .45, 'tap', 0.35], [W(18, 'وأدائها') + .8, 'tick', 0.3],
        [W(17, 'شخصية'), 'pop', 0.3]] + [[W(11, w), 'tick', 0.25] for w in ('مطعم', 'متجر', 'شركة')] + [[W(12, 'فكرة'), 'tick', 0.25]]
json.dump({'END': END, 'lines': L, 'scenes': scenes, 'chapters': chapters, 'sfx': sorted(sfx), 'music': music},
          open(f'{P}/timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('timeline', END, 's', {k: round(v[0], 1) for k, v in scenes.items()}, 'real voice' if os.path.exists(f'{P}/timing.json') else 'estimated')
