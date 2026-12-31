# «ليش كل المواقع تتشابه؟»: a wall of columns clatters round, three times to the same dull thud; then a blast of seeds, silk through the air, a ring of water; all three again, fast; the name
import random
LUFS = -14.5; CEIL = .62; DUR = 14.3; R = random.Random(11); A, B, C, Q = 2.12, 5.0, 7.9, 10.55; E = Q + 1.20; CUES = []
TURNS = [(.10, 'row', .34), (.60, 'back', .34), (1.10, 'row', .34), (A, 'mid', .56), (B, 'row', .56), (C, 'back', .56), (Q, 'mid', .30), (Q + .36, 'row', .30), (Q + .72, 'mid', .30), (E, 'mid', .62)]
def clatter(t, how, d, g=0., r=1.):      # one knock for every column as it comes to rest, across the picture
    n = 12
    for i in range(n):
        q = i / (n - 1); m = abs(2 * q - 1); dl = {'row': q, 'back': 1 - q, 'mid': m}[how] * .30 * (d / .5 if d < .5 else 1); x = 1.5 * q - .75
        CUES.append([t + dl + d * .30, 'paper/card', -14 + g, x, dict(rate=(1.0 + .03 * i) * r, cut=.12, fade=.06)]); CUES.append([t + dl + d * .82, ('toggle/shutter_shut', 'knock/plastic', 'type/mechanical')[i % 3], -7 + g + R.uniform(-1.5, 1), x, dict(rate=(.72 + .02 * i) * r * R.uniform(.97, 1.03), verb=.15)])
def spin(t, d, r=1., g=0.): CUES.extend([[t + d * .5, 'whoosh_fast/tight', -9 + g, -.2, dict(at='peak', rate=r, pan2=.2)], [t + d * .5, 'whoosh/stick', -11 + g, .1, dict(at='peak', rate=.8 * r)]])
def hit(t, g=0., r=1.): CUES.extend([[t, 'impact/deep', -3 + g, 0, dict(at='start', cut=1.1, fade=.8, rate=r)], [t, 'kick/punch', -5 + g, 0, dict(rate=r)], [t + .01, 'cut_hit/sub', -8 + g, 0, dict(at='start', cut=.9, fade=.6)]])
# the same page, the same page, the same page
CUES += [[.0, 'whoosh_big/gust', -13, 0, dict(at='start', cut=.35, fade=.2, rate=1.3)]]
for k, (t, how, d) in enumerate(TURNS[:3]): clatter(t, how, d, -1 + k * .6, .94); spin(t, d + .1, .95 + .04 * k, -1); CUES += [[t + d + .14, 'knock/hollow', -2, 0, dict(rate=.62)], [t + d + .14, 'kick/deep', -8, 0, dict(cut=.35, fade=.2)], [t + d + .15, 'buzzer/deny', -21, 0, dict(cut=.22, fade=.08, rate=.7)]]
# something is about to happen
CUES += [[A - .02, 'cymbal/reverse', -11, 0, dict(at='end', cut=.75)], [A - .02, 'riser/dark', -13, 0, dict(at='end', cut=.7, rate=1.2)], [A - .01, 'impact/suck', -12, 0, dict(at='end', cut=.4)]] + [[1.62 + .04 * k, 'type/light', -20 + .8 * k, .2 * (-1) ** k, dict(rate=1.2 + .03 * k)] for k in range(12)]
# seeds
hit(A, 2.); clatter(A, 'mid', .56, 0, 1.0); spin(A, .78, .8); CUES += [[A, 'impact/blast', -10, 0, dict(at='start', cut=.6, fade=.4)], [A + .02, 'splash/small', -9, 0, dict(rate=.8)], [A + .04, 'coins/handful', -19, 0, dict(at='start', cut=.7, fade=.4, rate=.7)]]
for k in range(46): u = R.random() ** 1.7; CUES.append([A + .03 + 1.25 * u, ('pop/soft', 'bubblewrap/pop', 'drip/tiny', 'pop/bubble')[k % 4], -13 - 11 * u + R.uniform(-2, 1), R.uniform(-.9, .9), dict(rate=R.uniform(.8, 1.6), verb=.12)])
CUES += [[A + .30, 'whoosh/airy', -15, -.5, dict(at='peak', pan2=.5)], [A + 1.3, 'own/shimmer', -23, 0, {}]] + [[A + 1.5 + .23 * k, 'drip/tiny', -22, R.uniform(-.8, .8), dict(rate=R.uniform(.9, 1.4), verb=.3)] for k in range(6)]
# a tap on the page, twice: juice into the basket, the first step of a routine; and a name that tries on its letters
for t0, q in ((A + 1.45, 'success/click'), (C + 1.45, 'success/fifth')): CUES += [[t0 - .02, 'typing_key/thock', 0, 0, dict(rate=.8)], [t0, 'kick/deep', -9, 0, dict(cut=.3, fade=.2)], [t0 + .12, q, -8, .1, dict(rate=.95)]] + [[t0 + .05 + .035 * k, 'knock/hollow', -13 - k, (-1) ** k * .09 * k, dict(rate=.7 + .05 * k, verb=.2)] for k in range(9)]
CUES += [[A + .80 + .09 * i, 'pop/soft', -8, .3 - .2 * i, dict(rate=.9 + .12 * i)] for i in range(4)] + [[B + t0, 'success/shutter', -8, 0, dict(rate=r)] for t0, r in ((.98, 1.0), (1.26, 1.12))] + [[B + 1.54, 'success/done', -11, 0, dict(rate=.8)], [B + 1.54, 'kick/deep', -8, 0, dict(cut=.35, fade=.2)], [B + 1.56, 'own/glint', -13, .2, {}]]
# silk
CUES += [[B + .10, 'whoosh/heavy', -5, .5, dict(at='peak', rate=.9, pan2=-.4)]]; clatter(B, 'row', .56, 0, .96); spin(B, .78, .85); hit(B + .44, -5, 1.1)
CUES += [[B + .20, 'cloth/flag', -6, .6, dict(at='start', cut=.8, fade=.35, rate=.8, pan2=-.6)], [B + .46, 'whoosh/cloth', -5, -.5, dict(rate=.75)], [B + .92, 'swipe/velvet', -6, .5, dict(rate=.8, pan2=-.5)], [B + 1.42, 'whoosh/cloth', -10, .5, dict(rate=.65)], [B + 1.75, 'swipe/glide', -9, -.5, dict(rate=.75, pan2=.5)], [B + 2.25, 'cloth/rustle', -13, .2, dict(rate=.8)], [B + .62, 'own/glint', -17, .3, dict(rate=.9)], [B + .70, 'heal/glow', -22, 0, dict(rate=.75)]]
# water
CUES += [[C + .10, 'whoosh/heavy', -6, -.5, dict(at='peak', rate=1.0, pan2=.4)]]; clatter(C, 'back', .56, 0, 1.04); spin(C, .78, .9); hit(C + .14, -2., 1.); CUES += [[C + .12, 'splash/big', -5, 0, dict(at='start', cut=1.25, fade=.6)], [C + .16, 'splash/plunge', -4, -.3, dict(rate=.9)], [C + .30, 'splash/small', -8, .5, dict(rate=1.1)], [C + .55, 'bubble/rise', -12, -.4, {}], [C + .75, 'stream/trickle', -16, 0, dict(at='start', cut=1.9, fade=.7)], [C + 1.05, 'whoosh/soft', -14, -.5, dict(at='peak', rate=.7, pan2=.5)], [C + 1.9, 'whoosh/soft', -15, .5, dict(at='peak', rate=.75, pan2=-.5)]] + [[C + .45 + .20 * k + R.uniform(0, .1), ('drip/plink', 'water/drop', 'drip/bloop', 'drip/drop')[k % 4], -12 - .5 * k, R.uniform(-.8, .8), dict(rate=R.uniform(.85, 1.35), verb=.3)] for k in range(11)]
# all three again
for k, (t, how, d) in enumerate(TURNS[6:9]): clatter(t, how, d, .5, 1.0 + .06 * k); spin(t, d + .1, 1. + .08 * k); hit(t + d * .8, -4 + k, 1.12 + .08 * k)
CUES += [[Q + .28, 'splash/small', -12, 0, {}], [Q + .26, 'bubblewrap/pop', -8, -.3, {}], [Q + .32, 'pop/bubble', -8, .4, {}], [Q + .62, 'whoosh/cloth', -7, .2, dict(rate=.9)], [Q + .98, 'drip/plink', -7, 0, {}], [E, 'cymbal/reverse', -13, 0, dict(at='end', cut=.5, rate=1.2)]]
# the name
clatter(E, 'mid', .62, 0, .9); hit(E + .10, 0., .92); CUES += [[E + .12, 'whoosh/deep', -8, 0, dict(at='peak', rate=1.)]] + [[E + .44 + .035 * k, 'knock/hollow', -10 + .3 * k, -.4 + .11 * k, dict(rate=.80 + .04 * k)] for k in range(8)]; hit(E + .62, -3., .86)
CUES += [[E + .56, 'own/swell', -14, 0, dict(at='start')], [E + .80, 'own/glint', -10, .35, dict(rate=.85)], [E + .90, 'heal/glow', -17, 0, dict(rate=.8)]]
CUES = [[float(c[0]), c[1], float(c[2]), float(c[3]), c[4]] for c in CUES]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact', 'rumble', 'heavy_drop')): c[4].setdefault('hp', 42)
