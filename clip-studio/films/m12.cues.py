# «رايق»: coffee hits a screen that turns out to be a surface, fills a cup inside; ice, milk, foam at a touch; the cup breaks the surface in slow air and lands on wood; cocoa, three beans
LUFS = -14.5; CEIL = .62; DUR = 13.9
T = dict(hit=.30, stop=1.86, ice=2.50, milk=3.54, foam=4.76, go=5.62, brk=6.36, real=7.52, land=7.90, over=9.75, dust=10.70, logo=11.15); H = [T['ice'] + .36 + d for d in (0, .09, .21, .33, .46)]
# the pour comes down and hits
CUES = [[T['hit'], 'whoosh_fast/heavy', -5, 0, dict(at='end', cut=.30, fade=.02)], [0, 'water/pour', -4, 0, dict(at='start', cut=.34, fade=.05, rate=.8)]]
CUES += [[T['hit'], 'splash/big', -1, 0, dict(rate=.82, cut=1.3, fade=.6)], [T['hit'], 'splash/plunge', -2, .1, dict(rate=.8)], [T['hit'], 'cut_hit/punch', -3, 0, {}], [T['hit'], 'boom/heavy', -3, 0, dict(cut=1.5, fade=1.1)], [T['hit'], 'glass/knock', -11, 0, dict(cut=.3, fade=.2, rate=.7)], [T['hit'] + .06, 'whoosh/long', -14, -.2, dict(at='start', rate=.62, cut=.9, fade=.3, pan2=.3)]]
for i, (t, n) in enumerate(((.62, 'drip/bubble'), (.74, 'drip/drop'), (.90, 'drip/bloop'), (1.02, 'drip/plink'), (1.16, 'drip/drop'), (1.30, 'drip/tiny'))): CUES += [[t, n, -13, (-.6, .5, -.3, .7, -.5, .2)[i], dict(rate=.75 + .06 * i)]]
CUES += [[.44, 'drink/pour', -5, 0, dict(at='start', cut=1.62, fade=.25, rate=.92)], [.95, 'water/pour', -9, 0, dict(at='start', cut=1.10, fade=.2, rate=1.05)], [1.62, 'whoosh/soft', -12, 0, dict(at='peak')], [1.70, 'whoosh/airy', -14, .1, dict(at='peak')], [2.12, 'drip/drop', -8, 0, {}], [2.27, 'drip/plink', -11, .1, {}]]
tap = lambda t, p, r=1: [[t, 'click/mouse', -2, p, dict(rate=r)], [t + .004, 'glass/tap', -9, p, dict(rate=.9 * r)], [t + .004, 'kick/deep', -13, p, dict(cut=.25, fade=.15)], [t + .02, 'drip/bubble', -13, p, dict(rate=.8 * r)]]
# ice
CUES += tap(T['ice'], .35); CUES += [[H[0] - .10, 'whoosh/pass', -17, .1, dict(at='peak', cut=.5, fade=.2)]]
for i, h in enumerate(H): CUES += [[h - .10, 'drip/bloop', -9 - i % 2 * 2, .15 - .08 * i, dict(rate=.9 + .07 * i)], [h, 'ice/cubes', (-2, -8, -3, -8, -2)[i], (.1, -.1, .05, .15, -.05)[i], dict(rate=(1, 1.18, .93, 1.1, .88)[i])], [h, 'splash/small', -7 - i, 0, dict(rate=.95 + .08 * i, cut=.4, fade=.2)], [h, 'boom/short', -16, 0, {}]]
# milk
CUES += [[3.62, 'whoosh/heavy', -13, 0, dict(at='peak')]] + tap(T['milk'], 0, 1.05) + [[T['milk'] + .17, 'drip/bloop', -10, 0, dict(rate=.8)], [T['milk'] + .24, 'water/pour', -5, 0, dict(at='start', cut=1.12, fade=.2, rate=.86, lp=5200)], [T['milk'] + .30, 'underwater/deep', -17, 0, dict(at='start', cut=1.3, fade=.5)], [T['milk'] + .75, 'own/shimmer', -21, .2, {}], [T['milk'] + 1.38, 'drip/drop', -11, .05, {}]]
# foam
CUES += tap(T['foam'], -.35, 1.1) + [[T['foam'] + .17, 'water/plop', -8, 0, dict(rate=.9, cut=.5, fade=.3)], [T['foam'] + .22, 'spray_can/spray', -17, 0, dict(at='start', cut=.42, fade=.15, rate=.7, lp=3800)], [T['foam'] + .32, 'bag/drop', -13, 0, dict(rate=1.2)], [T['foam'] + .56, 'pop/bubble', -10, 0, dict(rate=.8)]]
# ready: the surface stretches, gives, and time almost stops
CUES += tap(T['go'], .1, .92) + [[T['go'] + .06, 'success/fifth', -13, .1, {}], [T['brk'], 'riser/snatch', -7, 0, dict(at='end')], [T['brk'], 'cymbal/reverse', -17, 0, dict(at='end', cut=.6, fade=.02)], [6.16, 'water/plop', -10, 0, dict(rate=.6, cut=.5, fade=.3)]]
CUES += [[T['brk'], 'splash/big', 0, -.1, dict(rate=.70, verb=.25)], [T['brk'], 'splash/plunge', -2, .2, dict(rate=.62, verb=.25)], [T['brk'], 'cut_hit/punch', -2, 0, {}], [T['brk'], 'impact/slam', -6, 0, dict(rate=.7)], [T['brk'], 'boom/heavy', -2, 0, dict(cut=1.9, fade=1.4)], [T['brk'] + .10, 'whoosh/long', -11, -.3, dict(at='start', rate=.62, pan2=.4, cut=1.2, fade=.3)], [T['brk'] + .06, 'underwater/deep', -12, 0, dict(at='start', cut=1.15, fade=.3, lp=1400)], [T['brk'] + .16, 'own/hum', -19, 0, dict(at='start', rate=.62, cut=1.0, fade=.4)]]
for i, (t, n) in enumerate(((6.62, 'drip/bloop'), (6.78, 'drip/drop'), (6.93, 'drip/plink'), (7.10, 'drip/bubble'), (7.24, 'drip/bloop'))): CUES += [[t, n, -11, (-.6, .6, -.2, .4, -.5)[i], dict(rate=.60 + .05 * i, verb=.35)]]
CUES += [[T['real'] + .02, 'riser/rush', -9, 0, dict(at='end', cut=.45, fade=.02)], [T['land'] - .10, 'whoosh/heavy', -7, .2, dict(at='peak', pan2=0)]]
# on the table
CUES += [[T['land'], 'glass/set', 1, 0, dict(rate=.86)], [T['land'], 'land/wood', -3, 0, {}], [T['land'], 'boom/short', -3, 0, {}], [T['land'], 'dumbbell/place', -13, 0, dict(cut=.35, fade=.2)], [T['land'] + .05, 'ice/cubes', -5, .05, dict(rate=.95)], [T['land'] + .20, 'ice/cubes', -13, -.05, dict(rate=1.15)], [T['land'] + .10, 'water/plop', -9, 0, dict(rate=1.1, cut=.6, fade=.4)], [T['land'] + .02, 'splash/small', -9, 0, dict(rate=1.2)], [T['land'] + .52, 'drip/tiny', -13, -.4, {}], [T['land'] + .62, 'drip/plink', -14, .4, {}], [T['land'] + .70, 'drip/drop', -15, -.2, {}]]
CUES += [[8.30, 'own/glint', -16, .2, {}], [8.95, 'ice/crack', -8, 0, dict(cut=.45, fade=.25, rate=1.3)], [8.62, 'ice/cubes', -13, -.1, dict(rate=1.1)], [9.36, 'ice/cubes', -11, .1, dict(rate=.9)], [9.20, 'own/shimmer', -18, .1, {}], [8.40, 'underwater/deep', -20, 0, dict(at='start', cut=1.7, fade=.6)], [9.62, 'drip/plink', -13, .3, {}]]
# up and over, cocoa, the name
CUES += [[10.20, 'whoosh_big/swell', -8, -.2, dict(at='peak', pan2=.2)], [10.24, 'whoosh/heavy', -10, .1, dict(at='peak')]]
for i in range(6): CUES += [[10.60 + i * .125, 'shaker/tick', -12 - (i % 2) * 3, .35 - .13 * i, dict(rate=.85 + .05 * (i % 3), lp=8000)]]
CUES += [[10.98, 'whoosh/sweep', -11, .3, dict(at='peak', pan2=-.3)], [11.12, 'own/shimmer', -14, 0, {}], [11.38, 'own/glint', -10, -.1, {}], [11.38, 'own/swell', -13, 0, dict(at='start')], [11.62, 'cut_hit/sub', -9, 0, {}], [11.62, 'bass_drum/orchestral', -8, 0, dict(cut=1.5, fade=1.2)]]
for t, r, d in ((12.20, 1.35, 0), (12.42, 1.55, -1), (12.62, 1.2, 0)): CUES += [[t - .06, 'whoosh/soft', -19, 0, dict(at='peak', rate=1.3)], [t, 'apple/drop', -1 + d, 0, dict(rate=r)], [t, 'knock/hollow', -9 + d, 0, dict(rate=1.3 * r, cut=.2, fade=.1)], [t, 'boom/short', -13, 0, {}]]
CUES += [[12.62, 'success/fifth', -13, 0, {}], [12.86, 'own/shimmer', -19, .1, {}]]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact')): c[4].setdefault('hp', 42)
