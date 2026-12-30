# «كم رسالة قبل طلب واحد؟»: messages fall into a phone and pile up (every knock is a real contact of the physics); the site throws them out; five questions land and turn into answers; choose, send; one clean order; elyaweb
import json, os, random
import numpy as np
LUFS = -14.5; CEIL = .62; DUR = 14.8; R = random.Random(5); H = '/home/user/elya/clip-studio/films/m19/'
T = dict(push=2.52, q0=3.62, qs=.56, pick=7.02, qty=7.62, add=8.02, send=8.86, card=9.06, out=11.7, logo=12.35)
CUES = [[.0, 'cut_hit/sub', -7, 0, dict(at='start')], [.0, 'rumble/quake', -17, 0, dict(at='start', cut=2.5, fade=.2)], [.55, 'riser/dark', -12, 0, dict(at='start', rate=.95, cut=1.95, fade=.04)]]
# the pile: a knock where a block's fall is stopped
d = np.load(H + 'media/sim.npz'); P, born = d['pose'], d['born']; ev = []
for i in range(P.shape[1]):
    v = np.diff(P[:, i, 2]) * 60; last = -1
    for f in range(1, len(v)):
        hit = v[f] - v[f - 1]; t = (f + 1) / 60
        if hit > 9 and t > max(.0, born[i] + .05) and t - last > .11 and t < T['push'] - .02: ev.append((t, hit, float(P[f, i, 0]) / 3.4)); last = t
ev.sort(key=lambda e: -e[1]); keep = []
for e in ev:
    if all(abs(e[0] - k[0]) > .034 for k in keep) and len(keep) < 46: keep.append(e)
for n, (t, h, x) in enumerate(sorted(keep)):
    g = min(1., h / 34); CUES += [[t, ('knock/plastic', 'typing_key/thock', 'knock/plastic')[n % 3], -13 + 8 * g, max(-.8, min(.8, x)), dict(rate=.72 + .42 * R.random())]] + ([[t, 'kick/deep', -17, 0, dict(cut=.16, fade=.1)]] if g > .8 and n % 2 == 0 else [])
for i, b in enumerate(born):      # each message announces itself
    if 0 < b < T['push'] - .1 and i % 2 == 0: CUES += [[float(b), 'pop/soft' if i % 4 else 'pop/bubble', -14 + 4 * b / 2.5, R.uniform(-.5, .5), dict(rate=.9 + .5 * R.random())]]
CUES += [[T['push'] - .03, 'cymbal/reverse', -14, 0, dict(at='end')], [T['push'] + .02, 'impact/deep', -4, 0, dict(at='start', cut=1.1, fade=.7)], [T['push'] + .02, 'kick/punch', -6, 0, {}], [T['push'] + .16, 'whoosh_big/gust', -5, 0, dict(at='peak', rate=1.05)]]
for i in range(26): CUES += [[T['push'] + .18 + .85 * (i / 25) ** .85, 'knock/plastic', -13 - 7 * i / 25, R.uniform(-.7, .7), dict(rate=.7 + .5 * R.random())]]
CUES += [[T['push'] + .50, 'startup/rise', -15, 0, dict(at='start', rate=1.05, cut=.9, fade=.5)], [3.0, 'own/glint', -14, 0, dict(rate=.9)]]
for i, x in enumerate((-.4, .4, -.4, .4, -.4)):      # a question lands, turns over: answered
    t = T['q0'] + T['qs'] * i; r = 1 + .06 * i; CUES += [[t + .22, 'whoosh_fast/tight', -11, x, dict(at='peak', rate=.95 * r)], [t + .46, 'knock/plastic', -7, x * .5, dict(rate=.85)], [t + .74, 'swish/fast', -12, 0, dict(at='peak', rate=1.0 * r)], [t + .96, 'typing_key/thock', -4, 0, dict(rate=.86)], [t + .97, 'success/click', -10, 0, dict(rate=.94 * r)]]
CUES += [[6.36 + .10 * i, 'pop/soft', -11, 0, dict(rate=.9 + .12 * i)] for i in range(3)]
def tap(t, r=1., g=0): return [[t - .02, 'typing_key/thock', -1 + g, 0, dict(rate=.78 * r)], [t, 'kick/deep', -11 + g, 0, dict(cut=.25, fade=.15)]]
CUES += tap(T['pick']) + [[T['pick'] + .16, 'whoosh/soft', -8, 0, dict(at='peak', rate=1.1)], [T['pick'] + .30, 'tick/glass', -9, .2, dict(rate=.9)]] + tap(T['qty'], 1.12) + [[T['qty'] + .07, 'tick/glass', -9, -.2, dict(rate=1.05)], [T['add'] + .06, 'pop/bubble', -6, -.2, dict(rate=.95)], [T['add'] + .22, 'own/glint', -14, 0, dict(rate=1.05)]] + tap(T['send'], .84, 1)
CUES += [[T['card'] + .30, 'whoosh/deep', -4, 0, dict(at='peak', rate=1.0)], [T['card'] + .62, 'whoosh/airy', -9, 0, dict(at='peak', rate=.95)], [T['card'] + .98, 'heavy_drop/floor', -14, 0, dict(at='start', cut=.7, fade=.5)], [T['card'] + 1.0, 'success/click', -5, 0, dict(rate=.82)], [T['card'] + 1.03, 'own/glint', -10, .1, dict(rate=.8)]]
CUES += [[T['out'] + .42, 'whoosh/deep', -7, 0, dict(at='peak', rate=.8)], [T['logo'] - .28, 'own/swell', -12, 0, dict(at='start')], [T['logo'] + .12, 'whoosh_big/swell', -7, 0, dict(at='peak')], [T['logo'] + .50, 'heavy_drop/floor', -12, 0, dict(at='start', cut=.9, fade=.6)], [T['logo'] + .54, 'own/glint', -9, .1, dict(rate=.72)], [T['logo'] + .95, 'gem/sparkle', -17, 0, dict(rate=.8)]]
CUES = [[float(c[0]), c[1], float(c[2]), float(c[3]), c[4]] for c in CUES]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact', 'rumble', 'heavy_drop')): c[4].setdefault('hp', 42)
