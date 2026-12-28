# «أوضح؟»: an eye doctor's instrument. Every lens drops in with a heavy click, focus hunts with a small motor, then a blink and the picture opens
LUFS = -14.5; CEIL = .70; DUR = 14.6
K1, K2, K3, READ, MSG, SEEN, Q1, Q2, R1, R2, R3, R4, R5, R6, SNAP, WHAT, RACK, B2, TAP, B3, OUT, LOGO = 1.00, 1.52, 1.96, 2.42, 3.02, 3.95, 4.95, 5.72, 6.36, 6.62, 6.84, 7.02, 7.17, 7.30, 7.62, 8.02, 8.52, 9.24, 10.02, 10.70, 12.04, 12.52
# one lens swung into place: the arm, the clunk, the latch, the dial's notch
def lens(t, db=0, p=.2, r=1.0, heavy=True): return [[t - .05, 'whoosh_fast/tight', -15 + db, p, dict(at='peak', pan2=-p, rate=1.1 * r)], [t + .03, 'lock/latch', -6 + db, -p * .5, dict(rate=.80 * r)], [t + .035, 'switch/heater', -10 + db, p * .5, dict(rate=.72 * r, cut=.3, fade=.15)], [t + .10, 'dial/click', -12 + db, 0, dict(rate=.9 * r)]] + ([[t + .03, 'kick/deep', -10 + db, 0, dict(cut=.35, fade=.25)]] if heavy else [])
def motor(t, d, db=0, r=1.0): return [[t, 'own/whirr', -17 + db, 0, dict(at='start', rate=r, cut=d, fade=d * .5)]]
C = CUES = [[-.02, 'boom/short', -5, 0, {}], [0, 'whoosh_big/swell', -8, .3, dict(at='peak', pan2=-.3)], [.02, 'ratchet/wrench', -11, .2, dict(cut=.62, fade=.2, rate=1.25, pan2=-.2)], [.56, 'switch/industrial', -9, 0, dict(cut=.5, fade=.35, rate=1.1)], [.57, 'cut_hit/sub', -9, 0, {}], *motor(.10, .5, 2, 1.1)]
C += lens(K1, 0, .3) + motor(K1 + .12, .30) + lens(K2, -1, -.3, 1.06) + motor(K2 + .12, .24, 0, 1.12) + lens(K3, 0, .3, .96) + motor(K3 + .12, .24, 0, .95)
C += lens(READ, 2, -.2, 1.02) + [[READ + .05, 'own/zip', -11, 0, {}], [READ + .10, 'own/glint', -13, .2, {}], [READ + .06, 'cut_hit/sub', -9, 0, {}]] + motor(READ + .10, .40, 1, 1.2)
C += [[MSG + .10, 'boom/deep', -8, 0, dict(cut=.9, fade=.6)], [MSG + .10, 'tick/glass', -17, .2, dict(rate=.7)]]
C += lens(SEEN, 1, .3, .92) + motor(SEEN + .12, .5, 0, .85) + [[SEEN + .10, 'power_down/fall', -14, 0, dict(rate=.8, cut=.8, fade=.5)]]
C += lens(Q1, 0, -.3) + motor(Q1 + .12, .35, 0, 1.05) + lens(Q2, 0, .3, 1.08) + motor(Q2 + .12, .35, 0, 1.15)
for i, t in enumerate((R1, R2, R3, R4, R5, R6)): C += lens(t, -1 + i * .35, (-.4, .4)[i % 2], 1.04 + i * .055, i % 2 == 0)
C += [[SNAP - .10, 'riser/snatch', -7, 0, dict(at='end', cut=1.0, fade=.02)], [SNAP - .10, 'camera/shutter', -9, 0, dict(rate=.8)]]
# the picture opens
C += [[SNAP, 'boom/heavy', -2, 0, {}], [SNAP, 'cut_hit/punch', -4, 0, {}], [SNAP + .02, 'gong/hit', -17, 0, dict(cut=1.6, fade=1.3, rate=1.5)], [SNAP + .12, 'whoosh_big/swell', -7, -.3, dict(at='peak', pan2=.3)], [SNAP + .06, 'pan/sizzle', -12, .1, dict(cut=.95, fade=.6)], [SNAP + .04, 'own/shimmer', -13, 0, {}]]
C += [[WHAT + .28, 'lock/latch', -13, .1, dict(rate=1.2)], [RACK + .12, 'own/zip', -10, .3, dict(rate=.8, pan2=-.3)], [RACK + .02, 'whoosh/soft', -11, -.3, dict(at='start', pan2=.3)], [RACK + .24, 'cutlery/plate', -13, .3, {}], [RACK + .26, 'glass/tap', -14, -.3, {}]] + motor(RACK, .34, 3, .9)
C += [[B2, 'whoosh/fast', -6, .6, dict(at='peak', pan2=-.6)], [B2 + .05, 'whoosh/low', -11, .4, dict(at='peak', pan2=-.4)], [B2 + .34, 'dial/click', -12, 0, {}]] + motor(B2 + .05, .34, 2, 1.1) + [[B2 + .46, 'lock/latch', -14, .1, dict(rate=1.2)]]
C += [[TAP, 'click/trackpad', -3, .05, {}], [TAP + .005, 'kick/deep', -8, 0, dict(cut=.3, fade=.2)], [TAP + .03, 'own/pluck', -10, .1, {}], [TAP + .06, 'own/swish', -15, 0, {}]]
C += [[B3, 'whoosh/fast', -6, -.6, dict(at='peak', pan2=.6)], [B3 + .05, 'whoosh/low', -11, -.4, dict(at='peak', pan2=.4)], [B3 + .30, 'metal/drop', -17, .3, dict(rate=.7, cut=.7, fade=.4)], [B3 + .62, 'own/zip', -12, .4, dict(rate=.7, pan2=-.5)], [B3 + .92, 'boom/deep', -8, 0, dict(cut=.8, fade=.6)], [B3 + .46, 'lock/latch', -14, .1, dict(rate=1.2)]] + motor(B3 + .20, .72, 2, .85)
# everything opens into light, and closes into the name
C += [[OUT, 'whoosh_big/swell', -6, .4, dict(at='peak', pan2=-.4)], [OUT + .04, 'own/shimmer', -11, .2, {}], [LOGO - .02, 'riser/snatch', -9, 0, dict(at='end', cut=.5, fade=.02)]] + motor(LOGO - .20, .50, 3, 1.25)
C += lens(LOGO + .12, 0, .2, .96) + [[LOGO + .10, 'boom/deep', -4, 0, {}], [LOGO + .12, 'cut_hit/sub', -7, 0, {}], [LOGO + .16, 'own/glint', -10, .2, {}], [LOGO + .72, 'own/shimmer', -16, -.2, dict(rate=1.2)], [LOGO + .72, 'tick/glass', -17, .2, {}]]
CUES = C
