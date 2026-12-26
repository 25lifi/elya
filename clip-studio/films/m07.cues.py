# «نبض»: a monitor beeps twice and goes flat over a dead page. A charge climbs, «ابعدوا!», the shock. One heart, and with every beat a site opens with a sound of its own product
LUFS = -14.5; CEIL = .70; DUR = 15.0
M1, M2, FLAT, DEAD, CH, CL, SH, B1, B2, B3, B4, G, H1, H2, H3, H4, CLOSE, LOGO = .16, .84, 1.46, 1.60, 2.72, 3.22, 4.10, 5.02, 6.10, 7.02, 7.84, 8.62, 9.72, 10.52, 11.32, 12.12, 12.62, 12.90
def heart(t, db=0, big=False): return [[t, 'own/lub', -3 + db, 0, {}], [t + .20, 'own/dub', -8 + db, 0, {}]] + ([[t, 'bass_drum/orchestral', -9 + db, 0, dict(cut=.9, fade=.6, lp=500)]] if big else [])
C = CUES = [[-.02, 'boom/short', -7, 0, {}], [0, 'whoosh_fast/tight', -9, .6, dict(at='peak', pan2=-.2)], *heart(M1, 0, True), [M1, 'own/beep', -10, 0, {}], [M1 + .30, 'whoosh/low', -16, .3, dict(at='peak', pan2=-.4, cut=.5, fade=.3)], *heart(M2, -4), [M2, 'own/beep', -11, 0, {}]]
# flat
C += [[FLAT, 'own/flat', -17, 0, dict(cut=1.42, fade=.35)], [FLAT + .02, 'power_down/fall', -12, 0, dict(rate=.7)], [FLAT + .10, 'whoosh/deep', -12, 0, dict(at='peak')]] + [[DEAD - .1 + .09 * k, 'tick/glass', -20 + (k % 2) * 3, (-.3, .3)[k % 2], dict(rate=.7)] for k in range(6)] + [[DEAD + .06, 'switch/heater', -13, 0, dict(cut=.12, fade=.05)], [DEAD + .1, 'own/hum', -22, 0, dict(cut=1.1, fade=.4, rate=.6)]]
# charge
C += [[CH, 'switch/industrial', -10, 0, dict(cut=.35, fade=.2)], [CH, 'own/charge', -10, 0, dict(at='start')], [CL, 'cut_hit/punch', -5, 0, {}], [CL + .01, 'cut_hit/sub', -9, 0, {}], [SH - .02, 'riser/snatch', -8, 0, dict(at='end', cut=.55, fade=.02)]] + [[CH + .32 + .19 * k, 'own/beep', -18 + k, (-.4, .4)[k % 2], dict(rate=1.1 + .06 * k)] for k in range(6)]
# shock
C += [[SH, 'boom/heavy', -2, 0, {}], [SH, 'own/arc', -5, -.3, dict(pan2=.4)], [SH + .16, 'own/arc', -11, .5, dict(rate=1.25, pan2=-.4)], [SH, 'cut_hit/punch', -3, 0, {}], [SH, 'thunder/crack', -13, 0, dict(cut=.9, fade=.7)], [SH + .02, 'kick/deep', -6, 0, dict(cut=.6, fade=.4)], [SH + .62, 'land/heavy', -8, 0, {}], [SH + .78, 'land/soft', -16, 0, {}]]
# the beats that open the sites; under each, its product
def site(t, db, *own): return heart(t, db, True) + [[t, 'own/beep', -14, 0, {}], [t + .02, 'own/swell', -13, 0, dict(at='start', cut=.7, fade=.3)], [t + .04, 'own/spark', -13, .1, {}], [t + .13, 'whoosh/soft', -11, 0, dict(at='peak')], *own]
C += site(B1, 1, [B1 + .20, 'cup/set', -7, -.2, {}], [B1 + .28, 'spoon/stir', -17, -.3, dict(cut=.6, fade=.3)])
C += site(B2, 0, [B2 + .16, 'pan/sizzle', -13, .2, dict(cut=.75, fade=.45)], [B2 + .24, 'land/soft', -11, .1, {}])
C += site(B3, 0, [B3 + .18, 'glass/set', -8, -.2, {}], [B3 + .34, 'own/glint', -12, -.1, {}])
C += site(B4, 0, [B4 + .18, 'cash_register/open', -12, 0, dict(cut=.75, fade=.4)], [B4 + .30, 'coin/drop', -17, .3, dict(cut=.4, fade=.25)])
for a, b in ((B1 + .50, B2), (B2 + .46, B3), (B3 + .38, B4)): m = (a + b) / 2 + .06; C += [[m, 'whoosh/fast', -9, .5, dict(at='peak', pan2=-.6)], [m + .02, 'whoosh/low', -14, .4, dict(at='peak', pan2=-.4)], [m, 'own/beep', -19, .1, dict(rate=1.05)]]
# every page into one heart
C += [[G + .10, 'whoosh_big/swell', -5, .4, dict(at='peak', pan2=-.4)], [G + .02, 'cards/shuffle', -11, -.5, dict(rate=1.15, pan2=.5)], [G + .40, 'cards/shuffle', -13, .5, dict(rate=.9, pan2=-.4)], [H1 - .02, 'riser/rush', -9, 0, dict(at='end', cut=.95, fade=.03, fade_in=.4)]] + [[G + .20 + .045 * k, 'paper/card', -17 + (k * 7 % 5), ((k * 37) % 17) / 9 - .9, dict(rate=.85 + ((k * 13) % 9) / 14)] for k in range(18)]
C += heart(H1, 3, True) + [[H1, 'boom/deep', -5, 0, {}], [H1, 'cut_hit/sub', -7, 0, {}], [H1 + .02, 'own/shimmer', -13, 0, {}]] + heart(H2, 0, True) + [[H2 + .02, 'whoosh/soft', -15, 0, dict(at='peak')]] + heart(H3, 0, True) + heart(H4, 1, True)
C += [[CLOSE + .18, 'whoosh/heavy', -8, 0, dict(at='peak')], [LOGO - .01, 'riser/snatch', -9, 0, dict(at='end', cut=.5, fade=.02)], [LOGO + .02, 'bass_drum/orchestral', -4, 0, dict(cut=1.7, fade=1.3)], [LOGO + .02, 'cut_hit/sub', -7, 0, {}], [LOGO + .04, 'own/shimmer', -15, 0, {}]] + [[LOGO + .36 + .13 * k, 'tick/wood', -19, .3 - .15 * k, {}] for k in range(3)] + [[LOGO + .95, 'own/lub', -6, 0, {}], [LOGO + 1.15, 'own/dub', -11, 0, {}], [LOGO + .95, 'own/beep', -14, 0, {}]]
