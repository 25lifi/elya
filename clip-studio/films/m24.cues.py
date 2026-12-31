# «عندك 500 منتج؟»: glass bottles in a storm; a tap and they fly into rows, a run of clinks up the scale; a filter drops all but the reds; a typed name; one bottle opens and its lacquer pours round the phone; a wheel of glass, the name
import random
LUFS = -14.5; CEIL = .62; DUR = 14.4; R = random.Random(24); A, B, C, E = 2.80, 5.40, 8.05, 11.30; TAP = C + 1.95; CUES = []
GL = ('glass/tap', 'tock/glass', 'tap/glass', 'tick/glass', 'glass/clink', 'bottle/clink')
def add(*c): CUES.extend(c)
def hit(t, g=0., r=1.): add([t, 'impact/deep', -3 + g, 0, dict(at='start', cut=1.1, fade=.8, rate=r)], [t, 'kick/punch', -5 + g, 0, dict(rate=r)], [t + .01, 'cut_hit/sub', -8 + g, 0, dict(at='start', cut=.9, fade=.6)])
def tap(t, g=0.): add([t - .02, 'typing_key/thock', g, 0, dict(rate=.8)], [t, 'kick/deep', -9 + g, 0, dict(cut=.3, fade=.2)], [t + .03, 'success/click', -13 + g, .1, dict(rate=1.1)])
def glass(t, g, x, r, v=.12, cut=.35): add([t, GL[R.randrange(5)], g, x, dict(rate=r, verb=v, cut=cut, fade=.12)])
# the storm
hit(.02, 1., 1.05); add([.0, 'whoosh_big/gust', -7, -.6, dict(at='start', cut=1.3, fade=.5, rate=1.1, pan2=.6)], [.02, 'glass/cheers', -9, .2, dict(rate=.9)], [.05, 'coins/handful', -17, 0, dict(at='start', cut=.8, fade=.4, rate=.8)])
for k in range(4): add([.42 + .56 * k, ('whoosh/pass', 'whoosh/spin', 'whoosh/heavy', 'whoosh/pass')[k], -9 + k * .5, .8 * (-1) ** k, dict(at='peak', rate=.85 + .06 * k, pan2=-.8 * (-1) ** k)])
for k in range(58):
    t = .06 + 2.42 * (k / 58) + R.uniform(0, .03); near = R.random() < .22; glass(t, (-7 if near else -16) + R.uniform(-2.5, 1.5), R.uniform(-.95, .95), R.uniform(.72, 1.25))
add([A - .24, 'riser/dark', -14, 0, dict(at='end', cut=.8, rate=1.25)]); tap(A - .22, 1.5); add([A - .02, 'impact/suck', -9, 0, dict(at='end', cut=.35)], [A - .02, 'cymbal/reverse', -13, 0, dict(at='end', cut=.4)])
# the sort: everything flies out, then a run of glass up the scale as the columns land
SC = [0, 2, 4, 7, 9]; note = lambda n: 2 ** ((SC[n % 5] + 12 * (n // 5)) / 12)
hit(A, 1.5); add([A + .02, 'whoosh/heavy', -5, -.3, dict(at='peak', rate=1.0, pan2=.4)], [A + .26, 'whoosh_fast/tight', -8, .3, dict(at='peak', rate=.9)], [A + .04, 'coins/handful', -15, 0, dict(at='start', cut=.5, fade=.3)])
for k in range(20): x = -.8 + 1.6 * k / 19; t = A + .30 + .031 * k; add([t, 'glass/tap', -7 + .1 * k, x, dict(rate=.70 * note(k * 12 // 20), verb=.2, cut=.4, fade=.15)], [t + .012, 'knock/plastic', -13, x, dict(rate=.9 + .02 * k)])
add([A + .95, 'knock/hollow', -2, 0, dict(rate=.66)], [A + .95, 'kick/deep', -7, 0, dict(cut=.35, fade=.2)], [A + .96, 'glass/cheers', -12, 0, dict(rate=.85, verb=.2)], [A + 1.10, 'own/shimmer', -19, 0, {}], [A + 1.55, 'whoosh/soft', -17, -.4, dict(at='peak', rate=.7, pan2=.4)])
for k in range(10): glass(A + 1.25 + .1 * k, -24 + R.uniform(-1, 1), -.7 + .15 * k, 1.1 + .06 * k, .3)
# the filter: all but the reds drop
tap(B - .22, 1.5); add([B - .01, 'impact/suck', -11, 0, dict(at='end', cut=.3)]); hit(B, .5, 1.04)
for k in range(34): u = (k / 34) ** 1.3; glass(B + .05 + .75 * u, -9 - 9 * u + R.uniform(-2, 1), R.uniform(-.9, .9), R.uniform(1.0, 1.25) * (1 - .38 * u), .2)
add([B + .05, 'whoosh/long', -9, 0, dict(at='start', cut=.9, fade=.4, rate=.8)], [B + .30, 'whoosh/sweep', -7, -.6, dict(at='peak', rate=.9, pan2=.6)], [B + .55, 'coins/floor', -22, .3, dict(at='start', cut=.6, fade=.3, rate=.75)])
for k in range(16): x = .75 * (1 if k % 4 in (0, 1) else -1) * (.3 + .7 * (k % 4 in (1, 2))); add([B + .42 + .026 * k, 'glass/set', -9, x, dict(rate=.80 + .025 * k, verb=.15, cut=.3, fade=.12)])
add([B + .86, 'knock/hollow', -3, 0, dict(rate=.70)], [B + .86, 'kick/deep', -8, 0, dict(cut=.35, fade=.2)], [B + .92, 'heal/glow', -20, 0, dict(rate=.85)])
# the name, letter by letter
s = C - 1.12; add([s - .02, 'typing_key/thock', -3, 0, dict(rate=.9)], [s, 'kick/deep', -13, 0, dict(cut=.25, fade=.15)])
for i in range(6): add([s + .18 + .105 * i, 'typing_key/thock', -2 + .3 * i, .06 * (-1) ** i, dict(rate=.95 + .05 * i)], [s + .18 + .105 * i, 'typing_key/crisp', -8, .06 * (-1) ** i, dict(rate=1. + .04 * i)])
add([s + .72, 'whoosh/soft', -13, 0, dict(at='peak', rate=1.2)], [s + .76, 'glass/clink', -7, .1, dict(rate=1.15, verb=.25)])
# found: the phone turns, the bottle lands, its cap lifts
add([C + .12, 'whoosh/spin', -5, -.5, dict(at='peak', rate=.9, pan2=.5)], [C - .02, 'cymbal/reverse', -14, 0, dict(at='end', cut=.45)]); hit(C + .02, -1., .98)
for k in range(12): glass(C + .06 + .04 * k, -13 - .7 * k, R.uniform(-.9, .9), R.uniform(.9, 1.3), .2)
add([C + .30, 'whoosh/pass', -7, .7, dict(at='peak', rate=.8, pan2=.3)], [C + .55, 'glass/set', -1, .35, dict(rate=.62, verb=.15)], [C + .55, 'knock/hollow', -5, .3, dict(rate=.72)], [C + .55, 'kick/deep', -9, .2, dict(cut=.3, fade=.2)])
add([C + .84, 'cork/pop', -8, .35, dict(rate=.85)], [C + .82, 'glass/knock', -12, .35, dict(rate=1.2)], [C + .98, 'swish/soft', -10, .35, dict(rate=.8)])
# the lacquer, thick and heavy
add([C + .60, 'whoosh/low', -8, .4, dict(at='peak', rate=.75, pan2=-.4)], [C + .66, 'splash/plunge', -8, .2, dict(rate=.62)], [C + .78, 'drink/pour', -11, .3, dict(at='start', cut=2.2, fade=.8, rate=.62, lp=2600, pan2=-.3)], [C + .95, 'underwater/deep', -15, 0, dict(at='start', cut=2.0, fade=.8, lp=900)], [C + 1.10, 'drip/bloop', -12, -.4, dict(rate=.6)], [C + 1.42, 'water/plop', -11, .4, dict(rate=.6)], [C + 1.70, 'drip/bloop', -14, .1, dict(rate=.7)], [C + 1.3, 'own/glint', -15, .3, dict(rate=.8)])
tap(TAP, 1.5); add([TAP + .12, 'success/fifth', -8, .1, dict(rate=.95)], [TAP + .02, 'splash/small', -11, -.2, dict(rate=.6, lp=4200)], [TAP + .04, 'drip/bloop', -10, .3, dict(rate=.55)], [TAP + .55, 'whoosh/low', -13, -.5, dict(at='peak', rate=.7, pan2=.5)], [E - .32, 'glass/set', -9, .4, dict(rate=.9)], [E - .30, 'glass/knock', -12, .4, dict(rate=.8)])
# the wheel, the name
add([E - .02, 'riser/dark', -15, 0, dict(at='end', cut=.7, rate=1.2)], [E - .02, 'impact/suck', -10, 0, dict(at='end', cut=.35)]); hit(E, 1.5, .94)
add([E + .10, 'whoosh/heavy', -5, .4, dict(at='peak', rate=.85, pan2=-.4)], [E + .04, 'splash/plunge', -10, 0, dict(rate=.7)], [E + .34, 'whoosh/sweep', -9, -.6, dict(at='peak', rate=.8, pan2=.6)])
for k in range(25): a = k / 25; add([E + .16 + .022 * k, 'glass/tap', -9, .8 * (1 if (k * 7) % 25 < 12 else -1) * (.3 + .7 * a), dict(rate=.62 * note(k * 14 // 25), verb=.25, cut=.4, fade=.15)])
add(*[[E + .40 + .035 * k, 'knock/hollow', -9 + .3 * k, -.4 + .11 * k, dict(rate=.80 + .04 * k)] for k in range(8)]); hit(E + .74, -3., .86)
add([E + .62, 'own/swell', -14, 0, dict(at='start')], [E + .78, 'glass/cheers', -10, .1, dict(rate=.75, verb=.35)], [E + .92, 'own/glint', -10, .35, dict(rate=.85)], [E + 1.0, 'heal/glow', -17, 0, dict(rate=.8)])
CUES = [[float(c[0]), c[1], float(c[2]), float(c[3]), c[4]] for c in CUES if c[0] >= 0]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact', 'rumble', 'heavy_drop')): c[4].setdefault('hp', 42)
