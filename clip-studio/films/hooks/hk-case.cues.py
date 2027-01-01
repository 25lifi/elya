# «مين طرد العميل؟»: a torch, a siren far outside, a camera that fires on every fact. Real effects, no music
DUR = 6.4; LUFS = -16; CEIL = .62; CUES = []; PACK = []; L, G, F = 'c/lolli/', 'c/gift/', dict
def add(*c): CUES.extend(c)
def pack(*c): PACK.extend(c)
def hit(t, g=0., r=1.): add([t, 'impact/deep', -4 + g, 0, F(at='start', cut=1.1, fade=.8, rate=r)], [t, 'kick/punch', -6 + g, 0, F(rate=r)], [t + .01, 'cut_hit/sub', -9 + g, 0, F(at='start', cut=.9, fade=.6)])
def flash(t, g=0., p=0.): add([t, 'success/shutter', -2 + g, p, F()], [t, 'camera/shutter', -5 + g, p, F(rate=1.05)], [t + .24, 'cymbal/reverse', -30 + g, p, F(at='start', cut=.5, fade=.3, rate=1.8, hp=5000)]); pack([t, G + 'transition-camera-flashes/camera-flash-009', -6 + g, p, F()]); hit(t, -3 + g, 1.)
add([.10, 'switch/push', -1, .3, F(at='start')], [.10, 'kick/deep', -12, .2, F(cut=.2, fade=.12)], [.50, 'whoosh/low', -12, -.1, F(at='peak', rate=.9, pan2=.2)])
pack([0., G + 'cinematic-tension-drones/tension-drone-043', -12, 0, F(at='start', cut=6.4, fade=.5)])
add([0., 'siren/pass', -22, -.6, F(at='start', cut=6.0, fade=1.6, rate=.94, lp=900, verb=.5, pan2=.5)])
for t, p in ((.34, -.4), (.86, -.15)): add([t, 'step/floorboard', -12, p, F(rate=.85, lp=2600)])
flash(1.42, 1., -.2)
# the cut to the screen that never opens: its little tick goes on and on
add([2.40, 'whoosh/heavy', -8, 0, F(at='peak', rate=1.1)]); flash(2.52, 0., .2)
for i in range(6): add([2.72 + .24 * i, 'tick/glass', -17, .1, F(rate=.72 if i % 2 else .8, cut=.1, fade=.05)])
add([2.86, 'paper/card', -8, -.3, F()], [4.16, 'whoosh/heavy', -8, 0, F(at='peak', rate=1.1)]); flash(4.32, 0., -.2)
# the reading glass slides in over the small words
add([4.62, 'swish/soft', -10, .5, F(at='peak', rate=.7, pan2=-.1)], [4.98, 'glass/tap', -9, .05, F(rate=.8)], [5.0, 'pencil/write', -17, 0, F(at='start', cut=1.1, fade=.4, rate=.8)])
add([0, 'room_tone/quiet', -21, 0, F(at='start', cut=6.4, fade=.6)])
