# «قرّب»: the word knocks, its dot drops in; every dive swells and lands softly in a new room (coffee, a lake, glass, gold, a screen's hum);
# a breath of nothing at the pixels, one long pull back out, the layers part like cards, then the logo
import random
LUFS = -14.5; R = random.Random(8); DEP = [.66, 1.98, 3.50, 5.00, 6.36, 7.62]; DUR_D = .68; ARR = [0] + [d + DUR_D for d in DEP]; OUT, LAND, PRESS, LOGO = 9.86, 11.30, 13.10, 13.62; DUR = 15.8
C = CUES = [[.01, 'kick/deep', -4, 0, dict(cut=.5, fade=.3)], [.02, 'cut_hit/punch', -9, 0], [.12, 'swish/soft', -17, .2, dict(at='peak', rate=1.5)], [.355, 'glass/tap', -5, -.3, dict(rate=.8)], [.36, 'kick/punch', -9, -.2], [.36, 'own/glint', -14, -.3], [.45, 'tick/glass', -14, -.3, dict(rate=1.3)], [.56, 'tick/glass', -20, -.3, dict(rate=1.5)]]
for i, d in enumerate(DEP):
    s = (-1, 1)[i % 2]; m = d + DUR_D * .5
    if i: C += [[d - .44, 'shutter/snap', -13, .3 * s, dict(rate=1.2)], [d - .14, 'hover/tone', -8, .3 * s, dict(rate=1.0 + .08 * i)]]            # the ring finds its point
    C += [[m + .04, ('whoosh_big/swell', 'whoosh_big/thump_airy', 'whoosh_big/gust', 'whoosh_big/jet', 'whoosh_big/swell', 'whoosh_big/deep')[i], -6, -.5 * s, dict(at='peak', rate=1.25 + .05 * i, pan2=.5 * s)], [m, 'whoosh_fast/tight', -11, .4 * s, dict(at='peak', rate=.8, pan2=-.4 * s)], [ARR[i + 1] - .10, 'cut_hit/sub', -7 + .5 * i, 0], [ARR[i + 1] - .10, 'kick/deep', -11, 0, dict(rate=1.0 + .06 * i, cut=.4, fade=.25)]]
A = ARR
C += [[A[1] - .06, 'cup/set', -7, 0, {}], [A[1] - .1, 'cafe/busy', -27, 0, dict(cut=.95, fade=.35, fade_in=.15)]]                                      # the coffee
C += [[A[2] - .02, 'water/pour', -15, .2, dict(cut=1.0, fade=.4)], [A[2] + .02, 'tick/wood', -14, 0, {}]]                                                # the café's site: the kettle pours
C += [[A[3] - .06, 'water/plop', -13, 0, {}], [A[3] - .1, 'wind/mountain', -24, 0, dict(cut=1.4, fade=.5, fade_in=.2)]]                                  # the lake
C += [[A[4] - .04, 'glass/tap', -6, .1, dict(rate=.65)], [A[4] - .02, 'own/shimmer', -18, .2, {}], [A[4] + .1, 'cloth/rustle', -21, -.2, {}]]             # the perfume on silk
C += [[A[5] - .05, 'chain/rattle', -15, 0, dict(cut=.8, fade=.4, rate=1.25)], [A[5] + .06, 'own/glint', -13, -.1, {}]]                                    # the necklace
C += [[A[6] - .06, 'glitch/data', -13, 0, dict(cut=.4, fade=.2)], [A[6] + .30, 'tick/glass', -13, 0, dict(rate=1.4)], [A[6] + .02, 'cut_hit/rumble', -9, 0]]
C += [[A[6] + .12 + .055 * k, 'tick/glass', -25 - 3 * R.random(), R.uniform(-.8, .8), dict(rate=R.uniform(1.5, 2.4), cut=.07, fade=.04)] for k in range(14)]   # little lamps
# all the way back out
MID = (OUT + LAND) / 2
C += [[OUT + .02, 'click/mouse', -6, 0, dict(rate=.8)], [MID + .06, 'riser/rush', -8, 0, dict(at='end', cut=.75, fade=.03, fade_in=.2)], [MID + .05, 'whoosh_big/jet', -2, -.6, dict(at='peak', rate=.8, pan2=.6)], [MID + .10, 'whoosh/heavy', -6, .5, dict(at='peak', rate=.7, pan2=-.5)]]
C += [[MID + (k - 2.5) * .085, ('own/glint', 'chain/rattle', 'glass/tap', 'water/drop', 'tick/wood', 'cup/set')[k], -14, (-.4, .4)[k % 2], dict(rate=1.3, cut=.14, fade=.08)] for k in range(6)]   # the rooms rush past, last one first
C += [[LAND - .12, 'bass_drum/orchestral', -5, 0, dict(cut=1.6, fade=1.2)], [LAND - .10, 'boom/short', -9, 0]]
C += [[LAND + .30 + .055 * k, 'cards/shuffle', -14 - .4 * k, -.5 + .16 * k, dict(rate=1.0 + .05 * k, cut=.10, fade=.06)] for k in range(7)] + [[LAND + .34, 'whoosh/soft', -12, 0, dict(at='peak', rate=.8)]]
C += [[LAND + .38 + .15 * k, 'tick/wood', -19, (.3, .1, .2, -.1)[k], {}] for k in range(4)] + [[LAND + .84, 'tick/glass', -13, 0, {}]]
C += [[PRESS + .24, 'whoosh_fast/reverse', -10, 0, dict(at='peak')], [PRESS + .30, 'book/shut', -8, 0, {}], [LOGO - .01, 'rise/reverse', -13, 0, dict(at='end', cut=.5, fade=.02)], [LOGO + .02, 'whoosh/heavy', -8, 0, dict(at='peak', rate=.9)], [LOGO + .08, 'bass_drum/orchestral', -4, 0, dict(cut=1.8, fade=1.4)], [LOGO + .10, 'own/shimmer', -15, 0, {}], [LOGO + .38, 'tick/wood', -20, .3, {}], [LOGO + .53, 'tick/wood', -20, 0, {}], [LOGO + .68, 'tick/glass', -13, -.2, {}]]
C += [[LAND + 1.15, 'whoosh/long', -25, -.4, dict(at='onset', rate=.8, cut=1.2, fade=.6, pan2=.4)]]                                  # the layers hang in the air
