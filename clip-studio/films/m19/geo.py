"""Measures and beats shared by m19's physics (sim.py) and its film (show.py). Centimetres, z up, the camera looks along +y; the glass of the phone is the plane y = 0."""
K = .0175; GW, GH = 390 * K, 844 * K; CZ = 8.4; DEEP = 2.0; FACE = .30; RAMP = 17.; KB = .0106; BD = .42; DUR = 14.8
T = dict(push=2.52, q0=3.62, qs=.56, pick=7.02, qty=7.62, add=8.02, send=8.86, card=9.06, out=11.7, logo=12.35)
def ramp():         # the plinth's sloping front: where it starts, its length
    return (-.32, CZ - GH / 2 - .42), 3.0
def piston(t):      # how far behind the glass the site is
    u = max(0., min(1., (t - T['push'] - .02) / .36)); return DEEP * (1 - u * u * (3 - 2 * u))
