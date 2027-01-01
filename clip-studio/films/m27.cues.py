# «امسح هالجملة»: a drag, one key, the letters rattle down on the keyboard, typing, a button, a croissant on a plate, morning. Air is left where the voice speaks
import json, os
import numpy as np
M = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'm27/media/'); T = json.load(open(M + 't.json')); LUFS = -16; CEIL = .62; DUR = 18.0; CUES = []; PACK = []; L, F = 'c/lolli/', dict
def add(*c): CUES.extend(c)
def pack(*c): PACK.extend(c)
def hit(t, g=0., r=1.): add([t, 'impact/deep', -4 + g, 0, F(at='start', cut=1.1, fade=.8, rate=r)], [t, 'kick/punch', -6 + g, 0, F(rate=r)], [t + .01, 'cut_hit/sub', -9 + g, 0, F(at='start', cut=.9, fade=.6)])
# the greeting is marked and wiped
hit(.02, -5, .85); add([.04, 'whoosh/soft', -13, .3, F(at='peak', rate=.8, pan2=-.3)], [T['sel'], 'click/trackpad', -7, .3, F()], [T['sel'] + .22, 'swish/soft', -13, .4, F(at='peak', rate=.75, pan2=-.4)], [T['seld'], 'click/trackpad', -9, -.2, F(rate=.92)])
k = T['key']; add([k, 'typing_key/thock', 2, .2, F(rate=.72)], [k, 'keyboard/mechanical', -3, .2, F(rate=.8)], [k + .01, 'kick/deep', -5, 0, F(cut=.35, fade=.2)], [k + .10, 'whoosh/heavy', -9, .4, F(at='peak', rate=.9, pan2=-.4)])
# every letter on the keys, at the moment it really touches them (the letters' own paths)
P = np.load(M + 'fall.npy'); v = np.diff(P[:, :, 2], axis=0) * 60
for i in range(P.shape[1]):
    b = [f for f in range(1, len(v)) if v[f - 1, i] < -12 and v[f, i] - v[f - 1, i] > 18]
    for n, f in enumerate([f for j, f in enumerate(b) if j == 0 or f - b[j - 1] > 3][:2]):
        t = float(T['fall'] + (f + 1) / 60); x = float(np.clip(P[f, i, 0] / 16, -.8, .8)); big = i not in (1, 2, 4, 6, 8, 15); s = float(min(0, (v[f, i] - v[f - 1, i] - 90) / 12)); add([t, 'typing_key/thock', -4 + s * .6 - 5 * n, x, F(rate=(.62 if big else 1.15) + .03 * (i % 5))], [t, 'knock/hollow' if big else 'dice/throw', -9 + s * .6 - 5 * n, x, F(rate=(1.25 if big else 1.5) + .05 * (i % 4), cut=.22, fade=.1)])
add([T['blank'] + .1, 'whoosh/sweep', -15, 0, F(at='peak', rate=.7)])
# written again: laptop keys, one line, then the other
def typing(a, b, n, seed):
    g = np.random.default_rng(seed)
    for j in range(n): add([float(a + (b - a) * (j + .5) / n + g.uniform(-.012, .012)), 'keyboard/laptop', float(-4 + g.uniform(-2, 1.5)), float(.1 + .25 * g.uniform(-1, 1)), F(rate=float(g.uniform(.94, 1.14)), cut=.16, fade=.07)], [float(a + (b - a) * (j + .5) / n), 'typing_key/crisp', -14, .1, F(rate=float(g.uniform(.95, 1.15)), cut=.07, fade=.03)])
pack([T['B'], L + '02-whooshes/whoosh-08-air-soft-short', -9, 0, F(at='peak')], [T['C'], L + '02-whooshes/whoosh-08-air-soft-short', -9, 0, F(at='peak', rate=1.06)], [T['D'], L + '02-whooshes/whoosh-08-air-soft-short', -10, 0, F(at='peak', rate=.94)])
typing(T['w1'], T['w1e'], 12, 3); add([T['w1e'] + .02, 'whoosh/pass', -10, -.6, F(at='peak', rate=.85, pan2=-.1)], [T['w1e'] + .30, 'kick/deep', -11, -.3, F(cut=.3, fade=.2)]); typing(T['w2'], T['w2e'], 12, 8); add([T['w2e'] + .12, 'keyboard/space', -7, .1, F(cut=.3, fade=.12)])
b = T['btn']; add([b, 'pop/mouth', -4, .2, F(rate=.85)], [b + .02, 'kick/deep', -9, .2, F(cut=.25, fade=.15)]); p = T['press']; add([p, 'click/mouse', 0, .2, F()], [p, 'typing_key/thock', -4, .2, F(rate=.85)], [p, 'kick/deep', -9, 0, F(cut=.25, fade=.15)]); pack([p + .10, L + '13-ui/ui-15-message-sent', -9, .2, F()])
# it is real: through the glass, on the plate; flakes; the sun comes in
o, l = T['out'], T['land']; add([o + .02, 'impact/suck', -9, -.3, F(at='end', cut=.35)], [o + .16, 'whoosh/heavy', -6, -.4, F(at='peak', rate=.8, pan2=0.)]); hit(l, -1.5, .95); add([l, 'plate/ceramic', -5, 0, F(rate=.82, verb=.12)], [l, 'plate/set', -8, 0, F(rate=.9)], [l + .01, 'apple/bite', -13, .05, F(at='start', cut=.20, fade=.10, rate=.8)], [l + .05, 'crisp_packet/rustle', -19, .1, F(at='start', cut=.55, fade=.35, rate=1.2)], [l + .20, 'plate/ceramic', -15, 0, F(rate=.95)])
add([13.3, 'forest/morning', -25, .4, F(at='start', cut=4.6, fade=1.4)])
# the list
for n, d in enumerate((.45, 1.0, 1.55)): t = T['list'] + d; add([t, 'pen/ballpoint', -7, .2, F(rate=1.0 + .06 * n, cut=.2, fade=.08)], [t, 'kick/deep', -13, 0, F(cut=.2, fade=.12)]); pack([t + .02, L + '13-ui/ui-08-click-glass-tick', -12, .2, F(rate=.9 + .08 * n)])
add([T['list'] + 2.35, 'whoosh/soft', -14, 0, F(at='peak', rate=.8)]); hit(T['list'] + 2.42, -5., .9); pack([T['list'] + 2.42, L + '01-impacts/impact-01-logo-hit-sweet', -11, 0, F()])
add([0, 'room_tone/quiet', -21, 0, F(at='start', cut=18., fade=1.2)])
