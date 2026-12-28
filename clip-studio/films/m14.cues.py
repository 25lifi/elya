# «كِسرة»: a phone snaps like chocolate and caramel pulls; it claps shut; each filling cracks the bar in the page; a name is written; thick chocolate runs over the glass, the bar leaves it in slow air; one last snap under the maker's name
LUFS = -14.5; CEIL = .62; DUR = 13.2
T = dict(snap=.05, shut=1.80, c1=2.55, c2=3.45, c3=4.35, name=4.74, go=5.62, pour=5.70, out=6.42, slow=7.36, real=7.70, hover=8.05, logo=9.25, crack=9.88, say=10.80)
def snap(t, g=0, r=1, big=False):
    o = [[t, 'twigs/snap', -1 + g, 0, dict(rate=.92 * r, cut=.40, fade=.2)], [t, 'slapstick/crack', -6 + g, 0, dict(rate=.80 * r)], [t + .004, 'knuckles/crack', -8 + g, .1, dict(rate=.8 * r, cut=.35, fade=.2)], [t, 'apple/bite', -9 + g, -.1, dict(rate=.75 * r, cut=.4, fade=.2)]]
    if big: o += [[t, 'break/rock', -7 + g, 0, dict(rate=1.15, cut=.7, fade=.45)], [t, 'cut_hit/punch', -3 + g, 0, {}], [t, 'boom/heavy', -5 + g, 0, dict(cut=1.2, fade=.9)], [t + .06, 'step/pebbles', -13 + g, .2, dict(at='start', rate=1.2, cut=.55, fade=.35)]]
    return o
def goo(t, g=0, r=1, d=.6): return [[t, 'step/mud', -4 + g, 0, dict(at='start', rate=.62 * r, cut=d, fade=d * .5)], [t + .05, 'tape/peel', -17 + g, .1, dict(at='start', rate=.55 * r, cut=d * 1.2, fade=d * .5, lp=2600)]]
CUES = snap(T['snap'], 1, .95, True) + [[.0, 'break/glass', -15, 0, dict(at='start', rate=1.1, cut=.5, fade=.3)]] + goo(.13, 1, 1, .8) + [[.40, 'step/mud', -9, -.2, dict(at='start', rate=.45, cut=.8, fade=.4)], [.72, 'tape/roll', -23, .1, dict(at='start', rate=.42, cut=.9, fade=.4, lp=2000)], [.18, 'whoosh/long', -14, 0, dict(at='start', rate=.8, cut=.9, fade=.4)], [.90, 'step/mud', -12, .2, dict(at='start', rate=.55, cut=.6, fade=.3)]]
for i, t in enumerate((.46, .62, .81, .98, 1.17, 1.33)): CUES += [[t, ('pop/soft', 'drip/tiny', 'pop/bubble')[i % 3], -15 - i % 2 * 3, (-.4, .3, -.1, .5, -.3, .2)[i], dict(rate=.75 + .07 * i)]]
# shut
CUES += [[T['shut'], 'riser/snatch', -12, 0, dict(at='end', cut=.3, fade=.02)], [T['shut'] - .06, 'step/mud', -8, 0, dict(rate=1.2)], [T['shut'], 'lock/latch', -3, 0, {}], [T['shut'], 'cut_hit/punch', -4, 0, {}], [T['shut'], 'land/wood', -7, 0, {}], [T['shut'] + .10, 'whoosh_big/swell', -10, 0, dict(at='peak')], [T['shut'] + .14, 'coins/handful', -24, .2, dict(at='start', rate=.5, cut=.5, fade=.3, lp=2500)], [T['shut'] + .10, 'step/pebbles', -13, -.2, dict(at='start', cut=.4, fade=.2)]]
tap = lambda t, p=0, r=1: [[t, 'ui_pop/boop', -7, p, dict(rate=r)], [t, 'click/soft', -8, p, {}], [t + .004, 'kick/deep', -14, p, dict(cut=.25, fade=.15)]]
# raspberry
CUES += tap(T['c1']) + snap(T['c1'] + .10, -4, 1.12) + goo(T['c1'] + .15, -5, 1.25, .5) + [[T['c1'] + .30, 'whoosh/airy', -7, -.3, dict(at='peak', pan2=.4)], [T['c1'] + .22, 'cut_hit/sub', -11, 0, {}]]
for i in range(7): CUES += [[T['c1'] + .24 + i * .05, 'pop/pluck' if i % 2 else 'pop/soft', -12, (-.6, .5, -.3, .6, -.1, .3, -.5)[i], dict(rate=.95 + .06 * i)]]
# pistachio: shells rattle
CUES += tap(T['c2'], -.1, 1.06) + [[T['c2'] + .12, 'lock/latch', -11, 0, dict(rate=1.2)]] + snap(T['c2'] + .20, -3, 1.05) + goo(T['c2'] + .25, -5, 1.1, .5) + [[T['c2'] + .32, 'whoosh/airy', -7, .3, dict(at='peak', pan2=-.4, rate=1.1)], [T['c2'] + .26, 'step/pebbles', -7, .2, dict(at='start', rate=1.35, cut=.6, fade=.3)], [T['c2'] + .30, 'step/gravel', -9, -.3, dict(at='start', rate=1.5)]]
for i in range(8): CUES += [[T['c2'] + .28 + i * .055, 'tock/wood', -15 - i % 2 * 2, (.5, -.6, .3, -.3, .6, -.1, .4, -.5)[i], dict(rate=1.7 + .14 * (i % 4))]]
# the name: a turn, four letters
CUES += [[T['c3'] + .14, 'lock/latch', -9, 0, {}], [T['c3'] + .33, 'whoosh/soft', -7, -.2, dict(at='peak', pan2=.2)]] + tap(T['name'] - .22, 0, .95)
for i in range(4): CUES += [[T['name'] + .14 * i, 'typing_key/thock', -6, .1 - .06 * i, dict(rate=1 + .04 * i)], [T['name'] + .14 * i + .01, 'stamp/press', -12, 0, dict(rate=1.25 + .06 * i, cut=.2, fade=.1)]]
CUES += [[T['name'] + .56, 'own/glint', -13, .1, {}]]
# sent: the chocolate runs, thick
CUES += tap(T['go'], 0, .88) + [[T['go'] + .05, 'success/fifth', -15, 0, {}], [T['pour'] - .02, 'step/mud', -4, 0, dict(at='start', rate=.55, cut=.8, fade=.3)], [T['pour'], 'drink/pour', -13, 0, dict(at='start', rate=.42, cut=.95, fade=.25, lp=900)], [T['pour'] + .12, 'bubble/rise', -9, -.2, dict(at='start', rate=.5)], [T['pour'] + .34, 'step/mud', -7, .2, dict(at='start', rate=.7, cut=.5, fade=.2)], [T['out'] + .05, 'riser/snatch', -9, 0, dict(at='end')], [T['out'] - .1, 'whoosh/heavy', -13, 0, dict(at='peak', rate=.8)]]
# it leaves the chocolate; time almost stops
o = T['out'] + .06
CUES += [[o, 'cut_hit/punch', -1, 0, {}], [o, 'boom/heavy', -1, 0, dict(cut=1.6, fade=1.1)], [o, 'impact/slam', -7, 0, dict(rate=.75)], [o, 'splash/plunge', -4, 0, dict(rate=.55, lp=3500, verb=.2)], [o + .02, 'step/mud', -1, 0, dict(at='start', rate=.5, cut=1.1, fade=.6, verb=.2)], [o + .10, 'underwater/deep', -12, 0, dict(at='start', cut=1.0, fade=.4, lp=1400)], [o + .10, 'whoosh/long', -12, -.3, dict(at='start', rate=.6, pan2=.4, cut=1.1, fade=.4)]]
for i, t in enumerate((6.72, 6.88, 7.02, 7.17, 7.31, 7.44)): CUES += [[t, 'drip/bloop' if i % 2 else 'pop/bubble', -11, (-.6, .5, -.2, .6, -.5, .2)[i], dict(rate=.52 + .05 * i, verb=.35)]]
CUES += [[7.05, 'tape/peel', -17, .1, dict(at='start', rate=.40, cut=.7, fade=.3, lp=1800)], [T['real'] + .02, 'riser/rush', -9, 0, dict(at='end', cut=.45, fade=.02)], [T['real'] + .10, 'whoosh/heavy', -5, -.3, dict(at='peak', pan2=.3)], [T['real'] + .26, 'whoosh/fast', -8, .3, dict(at='peak', rate=.8)], [T['real'] + .12, 'step/pebbles', -10, -.2, dict(at='start', rate=1.2, cut=.5, fade=.3)]]
CUES += [[T['hover'], 'boom/short', -4, 0, {}], [T['hover'], 'land/wood', -9, 0, {}], [T['hover'] + .04, 'own/shimmer', -15, .1, {}], [T['hover'] + .20, 'success/done', -13, 0, {}]]
for i, t in enumerate((8.4, 8.72, 9.0, 10.5, 11.2, 11.7, 12.3, 12.8)): CUES += [[t, 'tock/wood', -22, (-.7, .6, -.3, .7, -.6, .4, -.5, .6)[i], dict(rate=1.8 + .1 * (i % 3))]]
# gold is swept in, then the last snap
CUES += [[T['logo'] + .36, 'whoosh/sweep', -8, -.4, dict(at='peak', pan2=.4)], [T['logo'] + .30, 'own/glint', -9, .1, {}], [T['logo'] + .10, 'shine/air', -12, -.2, dict(at='start', rate=.8)], [T['crack'] + .01, 'riser/snatch', -11, 0, dict(at='end', cut=.35, fade=.02)]] + snap(T['crack'] + .03, 0, .9, True) + goo(T['crack'] + .09, 0, .95, .9) + [[T['crack'] + .5, 'step/mud', -11, .2, dict(at='start', rate=.45, cut=.8, fade=.5)], [T['crack'] + .04, 'bass_drum/orchestral', -7, 0, dict(cut=1.5, fade=1.2)]]
CUES += [[T['say'] + .12 * i + .06, 'tick/soft', -15, .2 - .1 * i, {}] for i in range(5)] + [[T['say'] + .54, 'success/fifth', -12, 0, {}], [T['say'] + .85, 'own/shimmer', -18, -.1, {}], [11.75, 'step/mud', -17, -.1, dict(at='start', rate=.42, cut=.9, fade=.5)]]
for i, t in enumerate((10.35, 10.62, 11.0, 11.45, 12.05)): CUES += [[t, 'pop/bubble', -17, (-.3, .3, 0, -.2, .2)[i], dict(rate=.7 + .06 * i)]]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact')): c[4].setdefault('hp', 42)
