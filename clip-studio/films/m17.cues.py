# «كل ميزة تطلع من الزجاج»: keys of a calendar rise like a wave, a day and an hour are pressed, tiles sink and come forward, a page turns to English, a town grows, night falls, an order arrives at 2:14; elyaweb in the first light
import math
LUFS = -14.5; CEIL = .62; DUR = 15.4
T = dict(day=1.50, times=1.62, time=2.18, booked=2.42, chip=3.98, lang=5.85, map=7.55, route=8.05, pin=8.80, dusk=9.15, cta=10.20, order=10.62, out=11.65, dawn=12.55, logo=13.25)
# the wave: every key answers as it passes under it
CUES = [[.0, 'cut_hit/sub', -4, 0, dict(at='start')], [.0, 'boom/short', -8, 0, dict(at='start', cut=1.2, fade=.8)], [.16, 'whoosh/low', -9, .3, dict(at='peak', rate=1.1)], [.72, 'whoosh/low', -13, -.3, dict(at='peak', rate=1.25)]]
for r in range(3):
    for q in range(7):
        x, y = (3.0 - q) * .9, -2.0 - r * .79; d = math.hypot(x - 2.6, y + 4.3)
        for t0, g in ((-.20, -9), (.42, -12)):
            t = t0 + d / 6.6
            if t > .0: CUES.append([t, ('typing_key/thock', 'keyboard/mechanical', 'tick/wood')[(q + r) % 3], g - .5 * d, .11 * x, dict(rate=.78 + .05 * r + .035 * ((q * 3 + r) % 5))])
CUES += [[1.30, 'whoosh/airy', -10, 0, dict(at='peak', rate=.95)], [1.34, 'whoosh/deep', -9, 0, dict(at='peak', rate=1.1)]]
press = lambda t, p, r=1., g=0: [[t, 'typing_key/thock', -2 + g, p, dict(rate=.72 * r)], [t + .003, 'tap/tone', -5 + g, p, dict(rate=.95 * r)], [t + .004, 'kick/deep', -11 + g, p, dict(cut=.25, fade=.15)]]
# a day, an hour, booked
CUES += press(T['day'], -.12) + [[T['day'] + .10, 'own/glint', -15, -.1, dict(rate=.9)]] + [[T['times'] + .07 * i + .05, 'slide/panel', -14, .35 - .35 * i, dict(rate=1.35 + .08 * i, cut=.4, fade=.2)] for i in range(3)] + [[T['times'] + .07 * i + .24, 'tick/glass', -13, .35 - .35 * i, dict(rate=.85 + .09 * i)] for i in range(3)]
CUES += press(T['time'], 0, 1.12) + [[T['booked'] - .04, 'swish/soft', -8, 0, dict(at='start', rate=1.1)], [T['booked'] + .10, 'success/fifth', -9, 0, {}], [T['booked'] + .14, 'tick/glass', -11, 0, dict(rate=.7)], [3.44, 'whoosh/soft', -9, 0, dict(at='peak', rate=.9)], [3.62, 'land/soft', -17, 0, dict(rate=1.2)]]
# the filter: a chip, the rest sinks into the glass, two come forward, the fan turns
CUES += press(T['chip'], .15, 1.05) + [[T['chip'] + .10, 'drawer/slide', -9, -.2, dict(at='start', rate=.9, cut=.7, fade=.3)], [T['chip'] + .24, 'whoosh/fast', -8, .25, dict(at='peak', rate=.8)], [T['chip'] + .36, 'whoosh/fast', -9, -.25, dict(at='peak', rate=.86)], [T['chip'] + .50, 'knock/plastic', -7, .3, dict(rate=.8)], [T['chip'] + .61, 'knock/plastic', -8, -.3, dict(rate=.88)], [T['chip'] + .32, 'own/whirr', -15, .3, dict(at='start', rate=.8, cut=1.5, fade=.7)]]
# the language: a switch, letters go down and others come up, the tiles turn over in a wave
CUES += [[5.28, 'whoosh/airy', -11, 0, dict(at='peak', rate=.95)], [T['lang'] - .02, 'switch/small', -2, -.35, {}], [T['lang'] + .01, 'tap/tone', -8, -.35, {}], [T['lang'] + .22, 'cards/shuffle', -13, 0, dict(at='start', rate=.9, cut=.7, fade=.35)]] + [[T['lang'] + .20 + .075 * i, 'paper/card', -8 - .5 * i, -.45 + .18 * i, dict(rate=.86 + .05 * i)] for i in range(6)] + [[T['lang'] + .62 + .075 * i, 'tick/wood', -9 - .3 * i, .45 - .16 * i, dict(rate=.9 + .06 * i)] for i in range(6)] + [[T['lang'] + .36 + .03 * i, 'tick/soft', -16, -.4 + .07 * i, dict(rate=1. + .03 * i)] for i in range(10)]
# down to the map: the town grows from left to right, the way draws itself, the pin falls
CUES += [[7.36, 'whoosh/deep', -6, .2, dict(at='peak', rate=.9)], [7.42, 'whoosh/airy', -10, -.2, dict(at='peak', rate=.8)], [T['map'] - .02, 'rumble/quake', -11, 0, dict(at='start', rate=1.35, cut=1.0, fade=.6)]] + [[T['map'] + .06 + .031 * i, ('tick/wood', 'tock/wood', 'typing_key/thock', 'dice/throw')[i % 3], -12 - (i * 7 % 4), -.55 + .085 * i, dict(rate=.8 + .11 * (i * 5 % 6))] for i in range(14)]
CUES += [[T['route'], 'pencil/write', -13, -.3, dict(at='start', rate=.8, cut=.75, fade=.15, lp=7000)], [T['route'] + .02, 'own/rise', -17, 0, dict(at='start', rate=1.1, cut=.75, fade=.15)], [T['pin'] - .16, 'swish/fast', -8, .35, dict(at='peak', rate=.85)], [T['pin'], 'knock/plastic', -1, .3, dict(rate=.62)], [T['pin'], 'impact/deep', -9, .15, dict(at='start', cut=.8, fade=.5)], [T['pin'] + .285, 'knock/plastic', -13, .3, dict(rate=.8)], [T['pin'] + .03, 'own/glint', -14, .3, dict(rate=.8)]]
# the light goes; crickets; one press in the dark, the phone answers
CUES += [[T['dusk'] + .08, 'power_down/fall', -15, 0, dict(at='start', rate=.7, lp=3800)], [T['dusk'] + .45, 'whoosh/low', -7, 0, dict(at='peak', rate=.7)], [T['dusk'] + .55, 'switch/lamp', -9, .4, {}], [T['dusk'] + .35, 'night/crickets', -21, .3, dict(at='start', cut=3.5, fade=1.0)]]
CUES += press(T['cta'], 0, .92, 1) + [[T['cta'] + .03, 'bass_drum/orchestral', -13, 0, dict(cut=.9, fade=.6)], [T['order'] - .10, 'whoosh/soft', -9, 0, dict(at='peak', rate=.8)], [T['order'] + .04, 'phone/vibrate', -8, 0, dict(at='start', cut=.5, fade=.1)], [T['order'] + .14, 'notify/single', -7, 0, {}], [T['order'] + .30, 'tick/glass', -13, 0, dict(rate=.7)]]
# back, and the morning
CUES += [[12.15, 'whoosh/deep', -6, 0, dict(at='peak', rate=.75)], [12.35, 'whoosh/long', -11, 0, dict(at='peak', rate=.8)], [T['dawn'] + .25, 'own/swell', -13, 0, dict(at='start', rate=.9)], [T['dawn'] + .45, 'chirp/robin', -20, -.4, dict(at='start', cut=2.2, fade=.8)], [T['logo'] - .05, 'cymbal/reverse', -15, 0, dict(at='end')], [T['logo'] + .05, 'whoosh_big/swell', -8, 0, dict(at='peak')], [T['logo'] + .18, 'heavy_drop/floor', -12, 0, dict(at='start', cut=.9, fade=.6)], [T['logo'] + .20, 'own/glint', -10, .1, dict(rate=.75)], [T['logo'] + .72, 'gem/sparkle', -17, 0, dict(rate=.8)], [13.98, 'tick/wood', -12, .1, dict(rate=.8)], [14.07, 'tick/wood', -11, -.1, dict(rate=.72)]]
for c in CUES:
    if c[1].startswith(('boom', 'cut_hit', 'kick', 'bass_drum', 'impact', 'rumble', 'heavy_drop')): c[4].setdefault('hp', 42)
