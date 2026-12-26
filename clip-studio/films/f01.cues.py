# «المكعب»: every turn is a slide and a lock; the solve, the burst, the closing and the landing are the four big hits
DUR = 14.9
MOVES = [(.10, .36), (.52, .36), (.94, .36), (1.36, .36), (2.30, .32), (2.66, .30), (2.99, .28), (3.30, .26), (3.59, .25), (3.87, .23), (4.12, .21), (4.35, .20), (4.57, .19), (4.78, .18), (4.98, .17), (5.34, .36)]
C = CUES = [[0.0, 'boom/wide', -9, 0, dict(cut=1.6, fade=1.0)], [0.02, 'whoosh/airy', -14, -.3]]
for i, (t, d) in enumerate(MOVES):
    p = (-.45, .4, -.2, .5)[i % 4]; h = t + d * .86; big = i < 4; r = 1 + .018 * i
    C += [[t + d * .45, 'slide/panel', -11 if big else -15, p, dict(at='peak', cut=.12, rate=1.3 * r, hp=300)], [h, 'toggle/key_down', -2 if big else -5, p, dict(rate=.86 * r)], [h, 'tock/wood', -7, p, dict(rate=.8 * r)], [h, 'drop/sack', -9 if big else -14, 0, dict(rate=1.35, cut=.12)]]
    if i % 2 == 0: C += [[t + d * .5, 'whoosh/fast', -15 if big else -20, p, dict(at='peak', pan2=-p)]]
C += [[2.02, 'whoosh/pass', -5, -.7, dict(at='peak', pan2=.7)], [2.05, 'whoosh/deep', -9, 0, dict(at='peak')], [5.30, 'rise/air', -9, 0, dict(at='end', cut=2.4, fade=.02)]]
C += [[t, 'tock/glass', -17, p, dict(verb=.3)] for t, p in ((2.55, .2), (2.92, -.2))]
# solved
C += [[5.65, 'lock/latch', 0, 0], [5.65, 'boom/deep', 0, 0, dict(at='peak')], [5.65, 'kick/deep', -2, 0], [5.68, 'sparkle/burst', -9, .2, dict(verb=.5)], [5.70, 'shine/sweep', -13, -.6, dict(pan2=.6, verb=.4)]]
C += [[5.74 + .06 * k, 'dice/roll', -15, (-.5, .1, .5)[k], dict(cut=.25)] for k in range(3)] + [[6.08 + .055 * k, 'hit/drop', -8, (.4, 0, -.3, -.5)[k], dict(rate=1.25 + .06 * k)] for k in range(4)]
# faces
C += [[6.52, 'whoosh/fast', -7, .6, dict(at='peak', pan2=-.6)], [6.72, 'toggle/key_down', -8, -.2, dict(rate=.8)], [7.32, 'whoosh/fast', -6, .6, dict(at='peak', pan2=-.6, rate=.92)], [7.52, 'toggle/key_down', -8, -.2, dict(rate=.85)], [8.2, 'rise/breath', -6, 0, dict(at='end')], [8.22, 'cymbal/reverse', -12, 0, dict(at='end')]]
# the burst
C += [[8.25, 'boom/wide', 1, 0, dict(cut=2.6, fade=1.6)], [8.25, 'title/bag', -1, 0, dict(at='peak')], [8.27, 'chips/stack', -7, -.5, dict(verb=.35)], [8.33, 'dice/roll', -8, .5, dict(verb=.35)], [8.28, 'whoosh/heavy', -4, -.3, dict(at='peak', pan2=.5)], [8.42, 'heal/glow', -13, 0, dict(verb=.4)], [8.9, 'pass/air', -10, .7, dict(at='peak', pan2=-.7)]]
C += [[9.59 + .055 * k, 'hit/drop', -10, .5 - .11 * k, dict(rate=1.3 + .03 * k, cut=.15)] for k in range(8)]
C += [[9.40, 'tap/fingertip', -5, .1, dict(cut=.2)], [9.72, 'whoosh/soft', -12, .1, dict(at='peak')], [10.15, 'click/trackpad', -11, .1], [10.48, 'tap/fingertip', -5, .1, dict(cut=.2)], [10.82, 'whoosh/soft', -12, .1, dict(at='peak', rate=1.08)], [11.25, 'click/trackpad', -11, .1]]
# everything rushes back, locks, lands, signs
C += [[11.80, 'swoosh/in', -4, 0, dict(at='start')], [12.27, 'rise/hit', -5, 0, dict(at='end', cut=.8)], [12.30, 'lock/latch', 0, 0], [12.30, 'chips/stack', -7, 0, dict(cut=.2, rate=1.4)], [12.30, 'kick/deep', -1, 0], [12.31, 'whoosh/spin', -14, -.6, dict(cut=.7, fade=.4, pan2=.6)]]
C += [[12.72, 'boom/deep', 1, 0, dict(at='peak')], [12.72, 'impact/slam', -4, 0, dict(at='peak')], [12.92, 'drop/sack', -9, 0, dict(rate=1.2)], [13.08 + .055 * 0, 'shine/sweep', -12, -.7, dict(pan2=.7, verb=.5)]]
C += [[13.08 + .055 * k, 'tock/glass', -11, .6 - .17 * k, dict(rate=.9 + .05 * k, verb=.4)] for k in range(8)] + [[13.55, 'heal/chime', -17, 0, dict(verb=.5, cut=.8, fade=.6)]]
