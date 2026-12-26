# «واجهة ما تنّسى»: open wind, one dry crack, the mountain lets go, then hush; a stone button, and the lamps come on
import random
LUFS = -15.5; DUCK, VOICE = -11, -13.5; DUR = 13.8; T_BTN = 9.15; R = random.Random(3)
REV = [[0, .88], [10, 1.32], [24, 2.1], [46, 3.85], [62, 5.45], [74, 6.5]]
C = CUES = [[0.0, 'wind/open', -19, -.2, dict(at='start', cut=7.4, fade=1.8)], [6.2, 'wind/trees', -31, .2, dict(at='start', cut=7.6, fade=.5)], [0.0, 'wind/mountain', -25, .4, dict(at='start', cut=.70, fade=.1)], [7.6, 'night/crickets', -27, .5, dict(at='start', cut=4.7, fade=.4)]]
# the crack runs along the line
C += [[.05, 'ice/crack', -5, -.7, dict(rate=.82, cut=.55, fade=.2, pan2=.5)], [.07, 'thunder/crack', -16, -.5, dict(cut=.5, fade=.3, hp=500, pan2=.6)]]
C += [[.05 + .05 * i + R.uniform(-.012, .012), ('twigs/snap', 'knuckles/crack', 'hit/wood')[i % 3], -15 - R.random() * 3, -.8 + 1.6 * i / 12, dict(rate=R.uniform(.55, .8), cut=.10)] for i in range(12)]
# the slab jumps out of the wall
C += [[.76, 'impact/blast', 0, 0, dict(at='peak', cut=2.6, fade=1.6)], [.76, 'hammer/drop', -7, -.2, dict(rate=.5, cut=.5)], [.77, 'land/concrete', -4, .3, dict(rate=.55)], [.76, 'cut_hit/rumble', -3, 0], [.80, 'step/pebbles', -11, .4, dict(rate=.7)]]
# it all comes down: a low bed that swells and dies, and a stone every moment
C += [[1.0, 'thunder/roll', -12, -.2, dict(at='start', cut=6.0, fade=2.4, rate=1.0)], [1.2, 'tree/fall', -15, .2, dict(at='start', cut=5.6, fade=2.0, rate=.62, lp=2600)], [2.4, 'explosion/far', -8, -.4, dict(rate=.9, cut=2.2, fade=1.2)], [4.1, 'explosion/far', -7, .3, dict(rate=.8, cut=2.2, fade=1.2)], [5.7, 'explosion/far', -6, 0, dict(rate=.75, cut=2.0, fade=1.5)]]
import bisect
def fall(d): i = max(1, min(len(REV) - 1, bisect.bisect([r[0] for r in REV], d))); (a, b), (c, e) = REV[i - 1], REV[i]; return b + (d - a) / (c - a) * (e - b)
K = ['land/concrete', 'drop/sack', 'hammer/drop', 'hit/drop', 'step/pebbles', 'chips/stack', 'dumbbell/place']
for i in range(46):
    d = 74 * i / 45; t = fall(d) + R.uniform(-.06, .12); k = K[R.randrange(len(K))]; big = R.random()
    C += [[t, k, -17 + 6 * big ** 2, R.uniform(-.8, .8), dict(rate=R.uniform(.42, .75), cut=.55, fade=.25, verb=.3)]]
for i in range(16): t = 2.6 + 4.3 * i / 15 + R.uniform(-.1, .1); C += [[t, ('land/concrete', 'drop/sack', 'dumbbell/place')[i % 3], -7 - 3 * R.random(), R.uniform(-.7, .7), dict(rate=R.uniform(.36, .5), cut=.7, fade=.3, verb=.35)]]
C += [[t, 'broom/sweep', -20, p, dict(rate=.6, lp=3000)] for t, p in ((1.5, -.4), (2.8, .4), (4.3, -.3), (5.6, .5), (6.7, 0))] + [[t, 'step/pebbles', -20 - 4 * i, p, dict(rate=.9, cut=.5, fade=.3)] for i, (t, p) in enumerate(((7.05, .5), (7.45, -.4), (7.9, .2)))]
# the drone pulls back, the sun goes: only air
C += [[7.9, 'whoosh/low', -25, 0, dict(at='peak')]]
# the button: stone on stone; the lamps, one after the other
C += [[T_BTN + .06, 'dumbbell/place', -1, 0, dict(rate=.62)], [T_BTN + .06, 'cut_hit/sub', -3, 0], [T_BTN + .02, 'slide/panel', -13, 0, dict(rate=.6)]]
C += [[T_BTN + .22, 'switch/industrial', -4, 0, dict(cut=1.7, fade=.9)], [T_BTN + .30, 'switch/heater', -11, -.5, dict(rate=.8)]] + [[T_BTN + .50 + .12 * i, 'switch/panel', -7, (-.5, .5, -.4, .4)[i], dict(rate=.72 + .05 * i, verb=.4)] for i in range(4)] + [[T_BTN + 1.05, 'switch/industrial', -6, 0, dict(cut=1.6, fade=1.0, rate=1.12)]]
C += [[T_BTN + .25, 'fridge/hum', -31, 0, dict(at='start', cut=4.3, fade=.5)], [10.9, 'wind/open', -25, -.3, dict(at='start', cut=2.9, fade=.3)]]
