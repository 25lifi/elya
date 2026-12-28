# «طلعت من الشاشة»: a car in a laptop. Lamps on a relay, a click and a coat of paint, then it drives out: its motor follows its real speed (m10/ev.py), every key it presses is heard
LUFS = -14.5; CEIL = .72; DUR = 14.8
IGN, ON, C, REV, GO, NOSE, STOP, PHONE, COVER, TAP, FLASH, LOGO = .05, 1.50, (2.70, 3.62, 4.52), 5.48, 5.84, 6.36, 9.55, 9.72, 10.42, 11.42, 11.86, 12.16
KEYS = [(6.667, -.53), (6.667, .53), (6.742, -.56), (6.742, .56), (6.875, -.56), (6.875, .56), (7.017, -.5), (7.017, .5), (7.15, -.51), (7.15, .51), (7.25, -.1), (7.25, .54), (7.467, -.53), (7.467, .53), (7.508, -.56), (7.508, .56), (7.575, -.56), (7.575, .56), (7.642, -.5), (7.642, .5), (7.708, -.51), (7.708, .51), (7.767, -.1), (7.767, .54)]
CUES = [[0, 'own/m10car', -5, 0, dict(at='start', fade=.3)]]
# the lamps
CUES += [[IGN, 'switch/industrial', 0, 0, dict(cut=.9, fade=.6)], [IGN, 'cut_hit/punch', -4, 0, {}], [IGN, 'own/arc', -15, -.3, dict(at='start', cut=.08, fade=.03)], [IGN + .15, 'switch/electronic', -5, .3, {}], [IGN + .15, 'own/arc', -16, .3, dict(at='start', cut=.07, fade=.03)], [IGN + .30, 'switch/panel', -2, 0, {}], [IGN + .30, 'boom/deep', -3, 0, dict(cut=1.4, fade=1.0)], [IGN + .30, 'own/swell', -13, 0, dict(at='start')], [IGN + .32, 'own/hum', -20, 0, dict(at='start', cut=1.1, fade=.5, rate=1.5)]]
# the room lights up, the camera backs away
CUES += [[ON, 'switch/industrial', -7, .2, dict(cut=.7, fade=.4, rate=1.15)], [ON, 'boom/heavy', -8, 0, {}], [ON + .11, 'switch/light', -9, -.3, {}], [ON + .55, 'whoosh_big/swell', -11, -.3, dict(at='peak', pan2=.3)], [ON + .18, 'own/shimmer', -17, .2, {}], [ON + .10, 'own/whirr', -25, 0, dict(at='start', rate=.5, cut=2.6, fade=.6)]]
# click, then the colour runs over the body
for k, c in enumerate(C):
    r = 1 + .06 * k
    CUES += [[c, 'click/mouse', -1, -.35, dict(rate=.96 + .03 * k)], [c + .005, 'kick/deep', -12, 0, dict(cut=.25, fade=.15)], [c + .10, 'spray_can/spray', -17, .4, dict(at='start', pan2=-.4, cut=.62, fade=.35, rate=.8 * r, hp=700)], [c + .36, 'whoosh/heavy', -8 + k, .4, dict(at='peak', pan2=-.4, rate=r)], [c + .52, 'own/glint', -14, -.2, dict(rate=r)], [c + .55, 'own/shimmer', -19, -.1, dict(rate=r)]]
# lamps flash with the pedal, and it goes
CUES += [[REV, 'switch/electronic', -13, -.1, {}], [REV + .18, 'switch/electronic', -12, .1, {}], [GO + .02, 'cut_hit/sub', -7, 0, {}], [GO + .30, 'whoosh/low', -8, 0, dict(at='peak')], [NOSE, 'riser/rush', -9, 0, dict(at='end', cut=.8, fade=.02)]]
# through the glass
CUES += [[NOSE, 'cut_hit/punch', -5, 0, {}], [NOSE, 'boom/deep', -5, 0, dict(cut=1.6, fade=1.2)], [NOSE + .01, 'glass/tap', -7, 0, dict(rate=.7, verb=.4)], [NOSE + .02, 'own/swell', -9, 0, dict(at='start')], [NOSE + .10, 'own/shimmer', -11, .3, dict(verb=.4)], [NOSE + .30, 'whoosh_big/swell', -8, .4, dict(at='peak', pan2=-.4)]]
# over the keys, two at a time
for i, (t, x) in enumerate(KEYS): CUES += [[t + (i % 3) * .004, ('keyboard/mechanical', 'toggle/key_down', 'type/mechanical')[i % 3], -7 - (i * 5 % 4), x * 1.1, dict(rate=.82 + (i * 7 % 5) * .05)]]
# off the edge: front wheels, back wheels
for t, a in ((7.80, 0), (8.17, 2)): CUES += [[t, 'land/soft', -5 + a, 0, {}], [t + .003, 'own/thud', -7 + a, 0, {}], [t + .006, 'dumbbell/place', -14 + a, 0, dict(rate=1.2, cut=.4, fade=.3)]]
CUES += [[8.10, 'whoosh/heavy', -8, .3, dict(at='peak', pan2=-.4)], [8.40, 'tyres/screech', -19, .1, dict(at='start', pan2=-.3, cut=.62, fade=.40, rate=1.12, hp=500)], [8.62, 'whoosh/soft', -13, .2, dict(at='peak', pan2=-.3)], [STOP - .12, 'brake_drum/hit', -21, 0, dict(cut=.4, fade=.3, rate=.8)], [STOP, 'power_down/fall', -17, 0, dict(rate=1.1, cut=.7, fade=.5)]]
# the phone, the tap
CUES += [[PHONE + .22, 'whoosh/heavy', -7, .2, dict(at='peak', pan2=0)], [PHONE + .24, 'whoosh/low', -9, 0, dict(at='peak', rate=1.2)], [COVER, 'tap/tone', -9, 0, {}], [COVER + .01, 'land/soft', -11, 0, dict(rate=1.2)], [COVER + .30, 'whoosh/soft', -16, -.3, dict(at='peak', pan2=.2)], [TAP, 'click/trackpad', -1, 0, {}], [TAP + .005, 'kick/deep', -7, 0, dict(cut=.3, fade=.2)], [TAP + .04, 'own/glint', -11, .1, {}], [FLASH, 'riser/rush', -9, 0, dict(at='end', cut=.45, fade=.02)]]
# the name
CUES += [[FLASH, 'boom/heavy', -4, 0, {}], [FLASH, 'cut_hit/punch', -8, 0, {}], [FLASH + .03, 'own/swell', -9, 0, dict(at='start')], [LOGO + .10, 'whoosh/heavy', -12, 0, dict(at='peak')], [LOGO + .34, 'cut_hit/sub', -7, 0, {}], [LOGO + .34, 'bass_drum/orchestral', -7, 0, dict(cut=1.7, fade=1.4)], [LOGO + .38, 'own/glint', -11, .2, {}], [LOGO + .66, 'own/shimmer', -15, -.2, dict(rate=1.15)]]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum')): c[4].setdefault('hp', 42)
