# «هفيف»: three buzzes on the wood, a page pulled off the glass like a cloth, three colours pressed, silk that pours out of the screen, one order, one buzz. Cloth and air; space is left where the voice speaks
import json, os
T = json.load(open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'm26/media/t.json'))); LUFS = -16; CEIL = .62; DUR = 19.2; CUES = []; PACK = []
def add(*c): CUES.extend(c)
def pack(*c): PACK.extend(c)
def hit(t, g=0., r=1.): add([t, 'impact/deep', -4 + g, 0, dict(at='start', cut=1.1, fade=.8, rate=r)], [t, 'kick/punch', -6 + g, 0, dict(rate=r)], [t + .01, 'cut_hit/sub', -9 + g, 0, dict(at='start', cut=.9, fade=.6)])
L, F = 'c/lolli/', dict
def buzz(t, n, g=0.):
    for j in range(n): add([t + .024 * j, 'knock/wood', -18 + g, -.2, F(rate=.55, cut=.05, fade=.03, lp=900)])
    add([t, 'underwater/deep', -13 + g, -.2, F(at='start', cut=.024 * n, fade=.06, rate=1.6, lp=420, warm=3.)])
# the same question, three times
for i, k in enumerate(('m1', 'm2', 'm3')): pack([T[k], L + '13-ui/ui-13-notification-glass-duo', -8 + i, -.15, F(rate=1. + .06 * i)]); buzz(T[k] + .02, 13, i)
add([T['m3'] + .55, 'whoosh/low', -15, .3, F(at='peak', rate=.8)])
# the tug, then the cloth runs off the glass and past us
p = T['pull']; add([p, 'cloth/rustle', -9, .1, F(rate=1.1)], [p + .02, 'swish/soft', -11, 0, F(rate=1.2)], [p + .20, 'impact/suck', -11, 0, F(at='end', cut=.3)], [p + .22, 'cloth/rustle', -3, 0, F(rate=.8)], [p + .40, 'swish/fast', -5, .1, F(at='peak', rate=.72, pan2=-.2)], [p + .55, 'cloth/flag', -4, .1, F(rate=.85, cut=.8, fade=.35, pan2=-.4)], [p + .82, 'whoosh/heavy', -6, 0, F(at='peak', rate=.8, pan2=-.5)], [p + .90, 'cloth/flag', -6, -.2, F(rate=1.1, cut=.5, fade=.3)]); hit(p + .28, .5, .95)
pack([p + .86, L + '02-whooshes/whoosh-09-air-soft-medium-l-r', -9, 0, F(at='peak')], [T['gone'] + .12, L + '16-tactile/tactile-08-swish-tap', -12, .2, F()])
add([T['gone'] + .10, 'kick/deep', -9, 0, F(cut=.35, fade=.2)])
# close on the page: a press, and the colour runs along the silk
pack([T['B'], L + '02-whooshes/whoosh-08-air-soft-short', -11, 0, F(at='peak')])
for i, k in enumerate(('c1', 'c2', 'c3')):
    t = T[k]; add([t, 'typing_key/thock', -2, .1 - .1 * i, F(rate=.9 + .06 * i)], [t, 'kick/deep', -11, 0, F(cut=.22, fade=.14)], [t + .30, 'swish/soft', -7, -.5, F(at='peak', rate=.72 + .07 * i, pan2=.5)], [t + .10, 'cloth/rustle', -13, 0, F(rate=.7 + .1 * i, cut=.6, fade=.3)]); pack([t + .03, L + '16-tactile/tactile-25-bubble-gel-tap', -12, .1 - .1 * i, F(rate=.80 + .10 * i)])
# the silk comes out of the screen
c = T['C']; add([c + .06, 'cymbal/reverse', -15, 0, F(at='end', cut=.45)], [c + .06, 'impact/suck', -10, 0, F(at='end', cut=.3)], [c + .20, 'cloth/flag', -5, 0, F(rate=.70, cut=1.3, fade=.6, pan2=-.3)], [c + .45, 'whoosh/heavy', -7, .2, F(at='peak', rate=.62, pan2=-.4)], [c + .80, 'cloth/rustle', -6, -.1, F(rate=.62)], [c + 1.25, 'swish/soft', -10, .2, F(at='peak', rate=.6, pan2=-.3)], [c + 1.55, 'cloth/rustle', -11, -.2, F(rate=.55)], [c + 2.10, 'cloth/rustle', -15, .2, F(rate=.6)]); hit(c + .10, .5, .9); pack([c + .5, L + '02-whooshes/whoosh-09-air-soft-medium-l-r', -11, 0, F(at='peak', rate=.8)])
# the order: a pointer, one press
d = T['D']; q = T['press']; pack([d, L + '02-whooshes/whoosh-08-air-soft-short', -11, 0, F(at='peak', rate=1.05)], [q + .06, L + '13-ui/ui-15-message-sent', -8, .1, F()]); add([q, 'typing_key/thock', 0, 0, F(rate=.85)], [q, 'kick/deep', -10, 0, F(cut=.25, fade=.15)], [q + .09, 'typing_key/crisp', -8, 0, F(rate=1.1)])
# the owner's phone: one order
e = T['E']; r = T['ring']; pack([e, L + '02-whooshes/whoosh-08-air-soft-short', -11, 0, F(at='peak', rate=.95)], [r, L + '13-ui/ui-13-notification-glass-duo', -5, -.15, F()]); buzz(r, 11, 0.); buzz(r + .42, 11, 0.)
add([r + 1.5, 'whoosh/low', -14, .3, F(at='peak', rate=.8)], [r + 1.7, 'cloth/rustle', -15, .3, F(rate=.6)]); hit(T['logo'] - .1, -3., .9); pack([T['logo'] - .1, L + '01-impacts/impact-01-logo-hit-sweet', -9, 0, F()])
# the room itself, very low: no hole of pure silence anywhere
add([0, 'room_tone/quiet', -21, 0, dict(at='start', cut=19.2, fade=1.2)], [.2, 'night/crickets', -31, .3, dict(at='start', cut=18.8, fade=1.5, lp=5200)])
