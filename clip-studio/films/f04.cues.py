# «لوحة المطار»: one flap at a time, each like a small hammer; then two thousand of them, their clatter drawn from the flaps' real turning times
import math, numpy as np
DUR = 14.4; W, FL = 40 * .16, .135; TT = np.load('/home/user/clip-studio/films/art/board/times.npy'); rng = np.random.default_rng(4)
C = CUES = [[0, 'room_tone/quiet', -20, 0, dict(at='start', cut=2.0, fade=.6)], [0.0, 'boom/wide', -12, 0, dict(cut=1.3, fade=.9)], [0.0, 'drone/dark', -20, 0, dict(at='start', cut=2.4, fade=.8)]]
for i, t in enumerate((.52, 1.06, 1.56)): C += [[t + .02, 'flick/thin', -12, 0], [t + FL, 'typewriter/key', -1 + i, 0, dict(rate=.72)], [t + FL, 'switch/industrial', -5 + i, 0, dict(rate=.9)], [t + FL, 'kick/deep', -7 + 2 * i, 0, dict(cut=.5)], [t + FL, 'tock/wood', -8, 0, dict(rate=.7, verb=.4)]]
for i in range(26): C.append([.18 + i * .056 + float(rng.uniform(-.02, .02)), 'tick/wood', -25, float(rng.uniform(-.8, .8)), dict(rate=float(rng.uniform(.9, 1.3)), verb=.3)])      # the flaps round it, further away
C += [[1.70, 'whoosh_big/reverse', -7, 0, dict(at='end', cut=.8)], [1.74, 'boom/wide', -1, 0, dict(cut=2.0, fade=1.4)], [1.78, 'whoosh_big/deep', -5, 0, dict(at='peak')]]
col = np.arange(40)[None, :].repeat(58, 0)
for i in (2, 3, 4, 5, 6, 7, 8, 9):      # every wave: a few hundred ticks picked from its true times, and a soft wooden rush under it
    t = TT[..., i].ravel() + FL; x = (col.ravel() + .5) / 40 * 1.5 - .75; pick = rng.choice(len(t), 70 if i in (3, 5, 9) else 110, replace=False)
    for j in pick: C.append([float(t[j]), ('tick/wood', 'tock/wood', 'typewriter/key', 'flick/thin', 'switch/small')[int(rng.integers(5))], float(rng.uniform(-24, -16)), float(x[j]), dict(rate=float(rng.uniform(.75, 1.25)), cut=.12, verb=.15)])
for t, db, a, b in ((2.0, -9, 0, .6), (4.75, -7, -.7, .7), (7.35, -7, .8, -.8), (9.55, -7, 0, 0), (11.55, -7, .7, -.1)): C += [[t, 'cards/shuffle', db, a, dict(at='peak', pan2=b, rate=1.15)], [t + .1, 'wings/flap', db - 6, a, dict(at='peak', pan2=b, rate=1.3)]]
C += [[t, 'whoosh/deep', -6, p, dict(at='peak', pan2=-p)] for t, p in ((4.62, .5), (5.75, -.5), (7.22, -.5), (8.32, .5), (9.45, 0), (10.5, 0), (11.9, .4))]
C += [[2.72, 'land/heavy', -5, 0, dict(verb=.5)], [6.05, 'land/heavy', -9, 0, dict(verb=.4)], [8.62, 'land/heavy', -9, 0, dict(verb=.4)], [10.75, 'land/heavy', -9, 0, dict(verb=.4)], [3.2, 'pass/jet', -13, -.8, dict(at='peak', pan2=.8, cut=1.6, fade=.8)]]
C += [[11.1, 'riser/dark', -12, 0, dict(at='end', cut=1.2)], [12.30, 'boom/wide', 0, 0, dict(cut=2.1, fade=1.6)], [12.30, 'typewriter/key', -4, 0, dict(rate=.6)], [12.32, 'switch/industrial', -7, 0], [12.4, 'shine/sweep', -12, -.6, dict(pan2=.6, verb=.5)], [12.75, 'sparkle/burst', -14, .4, dict(verb=.5)]]
