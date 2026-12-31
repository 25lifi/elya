"""m22 «وش داخل كلمة موقع؟»: the word falls into a sea of terraces and it ripples; then one flight through its letters: م a clock (bookings), و a ready order (WhatsApp), ق a menu, ع turns into E (two languages); elyaweb.
Every world is a letter with terraces cut round it (its own outline, wider and wider), the way on goes through the hole of the letter. x right, z up, y away from the camera; h = height over a world's wall, towards the camera.
First pages.cjs. .venv3d/bin/python show.py --out media/DIR [--list frames] [--width 360] [--samples 12]   (60 to the second)"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from lib import *
import lib, real, bpy, numpy as np; lib.ROOT = real.ROOT = '/home/user/clip-studio'; lib.HERE = real.HERE = '/home/user/clip-studio/films'; real.PH = lib.HERE + '/ph'
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); from geo import *
UI = HERE + '/media/ui/'; R = json.load(open(UI + 'rects.json')); N = round(DUR * FPS) + 2; TT = np.arange(N) / FPS; X90 = Matrix.Rotation(rad(90), 4, 'X')
io = lambda t, a, b: smoother((t - a) / (b - a)); up = lambda t, a, d=.42, k=1.5: back((t - a) / d, k); HID = Matrix.Translation((0, 0, -400)) @ Matrix.Scale(.001, 4)
OBJ = [[] for _ in W]                         # what belongs to each world (it is only there while it can be seen)
def mixc(a, b, u): a, b = lin(a), lin(b); return [lerp(x, y, u) for x, y in zip(a, b)]
def at(i, x, z, h): return Vector((x, i * GAP - h, z))
def ripple(t, hits, k, amp=1.):      # a blow travels out through the terraces like a ring in water
    s = 0.
    for t0, a in hits:
        q = t - t0 - .026 * k
        if q > 0: s -= a * amp * math.exp(-q / .34 - k / 17) * math.sin(2 * math.pi * 1.9 * q)
    return s
def plate(i, name, S, depth, ms, bev=.045, res=3):
    """Outlines as one solid plate; its origin is the middle of its thickness. Returns the object, lying in the world's wall."""
    S = geoms(S); P = [p for q in S for p in q.exterior.coords]; loops = []
    for q in S: q = q.simplify(.003); loops += [list(l.coords)[:-1] for l in [q.exterior, *q.interiors] if Polygon(l).area > .003]
    me = curve_mesh(name, loops, depth, bev, res); o = add(name, me, ms); shade(o, 30); o.rotation_euler = (rad(90), 0, 0); OBJ[i].append(o)
    if len(ms) > 1:
        nm = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', nm); me.polygons.foreach_set('material_index', (np.abs(nm.reshape(-1, 3)[:, 2]) <= .9).astype(np.int32))
    return o
def rest(i, o, h, x=0., z=0.): o.location = at(i, x, z, h)
def moves(i, o, fn, x=0., z=0.):      # fn(t) = its height
    bake(o, 'location', np.array([[x, i * GAP - fn(t), z] for t in TT]))

HITS = [[(T['hit'], 1.5), (T['hit'] + .10, .9)], [(T['d0'] + DV - .02, 1.2), (T['stop'], .8), (T['pill'] + .16, .5)], [(T['d1'] + DV - .05, .8), (T['land'], 1.5), (T['ping'], .8)], [(T['d2'] + DV - .02, 1.0), (T['i0'] + .5, .5), (T['pick'], .6), (T['add'] + .04, .8)], [(T['d3'] + DV - .05, .7), (T['flip'] + T['turn'], 1.7)], [(T['logo'], 1.5)]]
HOLE = []
def ways():
    for i, w in enumerate(W):
        P = shape(w); E = shape(w, 'E', 9.8) if w['t'] == 'ع' else None
        if i == 0: h, c, r = counter(P, .02, (1.33, .7))
        elif i == 4: c = (.85, 2.05); r = .92; h = Point(*c).buffer(r, quad_segs=24)
        elif i == 5: h = c = None; r = 0
        else: h, c, r = counter(P)
        HOLE.append((P, E, h, c, r))

def terraces(i):
    w = W[i]; P, E, H, c, r = HOLE[i]; hit = HITS[i]; big = box(-70, -70, 70, 70); amp = .62 if i in (0, 5) else 1.
    def ring_set(P, tag, into=None, out=None):
        D_ = widths(w['step']); prev = P; n = len(D_)
        for k in range(n):
            q = P.buffer(D_[k], quad_segs=20) if k < n - 1 else big; S = q.difference(prev.buffer(.014)); prev = q
            if H is not None: S = S.difference(H.buffer(.02))
            if not geoms(S): continue
            u = k / (n - 1); m = mat(f'c{i}{tag}{k}', mixc(w['a'], w['b'], smooth(u * 1.12) ** .85), rough=.36, coat=.30, coat_rough=.14, spec=.45); o = plate(i, f'R{i}{tag}{k}', S, 7., [m])
            def h(t, k=k, u=u):
                z = -2.0 + amp * (1.55 * math.sin(.50 * k - 1.7 * t + 1.6 * i) * min(1., .55 + k / 9) + .075 * k) + ripple(t, hit, k, amp)
                if into is not None: z -= 9 * (1 - back((t - into - .022 * k) / .50, 1.3))
                if out is not None: z -= 9 * smoother((t - out - .022 * k) / .34)
                return z - 3.5
            moves(i, o, h)
    f = T['flip'] + T['turn'] - .10
    if E is None: ring_set(P, 'a')
    else: ring_set(P, 'a', out=f + .06); ring_set(E, 'e', into=f)
    bk = mat(f'back{i}', mixc(w['a'], w['b'], .55), rough=.8); S = big if c is None else big.difference(Point(*c).buffer(2.6 * r + 1.2)); o = plate(i, f'back{i}', S, .4, [bk], 0); rest(i, o, -10.5)
    if c is None: return
    # the way on: steps that go down through the hole, from this colour to the next one
    nx = W[i + 1]; J = 14; R1 = 3.1
    for j in range(J):
        a = Point(*c).buffer(lerp(.62 * r, R1, (max(0, j - 3) / (J - 4)) ** 1.25), quad_segs=20); hole = H.buffer(-.17 * r * (j + 1), quad_segs=12) if j < 3 and i != 4 else a; out = H.buffer(.32 if i else .16) if j < 6 else Point(*c).buffer(lerp(.62 * r, R1, max(0, j - 3) / (J - 4)) + 2.6); S = out.difference(hole); u = j / (J - 1)
        if not geoms(S): continue
        m = mat(f'w{i}{j}', mixc(w['a'], nx['a'], smooth(u * 1.3)), rough=.4, coat=.2, emit=None); I = bsdf(m).inputs; I['Emission Color'].default_value = mixc(w['a'], nx['a'], smooth(u * 1.5)); I['Emission Strength'].default_value = .05 + .75 * u ** 1.4
        o = plate(i, f'W{i}{j}', S, 1.6, [m], .04); moves(i, o, lambda t, j=j: -1.9 - 1.2 * j + .22 * math.sin(.8 * j - 3.2 * t) + .4 * ripple(t, hit, j + 2) - .8)

def letters():
    iv = mat('ivory', '#f4ead6', rough=.24, coat=.55, coat_rough=.06); gd = mat('trim', '#eebf72', rough=.20, metal=1., emit='#d98f2c', emit_power=.13); lg = mat('logog', '#ffd592', rough=.30, metal=.35, coat=.4, emit='#ffb95a', emit_power=.42)
    def one(i, name, S, d=3.6, bev=.10, line=.40, mats=None):
        c = S.centroid; o = plate(i, name, affinity.translate(S, -c.x, -c.y), d, mats or [iv, gd], bev, 4); L = S.buffer(-line).difference(S.buffer(-line - .075)) if line else None; n = None
        if L is not None and geoms(L): n = plate(i, name + 'n', affinity.translate(L, -c.x, -c.y), .12, [D.materials.get(f'inl{i}') or mat(f'inl{i}', W[i]['a'], rough=.3, coat=.4)], .02, 2); n.parent = o; n.rotation_euler = (0, 0, 0); n.location = (0, 0, d / 2)
        return o, (c.x, c.y)
    # the word: falls out of the camera's lap into the terraces
    P = HOLE[0][0]; G = sorted(geoms(P), key=lambda q: -q.area)
    for n, S in enumerate(G):
        o, c = one(0, f'w{n}', S, 2.4, .06, .19 if n < 2 else None); t0 = T['hit'] + (0, .10, .24, .32)[n]
        def fn(t, t0=t0, n=n, o=o):
            u = clamp((t - t0 + .52) / .52); z = lerp(17 + 2 * n, 0, u ** 2.4) + ripple(t, [(t0, .42)], 0); r = (1 - u) ** 1.0; return Matrix.Translation(at(0, c[0] * (1 + .25 * r), c[1] * (1 + .5 * r), 1.0 + z)) @ Matrix.Rotation(rad((-26, 20, 40, -40)[n] * r), 4, 'Z') @ Matrix.Rotation(rad((14, -18, 30, 30)[n] * r), 4, 'X') @ X90
        bake_mats(o, [fn(t) for t in TT])
    for i in (1, 2, 3, 4):
        G = sorted(geoms(HOLE[i][0]), key=lambda q: -q.area); ta = DIVE[i - 1] + DV - .02
        for n, S in enumerate(G):
            o, c = one(i, f'l{i}{n}', S, line=.40 if n == 0 else None); t0 = ta + (0, .13, .21)[n]
            def h(t, i=i, n=n, t0=t0):
                if i in (1, 3) or n: u = clamp((t - t0 + .46) / .46); return lerp(9 if n == 0 else 13, 0, u ** 2.2) + ripple(t, [(t0, .5)], 0)
                return lerp(-7, 0, back((t - t0 + .34) / .62, 1.6))
            if i != 4: moves(i, o, lambda t, h=h: 1.3 + h(t), c[0], c[1]); continue
            E, ce = one(4, 'E', HOLE[4][1])
            def fl(t, e, c):
                u = clamp((t - T['flip']) / T['turn']); g = smoother(u); lift = 6.6 * math.sin(math.pi * u) ** .8; ph = 180 * g; vis = (ph < 90) != e
                if not vis: return HID
                return Matrix.Translation(at(4, 0, 0, 1.3 + h(t) + lift + ripple(t, [(T['flip'] + T['turn'], .5)], 0))) @ Matrix.Rotation(rad(ph - (180 if e else 0)), 4, 'Z') @ Matrix.Translation((c[0], 0, c[1])) @ X90
            bake_mats(o, [fl(t, False, c) for t in TT]); bake_mats(E, [fl(t, True, ce) for t in TT])
    G = sorted(geoms(HOLE[5][0]), key=lambda q: q.centroid.x)
    for n, S in enumerate(G):
        o, c = one(5, f'g{n}', S, 1.5, .035, None, [lg, gd]); t0 = T['logo'] - .10 + .028 * n
        def h(t, t0=t0): u = clamp((t - t0 + .40) / .40); return lerp(10, 0, u ** 2.2) + ripple(t, [(t0, .3)], 0)
        moves(5, o, lambda t, h=h: .55 + h(t), c[0], c[1])

# ── what each letter does ──
def card_mat(name, pic, glow=.10, rough=.30):
    m = mat(name, rough=rough, coat=.5, coat_rough=.07); nt = NT(m.node_tree); b = bsdf(m); c = nt.n('TexImage', _image=D.images.load(UI + pic + '.png', check_existing=True), _extension='EXTEND', _interpolation='Cubic').outputs[0]; nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; return m
def card(i, name, pic, w, d=.42, r=.5, side='#d9b06a', glow=.10):
    pw, ph = R[pic]; h = w * ph / pw; o = slab(name, w, h, d, min(r, h * .48), .05, None); o.data.materials.append(card_mat(name, pic, glow)); o.data.materials.append(mat(name + 's', side, rough=.2, metal=1.)); uv_plane(o, w, h); nm = np.empty(len(o.data.polygons) * 3); o.data.polygons.foreach_get('normal', nm); o.data.polygons.foreach_set('material_index', (nm.reshape(-1, 3)[:, 2] < .9).astype(np.int32)); OBJ[i].append(o); o['hh'] = h; return o
def bar(r0, r1, w0, w1): return Polygon([(-w0 / 2, r0), (w0 / 2, r0), (w1 / 2, r1), (-w1 / 2, r1)]).buffer(.05, quad_segs=6)
def clock():
    i = 1; c = HOLE[1][3]; gd = mat('posts', '#f2c06c', rough=.24, metal=.9, emit='#e79a35', emit_power=.22); dk = mat('hand', '#ffcf7d', rough=.22, metal=.6, coat=.5, emit='#f2a53c', emit_power=.30); R0 = 3.85
    for k in range(12):
        a = rad(30 * k); S = box(-.13, -.42, .13, .42).buffer(.03) if k % 3 else box(-.2, -.55, .2, .55).buffer(.03); o = plate(i, f'post{k}', affinity.rotate(S, -30 * k, origin=(0, 0)), 5., [gd], .04); t0 = T['d0'] + DV + .02 + .032 * k
        moves(i, o, lambda t, t0=t0: 1.35 - 6.5 * (1 - up(t, t0, .40, 2.2)), c[0] + R0 * math.sin(a), c[1] + R0 * math.cos(a))
    ring = plate(i, 'hub', Point(0, 0).buffer(.74, quad_segs=24).difference(Point(0, 0).buffer(.47, quad_segs=24)), .7, [gd], .06); rest(i, ring, 4.05, *c)
    H = plate(i, 'hour', bar(.80, 2.45, .50, .32), .34, [dk, gd], .04); M = plate(i, 'minute', bar(.80, 3.55, .36, .20), .30, [dk, gd], .04); s = lambda t: 3.5 + 5 * (.45 * smoother((t - T['spin']) / (T['stop'] - T['spin'])) + .55 * out3((t - T['spin']) / (T['stop'] - T['spin'])))
    def hand(t, a, h, go): v = s(t); a = a(v) + 2.4 * math.exp(-(t - T['stop']) / .09) * math.sin(38 * (t - T['stop'])) * (t > T['stop']); q = go * 9 * smoother((t - T['d1'] - .02) / .42); return Matrix.Translation(at(i, c[0], c[1], h)) @ X90 @ Matrix.Rotation(rad(-a), 4, 'Z') @ Matrix.Translation((0, q, 0))
    bake_mats(H, [hand(t, lambda v: 30 * v, 3.85, 1.) for t in TT]); bake_mats(M, [hand(t, lambda v: 360 * v, 4.25, 1.) for t in TT])
    p = card(i, 'pill', 'pill', 6.6, .5, .62)
    def f(t): u = up(t, T['pill'], .46, 1.7); v = clamp((t - T['pill']) / .3); return HID if t < T['pill'] else Matrix.Translation(at(i, 1.15, -3.75 - 3.0 * (1 - u), 5.0 + 5 * (1 - u))) @ Matrix.Rotation(rad(-7 - 26 * (1 - u)), 4, 'Z') @ Matrix.Rotation(rad(60 * (1 - u)), 4, 'X') @ X90 @ Matrix.Scale(max(.05, .4 + .6 * v), 4)
    bake_mats(p, [f(t) for t in TT])
def order():
    i = 2; c = HOLE[2][3]; o = card(i, 'order', 'order', 5.9, .5, .55); A = at(i, c[0], c[1], -13); B = at(i, -.75, -3.35, 4.8); M1 = at(i, .6, 1.6, 13)
    def f(t):
        if t < T['card']: return HID
        u = clamp((t - T['card']) / (T['land'] - T['card'])); g = u ** .8; p = A * (1 - g) ** 2 + M1 * 2 * g * (1 - g) + B * g * g; q = t - T['land']; b = .55 * math.exp(-q / .16) * math.sin(2 * math.pi * 2.6 * q) if q > 0 else 0; e = 1 - smoother(u); fl = .10 * math.sin(2.2 * q) if q > 0 else 0
        jog = .22 * math.exp(-(t - T['ping']) / .12) * math.sin(46 * (t - T['ping'])) if t > T['ping'] else 0
        return Matrix.Translation(p + Vector((jog, b, fl))) @ Matrix.Rotation(rad(9 - 360 * e), 4, 'Z') @ Matrix.Rotation(rad(-50 * e), 4, 'X') @ Matrix.Rotation(rad(-3 * (1 - e)), 4, 'Y') @ X90 @ Matrix.Scale(lerp(.12, 1., smooth(u * 1.15)), 4)
    bake_mats(o, [f(t) for t in TT])
    # a new message: a gold dot on the corner of the card
    gd = gold('dot', rough=.2, emit='#ffb84d', emit_power=.5); s = plate(i, 'ping', Point(0, 0).buffer(.52, quad_segs=24), .4, [gd], .1); bake_mats(s, [Matrix.Translation(at(i, 2.3, -.75, 6.4)) @ X90 @ Matrix.Scale(max(.001, up(t, T['ping'], .34, 2.6)), 4) if t > T['ping'] else HID for t in TT])
def menu():
    i = 3; c = HOLE[3][3]; A = at(i, c[0], c[1], -13); IT = [('croissant', 4.8, (-1.0, -1.7, 4.2), T['i0'], 't0', 2.6, 20, 30, 1.45), ('carrot_cake', 3.9, (-2.75, 3.7, 4.2), T['i1'], 't1', 2.8, -35, 38, 1.85), ('strawberry_chocolate_cake', 3.9, (2.7, -3.0, 4.6), T['i2'], 't2', 3.2, 30, 38, 1.75)]
    for n, (name, w, p, t0, tag, tw, yaw, pitch, dz) in enumerate(IT):
        before = set(D.objects); r = real.scan(name, width=w); OBJ[i] += [o for o in D.objects if o not in before]; hh = r['h']; B = at(i, p[0], p[1], p[2]); M1 = A.lerp(B, .6) + Vector((.9 * (p[0] - c[0]) * .5, -12, 2.5)); g = card(i, 'tag' + tag, tag, tw, .3, .44)
        def pose(t):
            u = clamp((t - t0) / .62); q = out3(u) * .6 + smoother(u) * .4; P = A * (1 - q) ** 2 + M1 * 2 * q * (1 - q) + B * q * q; s = lerp(.08, 1., smooth(u * 1.2)); k = up(t, T['pick'], .55, 1.4) if t > T['pick'] else 0.
            if n == 0: P = P.lerp(at(i, -.9, -.6, 8.), k); s *= 1 + .42 * k + .05 * math.sin(math.pi * clamp((t - T['add']) / .3))
            else: P = P + Vector((1.1 * (1 if p[0] > 0 else -1) * k * .5, 2.0 * k, .5 * (1 if p[1] > 0 else -1) * k)); s *= 1 - .16 * k
            P.z += .10 * math.sin(1.9 * t + n); return P, s, u
        def food(t):
            if t < t0: return HID
            P, s, u = pose(t); return Matrix.Translation(P) @ Matrix.Rotation(rad(pitch), 4, 'X') @ Matrix.Rotation(rad(yaw + 26 * (t - t0) - 300 * (1 - out3(u))), 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -hh / 2))
        def label(t):
            a = t0 + .50
            if t < a: return HID
            P, s, u = pose(t); v = up(t, a, .36, 1.8) * (1 if n == 0 else 1 - smoother((t - T['pick'] - .02) / .22)); return HID if v < .02 else Matrix.Translation(P + Vector((0, -1.6, -dz * s - .6 * (1 - v)))) @ X90 @ Matrix.Scale(max(.02, v) * (1 if n else 1 + .1 * (s - 1)), 4)
        bake_mats(r, [food(t) for t in TT]); bake_mats(g, [label(t) for t in TT])
    b0 = card(i, 'add', 'add', 4.6, .6, .75, glow=.05); b1 = card(i, 'added', 'added', 4.6, .6, .75, glow=.16)
    def f(t, e):
        a = T['pick'] + .10
        if t < a: return HID
        v = up(t, a, .40, 1.6); u = smoother((t - T['add'] - .04) / .30); ph = 180 * u; press = -1.1 * math.sin(math.pi * clamp((t - T['add'] + .10) / .22))
        return HID if (ph < 90) == e else Matrix.Translation(at(i, -.2, -5.0 - 2.5 * (1 - v), 7.0 + press)) @ Matrix.Rotation(rad(ph - (180 if e else 0)), 4, 'X') @ X90 @ Matrix.Scale(max(.02, v), 4)
    bake_mats(b0, [f(t, False) for t in TT]); bake_mats(b1, [f(t, True) for t in TT])
def tongue():
    i = 4; a = card(i, 'ar', 'ar', 5.4, .6, .75); b = card(i, 'en', 'en', 5.4, .6, .75); t0 = T['d3'] + DV + .02
    def f(t, e):
        if t < t0: return HID
        v = up(t, t0, .44, 1.6); u = smoother((t - T['flip'] - .22) / .46); ph = 180 * u; return HID if (ph < 90) == e else Matrix.Translation(at(i, 0, -5.75 - 2.5 * (1 - v), 5.4 + 1.5 * math.sin(math.pi * u))) @ Matrix.Rotation(rad(6), 4, 'Z') @ Matrix.Rotation(rad(ph - (180 if e else 0)), 4, 'X') @ X90 @ Matrix.Scale(max(.02, v), 4)
    bake_mats(a, [f(t, False) for t in TT]); bake_mats(b, [f(t, True) for t in TT])

def light():
    world('#ffffff', .25, hdri='studio_small_09_2k.hdr', hdri_power=.26)
    for i, w in enumerate(W):
        y = i * GAP; L = [area(f'k{i}', (-25, y - 21, 23), (2.4, 2.4), 34000, look=(0, y, 0), color="#ffeeda", glossy=False), area(f'fl{i}', (24, y - 22, -12), (12, 20), 3000, look=(0, y, 0), color=w['g'], glossy=False),
             panel(f'p{i}', (-18, y - 18, 10), (4, 40), 3.0, look=(0, y, 0)), panel(f'q{i}', (20, y - 14, 4), (3, 40), 2.4, look=(0, y, 0), color=w['g']), panel(f'r{i}', (0, y - 16, 26), (30, 4), 2.2, look=(0, y, 0))]; OBJ[i] += L

# azimuth, elevation, distance at both ends, where it looks (x, z)
VIEW = [(-34, -18, 19., 9, 5, 33.5, .1, .9), (-24, 9, 33., -9, 4, 31., .3, 1.0), (25, 8, 33., 11, 2, 31., 0, .9), (-22, -7, 34., -8, -2, 32., 0, .9), (22, -8, 33., 9, -2, 31., 0, .9), (-26, 12, 34., -5, 2, 30., 0, 1.3)]
def shot():
    A = [0.] + [d + DV for d in DIVE]; Z = DIVE + [DUR]
    def hold(i, t):
        a0, e0, d0, a1, e1, d1, x, z = VIEW[i]; u = clamp((t - A[i]) / (Z[i] - A[i])); u = (out3(u / .75) * .85 + .15 * u) if i == 0 else lerp(u, out3(u), .5); az, el, d = rad(lerp(a0, a1, u)), rad(lerp(e0, e1, u)), lerp(d0, d1, u); near = 3.2 + (4.6 * io(t, T['pick'], T['pick'] + .4) if i == 3 else 0); aim = Vector((x, i * GAP, z))
        return aim + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d, aim, d - near
    P, G, F = [], [], []
    for t in TT:
        i = sum(t >= d for d in DIVE)
        if i and t < DIVE[i - 1] + DV:
            j = i - 1; u = (t - DIVE[j]) / DV; p0, a0, f0 = hold(j, DIVE[j]); p3, a3, f3 = hold(j + 1, A[j + 1]); Y = j * GAP; hx, hz = HOLE[j][3]; y = lerp(p0.y, p3.y, .72 * smoother(u) + .28 * smooth(u)); v = smoother((y - p0.y) / (Y - 6 - p0.y)); q = smoother((y - Y - 15) / (p3.y - Y - 15))
            x = lerp(lerp(p0.x, hx, v), p3.x, q); z = lerp(lerp(p0.z, hz, v), p3.z, q); deep = Vector((hx, Y + GAP, hz)); g = a0.lerp(deep, smoother(u / .42)).lerp(a3, smoother((y - Y - 4) / (p3.y - Y - 4))); p = Vector((x, y, z)); f = lerp(max(6., Y - y), a3.y - y - 2, smooth(u / .4))
        else: p, g, f = hold(i, t)
        P.append(p); G.append(g); F.append(max(3., f))
    def soft(a, s=.045):
        a = np.array(a, float); a = a[:, None] if a.ndim == 1 else a; s *= FPS; r = int(3 * s) + 1; w = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); w /= w.sum(); p = np.pad(a, ((r, r), (0, 0)), mode='edge'); return np.stack([np.convolve(p[:, k], w, 'valid') for k in range(a.shape[1])], 1)
    P, G, F = soft(P), soft(G), soft(F)[:, 0]; c = D.cameras.new('cam'); o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = 50; c.clip_start = .03; c.clip_end = 500; ms = []; SH = [(T['hit'] + .02, .34), (T['land'], .16), (T['flip'] + T['turn'], .24), (T['logo'], .20), (T['stop'], .08)]
    for f, t in enumerate(TT):
        e = Vector(P[f]); s = sum(a * math.exp(-(t - h) / .13) * math.sin(52 * (t - h)) for h, a in SH if t >= h); g = Vector(G[f]) + Vector((.5 * s, 0, s)); ms.append(Matrix.LocRotScale(e, (g - e).to_track_quat('-Z', 'Y'), None))
    bake_mats(o, ms); c.dof.use_dof = True; bake(c, 'dof.focus_distance', F); bake(c, 'dof.aperture_fstop', np.array([lerp(.30, .10, smooth((t - .3) / .5)) for t in TT])); S = bpy.context.scene; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 1. if '--prev' in sys.argv else .5
    # a world is there from the moment it can be seen through the letter before it until the camera has left it behind
    for i, L in enumerate(OBJ):
        on = np.array([(i == 0 or t > (DIVE[i - 2] + .5 * DV if i > 1 else -1)) and P[f][1] < i * GAP + 22 for f, t in enumerate(TT)])
        for ob in L:
            if ob.type == 'EMPTY': continue
            bake(ob, 'hide_render', (~on).astype(float))

def build(): bpy.context.scene.world = None; ways(); [terraces(i) for i in range(len(W))]; letters(); clock(); order(); menu(); tongue(); light(); shot()
if __name__ == '__main__': run(build, DUR, samples=16, exposure=.06, bounces=4)
