# «نسخة»: a copier runs four times (lamp, motor, clunk), then hundreds of knocks, and one rubber stamp. A breath, one card turns,
# and the turn runs away through the wall like a split-flap board. Three flights, three materials; an empty place hums; the logo
import random
LUFS = -14.5; R = random.Random(12); CEIL = .70; S = [0, .70, 1.40, 2.10]; PULL, FULL, STAMP, FLIP, SAY, DIVE = 2.74, 3.72, 3.66, 4.58, 5.46, 7.04; V = [7.52, 8.52, 9.52]; SLOT, FILL, LOGO = 10.52, 11.96, 12.32; DUR = 14.6
C = CUES = []
for i, s in enumerate(S): C += [[s - (.05 if i else .12), 'own/scan', -3, .5, dict(at='start', pan2=-.5, rate=(1, 1.03, 1.06, .84)[i])], [s + .02, 'cut_hit/sub', -13, 0, {}], [s + .27, 'land/wood', -6, -.3, dict(rate=.72)], [s + .27, 'kick/punch', -11, -.2, {}]] + ([[s - .15, 'cards/shuffle', -10, .2, dict(cut=.14, fade=.06)], [s - .16, 'tick/wood', -10, 0, dict(rate=.7)]] if i else [])
C += [[S[3] + .02, 'cut_hit/sub', -8, 0, {}], [PULL + .40, 'whoosh_big/jet', -6, 0, dict(at='peak', rate=1.0)]]
C += [[PULL + .12 + (k / 34) ** .75 * .86, ('land/wood', 'cards/shuffle', 'tick/wood')[k % 3], -13 - k * .16, R.uniform(-.8, .8), dict(rate=R.uniform(.9, 1.5), cut=.10, fade=.06)] for k in range(34)]                       # copies, copies, copies
C += [[STAMP - .01, 'swish/soft', -14, 0, dict(at='end', cut=.2, fade=.02)], [STAMP + .005, 'boom/short', -3, 0, {}], [STAMP, 'cut_hit/punch', -4, 0, {}], [STAMP + .01, 'book/shut', -4, 0, dict(rate=.75)], [STAMP + .02, 'kick/deep', -5, 0, dict(cut=.5, fade=.35)], [STAMP + .14, 'cloth/rustle', -20, 0, dict(cut=.3, fade=.2)]]
# one card turns, then all of them
C += [[FLIP + .02, 'own/glint', -8, 0, {}], [FLIP + .20, 'cards/shuffle', -7, 0, dict(rate=.8, cut=.16, fade=.08)], [FLIP + .22, 'tick/glass', -9, 0, dict(rate=1.2)], [FLIP + .95, 'whoosh_big/swell', -6, 0, dict(at='peak', rate=.95)], [FLIP + 1.4, 'riser/rush', -17, 0, dict(at='end', cut=1.1, fade=.2, fade_in=.5)]]
C += [[FLIP + .34 + (k / 58) ** .85 * 1.25, ('cards/shuffle', 'tick/wood', 'cards/shuffle', 'tick/glass')[k % 4], -13 - 3 * R.random() - 4 * (k / 58), max(-.9, min(.9, R.uniform(-1, 1) * (.3 + k / 58))), dict(rate=R.uniform(.9, 1.7), cut=.09, fade=.05)] for k in range(58)]
C += [[SAY + .04, 'whoosh/soft', -13, 0, dict(at='peak')], [SAY + .28, 'kick/punch', -8, 0, {}], [SAY + .45, 'bass_drum/orchestral', -5, 0, dict(cut=1.2, fade=.9)], [SAY + .45, 'own/shimmer', -16, 0, {}]]
# three visits
for i, v in enumerate(V): C += [[v - .16, ('whoosh_big/gust', 'whoosh_big/jet', 'whoosh_big/swell')[i], -5, (-.6, .6, .6)[i], dict(at='peak', rate=1.3, pan2=(.6, -.6, -.6)[i])], [v - .20, 'whoosh_fast/tight', -11, (.4, -.4, -.4)[i], dict(at='peak', rate=.85)], [v + .04, 'cut_hit/sub', -8, 0, {}], [v + .05, 'kick/deep', -11, 0, dict(cut=.35, fade=.2)]]
C += [[V[0] + .06, 'cup/set', -6, 0, {}], [V[0] + .10, 'water/pour', -17, .1, dict(cut=.55, fade=.25)], [V[1] + .06, 'glass/tap', -4, 0, dict(rate=.65)], [V[1] + .10, 'own/shimmer', -16, 0, {}], [V[2] + .08, 'cloth/rustle', -11, 0, dict(rate=1.2, cut=.4, fade=.25)], [V[2] + .10, 'water/drop', -11, .2, {}]]
# the empty place
C += [[SLOT - .16, 'whoosh_big/gust', -7, -.5, dict(at='peak', rate=1.1, pan2=.5)], [SLOT + .03, 'boom/short', -13, 0, {}], [SLOT + .10, 'hover/tone', -8, 0, dict(rate=.8)], [SLOT + .62, 'tick/glass', -17, 0, dict(rate=.9)], [SLOT + 1.02, 'tick/glass', -15, 0, dict(rate=1.0)]]
C += [[FILL - .12, 'own/glint', -9, 0, {}], [FILL + .34, 'riser/snatch', -7, 0, dict(at='end', cut=.7, fade=.02)], [FILL + .30, 'whoosh/heavy', -7, 0, dict(at='peak', rate=1.0)]]
C += [[LOGO + .02, 'bass_drum/orchestral', -4, 0, dict(cut=1.8, fade=1.4)], [LOGO + .04, 'own/shimmer', -14, 0, {}], [LOGO + .02, 'cut_hit/sub', -7, 0, {}]] + [[LOGO + .36 + .13 * k, 'tick/wood', -19, .3 - .15 * k, {}] for k in range(3)] + [[LOGO + .78, 'tick/glass', -12, -.2, {}]]
