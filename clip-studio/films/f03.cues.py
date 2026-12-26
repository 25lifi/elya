# «الكرة الذهبية»: brass under a rolling ball (the ties tick faster and faster), a held breath in the leap, one deep press, the lid's soft clack, letters standing up
import math
DUR = 14.8
T_LIP, T_HIT, T_LID, T_WORD, T_LOGO, T_HOP, T_STAR = 5.70, 7.10, 7.22, 8.15, 11.95, 12.70, 13.35
C = CUES = [[0.0, 'boom/wide', -11, 0, dict(cut=1.4, fade=.9)], [0.0, 'glass/clink', -12, -.3, dict(verb=.4, cut=.5)], [0.0, 'skateboard/roll', -13, -.4, dict(at='start', cut=1.6, fade=.3, rate=1.35, hp=500, pan2=.4)], [1.55, 'skateboard/roll', -10, .3, dict(at='start', cut=2.5, fade=.3, rate=1.6, hp=450, pan2=-.3)], [3.95, 'skateboard/roll', -10, 0, dict(at='start', cut=1.78, fade=.06, rate=1.9, hp=450, pan2=-.4)]]
t, k = .12, 0
while t < T_LIP - .04:      # the ties under the ball
    v = .20 if t < 1.55 else .105 if t < 3.9 else .085; C.append([t, ('tick/metal', 'tock/glass')[k % 2], -17 if t < 1.6 else -19, .5 * math.sin(t * 4.6), dict(rate=.9 + .03 * (k % 5) + .05 * t, cut=.12, verb=.2)]); t += v; k += 1
C += [[1.95, 'whoosh/soft', -10, -.4, dict(at='peak', pan2=.5)], [2.75, 'whoosh/spin', -14, -.6, dict(cut=1.2, fade=.5, pan2=.6)], [4.3, 'whoosh/fast', -11, .5, dict(at='peak', pan2=-.3)], [5.05, 'whoosh/fast', -10, -.6, dict(at='peak', pan2=.2)]]
C += [[T_LIP + .02, 'metal/drop', -10, 0, dict(cut=.5, fade=.3, rate=1.3)], [T_LIP + .10, 'swoosh/out', -5, 0], [T_LIP + .12, 'fall/sub', -8, 0, dict(cut=1.1, fade=.4)], [T_HIT - .02, 'rise/breath', -5, 0, dict(at='end', cut=.9)], [T_HIT - .03, 'cymbal/reverse', -13, 0, dict(at='end', cut=1.0)]]
C += [[T_HIT, 'boom/wide', 1, 0, dict(cut=2.2, fade=1.5)], [T_HIT, 'switch/push', 0, 0, dict(rate=.62)], [T_HIT, 'title/bag', -2, 0, dict(at='peak')], [T_HIT, 'glass/clink', -10, 0, dict(verb=.5)], [T_HIT + .40, 'tick/metal', -10, 0], [T_HIT + .60, 'tick/metal', -15, 0]]
C += [[T_LID + .02, 'lock/latch', -9, 0, dict(rate=1.2)], [T_LID + .25, 'slide/panel', -10, 0, dict(at='peak', rate=.8)], [T_LID + .62, 'toggle/key_down', -9, 0, dict(rate=.7)], [T_LID + .3, 'heal/glow', -10, 0, dict(verb=.4)], [7.75, 'whoosh/deep', -9, 0, dict(at='peak')]]
C += [[T_WORD + .22 + .06 * k, 'land/heavy', -8, .4 - .25 * k, dict(rate=1.3 + .06 * k, cut=.2)] for k in range(4)]
C += [[9.05, 'click/mouse', -6, .2], [9.35, 'whoosh/soft', -13, .1, dict(at='peak')], [10.35, 'click/mouse', -6, .2], [10.7, 'whoosh/soft', -13, .1, dict(at='peak', rate=1.08)]]
C += [[11.62 + .05 * k, 'swish/air' if 0 else 'whoosh/blade', -13, .4 - .25 * k, dict(at='peak', rate=1 + .06 * k)] for k in range(4)] + [[11.95, 'whoosh/deep', -9, 0, dict(at='peak')]]
C += [[T_LOGO + .16 + .055 * k, 'tick/metal', -8, -.6 + .13 * k, dict(rate=.75 + .03 * k, verb=.3)] for k in range(10)] + [[T_LOGO + .16 + .055 * k, 'tock/wood', -7, -.6 + .13 * k, dict(rate=.8)] for k in range(10)]
C += [[T_HOP, 'jump/spring', -14, 0, dict(rate=1.3, cut=.3)], [T_HOP + .02, 'switch/push', -5, 0, dict(rate=.8)], [T_HOP + .3, 'swoosh/in', -9, 0, dict(at='peak', pan2=.5)], [T_STAR, 'boom/wide', -2, .2, dict(cut=1.4, fade=.9)], [T_STAR, 'coin/bright', -9, .4, dict(verb=.5)], [T_STAR + .02, 'sparkle/burst', -8, .4, dict(verb=.5)], [T_STAR + .1, 'shine/sweep', -12, .6, dict(pan2=-.6, verb=.5)]]
C += [[T_STAR + .30 + .035 * k, 'tock/glass', -14, -.5 + .14 * k, dict(rate=.95 + .05 * k, verb=.4)] for k in range(8)]
