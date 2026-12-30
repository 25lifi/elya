# «موقع واحد، كل الشاشات»: a page made for a computer squeezed into a phone; it bursts, its blocks find their places with a knock each; they fly to a tablet, to a laptop; one edit, twice, runs over all three; elyaweb
LUFS = -14.5; CEIL = .62; DUR = 15.2
T = dict(burst=1.46, tab=4.30, lap=6.36, ed1=9.62, ed2=10.92, out=12.2, logo=12.85); ORDER = 12
import random; R = random.Random(3)
CUES = [[.0, 'cut_hit/sub', -5, 0, dict(at='start')], [.0, 'boom/short', -10, 0, dict(at='start', cut=1.1, fade=.8)], [.05, 'riser/dark', -13, 0, dict(at='start', rate=1.25, cut=1.36, fade=.05)], [.45, 'whoosh/low', -11, .3, dict(at='peak', rate=.9)], [T['burst'] - .02, 'cymbal/reverse', -15, 0, dict(at='end')]]
# the burst
CUES += [[T['burst'], 'impact/deep', -4, 0, dict(at='start', cut=1.2, fade=.8)], [T['burst'], 'break/glass', -15, .1, dict(at='start', rate=.85, cut=.9, fade=.5, hp=400)], [T['burst'] + .02, 'kick/punch', -6, 0, {}], [T['burst'] + .16, 'whoosh_big/gust', -7, 0, dict(at='peak', rate=1.1)]]
def flock(t0, step, dur, grow, px, wg):        # blocks leave and arrive one by one
    c = []
    for i in range(ORDER):
        a = t0 + step * i; b = a + dur + grow * i; p = px(i); c += [[a + .10, 'whoosh_fast/tight' if i % 2 else 'swish/fast', wg - (i % 3), p * .5, dict(at='peak', rate=.78 + .04 * (i * 5 % 9))]] if i % 2 == 0 else []
        big = i in (0, 1, 4); c += [[b, 'knock/plastic', (-4 if big else -8), p, dict(rate=(.62 if big else .86) + .045 * (i * 7 % 6))], [b + .002, 'typing_key/thock', -8, p, dict(rate=.8 + .05 * (i * 5 % 7))]] + ([[b, 'kick/deep', -12, 0, dict(cut=.22, fade=.14)]] if big else [])
    return c
CUES += flock(T['burst'], .045, .98, .02, lambda i: (.35 if i % 2 else -.35), -12) + [[3.02, 'success/click', -9, 0, {}], [3.05, 'own/glint', -15, 0, dict(rate=.9)]]
CUES += [[T['tab'] + .52, 'whoosh/deep', -5, -.2, dict(at='peak', rate=.95)], [T['tab'] + .60, 'whoosh/airy', -9, -.4, dict(at='peak', rate=.85)], [T['tab'] + .40, 'startup/rise', -18, -.2, dict(at='start', rate=1.1, cut=.8, fade=.5)]] + flock(T['tab'], .05, 1.12, 0, lambda i: -.15 + (.3 if i % 2 else -.3), -11)
CUES += [[T['lap'] + .55, 'whoosh/deep', -4, .2, dict(at='peak', rate=.85)], [T['lap'] + .62, 'whoosh/long', -10, .3, dict(at='peak', rate=.95)], [T['lap'] + .40, 'startup/rise', -17, .1, dict(at='start', rate=.92, cut=.9, fade=.5)]] + flock(T['lap'], .05, 1.20, 0, lambda i: (.4 if i % 2 else -.4), -11)
# back: the three of them
CUES += [[8.82, 'whoosh/deep', -6, 0, dict(at='peak', rate=.8)], [8.90, 'whoosh/airy', -11, 0, dict(at='peak', rate=.75)]]
def edit(t, r, g=0): return [[t - .02, 'typing_key/thock', -1 + g, 0, dict(rate=.70 * r)], [t, 'kick/deep', -8 + g, 0, dict(cut=.35, fade=.2)], [t + .16, 'cards/shuffle', -13 + g, 0, dict(at='start', rate=1.05 * r, cut=.6, fade=.3)], [t + .22, 'tick/glass', -9 + g, 0, dict(rate=.80 * r)], [t + .40, 'tick/glass', -9 + g, -.35, dict(rate=.95 * r)], [t + .52, 'tick/glass', -9 + g, .4, dict(rate=1.10 * r)], [t + .30, 'whoosh/soft', -10 + g, 0, dict(at='peak', rate=1.0 * r)]] + [[t + .10 + .05 * i, 'tick/soft', -13 + g, (-.3, .3, 0)[i % 3], dict(rate=(.9 + .03 * i) * r)] for i in range(14)]
CUES += edit(T['ed1'], 1.) + edit(T['ed2'], .82, 1) + [[T['ed2'] + .05, 'switch/lamp', -8, 0, {}], [T['ed2'] + .1, 'bass_drum/orchestral', -13, 0, dict(cut=1., fade=.7)]]
CUES += [[T['logo'] - .30, 'own/swell', -12, 0, dict(at='start')], [T['logo'] - .02, 'cymbal/reverse', -13, 0, dict(at='end')], [T['logo'] + .05, 'whoosh_big/swell', -5, 0, dict(at='peak')], [T['logo'] + .55, 'heavy_drop/floor', -13, 0, dict(at='start', cut=.9, fade=.6)], [T['logo'] + .58, 'own/glint', -10, .1, dict(rate=.72)], [T['logo'] + 1.0, 'gem/sparkle', -17, 0, dict(rate=.8)]]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact', 'rumble', 'heavy_drop')): c[4].setdefault('hp', 42)
