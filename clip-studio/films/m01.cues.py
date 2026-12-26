# «وين موقعك؟»: messages keep popping, a hit under every question, the pile-up, a breath, the fall into the dot, silence;
# a click opens the site; air at each camera whip, a card turning over with a light switch; one last message; the logo
import json, random
LUFS = -14.5; R = random.Random(5); E = json.load(open('/home/user/clip-studio/films/m01/events.json')); T = E['T']; DUR = T['end']
C = CUES = []
SW = T['swap']
for i, t in enumerate(SW):      # each question: a deep knock, and a phone-like pop on top
    C += [[t + .01, 'kick/deep', -5 + i * .6, 0, dict(cut=.5, fade=.3)], [t + .015, 'notify/pop', -9, (-.3, .3, -.4, .4, 0)[i], dict(rate=1.0 + .07 * i, cut=.35, fade=.15)], [t + .012, 'land/wood', -15, 0, dict(rate=.7, cut=.3, fade=.2)]]
for k, (t, x) in enumerate(E['pops']): C += [[t + .05, ('receive/cork', 'like/pop', 'pop/mouth', 'bubblewrap/pop')[k % 4], -19 - 5 * R.random(), max(-.9, min(.9, x)), dict(rate=R.uniform(.85, 1.35), cut=.2, fade=.1)]]
# the camera flies back through them
C += [[T['pull'] + .62, 'whoosh/heavy', -5, 0, dict(at='peak', rate=.62)], [T['pull'] + .55, 'whoosh/low', -8, -.3, dict(at='peak', rate=.9, pan2=.4)], [T['full'] - .28, 'bass_drum/orchestral', -7, 0, dict(cut=1.6, fade=1.2)]]
C += [[T['pull'] + .15 + 1.25 * (i / 34) ** 1.2, ('receive/cork', 'like/pop', 'bubblewrap/pop')[i % 3], -20 - 4 * R.random(), R.uniform(-.8, .8), dict(rate=R.uniform(.9, 1.5), cut=.16, fade=.08)] for i in range(35)]
# you keep answering: three taps of the send key, each heavier
C += [[T['full'] - .42 + d + .04, 'type/mechanical', -11 + g, 0, dict(rate=.9)] for d, g in ((.16, 0), (.5, 1.5), (.84, 3))] + [[T['full'] - .42 + d + .06, 'send/swoosh', -17, p, dict(rate=1.1)] for d, p in ((.16, .3), (.5, 0), (.84, -.3))]
# everything falls into the dot, faster and faster, then nothing
C += [[T['sunk'] + .02, 'cymbal/reverse', -9, 0, dict(at='end', cut=.95, fade=.02)], [T['sink'] + .42, 'whoosh/spin', -10, -.5, dict(at='peak', rate=1.9, pan2=.5)]]
C += [[t, 'tick/glass', -21, R.uniform(-.5, .5), dict(rate=.9 + .9 * k / max(1, len(E['falls'])), cut=.09, fade=.05)] for k, t in enumerate(E['falls'])]
C += [[T['sunk'] + .03, 'cut_hit/sub', -4, 0]]
# «خلّ موقعك يردّ عنك»
A = T['ans']; C += [[A + .22, 'whoosh/airy', -15, 0, dict(at='peak')], [A + .36, 'glass/tap', -9, 0, dict(rate=.8)], [A + .40, 'own/glint', -15, 0, {}], [A + .55, 'tick/wood', -19, .3, {}], [A + .74, 'tick/wood', -19, .1, {}], [A + .88, 'tick/wood', -18, -.2, {}]]
P = T['press']; C += [[P + .02, 'click/mouse', 0, 0, dict(rate=.85)], [P + .02, 'toggle/key_down', -8, 0, {}], [T['w'][0] + .10, 'whoosh/heavy', -5, 0, dict(at='peak', rate=1.1)], [T['w'][0] + .04, 'boom/heavy', -8, 0, dict(cut=.9, fade=.7)]]
# three businesses: the question lands, the card turns over
for i, t in enumerate(T['w']):
    s = (-1, 1, -1)[i]
    if i: C += [[t, 'whip/swish', -8, -.7 * s, dict(at='peak', rate=.8, pan2=.7 * s)], [t + .01, 'whoosh/heavy', -7, .5 * s, dict(at='peak', rate=1.25, pan2=-.5 * s)], [t + .12, 'land/wood', -13, 0, dict(rate=.6, cut=.3, fade=.2)]]
    C += [[t + .22, 'notify/pop', -9, .2 * s, dict(rate=(1.0, 1.08, 1.16)[i], cut=.35, fade=.15)], [t + .64, 'page/turn', -13, 0, dict(at='peak', rate=1.8, cut=.25, fade=.15)], [t + .72, 'toggle/rocker_on', -5, 0, dict(rate=.9)], [t + .74, 'tick/glass', -10, 0, dict(rate=(1.0, 1.12, 1.26)[i])], [t + 1.05, 'swish/fast', -25, 0, dict(rate=.7, lp=4000)]]
C += [[T['w'][0] + .62 + .055 * i, 'clock/tick', -20, 0, dict(rate=1.4, cut=.06, fade=.03)] for i in range(8)]
C += [[T['w'][0] + .03, 'cafe/busy', -30, 0, dict(at='start', cut=1.55, fade=.25)]]
# every answer behind one link
G = T['gal']; C += [[G + .20, 'whoosh/low', -7, 0, dict(at='peak', rate=1.25)], [G + .55, 'glass/tap', -10, 0, dict(rate=.8)], [G + .60, 'own/glint', -16, 0, {}]] + [[G + .26 + .06 * i, 'cards/shuffle', -22, (-.6, .6)[i % 2], dict(rate=1.3, cut=.10, fade=.06)] for i in range(5)]
C += [[T['close'] + .28, 'swish/fast', -8, 0, dict(at='peak', rate=.7)], [T['close'] + .38, 'cymbal/reverse', -14, 0, dict(at='end', cut=.5, fade=.02)], [T['close'] + .40, 'cut_hit/sub', -9, 0]]
# the last question, in a quiet room
Q = T['q']; C += [[Q + .08, 'receive/cork', -11, 0, dict(rate=.8)]] + [[Q + .18 + .16 * i, 'hover/tone', -15, (-.2, 0, .2)[i % 3], dict(rate=.9 + .1 * i)] for i in range(3)] + [[Q + .60, 'notify/pop', -4, 0, dict(rate=.92)], [Q + .60, 'kick/deep', -9, 0, dict(cut=.5, fade=.3)]]
L = T['logo']; C += [[L + .02, 'cymbal/reverse', -12, 0, dict(at='end', cut=.7, fade=.02)], [L + .02, 'whoosh/heavy', -7, 0, dict(at='peak', rate=.9)], [L + .10, 'bass_drum/orchestral', -4, 0, dict(cut=1.8, fade=1.4)], [L + .12, 'own/shimmer', -15, 0, {}], [L + .38, 'tick/wood', -20, .3, {}], [L + .53, 'tick/glass', -14, 0, {}], [L + .68, 'tick/wood', -20, -.3, {}]]
