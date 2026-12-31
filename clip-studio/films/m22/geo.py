"""m22: the shapes (letters, the terraces round them, the way through them) and the clock of the film."""
import math
import numpy as np
from shapely.ops import unary_union
from shapely.geometry import box, Point, Polygon
from shapely import maximum_inscribed_circle, affinity
from real import polys_of
DUR = 15.6; GAP = 60.; DIST = 34.
T = dict(hit=.30, d0=1.80, spin=2.62, stop=3.60, pill=3.70, d1=4.55, card=5.42, land=5.98, ping=6.55, d2=7.25, i0=8.05, i1=8.17, i2=8.29, pick=9.10, add=9.62, d3=10.25, flip=11.42, turn=.62, d4=12.72, logo=13.62, end=15.6)
DV = .84                                            # how long a flight from one letter to the next takes
DIVE = [T['d0'], T['d1'], T['d2'], T['d3'], T['d4']]
# colours: a = near the letter, b = far from it, g = the light that is thrown on it
W = [dict(t='موقع', w=11.3, wg=600, a='#6a2fd0', b='#0d0218', g='#b58cff', step=.36, z0=.3), dict(t='م', h=10.4, wg=540, a='#1f4cf0', b='#010524', g='#6d93ff', step=.46, z0=0.), dict(t='و', h=10.4, wg=540, a='#0b8c69', b='#001410', g='#55e0ba', step=.46, z0=0.),
     dict(t='ق', h=11.2, wg=540, a='#e04606', b='#230500', g='#ffa562', step=.46, z0=0.), dict(t='ع', h=10.4, wg=540, a='#c40f49', b='#180009', g='#ff6a98', step=.46, z0=0.), dict(t=None, w=10.3, wg=0, a='#56249e', b='#07010f', g='#c79bff', step=.34, z0=.6)]
def geoms(S): return [q for q in (S.geoms if hasattr(S, 'geoms') else [S]) if q.geom_type == 'Polygon' and q.area > .004]
def shape(w, text=None, h=None):
    P = polys_of(text or w['t'], w=w.get('w'), h=h or w.get('h'), wght=w['wg'], at=(0, w['z0'])) if w['wg'] else polys_of(logo_=True, w=w['w'], at=(0, w['z0'])); return unary_union(P)
def counter(P, close=.55, pick=None):
    """The hole of a letter the camera goes through: (outline, centre, radius)."""
    Q = P.buffer(close, quad_segs=16).buffer(-close, quad_segs=16); H = [Polygon(r) for q in geoms(Q) for r in q.interiors]; H = [(maximum_inscribed_circle(h), h) for h in H]; H = [(l.length, l.coords[0], h) for l, h in H if l.length > .15]; H.sort(key=lambda e: -e[0])
    r, c, h = H[0] if pick is None else min(H, key=lambda e: math.dist(e[1], pick)); return h.difference(P.buffer(-.01)), c, r
def widths(step, n=24, grow=1.062): return np.cumsum([step * grow ** k for k in range(n)])
