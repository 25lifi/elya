# m21: coffee hits the glass of a phone, hangs, a tumbler comes up and catches it; ice, milk; the page turns over tile by tile, roses push through and open; a colour, an order; both at once and elyaweb
import math
LUFS = -14.5; CEIL = .62; DUR = 15.4
T = dict(hit=.06, glass=1.28, ice=3.36, milk=4.18, askA=5.30, turn=5.86, grow=6.50, color=8.72, ask=10.10, order=10.34, back=11.72, all=12.35, pour=13.55, logo=12.75)
tap = lambda t, p, r=1.: [[t, 'typing_key/thock', -2, p, dict(rate=.74 * r)], [t + .003, 'tap/tone', -6, p, dict(rate=.95 * r)], [t + .004, 'kick/deep', -11, p, dict(cut=.25, fade=.15)], [t + .004, 'glass/tap', -12, p, dict(rate=.9 * r)]]
# the hit, then slow air
CUES = [[T['hit'], 'splash/big', 0, 0, dict(rate=.80, cut=1.4, fade=.6)], [T['hit'], 'splash/plunge', -2, .1, dict(rate=.72)], [T['hit'], 'cut_hit/punch', -2, 0, {}], [T['hit'], 'boom/heavy', -3, 0, dict(cut=1.5, fade=1.1)], [T['hit'], 'glass/knock', -8, 0, dict(cut=.3, fade=.2, rate=.7)], [.0, 'water/pour', -7, 0, dict(at='start', cut=1.6, fade=.3, rate=.82)], [.10, 'keyboard/mechanical', -13, -.3, dict(rate=.7)]]
for i in range(9): CUES.append([.14 + .055 * i, ('tick/glass', 'tick/wood', 'typing_key/thock')[i % 3], -13 - .8 * i, (-.6, .5, -.3, .7, -.5, .3, -.7, .6, 0)[i], dict(rate=.72 + .05 * (i * 5 % 7))])
for i, (t, n) in enumerate(((.42, 'drip/bubble'), (.56, 'drip/drop'), (.70, 'drip/bloop'), (.84, 'drip/plink'), (1.00, 'drip/drop'), (1.14, 'drip/tiny'))): CUES.append([t, n, -12, (-.6, .5, -.3, .7, -.5, .2)[i], dict(rate=.62 + .05 * i, verb=.3)])
# the tumbler comes up through the page and takes it all
CUES += [[T['glass'] + .10, 'own/m11glass', -14, 0, dict(at='start', cut=.7, fade=.3)], [T['glass'] + .06, 'whoosh/heavy', -9, 0, dict(at='peak', rate=.9)], [T['glass'] + .36, 'glass/set', -2, 0, dict(rate=.9)], [T['glass'] + .36, 'boom/short', -9, 0, {}], [1.60, 'splash/small', -5, 0, dict(rate=.8)], [1.62, 'drink/pour', -4, 0, dict(at='start', cut=1.62, fade=.25, rate=.92)], [2.0, 'water/pour', -11, 0, dict(at='start', cut=1.1, fade=.2, rate=1.05)]]
CUES += [[1.95 + .08 * i + .16, 'knock/plastic', -13, .4 - .4 * i, dict(rate=.9 + .07 * i)] for i in range(3)] + [[2.38, 'knock/plastic', -12, 0, dict(rate=.72)], [3.20, 'drip/drop', -9, 0, {}], [3.18, 'whoosh/soft', -12, 0, dict(at='peak')]]
# ice
CUES += tap(T['ice'], .35)
for i, d in enumerate((0, .09, .19)): h = T['ice'] + .24 + d; CUES += [[h, 'ice/cubes', (-2, -5, -3)[i], (-.1, .12, .0)[i], dict(rate=(1, 1.16, .92)[i])], [h, 'splash/small', -7 - i, 0, dict(rate=.95 + .08 * i, cut=.4, fade=.2)]]
CUES += [[T['ice'] + .62, 'ice/cubes', -12, .05, dict(rate=.9)]]
# milk
CUES += tap(T['milk'], 0, 1.05) + [[T['milk'] + .20, 'drip/bloop', -9, 0, dict(rate=.8)], [T['milk'] + .24, 'water/pour', -5, 0, dict(at='start', cut=.80, fade=.2, rate=.86, lp=5200)], [T['milk'] + .30, 'underwater/deep', -17, 0, dict(at='start', cut=1.1, fade=.4)], [T['milk'] + .92, 'drip/drop', -10, .05, {}], [4.95, 'ice/cubes', -14, -.05, dict(rate=1.05)]]
# made; everything sinks and the page turns over
CUES += tap(T['askA'], .05, .92) + [[T['askA'] + .06, 'success/fifth', -12, 0, {}], [5.62, 'water/plop', -7, 0, dict(rate=.62, cut=.5, fade=.3)], [5.70, 'whoosh/low', -7, 0, dict(at='peak', rate=.9)], [T['turn'] + .12, 'cards/shuffle', -9, 0, dict(at='start', rate=.86, cut=.9, fade=.35)], [T['turn'] + .30, 'whoosh/airy', -8, 0, dict(at='peak', rate=.85)]]
for i in range(16): CUES.append([T['turn'] + .06 + .048 * i, ('paper/card', 'tick/wood', 'typing_key/thock', 'tick/glass')[i % 4], -8 - (i * 5 % 4), (-.5, .4, -.2, .6, 0, -.4, .3)[i % 7], dict(rate=.80 + .025 * i + .06 * (i % 3))])
for i in range(12): CUES.append([T['turn'] + .46 + .055 * i, ('tock/wood', 'typing_key/thock', 'tick/glass')[i % 3], -11 - (i * 3 % 4), (.5, -.4, .2, -.6, 0, .4)[i % 6], dict(rate=.9 + .03 * i)])
# roses
CUES += [[T['grow'] + .06, 'pop/mouth', -5, 0, dict(rate=.72)], [T['grow'] + .04, 'kick/deep', -9, 0, dict(cut=.3, fade=.2)], [T['grow'] + .12, 'step/leaves', -6, 0, dict(at='start', rate=.75, cut=.7, fade=.3)], [T['grow'] + .30, 'cloth/rustle', -4, 0, dict(at='start', rate=.72)], [T['grow'] + .56, 'whoosh/cloth', -7, 0, dict(at='peak', rate=.7)], [T['grow'] + .75, 'cloth/flag', -12, .1, dict(at='start', rate=.7, cut=.8, fade=.4)], [6.86, 'whoosh/deep', -9, 0, dict(at='peak', rate=.95)]]
for i, d in enumerate((.07, .10, .12, .15, .16, .20, .22, .20, .22, .26, .24)): x = (-.5, .5, -.6, .6, 0, -.2, .25, -.7, .7, -.6, .6)[i]; t = T['grow'] + d * 2.6 + .06; CUES += [[t, 'pop/pluck' if i % 3 == 0 else 'pop/soft', -8 - i % 2 * 2, x, dict(rate=.80 + .05 * (i * 4 % 9))], [t + .10, 'step/leaves', -14, x, dict(at='start', rate=1 + .1 * (i % 3), cut=.35, fade=.2)]]
CUES += [[7.55, 'own/shimmer', -16, 0, {}], [8.44, 'whoosh/airy', -10, 0, dict(at='peak', rate=.95)]]
# the colour runs through page and petals
CUES += tap(T['color'], 0, 1.08) + [[T['color'] + .24, 'whoosh/cloth', -7, 0, dict(at='peak', rate=.8)], [T['color'] + .26, 'whoosh/airy', -8, .3, dict(at='peak', pan2=-.4)], [T['color'] + .12, 'gem/sparkle', -15, 0, {}], [T['color'] + .24, 'own/shimmer', -13, -.2, {}]] + [[T['color'] + .10 + i * .075, 'pop/soft', -12, (-.6, .5, -.3, .6, -.1, .3, -.5, .5)[i], dict(rate=.9 + .08 * i)] for i in range(8)]
# asked for, and it arrives
CUES += [[9.92, 'whoosh/soft', -10, 0, dict(at='peak')]] + tap(T['ask'], 0, .90) + [[T['ask'] + .03, 'bass_drum/orchestral', -12, 0, dict(cut=.9, fade=.6)], [T['order'] + .02, 'whoosh/soft', -8, 0, dict(at='peak', rate=.85)], [T['order'] + .06, 'cloth/rustle', -9, 0, dict(at='start', rate=.95)], [T['order'] + .10, 'phone/vibrate', -9, 0, dict(at='start', cut=.45, fade=.1)], [T['order'] + .26, 'notify/single', -6, 0, {}], [T['order'] + .30, 'tick/glass', -12, 0, dict(rate=.7)]]
for i, t in enumerate((10.62, 10.86, 11.05, 11.31)): CUES.append([t, 'flick/paper' if i % 2 else 'page/turn', -19, (-.6, .5, -.3, .6)[i], dict(rate=1.1 + .07 * i, cut=.3, fade=.2, lp=7000)])
# both at once
CUES += [[T['back'] + .02, 'whoosh/deep', -6, 0, dict(at='peak', rate=.8)], [T['back'] + .10, 'cards/shuffle', -10, 0, dict(at='start', rate=.9, cut=.9, fade=.3)]] + [[T['back'] + .06 + .042 * i, ('paper/card', 'tick/wood', 'typing_key/thock', 'tick/glass')[i % 4], -10 - (i * 5 % 4), (-.5, .4, -.2, .6, 0, -.4, .3)[i % 7], dict(rate=1.05 - .018 * i + .06 * (i % 3))] for i in range(16)]
CUES += [[T['all'], 'riser/snatch', -10, 0, dict(at='end')], [T['all'] + .06, 'cut_hit/punch', -3, 0, {}], [T['all'] + .06, 'boom/heavy', -3, 0, dict(cut=1.7, fade=1.2)], [T['all'] + .10, 'party_popper/pop', -7, 0, dict(rate=.7)], [T['all'] + .12, 'wings/flap', -7, -.2, dict(at='start', rate=.8, cut=.9, fade=.5, pan2=.2)], [T['all'] + .44, 'glass/set', -5, 0, dict(rate=.86)], [T['all'] + .46, 'ice/cubes', -8, 0, {}]]
CUES += [[T['logo'] + .20, 'whoosh_big/swell', -9, 0, dict(at='peak')], [T['logo'] + .34, 'heavy_drop/floor', -9, 0, dict(cut=.8, fade=.5)], [T['logo'] + .38, 'own/glint', -9, -.1, {}], [T['logo'] + .40, 'own/shimmer', -14, .1, {}]]
# and the coffee comes again
CUES += [[T['pour'] + .30, 'whoosh/pass', -13, 0, dict(at='peak', cut=.5, fade=.2)], [T['pour'] + .36, 'splash/small', -4, 0, dict(rate=.85)], [T['pour'] + .36, 'splash/plunge', -9, 0, dict(rate=.9)], [T['pour'] + .38, 'drink/pour', -6, 0, dict(at='start', cut=1.45, fade=.12, rate=.95)], [T['pour'] + .5, 'ice/cubes', -8, .05, dict(rate=1.05)], [T['pour'] + .55, 'success/fifth', -13, 0, {}]]
for i, t in enumerate((13.3, 13.7, 14.2, 14.6, 15.0)): CUES.append([t, 'flick/paper' if i % 2 else 'page/turn', -20, (-.6, .5, -.3, .6, -.1)[i], dict(rate=1.1 + .07 * i, cut=.3, fade=.2, lp=7000)])
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact', 'heavy_drop')): c[4].setdefault('hp', 42)
