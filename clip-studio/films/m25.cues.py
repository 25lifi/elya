# «هَشّ»: a dull page, thick caramel down the glass, a pour, three nuts, the cake opens layer by layer, one press, a phone buzzes on the wood. Air is left where the voice speaks
import json, os
T = json.load(open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'm25/media/t.json'))); LUFS = -16; CEIL = .62; DUR = 19.0; CUES = []; PACK = []
def add(*c): CUES.extend(c)
def pack(*c): PACK.extend(c)
def hit(t, g=0., r=1.): add([t, 'impact/deep', -4 + g, 0, dict(at='start', cut=1.1, fade=.8, rate=r)], [t, 'kick/punch', -6 + g, 0, dict(rate=r)], [t + .01, 'cut_hit/sub', -9 + g, 0, dict(at='start', cut=.9, fade=.6)])
L, F = 'c/lolli/', dict
# the dull page: a mouse wheel
add([.02, 'typing_key/thock', -8, 0, F(rate=.9)], [.0, 'whoosh/soft', -15, -.3, F(at='peak', rate=.7, pan2=.4)])
for k in range(7): add([.30 + .13 * k, 'typing_key/crisp', -17, .1, F(rate=1.25, cut=.08, fade=.04)])
# the caramel comes down
c = T['curt']; add([c, 'impact/suck', -12, 0, F(at='end', cut=.35)], [c + .05, 'splash/plunge', -4, 0, F(rate=.52, lp=3800)], [c + .06, 'drink/pour', -8, -.4, F(at='start', cut=2.1, fade=.6, rate=.50, lp=2200, pan2=.4)], [c + .10, 'underwater/deep', -12, 0, F(at='start', cut=2.0, fade=.7, lp=900)], [c + .45, 'whoosh/heavy', -11, .3, F(at='peak', rate=.65, pan2=-.3)])
for k, (d, r) in enumerate(((.18, .62), (.41, .55), (.62, .70), (.80, .58))): add([c + d, 'drip/bloop', -14, (-.6, .5, -.2, .7)[k], F(rate=r)])
hit(T['cover'] + .02, .5, .92); pack([T['cover'], L + '16-tactile/tactile-38-underwater-deep-press', -7, 0, F(at='onset')]); add([T['clear'] - .25, 'whoosh/sweep', -9, 0, F(at='peak', rate=.7)], [T['clear'] - .05, 'splash/small', -11, .2, F(rate=.6, lp=5000)])
pack([T['clear'] + .15, L + '02-whooshes/whoosh-09-air-soft-medium-l-r', -13, 0, F(at='peak')], [T['clear'] + .60, L + '16-tactile/tactile-08-swish-tap', -14, -.4, F()])
# the pour
l = T['land']; add([l, 'splash/small', -7, 0, F(rate=.52, lp=3600)], [l, 'kick/deep', -9, 0, F(cut=.3, fade=.2)], [l + .02, 'drink/pour', -10, 0, F(at='start', cut=T['stop'] - l + .1, fade=.4, rate=.55, lp=2600)])
b = T['B']; pack([b, L + '02-whooshes/whoosh-08-air-soft-short', -9, 0, F(at='peak')]); add([b + .02, 'drink/pour', -9, 0, F(at='start', cut=T['stop'] - b + .1, fade=.4, rate=.70, lp=5200)], [b + .5, 'drip/bubble', -15, -.3, F(rate=.7)], [b + 1.1, 'drip/bloop', -16, .3, F(rate=.6)], [T['stop'] + .22, 'drip/plink', -13, 0, F(rate=.75, verb=.15)])
# the nuts
for k in range(3): add([T['nuts'] + .30 + .10 * k, 'knock/hollow', -6 - k, (.15, -.2, .1)[k], F(rate=1.10 + .12 * k)], [T['nuts'] + .30 + .10 * k, 'drip/bloop', -14, 0, F(rate=.8 + .1 * k)])
# it opens
pack([T['C'], L + '02-whooshes/whoosh-08-air-soft-short', -11, 0, F(at='peak', rate=.9)]); o = T['open']; add([o + .03, 'cymbal/reverse', -15, 0, F(at='end', cut=.35)], [o + .03, 'impact/suck', -10, 0, F(at='end', cut=.3)]); hit(o + .06, 1.5, 1.); add([o + .24, 'whoosh/heavy', -6, -.3, F(at='peak', rate=.85, pan2=.3)], [o + .5, 'whoosh/spin', -12, .4, F(at='peak', rate=.85, pan2=-.4)])
for k in range(6): add([o + .16 + .065 * k, 'swish/soft', -10, (-.5, .5)[k % 2], F(rate=.8 + .08 * k)]); pack([o + .20 + .065 * k, L + '16-tactile/tactile-25-bubble-gel-tap', -13, (-.3, .3)[k % 2], F(rate=.62 + .06 * k)])
for k in range(5): pack([T['lab'] + .16 * k, L + '13-ui/ui-08-click-glass-tick', -13, (.5, -.5, .5, -.5, .5)[k], F(rate=.85 + .05 * k)])
# it closes, a pointer comes, one press
s = T['shut']; pack([s, L + '02-whooshes/whoosh-04-reverse-into-pop', -14, 0, F(at='end', cut=.6, rate=.9)]); add([s + .20, 'whoosh/pass', -10, 0, F(at='peak', rate=.9)], [s + .53, 'knock/hollow', -5, 0, F(rate=.62)], [s + .53, 'kick/deep', -8, 0, F(cut=.3, fade=.2)], [s + .55, 'splash/small', -15, 0, F(rate=.6, lp=3000)])
p = T['press']; add([p, 'typing_key/thock', 0, -.1, F(rate=.85)], [p, 'kick/deep', -11, 0, F(cut=.25, fade=.15)], [p + .09, 'typing_key/crisp', -8, -.1, F(rate=1.1)]); pack([p + .06, L + '13-ui/ui-15-message-sent', -8, .1, F()])
# the phone on the wood
e = T['E']; r = T['ring']; pack([e, L + '02-whooshes/whoosh-08-air-soft-short', -11, 0, F(at='peak', rate=.95)], [r, L + '13-ui/ui-13-notification-glass-duo', -6, -.15, F()])
for k in range(2):
    for j in range(11): add([r + .42 * k + .024 * j, 'knock/wood', -19, -.15, F(rate=.55, cut=.05, fade=.03, lp=900)])
    add([r + .42 * k, 'underwater/deep', -14, -.15, F(at='start', cut=.26, fade=.06, rate=1.6, lp=420, warm=3.)])
add([r + 1.5, 'whoosh/low', -14, .3, F(at='peak', rate=.8)], [T['logo'] - .12, 'cutlery/plate', -14, .3, F(rate=.9, verb=.15)]); hit(T['logo'], -3., .9); pack([T['logo'], L + '01-impacts/impact-01-logo-hit-sweet', -9, 0, F()])
# the room itself, very low: no hole of pure silence anywhere
add([0, 'room_tone/quiet', -21, 0, dict(at='start', cut=19., fade=1.2)], [.2, 'night/crickets', -31, .3, dict(at='start', cut=18.6, fade=1.5, lp=5200)])
for t, p in ((9.95, -.4), (10.42, .5), (10.80, -.2)): add([t, 'drip/bubble', -20, p, dict(rate=.62)])
