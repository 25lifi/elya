"""m24 «عندك 500 منتج؟»: five hundred bottles of lacquer in a storm round a phone. A tap, and they stand in order, light to dark, hue by hue; another, and only the reds stay, as rays round the phone;
a name typed, and one is left, open, its lacquer running round it; then all five hundred as a wheel round elyaweb. The shop «طيف» is made up.
x right, y away from the camera, z up; centimetres (the phone is 7.2 × 15.1). First pages.cjs, colours.py, sheet.py, screen.cjs. .venv3d/bin/python show.py --out media/DIR [--list frames] [--width 360]   (60 to the second)"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
from lib import *
import lib, real, bpy, numpy as np; lib.ROOT = real.ROOT = '/home/user/clip-studio'; lib.HERE = real.HERE = '/home/user/clip-studio/films'; real.PH = lib.HERE + '/ph'
from colours import colour, COLS, ROWS, REDS, FOUND
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); ART = HERE + '/media/art/'; DUR = 14.4; N = round(DUR * FPS) + 2; TT = np.arange(N) / FPS; X90 = Matrix.Rotation(rad(90), 4, 'X')
A, B, C, E = 2.80, 5.40, 8.05, 11.30          # in order, only the reds, the one, the studio
TAP = C + 1.95; CZ = -1.0; HERO = (3.3, -6.2, -6.2)
ex = lambda t, a, k: math.exp(-(t - a) / k) if t >= a else 0.
up = lambda t, a, d=.42, k=1.5: back((t - a) / d, k)
# the same easings on whole rows of numbers
cl = lambda u: np.clip(u, 0, 1); sm_ = lambda u: (lambda v: v * v * (3 - 2 * v))(cl(u)); o3 = lambda u: 1 - (1 - cl(u)) ** 3; i3 = lambda u: cl(u) ** 3; bk = lambda u, s=1.3: (lambda v: v * v * ((s + 1) * v + s) + 1)(cl(u) - 1); io3 = lambda u: (lambda v: np.where(v < .5, 4 * v ** 3, 1 - (2 - 2 * v) ** 3 / 2))(cl(u))

# ── one bottle: all of one colour, a gold ring at its neck; its middle is the origin ──
def joined(name, parts, slots):
    """Objects → one mesh; every object's faces take the slot given for it."""
    import bmesh; bm = bmesh.new()
    for o, s in parts:
        n0 = len(bm.faces); me = o.data.copy(); me.transform(o.matrix_basis); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index = s
        D.objects.remove(o, do_unlink=True); D.meshes.remove(me)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in slots]; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=rad(32)); return me
def lacquer():
    m = mat('lacquer', '#ffffff', rough=.16, coat=1., coat_rough=.03, spec=.6); nt = NT(m.node_tree); b = bsdf(m); c = nt.n('ObjectInfo').outputs['Color']; nt.link(c, b.inputs['Base Color']); g = nt.n('TexCoord').outputs['Object']; z = nt.n('SeparateXYZ', Vector=g).outputs[2]
    k = nt.n('MapRange', Value=z, From__Min=-.80, From__Max=-.72, To__Min=.34, To__Max=0.).outputs[0]; nt.link(nt.mix(k, c, (1., .97, .94, 1.)), b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .10; m.cycles.emission_sampling = 'NONE'; return m      # the thick foot of the glass is paler
def capmat(): m = mat('capm', '#ffffff', rough=.34, coat=.25, coat_rough=.2); nt = NT(m.node_tree); b = bsdf(m); c = nt.n('ObjectInfo').outputs['Color']; nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .08; m.cycles.emission_sampling = 'NONE'; return m
def bottle_mesh(seg_=28):
    g = gold('ringg', .18); return joined('bottle', [(slab('b0', 1.18, .78, 1.0, .27, .10, loc=(0, 0, -.42), n=7), 0), (cyl('b1', .29, .07, loc=(0, 0, .115), seg_=seg_, bevel=.015), 1), (cyl('b2', .315, .78, loc=(0, 0, .54), seg_=seg_, bevel=.05, r2=.265), 2)], [lacquer(), g, capmat()])

# ── where each of them is, moment by moment ──
def axisq(ax, an): ax = np.asarray(ax, float); s = np.sin(an / 2); return np.stack([np.cos(an / 2), ax[0] * s, ax[1] * s, ax[2] * s], -1)
def qmul(a, b): w1, x1, y1, z1 = np.moveaxis(a, -1, 0); w2, x2, y2, z2 = np.moveaxis(b, -1, 0); return np.stack([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2], -1)
def blend(a, b, u, v=None):      # from one way of being to another: place by u, turn and size by v
    v = cl(u) if v is None else v; p = a[0] + (b[0] - a[0]) * u[:, None]; qb = np.where((a[1] * b[1]).sum(1, keepdims=True) < 0, -b[1], b[1]); q = a[1] + (qb - a[1]) * v[:, None]; q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-9; return p, q, a[2] + (b[2] - a[2]) * v
V3 = lambda x, y, z: np.stack([np.broadcast_to(x, N), np.broadcast_to(y, N), np.broadcast_to(z, N)], 1).astype(float)
def storm(rnd):
    near = rnd.random() < .02; r = rnd.uniform(26, 30) if near else 9.5 + 15 * rnd.random() ** .8; a0 = rnd.uniform(0, 2 * math.pi); w = rnd.uniform(.85, 1.15) * 1.15 * (12 / r) ** .55; z0 = rnd.gauss(-.5, 4.2) + (rnd.choice((-1, 1)) * 5 if rnd.random() < .45 else 0); a = a0 + w * (TT + 1.5 * i3((TT - A + 1.1) / 1.1)); s = np.sin(a); y = 2. + r * s * np.where(s < 0, .80, .27); z = z0 + .62 * r * s * np.where(s < 0, .9, .62) + .6 * np.sin(1.3 * TT + a0)
    ax = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized(); return V3(r * np.cos(a), y, z), axisq(ax, a0 * 3 + rnd.uniform(-2.6, 2.6) * TT), np.full(N, rnd.uniform(1.45, 2.2))
PX, PZ, GY = 1.46, 2.16, 7.0
def order(c, r):
    x, z = (c - (COLS - 1) / 2) * PX, ((ROWS - 1) / 2 - r) * PZ; d = math.hypot(x, z - CZ); pulse = 1.5 * np.exp(-cl((TT - B + .16 - d * .010) / .001) * np.maximum(0, TT - B + .16 - d * .010) / .10) * (TT > B - .16 + d * .010); wave = np.sin(2.3 * TT - .42 * c - .17 * r)
    return V3(x, GY - pulse - .22 * wave, z), axisq((0, 0, 1), .30 * wave), np.full(N, 1.10)
RINGS = [(19, 6.9, 1.50, 1, 4.6), (24, 10.6, 1.92, -1, 4.0), (32, 14.9, 2.35, 1, 3.4)]
def rays(k):      # the reds, light ones inside
    n = 0
    for m, (cnt, R, s, dr, y) in enumerate(RINGS):
        if k < n + cnt: break
        n += cnt
    th = 2 * math.pi * (k - n + .5 * (m % 2)) / cnt + dr * (.20 * (TT - B) + 1.1 * np.exp(-np.maximum(0, TT - B) / .5)); beat = 1 + .035 * np.sin(5.2 * (TT - B) - 1.5 * m); return V3(R * beat * np.cos(th), y, CZ + R * beat * np.sin(th)), axisq((0, 1, 0), math.pi / 2 - th), np.full(N, s)
def wheel(k):     # all of them round the name, like rays; hue goes round, dark goes out
    c, r = k; j = 2 * c + r % 2; n = r // 2; g = 1.165 ** n; th = 2 * math.pi * j / 40 + .13 * (TT - E) + .5 * np.exp(-np.maximum(0, TT - E) / .45); R = 10.8 * g * (1 + .022 * np.sin(3.4 * (TT - E) - .8 * n)) * (1 + .0 * TT); return V3(R * np.cos(th), 3., .3 + R * np.sin(th)), axisq((0, 1, 0), math.pi / 2 - th), np.full(N, .82 * g)
def bottles():
    me = bottle_mesh(); rnd = random.Random(24); gone = (V3(0, 0, -500), axisq((0, 0, 1), 0 * TT), np.full(N, .001)); reds = sorted([(r, c) for c in REDS for r in range(ROWS)]); ix = {(c, r): k for k, (r, c) in enumerate(reds)}
    # the one that will be found stands in the middle ring
    for r in range(ROWS):
        for c in range(COLS):
            it = (c, r) == FOUND; o = hero() if it else add(f'b{c}-{r}', me); col = (*colour(c, r), 1.); 
            for q in ([o] if not it else o.children_recursive): q.color = col
            S_ = storm(rnd); G = order(c, r); d = .30 * math.hypot(c - 9.5, (r - 12) * 1.5) / 20 + .10 * rnd.random(); u = (TT - A - d) / .66; P = blend(S_, G, bk(u, 1.1), sm_(u * 1.15)); sway = rnd.uniform(-3, 3); P = (P[0] + V3(sway, -4, 0) * np.sin(np.pi * cl(u))[:, None], P[1], P[2])
            if (c, r) in ix:
                k = ix[(c, r)]; R_ = rays(k); d = .06 + .20 * rnd.random(); u = (TT - B - d) / .70; P = blend(P, R_, bk(u, 1.2), sm_(u * 1.1))
                if it:
                    pop = .14 * np.exp(-np.maximum(0, TT - TAP) / .16) * np.sin(16 * np.maximum(0, TT - TAP)); H = (V3(HERO[0], HERO[1], HERO[2] + .22 * np.sin(1.5 * TT)), qmul(axisq((0, 1, 0), 0 * TT + rad(7)), axisq((0, 0, 1), rad(-24) + .30 * np.sin(1.1 * (TT - C)))), 3.25 * (1 + pop)); u = (TT - C + .04) / .80; P = blend(P, H, bk(u, 1.1), sm_(u)); spin_ = axisq((0, 0, 1), 2 * math.pi * io3(u)); P = (P[0] + V3(0, -5, 1) * np.sin(np.pi * cl(u))[:, None], qmul(P[1], spin_), P[2])
                else:
                    u = (TT - C + .06 - .16 * rnd.random()) / .62; g = i3(u); p = P[0].copy(); cen = np.array([0, 0, CZ]); v = p - cen; v[:, 1] = 0; P = (p + v * (2.6 * g)[:, None] + V3(0, -13, 0) * g[:, None], P[1], P[2]); P = tuple(np.where((TT < C + .75)[:, None] if x.ndim == 2 else TT < C + .75, x, y) for x, y in zip(P, gone))
            else:
                t0 = B + .02 + .30 * rnd.random() + .22 * abs(c - 8) / 12 + .10 * (ROWS - r) / ROWS; u = np.maximum(0, TT - t0); tw = rnd.uniform(-1, 1); P = (P[0] + V3(tw * 5 * u, -3.5 * u, 11 * u - 105 * u * u), qmul(P[1], axisq((.8, .6 * tw, 0), rnd.uniform(-5, 5) * u)), P[2]); P = tuple(np.where((u < 1.25)[:, None] if x.ndim == 2 else u < 1.25, x, y) for x, y in zip(P, gone))
            W_ = wheel((c, r)); n = r // 2; d = .04 + .030 * n + .10 * rnd.random(); u = (TT - E - d) / .72; far = (W_[0] * np.array([1.9, 1, 1.9]) + V3(0, -22, 0), W_[1], W_[2])
            if it: P = blend(P, W_, io3(u), sm_(u)); P = (P[0] + V3(0, -3, -9) * np.sin(np.pi * cl(u))[:, None], P[1], P[2])      # below the name, not through it
            else: Q_ = blend(far, W_, bk(u, .9)); on = u > 0; P = tuple(np.where(on[:, None] if x.ndim == 2 else on, x, y) for x, y in zip(Q_, P))
            p, q, s = P; f = np.cumprod(np.concatenate([[1.], np.where((q[1:] * q[:-1]).sum(1) < 0, -1., 1.)])); q = q * f[:, None]; o.rotation_mode = 'QUATERNION'; bake(o, 'location', p); bake(o, 'rotation_quaternion', q); bake(o, 'scale', np.repeat(s[:, None], 3, 1))
def hero():      # the one we come close to: real glass, the lacquer inside, a brush under the cap
    G = empty('hero'); gl = D.materials.new('hglass'); gl.use_nodes = True; b = bsdf(gl)
    for k, v in (('Transmission Weight', 1.), ('Roughness', 0.), ('IOR', 1.46), ('Base Color', (1., .97, .97, 1.)), ('Coat Weight', .4)): b.inputs[k].default_value = v
    L = mat('hlac', '#ffffff', rough=.07, coat=1., coat_rough=.012, spec=.7); nt = NT(L.node_tree); nt.link(nt.n('ObjectInfo').outputs['Color'], bsdf(L).inputs['Base Color']); slab('h1', 1.17, .77, .84, .27, .07, L, G, (0, 0, -.34), n=20); slab('h0', 1.20, .80, .20, .28, .06, gl, G, (0, 0, -.835), n=20); cyl('h2', .29, .07, gold('hring', .16), (0, 0, .115), seg_=64, bevel=.015, parent=G); cyl('h2b', .22, .12, L, (0, 0, .10), seg_=48, parent=G)
    K = empty('hcap', parent=G); cm = mat('hcapm', '#ffffff', rough=.30, coat=.4, coat_rough=.15); nt = NT(cm.node_tree); nt.link(nt.n('ObjectInfo').outputs['Color'], bsdf(cm).inputs['Base Color']); cyl('h3', .315, .78, cm, (0, 0, .54), seg_=72, bevel=.05, r2=.265, parent=K); cyl('h4', .035, .62, L, (0, 0, -.12), seg_=20, parent=K); lathe('h5', [(0., -.92), (.035, -.91), (.075, -.84), (.085, -.70), (.070, -.52), (.036, -.42), (0., -.42)], L, 28, parent=K)
    lift = np.array([1.12 * back((t - C - .85) / .55, 1.2) * (1 - smoother((t - E + .30) / .26)) for t in TT]); tw = np.array([rad(230) * smoother((t - C - .75) / .7) - rad(230) * smoother((t - E + .30) / .26) for t in TT]); bake(K, 'location', np.stack([0 * TT, 0 * TT, lift], 1)); K.rotation_mode = 'XYZ'; bake(K, 'rotation_euler', np.stack([0 * TT, rad(-7) * lift, tw], 1)); return G

# ── the lacquer that runs round ──
def flow():
    m = mat('flow', '#6e0420', rough=.05, coat=1., coat_rough=.015, spec=.7); b = bsdf(m); b.inputs['Base Color'].default_value = (*colour(*FOUND), 1.); b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.8, .06, .05); t0_ = C + .55; times = np.linspace(t0_, E + .5, 46); nu, nv = 320, 28; u = np.arange(nu) / nu * 2 * math.pi; v = np.arange(nv) / nv * 2 * math.pi; U, V_ = np.meshgrid(u, v, indexing='ij'); F = [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu) for j in range(nv)]
    def ring(name, R, r, ph, sp, tilt, z, late):
        S_ = []
        for t in times:
            q = max(0., t - t0_ - late); g = back(q / .75, 1.3) if q > 0 else .001; gone = in3((t - E + .02) / .44); a = U + sp * q; n = 1 + .46 * np.sin(2 * U + 1.5 * q + ph) + .26 * np.sin(3 * U - 2.1 * q + 2 * ph) + .10 * np.sin(5 * U + 2.6 * q + V_) + .05 * np.sin(8 * U - 3 * q - V_); rr = r * n * min(1, .2 + q * 2.0) * (1 - .8 * gone); wob = .75 * np.sin(2 * U + 1.1 * q + ph) + .28 * np.sin(4 * U - 1.9 * q); hit_ = 1.3 * ex(t, TAP, .32) * math.sin(5 * max(0, t - TAP)); RR = R * max(.02, g) * (1 + 2.6 * gone) + hit_ + .5 * np.sin(3 * U - 1.4 * q + ph) + rr * np.cos(V_); x, y, zz = RR * np.cos(a), .80 * RR * np.sin(a), 1.12 * rr * np.sin(V_) + wob; tl = tilt + .10 * math.sin(1.1 * q); c, s = math.cos(tl), math.sin(tl); S_.append(np.stack([x * c - zz * s - .3, y, x * s + zz * c + z], -1).reshape(-1, 3))
        me = D.meshes.new(name); me.from_pydata(S_[0].tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = add(name, me, [m])
        for i, p in enumerate(S_): kb = o.shape_key_add(name=str(i), from_mix=False); kb.data.foreach_set('co', np.asarray(p, np.float32).ravel()); kb.interpolation = 'KEY_LINEAR'
        K = o.data.shape_keys; K.use_relative = False; fr = np.array([k.frame for k in K.key_blocks]); bake(K, 'eval_time', np.interp(TT, times, fr)); bake(o, 'hide_render', ((TT < t0_ + late) | (TT > E + .44)).astype(float))
    ring('f1', 7.7, .92, .4, 1.25, .34, -1.4, 0.); ring('f2', 6.7, .40, 2.2, -1.7, -.40, -2.6, .14)

# ── the wall behind: each world spreads from the phone ──
def behind():
    m = mat('wall', '#ffffff', rough=.62, spec=.35); nt = NT(m.node_tree); b = bsdf(m); g = nt.n('TexCoord').outputs['Object']; xyz = nt.n('SeparateXYZ', Vector=g); uv = nt.n('CombineXYZ', X=nt.math('MULTIPLY_ADD', xyz.outputs[0], 1 / 84, .5), Y=nt.math('MULTIPLY_ADD', xyz.outputs[1], 1 / 112, .5)).outputs[0]; dist = nt.math('SQRT', nt.math('ADD', nt.math('POWER', xyz.outputs[0], 2.), nt.math('POWER', nt.math('SUBTRACT', xyz.outputs[1], CZ), 2.)))
    im = lambda f: nt.n('TexImage', _image=D.images.load(ART + f, check_existing=True), _extension='EXTEND', _interpolation='Cubic', Vector=uv).outputs[0]; c = im('w0.jpg')
    for f, t0, d in (('w1.jpg', A - .02, .62), ('w2.jpg', B - .04, .60), ('w3.jpg', C - .04, .62), ('w4.jpg', E - .02, .60)):
        v = nt.n('Value').outputs[0]; bake(m.node_tree, v.path_from_id('default_value'), np.array([-2 + 72 * smooth((t - t0) / d) ** 1.25 for t in TT])); e = nt.math('LESS_THAN', dist, nt.math('ADD', v, .9)); c = nt.mix(e, c, lin('#e8bf78')); c = nt.mix(nt.math('LESS_THAN', dist, v), c, im(f))
    nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16; m.cycles.emission_sampling = 'NONE'; bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.data.transform(Matrix.Diagonal((130, 150, 1, 1))); o.data.materials.append(m); o.location = (0, 10.8, 0); o.rotation_euler = (rad(90), 0, 0)

# ── the phone ──
POSE = [(0, -20, 5, 0, 0), (1.15, 13, -4, .2, .3), (A - .30, 2, 0, 0, -.2), (A + .5, 2, 0, 0, 0), (A + 1.3, -9, 3, 0, 0), (B - .30, 5, -1, 0, 0), (B + .6, -7, 3, 0, 0), (C - .30, 8, -2, 0, 0), (C + .55, 10, 2, -2.0, .6), (TAP, 15, -1, -2.1, .6), (E - .1, 9, 2, -2.0, .5), (DUR, 9, 2, -2.0, .5)]
def phone_():
    ti = mat('ti', '#8b8078', rough=.22, metal=1.); gl = mat('bezel', '#040305', rough=.05, coat=1., coat_rough=.02); G = empty('phone'); I = empty('in', parent=G); I.rotation_euler = (rad(90), 0, 0); kid = lambda o: (setattr(o, 'parent', I), o)[1]
    kid(slab('body', 7.24, 15.09, .80, 1.12, .16, ti, loc=(0, 0, 0), n=20)); kid(slab('front', 7.08, 14.93, .10, 1.06, .045, gl, loc=(0, 0, .375), n=20)); kid(slab('backg', 7.0, 14.85, .10, 1.02, .04, mat('backg', '#2b2523', rough=.32, coat=.4), loc=(0, 0, -.375), n=20)); kid(slab('hump', 3.5, 3.6, .22, .95, .07, mat('hump', '#3a322e', rough=.2, metal=.6), loc=(-1.45, 5.35, -.50), n=16))
    for x, y in ((-2.2, 6.1), (-2.2, 4.6), (-.72, 5.35)): kid(cyl(f'cam{y}{x}', .66, .22, ti, loc=(x, y, -.66), bevel=.04)); kid(cyl(f'len{y}{x}', .50, .05, mat(f'len{y}{x}', '#05060c', rough=.03, coat=1.), loc=(x, y, -.79)))
    m = mat('screen', '#020203', rough=.12, coat=1., coat_rough=.03); nt = NT(m.node_tree); im = D.images.load(ART + 'scr/s0002.jpg'); im.source = 'SEQUENCE'; x = nt.n('TexImage', _image=im, _extension='EXTEND', _interpolation='Cubic'); q = x.image_user; q.frame_duration = N; q.frame_start = 1; q.frame_offset = 0; q.use_auto_refresh = True; b = bsdf(m); nt.link(x.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .92; m.cycles.emission_sampling = 'NONE'
    s = kid(slab('scr', 6.75, 6.75 * 844 / 390, .012, .92, .003, m, loc=(0, 0, .432), n=20)); uv_plane(s, 6.75, 6.75 * 844 / 390); kid(slab('isle', 1.95, .52, .012, .259, .003, mat('isle', '#020203', rough=.08), loc=(0, 6.83, .443)))
    for x, y, h in ((3.64, 2.6, 1.7), (-3.64, 3.6, .55), (-3.64, 2.35, 1.05), (-3.64, 1.05, 1.05)): kid(rbox(f'btn{y}', (.09, h, .30), .035, 3, ti, (x, y, 0)))
    from scipy.interpolate import PchipInterpolator as P_; K = P_([k[0] for k in POSE], np.array([k[1:] for k in POSE], float))(np.clip(TT, 0, DUR)); ms = []
    for t, (yaw, pit, x, z) in zip(TT, K):
        push = sum(k * math.exp(-(t - h) / .13) * math.sin(15 * (t - h)) for h, k in ((A - .22, .55), (A, .9), (B - .22, .55), (B, .9), (TAP, .6)) if t >= h); go = in3((t - E + .04) / .46); rnd_ = 360 * smoother((t - C + .22) / .74); ms.append(Matrix.Translation((x, push * 1.3 - 6 * go, CZ - .4 + z + .16 * math.sin(1.6 * t) - 34 * go)) @ Matrix.Rotation(rad(yaw + rnd_), 4, 'Z') @ Matrix.Rotation(rad(pit + 45 * go - 1.5 * push), 4, 'X') @ Matrix.Rotation(rad(2.2 * math.sin(.9 * t + 1)), 4, 'Y'))
    bake_mats(G, ms)

def name_():
    from shapely.geometry import Polygon; from shapely import affinity; lg = mat('logog', '#ffd592', rough=.24, metal=.55, coat=.5, emit='#ffb95a', emit_power=.30); gd = mat('logos', '#c98d3c', rough=.2, metal=1.); G = sorted(real.polys_of(logo_=True, w=10.3), key=lambda q: q.centroid.x); Z = 1.55
    for n, S in enumerate(G):
        c = S.centroid; q = affinity.translate(S, -c.x, -c.y).simplify(.003); loops = [list(l.coords)[:-1] for l in [q.exterior, *q.interiors] if Polygon(l).area > .003]; o = add(f'g{n}', curve_mesh(f'g{n}', loops, 1.1, .035, 3), [lg, gd]); shade(o, 30); nm = np.empty(len(o.data.polygons) * 3); o.data.polygons.foreach_get('normal', nm); o.data.polygons.foreach_set('material_index', (np.abs(nm.reshape(-1, 3)[:, 2]) <= .9).astype(np.int32)); t0 = E + .22 + .035 * n
        def f(t):
            if t < t0: return Matrix.Translation((0, 0, -500)) @ Matrix.Scale(.001, 4)
            u = up(t, t0, .52, 1.6); v = clamp((t - t0) / .52); return Matrix.Translation((c.x * Z, lerp(8, -1, u), c.y * Z - .7)) @ Matrix.Rotation(rad(-120 * (1 - out3(v))), 4, 'Z') @ X90 @ Matrix.Scale(Z * max(.02, u), 4)
        bake_mats(o, [f(t) for t in TT])

def light():
    world('#ffffff', .25, hdri='studio_small_09_2k.hdr', hdri_power=.42)
    area('key', (-20, -27, 26), (4, 4), 19000, look=(0, 4, -1), color='#fff1e0', glossy=False); area('fill', (22, -20, -6), (12, 22), 3600, look=(0, 4, 0), color='#dfe8ff', glossy=False)
    panel('pl', (-13, -14, 2), (2.6, 34), 5., look=(0, 0, 0)); panel('pr', (14, -12, 0), (2.0, 34), 4., look=(0, 0, 0)); panel('pt', (0, -14, 24), (26, 5), 3.2, look=(0, 0, 0))

def shot():
    # (time, azimuth, elevation, distance, look x, z)
    K = [(0, 9, -7, 29, 0, -.6), (1.2, -7, 4, 37, 0, .2), (A - .06, 3, 1, 31, 0, -.6), (A + .52, -3, -2, 55, 0, .2), (A + 1.3, -12, 5, 51, 0, .3), (B - .08, -19, 8, 44, 0, 0), (B + .55, 9, -5, 44, 0, .2), (C - .08, 17, -8, 40, 0, .1), (C + .50, -6, 6, 43, 0, .3), (TAP, -9, 7, 40.5, 0, .1), (E - .08, -11, 8, 38, 0, -.2), (E + .60, 6, -4, 53, 0, .6), (DUR, -2, 1, 48, 0, .6)]; T_ = np.array([k[0] for k in K]); from scipy.interpolate import PchipInterpolator as P_; V = P_(T_, np.array([k[1:] for k in K], float))(np.clip(TT, 0, DUR)); r = 8; w = np.exp(-.5 * (np.arange(-r, r + 1) / 3.) ** 2); w /= w.sum(); V = np.stack([np.convolve(np.pad(V[:, k], r, mode='edge'), w, 'valid') for k in range(5)], 1)
    c = D.cameras.new('cam'); o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = 50; c.clip_start = .05; c.clip_end = 400; ms = []; SH = [(A, .30), (A + .55, .22), (B, .30), (B + .62, .26), (C + .55, .20), (TAP, .14), (E + .5, .32)]
    for t, (az, el, d, x, z) in zip(TT, V):
        a, e = rad(az), rad(el); g = Vector((x, 0, z)); p = g + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d; s = sum(k * math.exp(-(t - h) / .12) * math.sin(54 * (t - h)) for h, k in SH if t >= h); g = g + Vector((.5 * s, 0, s)); ms.append(Matrix.LocRotScale(p, (g - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), rad(1.1 * s)), None))
    bake_mats(o, ms); c.dof.use_dof = True; far = np.array([smooth((t - A - .2) / .5) * (1 - smooth((t - B + .1) / .5)) for t in TT]); bake(c, 'dof.focus_distance', V[:, 2] - .6 + 5. * far); bake(c, 'dof.aperture_fstop', .17 + .35 * far); S = bpy.context.scene; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 1. if '--prev' in sys.argv else .5

PARTS = dict(behind=behind, bottles=bottles, flow=flow, phone=phone_, name=name_, light=light, shot=shot)
def build(): bpy.context.scene.world = None; [f() for f in PARTS.values()]; S = bpy.context.scene; S.cycles.transmission_bounces = 6; S.cycles.max_bounces = 8
if __name__ == '__main__': run(build, DUR, samples=16, exposure=.04, bounces=6)
