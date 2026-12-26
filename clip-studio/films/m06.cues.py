# «ضايع»: a warm light hums and hurries. Three walls answer three times. It stops: a slow heart, and nothing else.
# One push of light, and a hundred and forty walls fall flat like dominoes; a straight road rings; one click; the logo
import json, os, random
LUFS = -14.5; CEIL = .70; R = random.Random(6); DIVE, A, B, C_, STOP, LOST, FALL, ROAD, RUN, HIT, SAY, CLOSE, LOGO = 1.36, 2.52, 4.62, 6.50, 7.66, 7.80, 8.60, 9.46, 10.00, 11.10, 11.42, 13.02, 13.28; DUR = 15.4
C = CUES = [[-.02, 'boom/short', -5, 0, {}], [0, 'cut_hit/sub', -8, 0, {}], [.0, 'own/hum', -15, 0, dict(cut=1.6, fade=.5)], [.02, 'own/shimmer', -14, .1, {}], [.14, 'swish/soft', -16, 0, dict(at='peak')],
  [.62, 'whoosh/soft', -12, .1, dict(at='peak', pan2=-.4)], [1.10, 'whoosh/airy', -12, -.1, dict(at='peak', pan2=-.6)], [DIVE + .42, 'whoosh_big/jet', -4, 0, dict(at='peak', rate=.95)], [DIVE + .40, 'whoosh/deep', -8, 0, dict(at='peak')], [DIVE + .86, 'cut_hit/sub', -10, 0, {}]]
# three dead ends: run up, knock, the wall lights and answers, the eye swings round with the light
def end_(t, ans): return [[t - .02, 'whoosh_fast/tight', -7, 0, dict(at='end', cut=.5, fade=.03)], [t, 'hit/metal', -8, 0, dict(rate=.72)], [t, 'cut_hit/punch', -5, 0, {}], [t + .01, 'glass/knock', -8, 0, dict(rate=.8, cut=.3, fade=.2)], [t + .02, 'switch/heater', -9, 0, dict(cut=.12, fade=.05)], *ans, [t + .70, 'whoosh_big/swell', -7, .5, dict(at='peak', rate=1.35, pan2=-.4)], [t + .74, 'whoosh/spin', -13, -.4, dict(at='peak', pan2=.5)]]
C += end_(A, [[A + .06, 'buzzer/deny', -10, 0, {}]]) + end_(B, [[B + .05, 'error/double', -9, 0, {}], [B + .05, 'ui/error_buzz', -17, 0, {}]]) + end_(C_, [[C_ + .06 + .11 * k, 'tick/glass', -11 - k, 0, dict(rate=.9 + .1 * k)] for k in range(3)] + [[C_ + .05, 'warning/pulse', -14, 0, dict(cut=.4, fade=.2)]])
for t, p in ((3.48, .4), (3.98, .5), (5.36, -.4), (5.92, -.5), (7.14, .5)): C += [[t, 'whoosh/fast', -10, -p, dict(at='peak', rate=1.1, pan2=p)], [t + .02, 'whoosh/low', -14, p, dict(at='peak')]]
# it stops
C += [[STOP - .06, 'power_down/fall', -10, 0, dict(rate=.8)], [LOST - .10, 'own/hum', -18, 0, dict(cut=.8, fade=.3, rate=.7)], [LOST + .06, 'kick/deep', -9, 0, dict(cut=.3, fade=.2, lp=900)], [LOST + .24, 'kick/deep', -13, 0, dict(cut=.3, fade=.2, lp=700)], [FALL - .06, 'riser/snatch', -9, 0, dict(at='end', cut=.45, fade=.02)]]
# the push, and the walls
C += [[FALL, 'boom/deep', -2, 0, {}], [FALL, 'cut_hit/punch', -4, 0, {}], [FALL + .02, 'bass_drum/orchestral', -5, 0, dict(cut=1.6, fade=1.2)], [FALL + .10, 'rumble/quake', -13, 0, dict(cut=1.5, fade=.8)], [FALL + .45, 'whoosh_big/gust', -7, -.4, dict(at='peak', pan2=.4)]]
W = sorted(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm06/walls.json')))); L = -9
for t, x, d in W:
    if t + .46 - L < .021: continue
    L = t + .46; C.append([L, R.choice(('land/wood', 'heavy_drop/floor', 'book/shut', 'land/wood', 'door/slam')), -9 - d * .72 - 2 * R.random(), max(-.9, min(.9, x / 9)), dict(rate=R.uniform(.72, 1.15), cut=.26, fade=.18, lp=max(1800, 9000 - d * 420))])
C += [[ROAD - .04, 'own/rise', -9, 0, dict(at='start')], [ROAD + .02, 'gem/sparkle', -14, 0, {}], [ROAD + .10, 'own/shimmer', -12, 0, {}], [ROAD + .06, 'cut_hit/sub', -10, 0, {}]]
C += [[HIT - .03, 'riser/rush', -8, 0, dict(at='end', cut=1.1, fade=.03, fade_in=.4)], [HIT - .02, 'whoosh_big/jet', -4, 0, dict(at='peak', rate=1.1)], [HIT, 'success/click', -5, 0, {}], [HIT + .005, 'boom/short', -4, 0, {}], [HIT + .01, 'kick/deep', -6, 0, dict(cut=.6, fade=.4)], [HIT + .08, 'own/glint', -9, 0, {}]]
C += [[SAY + .03, 'whoosh/soft', -14, 0, dict(at='peak')], [SAY + .44, 'whoosh/soft', -17, 0, dict(at='peak')]] + [[SAY + .1 + .19 * k, ('own/pluck', 'tick/glass')[k % 2], -17 - (k % 3), (-.3, .2, 0, .35)[k % 4], dict(rate=1 + .06 * (k % 5))] for k in range(8)]
C += [[CLOSE + .20, 'whoosh/heavy', -8, 0, dict(at='peak')], [LOGO - .01, 'riser/snatch', -10, 0, dict(at='end', cut=.5, fade=.02)], [LOGO + .02, 'bass_drum/orchestral', -4, 0, dict(cut=1.8, fade=1.4)], [LOGO + .04, 'own/shimmer', -14, 0, {}], [LOGO + .02, 'cut_hit/sub', -7, 0, {}]] + [[LOGO + .36 + .13 * k, 'tick/wood', -19, .3 - .15 * k, {}] for k in range(4)]
