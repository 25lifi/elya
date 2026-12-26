# «تفصيل»: so close that thread has a voice; needle, chalk, silk, machine; one quiet press, and the cloth breathes
import random
LUFS = -15.5; DUCK, VOICE = -11, -13.5; DUR = 10.9; T_P = 6.2; R = random.Random(5)
C = CUES = [[0.0, 'room_tone/quiet', -25, 0, dict(at='start', cut=10.9, fade=.3)]]
# the needle bursts through and pulls the thread
C += [[.02, 'pop/soft', -3, 0, dict(rate=.7)], [.02, 'pen/cap', -6, 0, dict(rate=1.3, cut=.12)], [.02, 'hit/drop', -8, 0, dict(rate=1.4)], [.10, 'zip_tie/pull', -9, -.3, dict(cut=.7, rate=1.1, pan2=.5)], [.12, 'slide/paper', -10, .2, dict(rate=.8)]]
C += [[1.00, 'whip/crack', -19, 0, dict(cut=.1, rate=1.3)], [1.02, 'belt/buckle', -8, 0, dict(cut=.2)], [1.10, 'pop/soft', -7, .1, dict(rate=.8)], [1.14, 'zip_tie/pull', -11, .3, dict(cut=.5, rate=1.35, pan2=-.4)], [1.66, 'leather/grab', -5, 0, dict(rate=.8)], [1.66, 'hit/drop', -7, 0, dict(rate=1.2)]]
# chalk
C += [[t, 'pencil/write', -9, p, dict(at='start', cut=c, fade=.05, rate=.8, pan2=-p)] for t, c, p in ((1.74, .24, -.6), (2.02, .22, .6), (2.28, .20, -.5))]
# silk lands three times
C += [[t - .05, 'cloth/flag', -9, p, dict(cut=.3, fade=.15, rate=.85)] for t, p in ((2.55, -.2), (2.86, -.5), (3.06, .5))] + [[t, 'bag/drop', -3, p, dict(rate=.8)] for t, p in ((2.62, 0), (2.93, -.4), (3.13, .4))] + [[t, 'drop/sack', -8, p] for t, p in ((2.62, 0), (2.93, -.4), (3.13, .4))]
# the machine along the edge, faster and slower
t = 2.70
while t < 4.20: u = (t - 2.7) / 1.5; C += [[t, 'stapler/press', -13, -.5 + u, dict(cut=.055, rate=1.5 + .15 * R.random())], [t + .018, 'typewriter/key', -19, -.5 + u, dict(cut=.05, rate=1.2)]]; t += .062 + .022 * (2 * u - 1) ** 2
# the word is embroidered, thread by thread
t = 4.02
while t < 5.45: u = (t - 4.0) / 1.45; C += [[t, 'toggle/micro', -13, .6 - 1.2 * u, dict(rate=.7 + .25 * R.random())], [t, 'slide/paper', -23, .6 - 1.2 * u, dict(cut=.05, rate=1.6)]]; t += .036
C += [[5.45, 'scissors/snip', -6, -.4]]
# hush. the press
C += [[T_P + .02, 'toggle/key_down', -2, 0, dict(rate=.55)], [T_P + .02, 'cut_hit/sub', -1, 0], [T_P + .04, 'bag/drop', -6, 0, dict(rate=.7)], [T_P + .30, 'toggle/key_up', -10, 0, dict(rate=.6)]]
C += [[T_P + .30, 'whoosh/low', -8, 0, dict(at='peak')], [T_P + .10, 'cloth/flag', -8, 0, dict(at='start', cut=.9, fade=.5, rate=.6)], [T_P + .55, 'cloth/rustle', -11, .4, dict(rate=.7)]]
# scroll down to the label, and one last pat
C += [[7.6, 'whoosh/soft', -9, 0, dict(at='peak', rate=.85)], [7.4, 'slide/sweep', -12, 0, dict(rate=.7)], [9.0, 'scissors/snip', -9, -.4], [9.25, 'cloth/rustle', -22, .3, dict(rate=.6)]]
t = 7.97
while t < 8.8: u = (t - 7.97) / .83; C += [[t, 'toggle/micro', -13, .5 - u, dict(rate=.75 + .25 * R.random())], [t, 'slide/paper', -23, .5 - u, dict(cut=.05, rate=1.6)]]; t += .036
