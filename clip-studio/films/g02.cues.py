# «متجرك جاهز»: rain, a buzzing phone, then metal unfolding bigger and bigger; the shutter, the lamps, eight steps in; and it buzzes again
LUFS = -15.5; DUCK, VOICE = -11, -13.5; DUR = 12.2
C = CUES = [[0.0, 'rain/street', 0, 0, dict(at='start', cut=8.15, fade=1.4)], [0.0, 'city/distant', -10, 0, dict(at='start', cut=8.35, fade=1.4)], [7.45, 'cafe/busy', 4, 0, dict(at='start', cut=4.75, fade=.2, lp=2500)]]
def buzz(t, db, r=1.0): return [[t, 'phone/vibrate', db, 0, dict(at='onset', cut=.29, fade=.03, rate=r)], [t, 'coin/drop', db - 20, .1, dict(cut=.2, rate=1.6)]]
C += buzz(.10, -5) + buzz(.50, -5)
C += [[1.0, 'whoosh/fast', -13, 0, dict(at='peak', rate=1.2)], [1.17, 'land/concrete', -9, 0, dict(rate=1.25)], [1.17, 'tick/metal', -8, 0], [1.10, 'splash/plunge', -22, 0, dict(rate=1.5)]]
# nine folds: each lower, heavier and wider than the last
END = [1.52, 1.80, 2.04, 2.25, 2.44, 2.61, 2.76, 2.92, 3.10]
for i, t in enumerate(END):
    u = i / 8; r = 1.5 - .85 * u; p = (.5, 0, .55, 0, .6, 0, .7, 0, 0)[i]
    C += [[t, 'lock/latch', -6 + 3 * u, p, dict(rate=r)], [t, 'gate/metal', -17 + 10 * u, p, dict(rate=1.5 - .5 * u, cut=.16 + .25 * u, fade=.1 + .2 * u)], [t, 'drop/sack', -14 + 10 * u, 0, dict(rate=r)], [t - .10, 'whoosh/plank' if i < 4 else 'whoosh/fast', -13 + 3 * u, -p, dict(at='peak', rate=1.2 - .4 * u, pan2=p)]]
C += [[3.10, 'impact/slam', -2, 0, dict(at='peak', rate=.8)], [3.10, 'boom/deep', -1, 0, dict(at='peak')], [3.10, 'gate/metal', -6, 0, dict(cut=1.0, fade=.7, rate=.8)], [3.12, 'step/puddle', -13, .3]]
# a held breath; then the shutter
C += [[3.60, 'lock/key', -9, -.3, dict(cut=.2)], [3.66, 'garage_door/open', 1, 0, dict(cut=.72, fade=.08, rate=1.9)], [3.70, 'chain/rattle', -12, .2, dict(cut=.6, fade=.2, rate=1.2)], [4.36, 'gate/metal', -5, 0, dict(cut=.5, fade=.35, rate=1.05)], [4.36, 'impact/car', -5, 0, dict(rate=.8)]]
C += [[4.30, 'switch/industrial', -8, .2, dict(cut=.6, fade=.4, rate=1.2)], [4.37, 'switch/panel', -11, -.4], [4.44, 'switch/panel', -11, .4, dict(rate=.9)], [4.52, 'cloth/flag', -7, 0, dict(cut=.4, fade=.2)], [4.86, 'belt/buckle', -9, .4]]
C += [[4.95, 'switch/heater', -7, 0], [5.13, 'switch/small', -10, 0], [5.25, 'switch/heater', -8, 0, dict(rate=.9)], [4.98, 'fridge/hum', -31, 0, dict(at='start', cut=2.6, fade=.8)]]
C += [[5.30, 'hit/wood', -9, -.7, dict(rate=.7)], [5.44, 'plate/ceramic', -11, .7, dict(rate=.7)], [5.60, 'chain/rattle', -17, .6, dict(cut=.2)], [5.62, 'hit/wood', -9, .6, dict(rate=.8)]]
# in we go: wet stone, the step, tiles
C += [[6.85 + .47 * i, 'step/puddle' if i < 2 else 'step/tile', (-5, -5, -4, -5, -7)[i], (-.15, .15)[i % 2], dict(cut=.35, fade=.12)] for i in range(5)] + [[7.80, 'bell/shop', -9, -.2, dict(rate=.95, verb=.35)]]
C += [[9.35, 'cloth/rustle', -22, 0]] + buzz(9.50, -5) + buzz(9.92, -5) + [[10.37, 'cup/set', -22, .5, dict(rate=.8)]]
