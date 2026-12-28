# «خطوة»: a sole slams the inside of a screen, clicks repaint the room, the glass breaks (m11/ev.py makes it from the pieces), slow air, steps on keys and concrete, a box shut
import json, os
LUFS = -14.5; CEIL = .72; DUR = 14.6
E = json.load(open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'm11/events.json'))); T = E['T']; L = E['land']
CUES = [[0, 'own/m11glass', -6, 0, dict(at='start', verb=.22)]]
# two blows on the glass, from inside
for h, d in ((T['h1'], 0), (T['h2'], 1.5)): CUES += [[h - .02, 'whoosh_fast/heavy', -8 + d, 0, dict(at='end', cut=.36, fade=.02)], [h, 'boom/short', 0 + d, 0, {}], [h, 'impact/slam', -4 + d, 0, dict(rate=.8)], [h, 'glass/knock', -3 + d, 0, dict(cut=.32, fade=.2, rate=.72, verb=.3)], [h + .004, 'ball/kick', -5 + d, 0, dict(rate=.8)], [h, 'boom/deep', -4 + d, 0, dict(cut=1.2, fade=.8)], [h + .03, 'keys/bunch', -30, .4, dict(cut=.3, fade=.2)], [h + .05, 'glass/tap', -14, .4, dict(rate=.6)]]
CUES += [[.70, 'whoosh/low', -18, 0, dict(at='peak', cut=.6, fade=.3)], [1.50, 'whoosh_big/reverse', -11, -.2, dict(at='peak', pan2=.2)], [1.80, 'step/floorboard', -10, -.2, dict(cut=.3, fade=.2)], [1.94, 'own/shimmer', -19, .2, {}], [2.0, 'whoosh/airy', -17, .1, dict(at='peak')], [2.10, 'own/blip', -22, -.2, {}]]
# click, and the colour runs over the shoes, the page and the wall
for k, c in enumerate((T['c1'], T['c2'], T['c3'])):
    r = 1 + .06 * k; CUES += [[c, 'click/mouse', -1, .3 - .15 * k, dict(rate=.96 + .03 * k)], [c + .005, 'kick/deep', -11, 0, dict(cut=.28, fade=.18)], [c + .24, ('whoosh/cloth', 'whoosh/sweep', 'whoosh/cloth')[k], -10, .4, dict(at='peak', pan2=-.4, rate=r)], [c + .30, 'whoosh/heavy', -9 + k * .8, -.3, dict(at='peak', pan2=.3, rate=r)], [c + .52, 'own/glint', -15, .1, dict(rate=r)]]
CUES += [[3.80, 'own/whirr', -25, 0, dict(at='start', cut=.55, fade=.25)], [4.62, 'own/whirr', -25, 0, dict(at='start', cut=.6, fade=.25, rate=1.1)]]
# into the basket, and something wakes up
CUES += [[T['add'], 'click/mouse', 0, -.25, {}], [T['add'] + .005, 'kick/deep', -8, 0, dict(cut=.3, fade=.2)], [T['add'] + .05, 'success/fifth', -13, -.2, {}], [T['kick'] + .02, 'step/floorboard', -13, -.2, dict(cut=.2, fade=.1)], [T['brk'] - .01, 'riser/snatch', -8, 0, dict(at='end')], [T['brk'] - .01, 'whoosh_fast/whip', -7, -.2, dict(at='end', cut=.5, fade=.02)]]
# through the glass, then time almost stops
CUES += [[T['brk'], 'glass/break', -1, -.1, dict(verb=.3)], [T['brk'], 'bulb/burst', -5, .2, dict(rate=.8, verb=.3)], [T['brk'], 'cut_hit/punch', -1, 0, {}], [T['brk'], 'impact/slam', -4, 0, dict(rate=.75)], [T['brk'], 'boom/heavy', -3, 0, dict(cut=1.8, fade=1.3)], [T['brk'] + .10, 'whoosh/long', -11, .3, dict(at='start', rate=.62, pan2=-.4, cut=1.3, fade=.3)], [T['brk'] + .14, 'own/hum', -17, 0, dict(at='start', rate=.62, cut=1.2, fade=.4)], [T['brk'] + .45, 'own/lub', -9, 0, dict(rate=.8)], [T['brk'] + .62, 'own/dub', -11, 0, dict(rate=.8)], [T['brk'] + 1.02, 'own/lub', -8, 0, dict(rate=.8)], [T['brk'] + 1.19, 'own/dub', -10, 0, dict(rate=.8)], [T['real'], 'riser/rush', -8, 0, dict(at='end', cut=.5, fade=.02)]]
# the walk: keys, concrete, concrete, concrete
CUES += [[L[0] - .10, 'whoosh/heavy', -7, -.3, dict(at='peak', pan2=.2)], [L[0], 'land/wood', -1, -.2, {}], [L[0], 'boom/short', -4, -.2, {}], [L[0], 'keyboard/space', -3, -.2, dict(cut=.5, fade=.3)], [L[0] + .01, 'dumbbell/place', -10, -.2, dict(cut=.4, fade=.25)]]
for i in range(9): CUES += [[L[0] + .002 + i * .007, ('keyboard/mechanical', 'keyboard/desktop', 'typewriter/key')[i % 3], -8 - i % 3 * 2, -.5 + i * .08, dict(rate=.8 + (i * 7 % 5) * .07, cut=.25, fade=.1)]]
for t, x in E['keys']: CUES += [[t, 'dice/throw', -17, x * .5, dict(cut=.10, fade=.06, rate=1.25)]]
for i, (t, p) in enumerate(zip(L[1:], (.25, -.25, .25))): CUES += [[t, 'land/concrete', -2 - i, p, dict(cut=.42, fade=.25)], [t, 'step/concrete', -6 - i, p, dict(rate=.85)], [t, 'boom/short', -9 - i * 1.5, p, {}], [t - .14, 'whoosh/soft', -15, p, dict(at='peak')], [t + .01, 'step/pebbles', -19, p, dict(cut=.35, fade=.2)]]
# back into place
CUES += [[T['healed'], 'cymbal/reverse', -15, 0, dict(at='end', cut=.95, fade=.02)], [T['healed'], 'impact/suck', -14, 0, dict(at='peak', cut=.5, fade=.3)], [T['healed'], 'tick/glass', -4, 0, dict(rate=.8, verb=.35)], [T['healed'] + .02, 'own/scan', -18, 0, dict(at='start', cut=.5, fade=.2)], [T['healed'] + .30, 'success/rise', -11, 0, {}]]
# the box, one foot, the other, the lid
CUES += [[T['box'] + .16, 'drawer/wood', -13, .6, dict(at='start', cut=.40, fade=.2, pan2=0, rate=1.1, lp=5200)], [T['box'] + .14, 'whoosh/heavy', -9, .7, dict(at='peak', pan2=0)], [T['boxIn'] - .16, 'knock/hollow', -10, 0, dict(rate=.6)]]
for t, p in ((T['inR'], -.2), (T['inL'], .2)): CUES += [[t - .17, 'whoosh/soft', -13, p, dict(at='peak')], [t, 'bag/drop', -3, p, dict(rate=.95)], [t, 'knock/hollow', -8, p, dict(rate=.5)], [t + .01, 'paper/ball', -21, p, dict(at='start', cut=.25, fade=.15)], [t, 'boom/short', -12, p, {}]]
CUES += [[T['lid'] - .04, 'whoosh_big/thump_airy', -8, .1, dict(at='peak', cut=.6, fade=.2)], [T['lid'], 'book/shut', 0, 0, dict(rate=.72)], [T['lid'], 'cupboard/shut', -5, 0, dict(rate=.8)], [T['lid'], 'boom/heavy', -3, 0, dict(cut=1.9, fade=1.4)], [T['lid'], 'cut_hit/punch', -4, 0, {}]]
# up over the lid, the name, the line
CUES += [[11.55, 'whoosh_big/swell', -10, -.2, dict(at='peak', pan2=.2)], [11.95, 'own/swell', -12, 0, dict(at='start')], [12.0, 'own/glint', -11, .2, {}], [12.32, 'own/shimmer', -17, -.1, {}], [12.56, 'cut_hit/sub', -10, 0, {}], [12.56, 'bass_drum/orchestral', -9, 0, dict(cut=1.7, fade=1.4)]]
# and something inside the box still wants out
for t, d in ((T['n1'], -3), (T['n2'], 0)): CUES += [[t, 'knock/hollow', -2 + d, 0, dict(rate=.55)], [t, 'cupboard/shut', -6 + d, 0, dict(rate=.75)], [t, 'boom/short', -2 + d, 0, {}], [t, 'ball/kick', -7 + d, 0, dict(rate=.75)]]
CUES += [[T['n1'] + .20, 'book/shut', -10, 0, dict(rate=.9, cut=.3, fade=.2)], [T['n2'] + .30, 'book/shut', -4, .05, dict(rate=.78)], [T['n2'] + .48, 'bag/drop', -13, .05, dict(rate=1.1, cut=.25, fade=.15)]]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact')): c[4].setdefault('hp', 42)
