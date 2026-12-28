# «أي دور؟»: a lift. Steel doors, a motor under the floor, the ding; behind the doors a brick wall, then floors that sound like what they sell
LUFS = -14.5; CEIL = .70; DUR = 15.0
O1, WALL, C1, GO1, O2, C2, O3, C3, O4, C4, O5, TAP, C5, UP, O6, LOGO = .80, 1.16, 2.86, 3.10, 3.92, 5.16, 5.74, 6.86, 7.40, 8.44, 8.94, 9.58, 10.40, 10.62, 11.98, 12.68
def ding(t, db=0, r=1.0): return [[t, 'elevator/ding', -6 + db, .1, dict(rate=r, cut=1.2, fade=.8)]]
def opens(t, db=0): return [[t, 'garage_door/open', -17 + db, 0, dict(at='start', rate=1.8, cut=.5, fade=.25)], [t + .02, 'own/door', -8 + db, 0, dict(at='start', cut=.6, fade=.3)], [t + .05, 'whoosh/heavy', -11 + db, -.4, dict(at='peak', pan2=.4)], [t + .40, 'lock/latch', -11 + db, .3, dict(rate=.7)], [t + .41, 'land/soft', -13 + db, -.3, {}]]
def shuts(t, db=0): return [[t, 'whoosh/soft', -11 + db, .5, dict(at='start', pan2=0)], [t + .25, 'dumbbell/place', -8 + db, 0, dict(rate=.9)], [t + .255, 'gate/metal', -17 + db, 0, dict(cut=.6, fade=.45, rate=1.3)], [t + .26, 'cut_hit/sub', -9 + db, 0, {}]]
def rides(t, d, db=0, r=1.0): return [[t, 'own/hum', -13 + db, 0, dict(at='start', rate=r, cut=d, fade=min(.25, d * .4))], [t, 'own/whirr', -21 + db, 0, dict(at='start', rate=.6 * r, cut=d, fade=min(.25, d * .4))]]
CUES = C = [[-.02, 'boom/short', -7, 0, {}]] + rides(0, .74, 4) + [[.02, 'chain/rattle', -20, .2, dict(cut=.6, fade=.3, rate=.8)]] + [[t, 'own/blip', -15, 0, dict(rate=.8)] for t in (.22, .42, .60)] + [[t, 'whoosh/low', -14, 0, dict(at='peak', cut=.4, fade=.2, rate=1.3)] for t in (.16, .40)] + [[.72, 'dumbbell/place', -9, 0, dict(rate=.75)]]
# the wall
C += ding(O1 - .10, 1) + opens(O1, 3) + [[WALL, 'boom/heavy', -4, 0, {}], [WALL, 'land/concrete', -5, 0, dict(rate=.8)], [WALL + .02, 'cut_hit/punch', -7, 0, {}]] + [[WALL + .10, 'own/zip', -22, .3, dict(rate=.5)], [WALL + .55, 'tick/metal', -20, .4, dict(rate=.5)], [WALL + .95, 'tick/metal', -22, -.3, dict(rate=.45)], [WALL + .30, 'power_down/fall', -13, 0, dict(rate=.75, cut=1.2, fade=.8)], [WALL + 1.0, 'own/hum', -18, 0, dict(at='start', rate=2.0, cut=.6, fade=.3)]]
C += shuts(C1, 2) + rides(GO1, .78, 3, 1.15) + [[GO1 + .25, 'whoosh/low', -13, 0, dict(at='peak')], [GO1 + .55, 'whoosh/low', -13, 0, dict(at='peak', rate=1.1)]]
# the floors, each with the sound of what it sells
def floor(o, c, db, r, *own): return ding(o - .10, db, r) + opens(o, db) + [[o + .10, 'own/swell', -11 + db, 0, dict(at='start', cut=.8, fade=.4)], [o + .18, 'whoosh_big/swell', -13 + db, .3, dict(at='peak', pan2=-.2)], *own] + shuts(c, db)
C += floor(O2, C2, 0, 1.0, [O2 + .40, 'cup/set', -5, -.3, {}], [O2 + .55, 'spoon/stir', -13, -.3, dict(cut=.65, fade=.35)]) + rides(C2 + .20, .36, 1, 1.3)
C += floor(O3, C3, 0, 1.06, [O3 + .42, 'glass/set', -6, .2, {}], [O3 + .52, 'own/glint', -11, .2, {}]) + rides(C3 + .20, .32, 1, 1.4)
C += floor(O4, C4, 0, 1.12, [O4 + .36, 'pot_lid/set', -15, -.2, dict(cut=.4, fade=.3)], [O4 + .50, 'own/shimmer', -14, -.2, {}]) + rides(C4 + .18, .30, 1, 1.5)
C += floor(O5, C5, 0, 1.18) + [[TAP, 'click/trackpad', -2, 0, {}], [TAP + .005, 'kick/deep', -9, 0, dict(cut=.3, fade=.2)], [TAP + .08, 'whoosh_fast/tight', -11, 0, dict(at='start')], [TAP + .30, 'cash_register/open', -7, .1, dict(cut=.9, fade=.6)], [TAP + .30, 'own/spark', -13, 0, {}]]
# up, fast
C += rides(UP, 1.30, 6, 1.7) + [[O6 - .06, 'riser/rush', -8, 0, dict(at='end', cut=1.3, fade=.02)]] + [[UP + .16 + k * .115 - k * k * .0028, 'whoosh/low', -15 + k * .4, (-.3, .3)[k % 2], dict(at='peak', cut=.3, fade=.15, rate=1.2 + k * .06)] for k in range(12)] + [[UP + .10 + 1.1 * (k / 14) ** .6, 'own/blip', -20, 0, dict(rate=.9 + k * .03)] for k in range(14)]
C += ding(O6 - .10, 3, .94) + opens(O6, 1) + [[O6 + .04, 'boom/deep', -4, 0, {}], [O6 + .06, 'own/swell', -7, 0, dict(at='start')], [O6 + .10, 'whoosh_big/swell', -8, -.3, dict(at='peak', pan2=.3)], [O6 + .16, 'own/shimmer', -10, .2, {}]]
C += [[LOGO + .04, 'whoosh/heavy', -11, 0, dict(at='peak')], [LOGO + .32, 'cut_hit/sub', -7, 0, {}], [LOGO + .32, 'bass_drum/orchestral', -7, 0, dict(cut=1.6, fade=1.3)], [LOGO + .36, 'own/glint', -11, .2, {}], [LOGO + .62, 'own/shimmer', -16, -.2, dict(rate=1.2)]]
CUES = C
