# «ثريّا»: a stone turns in the light, the eye backs out of a laptop on a desk at night; a click dyes the silk green, another red; the ring turns its inside, a name is typed and cut in the gold; basket; the phone wakes with the same shop; elyaweb
LUFS = -14.5; CEIL = .62; DUR = 15.2
T = dict(em=4.75, ru=6.20, name=7.00, keys=(8.35, 8.62, 8.92, 9.22), add=9.95, cut=10.45, wake=10.75, end=12.75, logo=13.45)
# the stone: one deep hit, light running over the facets
CUES = [[.0, 'cut_hit/sub', -3, 0, dict(at='start')], [.0, 'boom/heavy', -6, 0, dict(at='start', cut=1.7, fade=1.2)], [.01, 'glass/clink', -7, .1, dict(at='start', rate=.62, cut=1.1, fade=.7)], [.02, 'own/glint', -5, .1, dict(at='start')], [.10, 'own/shimmer', -11, -.2, {}],
        [.42, 'tick/glass', -13, .4, dict(rate=1.5)], [.66, 'own/glint', -13, -.4, dict(rate=1.25)], [.92, 'tick/glass', -14, -.2, dict(rate=1.9)], [1.18, 'gem/sparkle', -19, .3, {}], [1.42, 'own/glint', -14, .3, dict(rate=.85)], [.3, 'swell/gong', -20, 0, dict(at='start', cut=1.9, fade=.7)]]
# backing out of the laptop into the quiet room
CUES += [[1.86, 'cymbal/reverse', -15, 0, dict(at='end')], [1.90, 'whoosh/deep', -3, 0, dict(at='start', cut=1.3, fade=.7)], [2.20, 'whoosh_big/swell', -5, 0, dict(at='peak')], [2.35, 'whoosh/long', -9, 0, dict(at='peak', rate=.8)], [2.75, 'whoosh/airy', -13, .2, dict(at='peak', rate=.7)], [3.28, 'cut_hit/sub', -9, 0, {}], [3.28, 'land/soft', -9, 0, dict(rate=.7)], [3.30, 'success/fifth', -17, 0, {}], [2.95, 'tap/tone', -14, .1, {}], [3.12, 'tap/tone', -15, 0, dict(rate=1.12)]]
CUES += [[3.55 + i * 1.0, 'clock/tick', -23, -.5, dict(rate=.9 if i % 2 else 1., lp=5200)] for i in range(4)]
CUES += [[3.98, 'swipe/hand', -20, .3, dict(rate=.8, lp=5000)], [5.75, 'swipe/hand', -21, .2, dict(rate=.85, lp=5000)], [6.72, 'swipe/hand', -21, 0, dict(rate=.9, lp=5000)], [9.52, 'swipe/hand', -20, -.1, dict(rate=.85, lp=5000)]]
tap = lambda t, p, r=1: [[t, 'click/mouse', 0, p, dict(rate=r)], [t + .004, 'tick/glass', -13, p, dict(rate=.9 * r, cut=.2, fade=.12)], [t + .004, 'kick/deep', -12, p, dict(cut=.25, fade=.15)]]
# each stone: the click, the dye running through the silk, the stone's own note
for t, r, p in ((T['em'], 1., .25), (T['ru'], .84, .12)):
    CUES += tap(t, p) + [[t + .03, 'gem/sparkle', -9, p, dict(rate=r)], [t + .05, 'own/glint', -9, 0, dict(rate=r)], [t + .06, 'bass_drum/orchestral', -9, 0, dict(rate=r, cut=1.3, fade=1.)], [t + .34, 'whoosh/cloth', -4, 0, dict(at='peak', rate=.72)], [t + .10, 'cloth/rustle', -8, -.2, dict(at='start', rate=.66)], [t + .46, 'whoosh/low', -9, 0, dict(at='peak', rate=1.1 * r)], [t + .62, 'cloth/rustle', -14, .3, dict(at='start', rate=.8)], [t + .22, 'success/triad', -17, 0, dict(rate=r)]]
# into the gold, the name
CUES += tap(T['name'], 0) + [[T['name'] + .55, 'whoosh/deep', -7, 0, dict(at='peak')], [T['name'] + .78, 'whoosh/airy', -10, .1, dict(at='peak', rate=.75)], [T['name'] + 1.10, 'own/shimmer', -17, .1, {}], [T['name'] + 1.18, 'tick/metal', -15, 0, dict(rate=.7)]]
for i, t in enumerate(T['keys']):
    CUES += [[t, 'keyboard/laptop', -1 - (i % 2) * 1.5, .06 * (1 - i), dict(rate=.96 + .05 * (i % 3))], [t + .05, 'tick/metal', -10, .3 - .2 * i, dict(rate=1.15 + .08 * i)], [t + .06, 'pencil/write', -9, .3 - .2 * i, dict(at='start', rate=1.35, cut=.26, fade=.1, hp=900)], [t + .07, 'gem/sparkle', -24, .3 - .2 * i, dict(rate=1.1)]]
CUES += [[9.50, 'own/glint', -8, 0, {}], [9.52, 'coin/soft', -15, 0, dict(rate=.7)], [9.55, 'success/fifth', -14, 0, dict(rate=1.06)]]
# the basket, the cut, the phone wakes on its stand
CUES += tap(T['add'], -.2) + [[T['add'] + .10, 'purchase/chime', -11, -.2, {}], [T['add'] + .24, 'pop/pluck', -10, -.3, {}], [T['cut'] - .02, 'whoosh/airy', -7, 0, dict(at='peak')], [T['cut'], 'cut_hit/punch', -7, 0, {}], [T['cut'] + .02, 'cut_hit/sub', -9, 0, {}], [T['cut'] + .10, 'phone/vibrate', -6, -.15, dict(at='start', cut=.42, fade=.12)], [T['wake'], 'notify/single', -10, -.1, {}], [T['wake'] + .02, 'glass/tap', -7, -.1, {}], [T['wake'] + .12, 'whoosh/soft', -12, -.1, dict(at='peak')], [T['wake'] + .30, 'own/shimmer', -16, 0, {}]]
CUES += [[T['wake'] + .22 + i * .07, 'tap/tone', -14 - i, -.15, dict(rate=1 + .1 * i)] for i in range(5)]
# elyaweb rises on both screens
CUES += [[T['end'] + .02, 'cymbal/reverse', -13, 0, dict(at='end')], [T['end'] + .36, 'whoosh_big/swell', -4, 0, dict(at='peak')], [T['end'] + .40, 'whoosh/deep', -7, 0, dict(at='peak')], [T['logo'] - .12, 'own/swell', -12, 0, dict(at='start')], [T['logo'], 'own/glint', -7, .1, {}], [T['logo'], 'cut_hit/sub', -7, 0, {}], [T['logo'] + .02, 'bass_drum/orchestral', -6, 0, dict(cut=1.6, fade=1.3)], [T['logo'] + .06, 'heal/chime', -14, 0, {}], [T['logo'] + .60, 'own/shimmer', -17, -.1, {}]]
CUES += [[13.30 + .09 * i, 'tick/soft', -16, .2 - .13 * i, {}] for i in range(4)]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact')): c[4].setdefault('hp', 42)
