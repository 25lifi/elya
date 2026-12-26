# «٣ ثواني»: a heavy knock and a ticking clock; the bad page rattles with pop-ups until everything drops to one heartbeat;
# the tape runs back; then the same clock, warm and tidy: the burger lands, the words settle, one satisfying press
import random
CEIL = .70; LUFS = -14.5; R = random.Random(3); A, OUT, REW, B, DONE, SAY, CLOSE, LOGO = 1.10, 4.10, 5.20, 6.24, 9.24, 9.62, 11.62, 12.02; DUR = 14.2
C = CUES = [[.01, 'boom/deep', -4, 0, dict(cut=1.0, fade=.7)], [.01, 'kick/punch', -6, 0], [.03, 'cut_hit/rumble', -9, 0], [.04, 'whoosh/heavy', -10, -.3, dict(at='peak', rate=1.2, pan2=.3)]]
C += [[.10 + .055 * k, 'tick/metal', -22, -.6 + .15 * k, dict(rate=1.4 + .06 * k, cut=.05, fade=.03)] for k in range(8)]                                             # the marks light up
C += [[A - .02, 'riser/snatch', -13, 0, dict(at='end', cut=.45, fade=.02)]]
# take one: real seconds, a dry clock, and things nobody asked for
for s in range(3): C += [[A + s, 'kick/deep', -5 + s, 0, dict(cut=.5, fade=.3)], [A + s, 'tick/metal', -7, 0, dict(rate=.7)], [A + s, 'whoosh_fast/tight', -14, .4, dict(at='peak', pan2=-.4)]]
C += [[A + s / 4, 'tick/wood', -19 + s * .5, (-.25, .25)[s % 2], dict(rate=1.0 if s % 2 else 1.25)] for s in range(12) if s % 4]
for i, (d, p) in enumerate([(.34, .1), (1.10, -.2), (1.52, -.3), (1.90, .3), (2.16, -.4), (2.38, .4), (2.56, 0)]): C += [[A + d, 'own/pop' if False else 'toggle/key_down', -8 + .5 * i, p, dict(rate=.8 + .07 * i)], [A + d + .01, 'land/wood', -14 + .7 * i, p, dict(rate=1.3, cut=.2, fade=.1)], [A + d + .02, 'glass/tap', -19 + .6 * i, p, dict(rate=1.1 + .1 * (i % 3))]]
C += [[A + d, 'cards/shuffle', -20, 0, dict(cut=.12, fade=.06)] for d in (1.10, 1.52, 1.90, 2.38)] + [[OUT - .02, 'rise/air', -9, 0, dict(at='end', cut=1.3, fade=.03, fade_in=.8)]]
C += [[OUT + .10, 'cut_hit/sub', -3, 0], [OUT + .12, 'boom/short', -8, 0], [OUT + .30, 'whoosh_big/jet', -5, 0, dict(at='peak', rate=1.25)], [OUT + .46, 'whoosh/heavy', -12, .1, dict(at='peak', rate=1.3)]]
C += [[OUT + .62, 'kick/deep', -9, 0, dict(rate=.8, cut=.35, fade=.2)], [OUT + .80, 'kick/deep', -14, 0, dict(rate=.75, cut=.35, fade=.2)]]                                  # one heartbeat, nobody there
# backwards
C += [[REW - .28, 'click/mouse', -6, 0, dict(rate=.7)], [REW - .27, 'tick/metal', -12, 0], [B - .04, 'whoosh_big/reverse', -5, .6, dict(at='end', cut=1.0, fade=.02, fade_in=.2, pan2=-.6)], [B - .02, 'riser/rush', -9, 0, dict(at='end', cut=.8, fade=.02)]]
C += [[REW + .10 + (k / 22) ** .8 * .84, ('tick/wood', 'tick/metal', 'glitch/data')[k % 3], -17, (-.5, .5)[k % 2], dict(rate=1.2 + .05 * k, cut=.05, fade=.03)] for k in range(22)]
# take two: the same clock, warm; three things land in time
C += [[B + .02, 'bass_drum/orchestral', -6, 0, dict(cut=1.0, fade=.8)], [B + .04, 'own/shimmer', -15, 0], [B + .20, 'whoosh/heavy', -9, 0, dict(at='peak', rate=1.1)], [B + .34, 'land/wood', -6, 0, dict(rate=.75)], [B + .36, 'cloth/rustle', -18, 0, dict(rate=1.2, cut=.3, fade=.2)]]
for s in range(3): C += [[B + s, 'tick/glass', -9, 0, dict(rate=.8 + .1 * s)], [B + s, 'kick/deep', -9, 0, dict(rate=1.1, cut=.4, fade=.25)]]
C += [[B + s / 4, 'tick/glass', -23, (-.25, .25)[s % 2], dict(rate=1.2)] for s in range(12) if s % 4]
C += [[B + 1.02, 'whoosh/soft', -13, 0, dict(at='peak', rate=1.2)]] + [[B + 1.04 + .09 * k, 'tick/wood', -14, .3 - .3 * k, dict(rate=1.1)] for k in range(3)]
C += [[B + 2.02, 'whoosh_fast/crisp', -12, 0, dict(at='peak')], [B + 2.10, 'toggle/key_down', -10, 0, dict(rate=.8)], [B + 2.50, 'click/mouse', -5, 0, dict(rate=.75, lp=7000)], [B + 2.50, 'cut_hit/sub', -8, 0], [B + 2.62, 'swish/soft', -12, 0, dict(at='peak', rate=1.2)], [B + 2.98, 'own/glint', -8, 0], [B + 2.98, 'glass/tap', -8, 0, dict(rate=1.35)]]
# the close
C += [[DONE + .36, 'whoosh/heavy', -9, .4, dict(at='peak', pan2=-.4)], [DONE + .44, 'boom/short', -13, 0]]
C += [[SAY + d, 'tick/wood', -14, p, dict(rate=1.0)] for d, p in ((.02, .2), (.12, -.2), (.40, .2), (.50, -.2))] + [[SAY + .88, 'bass_drum/orchestral', -5, 0, dict(cut=1.3, fade=1.0)], [SAY + .88, 'cut_hit/punch', -9, 0]]
C += [[LOGO - .01, 'rise/reverse', -11, 0, dict(at='end', cut=.5, fade=.02)], [LOGO + .02, 'whoosh/heavy', -8, 0, dict(at='peak', rate=.9)], [LOGO + .08, 'bass_drum/orchestral', -4, 0, dict(cut=1.8, fade=1.4)], [LOGO + .10, 'own/shimmer', -15, 0]] + [[LOGO + .36 + .12 * k, 'tick/wood', -19, .3 - .15 * k, {}] for k in range(4)] + [[LOGO + .86, 'tick/glass', -12, -.2, {}]]
C[:] = [c if len(c) == 5 else c + [{}] for c in C]
