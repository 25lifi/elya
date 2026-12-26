# «الدومينو»: a ball, heavy letters, then forty-six phones: each blow is one knock, they pass across the room; a wave of seventy-two; silence, then the page scrolls
DUR = 14.6; import math
T_PUSH, T_FIRST, STEP, N, T_F = .82, 1.48, .095, 46, 5.85
P = lambda i: max(-.8, min(.8, (.75, .1, -.6, -.8, -.6, -.2, .2, .4, .6, .75)[min(9, i * 10 // N)]))
C = CUES = [[.40, 'ball/bounce', -5, .75, dict(cut=.35, fade=.15)], [T_PUSH, 'ball/bounce', -2, .4, dict(cut=.4, fade=.2)], [T_PUSH, 'impact/deep', -4, .3], [T_PUSH + .45, 'ball/bounce', -9, .5, dict(cut=.35, fade=.2, rate=1.2)]]
C += [[T_PUSH + .17 * k + .36, 'land/wood', -1 - .5 * k, .45 - .25 * k, dict(rate=.72 + .06 * k)] for k in range(4)] + [[T_PUSH + .17 * k + .36, 'kick/deep', -5, .4 - .2 * k] for k in range(4)]
for i in range(N):
    t = T_FIRST + (i + 1) * STEP; C += [[t, ('knock/plastic', 'pro_tap/knock', 'tap/glass')[i % 3], -6 - 1.5 * (i % 2), P(i), dict(rate=1.0 + .10 * math.sin(i * 1.7) + .004 * i, cut=.13, fade=.05, verb=.22)]]
    if i % 3 == 0: C += [[t, 'hit/drop', -10, P(i), dict(rate=1.2 + .01 * i, cut=.12)]]
C += [[1.70, 'whoosh/soft', -11, .5, dict(at='peak', pan2=-.5)], [2.65, 'whoosh/deep', -8, -.6, dict(at='peak', pan2=.2)], [5.1, 'whoosh/fast', -7, -.2, dict(at='peak', pan2=.6)]]
C += [[2.70 + .045 * k + .22, 'land/heavy', -5, .5 - .12 * k, dict(rate=1.15 + .03 * k, cut=.25, fade=.1)] for k in range(9)] + [[2.95, 'boom/deep', -6, 0, dict(at='peak')]]
C += [[T_F + .1, 'riser/snatch', -10, 0, dict(at='end', cut=.8)]]
for r in range(8): t = T_F + .16 + .135 * r + .40; C += [[t, 'knock/plastic', -2, -.5 + .14 * r, dict(rate=.8 + .02 * r, cut=.15, fade=.06, verb=.25)], [t + .03, 'pro_tap/knock', -4, .4 - .1 * r, dict(rate=.85, cut=.15, fade=.06)], [t + .07, 'tap/glass', -8, -.3 + .1 * r, dict(rate=.9, cut=.15)], [t, 'hit/drop', -5, 0, dict(rate=.9 + .02 * r, cut=.2)]]
C += [[T_F + 1.1, 'whoosh_big/swell', -5, 0, dict(at='peak')], [T_F + 1.55, 'impact/deep', 0, 0], [T_F + 1.55, 'boom/wide', -1, 0, dict(cut=2.2, fade=1.6)], [T_F + 1.62, 'shine/sweep', -12, -.6, dict(pan2=.6, verb=.6)], [T_F + 3.0, 'whoosh/deep', -6, -.5, dict(at='peak', pan2=.4)], [T_F + 3.55, 'swipe/glide', -8, 0, dict(at='peak', rate=.85)]]
# the wave: air under every phone, a flick for each turn, seventy-two landings from the middle outwards, then gold on glass
T_FLIP, T_LG = 10.55, 11.42; DL = sorted((.055 * math.hypot(c - 4, (r - 3.5) * 1.6), c, r) for r in range(8) for c in range(9))
C += [[T_FLIP, 'riser/snatch', -9, 0, dict(at='end', cut=.8)], [T_FLIP + .02, 'boom/deep', -4, 0], [T_FLIP + .36, 'whoosh_big/swell', -3, 0, dict(at='peak')], [T_FLIP + .30, 'whoosh/fast', -9, -.6, dict(at='peak', pan2=.6)]]
C += [[T_FLIP + d + .30, 'flick/thin', -11, (c - 4) / 5, dict(rate=.9 + .04 * (k % 7))] for k, (d, c, r) in enumerate(DL) if k % 5 == 0]
C += [[T_FLIP + d + .62, ('knock/plastic', 'pro_tap/knock', 'tap/glass')[k % 3], -7, (c - 4) / 5, dict(rate=.85 + .03 * (k % 9), cut=.14, fade=.05, verb=.25)] for k, (d, c, r) in enumerate(DL) if k % 3 == 0]
C += [[T_LG + .24 + .05 * k, 'land/heavy', -5 if k % 2 == 0 else -9, -.6 + .12 * k, dict(rate=1.0 + .03 * k, cut=.25, fade=.1)] for k in range(11)] + [[T_LG + .28, 'impact/deep', -1, 0], [T_LG + .28, 'boom/wide', 0, 0, dict(cut=2.4, fade=1.8)], [T_LG + .80, 'shine/sweep', -11, -.6, dict(pan2=.6, verb=.6)], [12.15, 'whoosh/soft', -10, 0, dict(at='peak')], [12.35, 'pro_tap/knock', -7, 0, dict(verb=.3)], [T_LG + 1.05, 'sparkle/burst', -11, .3, dict(verb=.6)]]
