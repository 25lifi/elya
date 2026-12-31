# «وش داخل كلمة موقع؟»: heavy letters land and the terraces round them answer in a run of knocks that travels out; a flight through every letter; clock, message, plates, a switch; elyaweb
import random
LUFS = -14.5; CEIL = .62; DUR = 15.6; R = random.Random(7); DV = .84
T = dict(hit=.30, d0=1.80, spin=2.62, stop=3.60, pill=3.70, d1=4.55, card=5.42, land=5.98, ping=6.55, d2=7.25, i0=8.05, i1=8.17, i2=8.29, pick=9.10, add=9.62, d3=10.25, flip=11.42, turn=.62, d4=12.72, logo=13.62); CUES = []
def ripple(t, g=0., n=14, r=1., x=0.):      # one knock for every terrace, further away and higher each time, and back again softer
    for k in range(n):
        s = -1 if k % 2 else 1; CUES.append([t + .05 + .030 * k * (1 + .022 * k), ('knock/hollow', 'tick/wood', 'knock/plastic')[k % 3], -9 - .85 * k + g, max(-.9, min(.9, x + s * .065 * k)), dict(rate=r * (.62 + .045 * k), verb=.2)])
    for k in range(n // 2): CUES.append([t + .62 + .045 * k, 'tick/wood', -19 - 1.1 * k + g, (-1 if k % 2 else 1) * .1 * k, dict(rate=r * (.95 - .03 * k), verb=.3)])
def slam(t, g=0., r=1.): CUES.extend([[t, 'impact/deep', -3 + g, 0, dict(at='start', cut=1.0, fade=.7, rate=r)], [t, 'kick/punch', -6 + g, 0, dict(rate=r)], [t, 'hit/wood', -8 + g, 0, dict(rate=.7 * r)], [t + .01, 'cut_hit/sub', -9 + g, 0, dict(at='start', cut=.9, fade=.6)]])
def flight(t, i):      # towards the hole, through it, out on the other side
    CUES.extend([[t + .30, 'cymbal/reverse', -17, 0, dict(at='end', cut=.7, rate=1. + .06 * i)], [t + .26, 'whoosh/heavy', -5, -.3, dict(at='peak', rate=.86 + .05 * i, pan2=.2)], [t + .40, 'own/scan' if i % 2 else 'whoosh/pipe', -16, .2, dict(at='peak', rate=1.1)], [t + .42, 'whoosh_big/gust', -7, 0, dict(at='peak', rate=1.0 + .05 * i, cut=.55, fade=.3)]])
    for j in range(7): CUES.append([t + .33 + .026 * j, 'knock/hollow', -13 - .6 * j, (-1 if j % 2 else 1) * .5, dict(rate=.7 + .09 * j + .04 * i, verb=.35)])
def tap(t, r=1., g=0): CUES.extend([[t - .02, 'typing_key/thock', -1 + g, 0, dict(rate=.78 * r)], [t, 'kick/deep', -11 + g, 0, dict(cut=.25, fade=.15)]])
# the word
CUES += [[.0, 'riser/dark', -13, 0, dict(at='start', rate=1.6, cut=.30, fade=.03)], [.16, 'whoosh/deep', -6, 0, dict(at='peak', rate=1.1)]]; slam(T['hit'], 1.5); ripple(T['hit'], 1.5, 16, .92); CUES += [[T['hit'] + .10, 'hit/wood', -6, -.3, dict(rate=.8)], [T['hit'] + .10, 'heavy_drop/floor', -9, -.3, dict(at='start', cut=.6, fade=.4)], [T['hit'] + .24, 'knock/hollow', -3, .1, dict(rate=.9)], [T['hit'] + .32, 'knock/hollow', -4, .2, dict(rate=1.02)]]
flight(T['d0'], 0)
# م: a clock
a = T['d0'] + DV - .02; slam(a, -3.5, 1.06); ripple(a, -3, 9, 1.05); CUES += [[a + .06 + .032 * k, 'tick/metal', -13 + .25 * k, .5 * (-1) ** (k // 3), dict(rate=.9 + .035 * k)] for k in range(12)]
n = 22      # the hands run and slow down
for k in range(n): u = (k / n) ** 1.75; CUES.append([T['spin'] + .06 + .90 * u, 'clock/tick' if k % 2 else 'dial/click', -12 + 4 * u, 0, dict(rate=1.35 - .3 * u, cut=.12, fade=.05)])
CUES += [[T['spin'] + .30, 'whoosh/airy', -13, 0, dict(at='peak', rate=1.1)], [T['stop'], 'clock/mechanical', -2, 0, dict(rate=.82)], [T['stop'], 'kick/deep', -9, 0, dict(cut=.3, fade=.2)], [T['pill'] + .10, 'swish/fast', -10, .2, dict(at='peak')], [T['pill'] + .20, 'knock/plastic', -5, .2, dict(rate=.8)], [T['pill'] + .30, 'success/fifth', -9, .1, dict(rate=.9)]]; ripple(T['stop'], -6, 7, 1.2)
CUES += [[T['d1'] + .12, 'own/swish', -13, 0, dict(at='peak', rate=.9)]]; flight(T['d1'], 1)
# و: the order comes out of the letter
a = T['d1'] + DV - .05; CUES += [[a - .1, 'whoosh/deep', -10, 0, dict(at='peak', rate=1.2)], [a + .04, 'heavy_drop/floor', -9, 0, dict(at='start', cut=.6, fade=.4)]]; ripple(a, -5, 8, .85)
CUES += [[T['card'] + .10, 'whoosh/spin', -12, -.3, dict(at='start', cut=.5, fade=.2, rate=1.5, pan2=.3)], [T['card'] + .30, 'swish/fast', -8, .2, dict(at='peak', rate=.8)]]; slam(T['land'], -2., 1.12); ripple(T['land'], 0, 14, 1.0, -.1); CUES += [[T['ping'], 'notify/pair', -7, .3, dict(rate=1.)], [T['ping'], 'pop/bubble', -8, .3, dict(rate=1.1)], [T['ping'] + .02, 'own/glint', -16, .3, {}]]; ripple(T['ping'], -8, 7, 1.3)
flight(T['d2'], 2)
# ق: a menu
a = T['d2'] + DV - .02; slam(a, -3.5, .96); ripple(a, -3, 9, .95); CUES += [[a + .13, 'knock/hollow', -4, .1, dict(rate=.95)], [a + .21, 'knock/hollow', -5, .2, dict(rate=1.08)]]
for t, x, r in ((T['i0'], -.2, .95), (T['i1'], -.4, 1.05), (T['i2'], .4, 1.12)): CUES += [[t + .22, 'whoosh_fast/tight', -11, x, dict(at='peak', rate=r)], [t + .54, 'plate/ceramic', -7, x, dict(rate=.9 * r)], [t + .60, 'pop/soft', -11, x, dict(rate=r)]]
tap(T['pick']); CUES += [[T['pick'] + .16, 'whoosh/soft', -7, 0, dict(at='peak', rate=.95)], [T['pick'] + .38, 'crisp_packet/rustle', -19, 0, dict(cut=.3, fade=.2, rate=1.2)], [T['pick'] + .24, 'pop/bubble', -9, 0, dict(rate=.85)]]; ripple(T['pick'], -7, 7, 1.1)
tap(T['add'], 1.1, 1); CUES += [[T['add'] + .18, 'swish/fast', -10, 0, dict(at='peak', rate=1.1)], [T['add'] + .34, 'success/click', -5, 0, dict(rate=.9)]]; ripple(T['add'], -5, 9, 1.15)
flight(T['d3'], 3)
# ع turns into E
a = T['d3'] + DV - .05; CUES += [[a - .1, 'whoosh/deep', -10, 0, dict(at='peak', rate=1.1)], [a + .04, 'heavy_drop/floor', -9, 0, dict(at='start', cut=.6, fade=.4)], [a + .18, 'pop/soft', -9, 0, dict(rate=.8)]]; ripple(a, -5, 8, .9); tap(T['flip'] - .04, .9)
f = T['flip'] + T['turn']; CUES += [[T['flip'] + .30, 'whoosh/heavy', -4, -.4, dict(at='peak', rate=.95, pan2=.4)], [T['flip'] + .34, 'own/whirr', -17, 0, dict(at='peak', rate=1.1)], [T['flip'] + .46, 'swish/fast', -10, 0, dict(at='peak', rate=.9)], [T['flip'] + .68, 'typing_key/thock', -6, 0, dict(rate=.95)]]; slam(f, .5, 1.); ripple(f - .04, 1, 16, 1.02); CUES += [[f + .10, 'notify/lift', -12, 0, dict(rate=.9)]]
flight(T['d4'], 4)
# elyaweb
CUES += [[T['logo'] - .10 + .028 * k, 'knock/hollow', -9 + .3 * k, -.4 + .11 * k, dict(rate=.80 + .04 * k)] for k in range(8)]; slam(T['logo'] + .02, 0., .9); ripple(T['logo'] + .02, .5, 16, .85)
CUES += [[T['logo'] + .12, 'own/swell', -13, 0, dict(at='start')], [T['logo'] + .18, 'own/glint', -10, .3, dict(rate=.85)], [T['logo'] + .30, 'heal/glow', -17, 0, dict(rate=.8)]]
CUES = [[float(c[0]), c[1], float(c[2]), float(c[3]), c[4]] for c in CUES]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact', 'rumble', 'heavy_drop')): c[4].setdefault('hp', 42)
