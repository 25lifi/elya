# «ندى»: keys fly off and flowers push up between them; colour, more flowers, paper and bow at a touch; the screen lets go as petals in slow air and the bouquet lands on the desk; petals rain, a card comes up
LUFS = -14.5; CEIL = .62; DUR = 13.9
T = dict(c1=2.52, c2=3.38, c3=4.26, go=5.22, brk=5.66, real=7.36, land=7.80, card=9.72, logo=10.70, say=11.35)
KEY = [(-.10, .05, .73), (.20, .52, .80), (.24, -.57, .73), (.32, .57, .94), (.38, -.62, .83), (.42, 1.12, .81), (.46, -.10, .90), (.52, -.90, 1.19), (.56, 1.04, 1.18), (.60, -1.05, 1.38), (.62, -.05, 1.31)]
# the first key goes, the rose opens at the lens
CUES = [[.0, 'keyboard/mechanical', 0, 0, dict(at='start')], [.0, 'cut_hit/punch', -4, 0, dict(at='start')], [.01, 'boom/heavy', -5, 0, dict(at='start', cut=1.3, fade=1.0)], [.02, 'pop/mouth', -4, 0, dict(at='start', rate=.8)], [.02, 'toggle/key_up', -3, 0, dict(at='start')],
        [.05, 'whoosh/long', -10, -.1, dict(at='start', rate=.9, cut=1.0, fade=.4)], [.06, 'step/leaves', -7, .1, dict(at='start', rate=.75, cut=.6, fade=.3)], [.16, 'cloth/rustle', -5, 0, dict(at='start', rate=.72)], [.34, 'whoosh/cloth', -8, 0, dict(at='peak', rate=.7)], [.46, 'cloth/flag', -12, .1, dict(at='start', rate=.6, cut=.8, fade=.4)], [.62, 'own/shimmer', -17, 0, {}], [.52, 'underwater/deep', -19, 0, dict(at='start', cut=.9, fade=.4)]]
for i, (t, x, l) in enumerate(KEY):
    if i: CUES += [[t + .01, 'keyboard/mechanical', -6 - i % 3 * 2, x * .7, dict(rate=.92 + .05 * (i % 4))], [t + .03, 'pop/soft', -9 - i % 2 * 2, x * .7, dict(rate=.85 + .07 * (i % 5))], [t + .16, 'step/leaves', -16, x * .7, dict(at='start', rate=1 + .1 * (i % 3), cut=.35, fade=.2)]]
    CUES += [[l, 'keyboard/desktop' if i % 2 else 'tock/wood', -8 - i % 3 * 2, x * .7, dict(rate=.95 + .06 * (i % 4))]]
CUES += [[1.72, 'whoosh_big/swell', -8, 0, dict(at='peak')], [1.80, 'whoosh/airy', -11, 0, dict(at='peak')], [1.60, 'success/fifth', -17, 0, {}], [2.16, 'whoosh/soft', -16, .2, dict(at='peak')]]
tap = lambda t, p, r=1: [[t, 'click/mouse', -1, p, dict(rate=r)], [t + .004, 'tick/glass', -12, p, dict(rate=.9 * r, cut=.2, fade=.12)], [t + .004, 'kick/deep', -13, p, dict(cut=.25, fade=.15)]]
# the colour: a wave through page and keyboard
CUES += tap(T['c1'], .35) + [[T['c1'] + .22, 'whoosh/airy', -6, .3, dict(at='peak', pan2=-.4)], [T['c1'] + .20, 'whoosh/cloth', -10, 0, dict(at='peak', rate=.8)], [T['c1'] + .12, 'gem/sparkle', -17, 0, {}], [T['c1'] + .24, 'own/shimmer', -14, -.2, {}]]
for i in range(6): CUES += [[T['c1'] + .14 + i * .062, 'pop/soft', -13, (-.6, .5, -.3, .6, -.1, .3)[i], dict(rate=.9 + .09 * i)]]
# more flowers
CUES += tap(T['c2'], .35, 1.05) + [[T['c2'] + .12, 'step/leaves', -8, 0, dict(at='start', rate=.85)], [T['c2'] + .10, 'cloth/rustle', -8, 0, dict(at='start', rate=.9)]]
for i in range(9): CUES += [[T['c2'] + .17 + i * .066, 'pop/soft' if i % 3 else 'pop/pluck', -9 - i % 2 * 2, (-.3, .25, -.15, .3, 0, -.25, .2, -.1, .1)[i], dict(rate=.82 + .06 * i)]]
CUES += [[T['c2'] + .80, 'own/glint', -14, .1, {}]]
# paper, then the bow
CUES += tap(T['c3'], .35, 1.1) + [[T['c3'] + .06, 'crisp_packet/rustle', -8, 0, dict(at='start', cut=.75, fade=.25, rate=.85)], [T['c3'] + .10, 'page/turn', -3, -.1, dict(at='start', rate=1.1, cut=.7, fade=.2)], [T['c3'] + .34, 'whoosh/sweep', -9, .2, dict(at='peak', pan2=-.2)], [T['c3'] + .44, 'paper/page', -5, .1, dict(at='start', rate=.9)], [T['c3'] + .66, 'zip_tie/pull', -15, 0, dict(at='start', rate=1.5, cut=.25, fade=.1)], [T['c3'] + .74, 'whoosh/cloth', -7, 0, dict(at='peak', rate=1.3)], [T['c3'] + .80, 'pop/pluck', -9, 0, {}]]
# sent: everything draws in, the screen lets go, time almost stops
CUES += tap(T['go'], .05, .92) + [[T['go'] + .06, 'success/fifth', -13, 0, {}], [T['brk'], 'riser/snatch', -7, 0, dict(at='end')], [T['brk'], 'cymbal/reverse', -16, 0, dict(at='end', cut=.5, fade=.02)], [T['brk'] - .20, 'cloth/rustle', -8, 0, {}]]
CUES += [[T['brk'], 'cut_hit/punch', -1, 0, {}], [T['brk'], 'impact/slam', -5, 0, dict(rate=.75)], [T['brk'], 'boom/heavy', -1, 0, dict(cut=1.9, fade=1.4)], [T['brk'], 'party_popper/pop', -5, 0, dict(rate=.7)], [T['brk'] + .02, 'wings/flap', -4, -.2, dict(at='start', rate=.8, cut=.9, fade=.5, pan2=.3, verb=.2)], [T['brk'] + .03, 'step/leaves', -4, .2, dict(at='start', rate=.7, verb=.2)], [T['brk'] + .05, 'cloth/flag', -6, 0, dict(at='start', rate=.7, verb=.25)], [T['brk'] + .08, 'whoosh/long', -9, -.3, dict(at='start', rate=.62, pan2=.4, cut=1.4, fade=.4)], [T['brk'] + .10, 'underwater/deep', -12, 0, dict(at='start', cut=1.35, fade=.4, lp=1400)], [T['brk'] + .16, 'own/hum', -19, 0, dict(at='start', rate=.62, cut=1.3, fade=.5)]]
for i, t in enumerate((6.05, 6.24, 6.45, 6.62, 6.84, 7.02)): CUES += [[t, 'whoosh/cloth' if i % 2 else 'cloth/rustle', -15, (-.7, .6, -.3, .5, -.6, .3)[i], dict(at='peak', rate=.55 + .04 * i, verb=.35)]]
CUES += [[6.30, 'own/shimmer', -16, .1, dict(rate=.8)], [T['real'] + .02, 'riser/rush', -9, 0, dict(at='end', cut=.45, fade=.02)], [T['land'] - .12, 'whoosh/heavy', -7, .1, dict(at='peak')]]
# on the desk, petals coming down
CUES += [[T['land'], 'bag/drop', 0, 0, {}], [T['land'], 'land/wood', -5, 0, {}], [T['land'], 'boom/short', -2, 0, {}], [T['land'] + .01, 'crisp_packet/rustle', -8, 0, dict(at='start', cut=.5, fade=.3, rate=.9)], [T['land'] + .03, 'step/leaves', -7, 0, dict(at='start', rate=.9)], [T['land'] + .10, 'cloth/rustle', -10, .1, {}], [T['land'] + .30, 'success/done', -13, 0, {}]]
for i, t in enumerate((8.12, 8.34, 8.52, 8.77, 8.95, 9.20, 9.44, 9.95, 10.3, 11.0, 11.9, 12.7)): CUES += [[t, ('flick/paper', 'page/turn', 'step/grass')[i % 3], -19 - (i > 7) * 3, (-.7, .6, -.2, .5, -.5, .1, .7, -.6, .4, -.4, .6, -.2)[i], dict(rate=1.1 + .07 * (i % 4), cut=.3, fade=.2, lp=7000)]]
CUES += [[8.22, 'whoosh/airy', -14, -.2, dict(at='peak')], [8.60, 'own/shimmer', -19, .2, {}]]
# the card
CUES += [[T['card'] + .16, 'whoosh/sweep', -8, 0, dict(at='peak')], [T['card'] + .10, 'step/leaves', -11, 0, dict(at='start', rate=1.1, cut=.4, fade=.2)], [T['card'] + .30, 'paper/card', -4, 0, {}], [T['card'] + .32, 'pop/pluck', -9, 0, dict(rate=.8)], [10.20, 'whoosh_big/swell', -9, 0, dict(at='peak')], [T['logo'], 'own/swell', -13, 0, dict(at='start')], [T['logo'] + .02, 'own/glint', -9, .1, {}], [T['logo'] + .05, 'cut_hit/sub', -9, 0, {}], [T['logo'] + .05, 'bass_drum/orchestral', -8, 0, dict(cut=1.5, fade=1.2)]]
CUES += [[T['say'] + .12 * i + .06, 'tick/soft', -15, .2 - .13 * i, {}] for i in range(4)] + [[T['say'] + .42, 'success/fifth', -12, 0, {}], [T['say'] + .70, 'own/shimmer', -18, -.1, {}]]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact')): c[4].setdefault('hp', 42)
