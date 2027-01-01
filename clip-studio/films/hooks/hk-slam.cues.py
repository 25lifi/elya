# «قفله»: one slam, two seconds of nothing, a heart inside a shut laptop, and everything bursts out. Real effects, no music
DUR = 6.4; LUFS = -16; CEIL = .62; CUES = []; PACK = []; L, G, F = 'c/lolli/', 'c/gift/', dict
def add(*c): CUES.extend(c)
def pack(*c): PACK.extend(c)
def hit(t, g=0., r=1.): add([t, 'impact/deep', -4 + g, 0, F(at='start', cut=1.1, fade=.8, rate=r)], [t, 'kick/punch', -6 + g, 0, F(rate=r)], [t + .01, 'cut_hit/sub', -9 + g, 0, F(at='start', cut=.9, fade=.6)])
add([.0, 'typing_key/thock', -10, .1, F()], [.38, 'swish/fast', -5, 0, F(at='peak', rate=.9)], [.44, 'car_trunk/slam', 0, 0, F(rate=1.1)], [.44, 'book/shut', -3, 0, F()], [.445, 'hit/wood', -4, 0, F(rate=.8)], [.56, 'plate/ceramic', -17, .5, F(rate=.7)], [.58, 'lock/latch', -11, 0, F()]); hit(.44, 2., .92); pack([.44, L + '01-impacts/impact-03-big-sub-reverb', -11, 0, F(at='start', cut=1.5, fade=1.0)])
# the heart: two beats, and the lid jumps with each
for t, d, g in ((2.05, .13, -4.), (2.55, .14, -2.), (3.0, .15, 0.), (3.35, .15, 1.5)):
    for u, k in ((t, 0.), (t + d, -3.)): add([u, 'kick/deep', -3 + g + k, 0, F(cut=.3, fade=.2, rate=.8)], [u, 'underwater/deep', -12 + g + k, 0, F(at='start', cut=.25, fade=.15, rate=1.1)], [u + .06, 'lock/latch', -12 + g + k, .1, F(rate=.85)], [u + .07, 'knock/hollow', -11 + g + k, -.1, F(rate=.7)])
pack([3.74, G + 'cinematic-risers/riser-083', -8, 0, F(at='peak', cut=3.3, fade=.05)])
add([2.6, 'rumble/quake', -14, 0, F(at='start', cut=1.14, fade=.05, rate=1.3)], [3.74, 'impact/suck', -7, 0, F(at='end', cut=.4)])
for i in range(9): add([3.02 + .08 * i, 'chain/rattle', -25 + i, .1 - .02 * i, F(at='start', cut=.07, fade=.03, rate=.7, lp=3000)])
# out
b = 3.75; hit(b, 2., .9); pack([b, G + 'cinematic-hits/hit-062', -7, 0, F(at='start', cut=2.2, fade=1.2)], [b + .25, L + '02-whooshes/whoosh-09-air-soft-medium-l-r', -7, 0, F(at='peak', rate=.8)], [b + .30, L + '10-rainbow/rainbow-06-glass-bloom', -15, 0, F(at='start', cut=2.3, fade=1.3)])
add([b, 'car_trunk/slam', -7, 0, F(rate=1.5)], [b + .18, 'whoosh/heavy', -3, 0, F(at='peak', rate=.7)], [b + .35, 'cloth/flag', -6, -.3, F(rate=.9, pan2=.3)], [b + .62, 'whoosh/heavy', -7, .3, F(at='peak', rate=.55, pan2=-.3)], [b + .95, 'cloth/flag', -9, .3, F(rate=1.15, pan2=-.2)])
for i, (t, p) in enumerate(((.42, -.5), (.58, .4), (.80, -.2), (1.02, .55), (1.26, -.45), (1.52, .2), (1.80, -.3), (2.10, .4))): add([b + t, 'flick/paper' if i % 2 else 'paper/page', -13 - i * .6, p, F(rate=1.15 + .05 * i, cut=.45, fade=.2)])
add([0, 'room_tone/quiet', -23, 0, F(at='start', cut=6.4, fade=.6)])
