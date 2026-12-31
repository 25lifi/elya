# «هَشّ»: a dull page, thick caramel down the glass, a pour, three nuts, and the cake opens layer by layer
LUFS = -14.5; CEIL = .62; DUR = 7.6; CUES = []; OLD, CURT, COVER, CLEAR, LAND, STOP, NUTS, OPEN, OPENED, LAB = 0, 1.05, 1.78, 2.48, 2.46, 4.10, 4.36, 5.05, 6.0, 5.72
def add(*c): CUES.extend(c)
def hit(t, g=0., r=1.): add([t, 'impact/deep', -3 + g, 0, dict(at='start', cut=1.1, fade=.8, rate=r)], [t, 'kick/punch', -5 + g, 0, dict(rate=r)], [t + .01, 'cut_hit/sub', -8 + g, 0, dict(at='start', cut=.9, fade=.6)])
# the dull page: a mouse wheel, nothing else
add([.03, 'typing_key/thock', -7, 0, dict(rate=.9)], [.0, 'whoosh/soft', -14, -.3, dict(at='peak', rate=.7, pan2=.4)])
for k in range(6): add([.22 + .10 * k, 'typing_key/crisp', -14, .1, dict(rate=1.25, cut=.08, fade=.04)])
# the caramel
add([CURT, 'impact/suck', -10, 0, dict(at='end', cut=.35)], [CURT + .02, 'splash/plunge', -3, 0, dict(rate=.58, lp=4200)], [CURT + .04, 'drink/pour', -7, -.4, dict(at='start', cut=1.5, fade=.5, rate=.55, lp=2400, pan2=.4)], [CURT + .10, 'underwater/deep', -11, 0, dict(at='start', cut=1.5, fade=.6, lp=900)], [CURT + .30, 'whoosh/heavy', -8, .3, dict(at='peak', rate=.75, pan2=-.3)])
for k, (d, r) in enumerate(((.12, .62), (.27, .55), (.40, .70), (.52, .58))): add([CURT + d, 'drip/bloop', -12, (-.6, .5, -.2, .7)[k], dict(rate=r)])
hit(COVER, 1., .95); add([CLEAR - .22, 'whoosh/sweep', -6, 0, dict(at='peak', rate=.8)], [CLEAR - .05, 'splash/small', -9, .2, dict(rate=.6, lp=5000)])
# the pour on the cake
add([LAND, 'splash/small', -5, 0, dict(rate=.52, lp=3600)], [LAND, 'kick/deep', -8, 0, dict(cut=.3, fade=.2)], [LAND + .02, 'drink/pour', -6, 0, dict(at='start', cut=STOP - LAND + .1, fade=.35, rate=.62, lp=2800)], [LAND + .4, 'drip/bubble', -14, -.3, dict(rate=.7)], [LAND + .95, 'drip/bloop', -15, .3, dict(rate=.6)], [2.95, 'typing_key/thock', -9, -.4, dict(rate=1.1)], [STOP + .22, 'drip/plink', -11, 0, dict(rate=.75, verb=.15)])
# the nuts land, one after another
for k in range(3): add([NUTS + .30 + .10 * k, 'knock/hollow', -5 - k, (.15, -.2, .1)[k], dict(rate=1.15 + .12 * k)], [NUTS + .30 + .10 * k, 'drip/bloop', -13, 0, dict(rate=.8 + .1 * k)])
# it opens
add([OPEN + .03, 'cymbal/reverse', -13, 0, dict(at='end', cut=.35)], [OPEN + .03, 'impact/suck', -9, 0, dict(at='end', cut=.3)]); hit(OPEN + .06, 1.5, 1.); add([OPEN + .22, 'whoosh/heavy', -4, -.3, dict(at='peak', rate=.9, pan2=.3)], [OPEN + .42, 'whoosh/spin', -9, .4, dict(at='peak', rate=.9, pan2=-.4)])
for k in range(6): add([OPEN + .14 + .055 * k, 'swish/soft', -8, (-.5, .5)[k % 2], dict(rate=.8 + .08 * k)], [OPEN + .18 + .055 * k, 'knock/plastic', -13, (-.3, .3)[k % 2], dict(rate=.75 + .07 * k)])
add([OPENED - .25, 'heal/glow', -19, 0, dict(rate=.8)])
for k in range(5): add([LAB + .11 * k, 'typing_key/crisp', -7, (.5, -.5, .5, -.5, .5)[k], dict(rate=1.0 + .05 * k)], [LAB + .11 * k, 'glass/tap', -15, (.5, -.5, .5, -.5, .5)[k], dict(rate=1.0 + .1 * k, verb=.2)])
add([7.2, 'whoosh/low', -13, 0, dict(at='peak', rate=.8)])
