# «محد يشوفني»: a wet finger on cold glass and nobody there; then one wide wipe and the room is warm. Real effects, no music
DUR = 6.4; LUFS = -16; CEIL = .62; CUES = []; PACK = []; L, G, F = 'c/lolli/', 'c/gift/', dict
def add(*c): CUES.extend(c)
def pack(*c): PACK.extend(c)
def hit(t, g=0., r=1.): add([t, 'impact/deep', -4 + g, 0, F(at='start', cut=1.1, fade=.8, rate=r)], [t, 'kick/punch', -6 + g, 0, F(rate=r)], [t + .01, 'cut_hit/sub', -9 + g, 0, F(at='start', cut=.9, fade=.6)])
hit(.0, -6, .8)
pack([0., G + 'cinematic-tension-drones/tension-drone-043', -15, 0, F(at='start', cut=3.3, fade=.10)], [0., G + 'horror-drones/horror-drone-001', -20, .1, F(at='start', cut=3.3, fade=.10)])
# the finger: each letter its own squeak, right to left
for t, d, r, p in ((.02, .20, 1.05, .25), (.24, .26, .92, .18), (.52, .22, 1.12, .05), (.76, .30, .86, -.1), (1.34, .24, 1.0, .35), (1.60, .20, 1.16, .2), (1.84, .30, .90, .05), (2.16, .24, 1.08, -.1), (2.42, .32, .84, -.25)):
    add([t, 'marker/whiteboard', -9, p, F(at='start', cut=d, fade=.06, rate=r * 1.25, hp=700, pan2=p - .1)], [t, 'hands/rub', -15, p, F(at='start', cut=d, fade=.08, rate=.8, lp=2600)])
for t, p in ((.98, .1), (1.5, .3), (2.55, 0.), (3.0, -.3)): pack([t, L + '09-bubbles/bubble-08-water-drop-plink', -16, p, F(rate=.9 + .1 * p)])
add([2.95, 'impact/suck', -12, 0, F(at='end', cut=.4)])
# the wipe: a whole palm, twice across
add([3.34, 'wipers/sweep', -4, .4, F(at='start', cut=.62, fade=.14, rate=1.3, pan2=-.4)], [3.34, 'hands/rub', -5, .4, F(at='start', cut=.60, fade=.15, rate=.9, pan2=-.4)], [3.46, 'whoosh/heavy', -8, .3, F(at='peak', rate=.95, pan2=-.4)], [3.66, 'swish/fast', -8, -.3, F(at='peak', rate=.8, pan2=.3)], [3.98, 'kick/deep', -8, 0, F(cut=.4, fade=.25)])
pack([3.52, L + '02-whooshes/whoosh-09-air-soft-medium-l-r', -11, 0, F(at='peak')])
# the fruit comes through the glass, drops on the keys, rolls off
add([4.34, 'impact/suck', -9, 0, F(at='end', cut=.3)], [4.52, 'whoosh/heavy', -5, 0, F(at='peak', rate=.78)], [4.46, 'splash/plunge', -9, 0, F()], [4.91, 'hit/wood', -5, .05, F(rate=.72, lp=2400)], [4.91, 'typing_key/thock', -4, .05, F(rate=.7)], [5.11, 'hit/wood', -13, .1, F(rate=.8, lp=2000)], [5.12, 'typing_key/thock', -11, .1, F(rate=.8)], [5.2, 'rumble/quake', -20, .1, F(at='start', cut=1.0, fade=.5, rate=2.2, lp=700)]); hit(4.90, -2., 1.); pack([4.44, L + '14-foley-and-typing/foley-08-water-drops', -9, .1, F(at='start', cut=1.5, fade=.7)])
add([0, 'room_tone/quiet', -21, 0, F(at='start', cut=6.4, fade=.6)])
