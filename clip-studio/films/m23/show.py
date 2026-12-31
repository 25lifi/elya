"""m23 «ليش كل المواقع تتشابه؟»: a phone in front of a wall of turning columns (three-sided, like a big street sign). Three turns, three times the same grey page. Then the wall turns to a world of its own for each shop:
«رمّان» (juice, its seeds burst out of the screen: colours), «حرير» (abayas, silk goes round the phone: type), «قطرة» (care, a ring of water: movement); all three once more, fast; elyaweb. The shops are made up.
x right, y away from the camera, z up; centimetres (the phone is 7.2 × 15.1). First pages.cjs and cut.py. .venv3d/bin/python show.py --out media/DIR [--list frames] [--width 360]   (60 to the second)"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from lib import *
import lib, real, bpy, numpy as np; lib.ROOT = real.ROOT = '/home/user/clip-studio'; lib.HERE = real.HERE = '/home/user/clip-studio/films'; real.PH = lib.HERE + '/ph'
from mathutils import Vector, Matrix, Euler, Quaternion
from shapely.geometry import Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); ART = HERE + '/media/art/'; DUR = 14.3; N = round(DUR * FPS) + 2; TT = np.arange(N) / FPS; X90 = Matrix.Rotation(rad(90), 4, 'X'); HID = Matrix.Translation((0, 0, -500)) @ Matrix.Scale(.001, 4)
A, B, C, Q = 2.12, 5.0, 7.9, 10.55; E = Q + 1.20          # the worlds: juice, silk, water, the studio
TURNS = [(.10, 'row', .34), (.60, 'back', .34), (1.10, 'row', .34), (A, 'mid', .56), (B, 'row', .56), (C, 'back', .56), (Q, 'mid', .30), (Q + .36, 'row', .30), (Q + .72, 'mid', .30), (E, 'mid', .62)]
io = lambda t, a, b: smoother((t - a) / (b - a)); up = lambda t, a, d=.42, k=1.5: back((t - a) / d, k); ex = lambda t, a, k: math.exp(-(t - a) / k) if t >= a else 0.
def attr(nt, n): return nt.n('Attribute', _attribute_type='OBJECT', _attribute_name=n).outputs['Fac']
def tex(nt, f): return nt.n('TexImage', _image=D.images.load(ART + f, check_existing=True), _extension='EXTEND', _interpolation='Cubic').outputs[0]
def printed(name, imgs, swaps, rough=.4, coat=.25, glow=.10, crough=.12):
    """A printed face that shows imgs one after the other; it changes while nobody sees it (swaps: the times)."""
    m = mat(name, rough=rough, coat=coat, coat_rough=crough); nt = NT(m.node_tree); b = bsdf(m); c = tex(nt, imgs[0])
    for f, t0 in zip(imgs[1:], swaps): v = nt.n('Value').outputs[0]; bake(m.node_tree, v.path_from_id('default_value'), (TT >= t0).astype(float)); c = nt.mix(v, c, tex(nt, f))
    nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; m.cycles.emission_sampling = 'NONE'; return m

# ── the wall ──
NS, PITCH, WH, WY = 19, 2.0, 62., 10.5
def wall():
    F = [printed('f0', ['grey.jpg', 'drop.jpg'], [B - .3]), printed('f1', ['grey.jpg', 'ruby.jpg', 'ely.jpg'], [A - .4, Q + .66]), printed('f2', ['grey.jpg', 'silk.jpg'], [A + 1.6])]; edge = mat('edge', '#d6ab62', rough=.22, metal=1.); s = PITCH * 1.0 + .075; R = s / math.sqrt(3); tri = Polygon([(R * math.cos(rad(90 + 120 * k)), R * math.sin(rad(90 + 120 * k))) for k in range(3)]).buffer(-.032).buffer(.032, quad_segs=4); W_ = NS * PITCH; o_ = []
    for i in range(NS):
        x0 = (i - (NS - 1) / 2) * PITCH; me = curve_mesh(f'slat{i}', [list(tri.simplify(.001).exterior.coords)[:-1]], WH, 0., 0); o = add(f'slat{i}', me, F + [edge]); shade(o, 25); n = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', n); n = n.reshape(-1, 3); idx = np.full(len(n), 3, np.int32)
        for k in range(3): a = rad(-90 - 120 * k); idx[(n[:, 0] * math.cos(a) + n[:, 1] * math.sin(a)) > .999] = k
        me.polygons.foreach_set('material_index', idx); u = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]; uv = np.zeros((len(me.loops), 2)); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
        for p in me.polygons:
            k = idx[p.index]
            if k > 2: continue
            a = rad(120 * k)
            for l in p.loop_indices: v = V[me.loops[l].vertex_index]; uv[l] = ((x0 + v[0] * math.cos(a) - v[1] * math.sin(a)) / W_ + .5, v[2] / 50. + .5)
        u.data.foreach_set('uv', uv.ravel()); q = i / (NS - 1); m = abs(i - (NS - 1) / 2) / ((NS - 1) / 2); th = np.zeros(N); dep = np.zeros(N)
        for t0, how, d in TURNS:
            dl = {'row': q * .30, 'back': (1 - q) * .30, 'mid': m * .30}[how] * (d / .5 if d < .5 else 1)
            th += [120 * back((t - t0 - dl) / d, 1.1) for t in TT]; dep += [-1.1 * math.sin(math.pi * clamp((t - t0 - dl) / d)) for t in TT]
        # the seeds' blast and the drop shake the wall as they pass
        dep += [-.55 * ex(t, A + 1.47 + .30 * m, .20) * math.sin(15 * (t - A - 1.47 - .30 * m)) - .45 * ex(t, C + 1.47 + .30 * m, .20) * math.sin(15 * (t - C - 1.47 - .30 * m)) for t in TT]
        dep += [-.7 * ex(t, A + .02 + .22 * m, .16) * math.cos(16 * (t - A)) + .5 * ex(t, C + .55 + .4 * m, .3) * math.sin(13 * (t - C - .55 - .4 * m)) for t in TT]
        o.rotation_mode = 'XYZ'; bake(o, 'rotation_euler', np.stack([0 * th, 0 * th, np.radians(th)], 1)); bake(o, 'location', np.stack([0 * th + x0, WY + dep, 0 * th - .6], 1))

# ── the phone ──
def turns(t):      # how far the phone has gone round
    return sum(360 * smoother((t - t0 + .06) / (d + (.10 if d < .5 else .22))) for t0, how, d in TURNS[:-1])
def phone_():
    ti = mat('ti', '#7d6f63', rough=.24, metal=1.); gl = mat('bezel', '#040305', rough=.05, coat=1., coat_rough=.02); G = empty('phone'); I = empty('in', parent=G); I.rotation_euler = (rad(90), 0, 0); kid = lambda o: (setattr(o, 'parent', I), o)[1]
    kid(slab('body', 7.24, 15.09, .80, 1.12, .16, ti, loc=(0, 0, 0), n=20)); kid(slab('front', 7.08, 14.93, .10, 1.06, .045, gl, loc=(0, 0, .375), n=20)); kid(slab('backg', 7.0, 14.85, .10, 1.02, .04, mat('backg', '#2b2523', rough=.32, coat=.4), loc=(0, 0, -.375), n=20))
    kid(slab('hump', 3.5, 3.6, .22, .95, .07, mat('hump', '#3a322e', rough=.2, metal=.6), loc=(-1.45, 5.35, -.50), n=16))
    for x, y in ((-2.2, 6.1), (-2.2, 4.6), (-.72, 5.35)): kid(cyl(f'cam{y}{x}', .66, .22, ti, loc=(x, y, -.66), bevel=.04)); kid(cyl(f'len{y}{x}', .50, .05, mat(f'len{y}{x}', '#05060c', rough=.03, coat=1.), loc=(x, y, -.79)))
    m = mat('screen', '#020203', rough=.12, coat=1., coat_rough=.03); nt = NT(m.node_tree); im = D.images.load(ART + 'scr/s0002.jpg'); im.source = 'SEQUENCE'; x = nt.n('TexImage', _image=im, _extension='EXTEND', _interpolation='Cubic'); q = x.image_user; q.frame_duration = N; q.frame_start = 1; q.frame_offset = 0; q.use_auto_refresh = True; b = bsdf(m); nt.link(x.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .92; m.cycles.emission_sampling = 'NONE'
    s = kid(slab('scr', 6.75, 6.75 * 844 / 390, .012, .92, .003, m, loc=(0, 0, .432), n=20)); uv_plane(s, 6.75, 6.75 * 844 / 390); kid(slab('isle', 1.95, .52, .012, .259, .003, mat('isle', '#020203', rough=.08), loc=(0, 6.83, .443)))
    for x, y, h in ((3.64, 2.6, 1.7), (-3.64, 3.6, .55), (-3.64, 2.35, 1.05), (-3.64, 1.05, 1.05)): kid(rbox(f'btn{y}', (.09, h, .30), .035, 3, ti, (x, y, 0)))
    def f(t):
        hop = sum(1.0 * math.sin(math.pi * clamp((t - t0) / (d + .1))) for t0, _, d in TURNS[:-1]); sh = .10 * io(t, 1.62, A - .06) * (t < A) * math.sin(95 * t); kick = -1.6 * ex(t, A, .12) * math.sin(14 * (t - A)) if t > A else 0; go = in3((t - E + .05) / .42); fl = .16 * math.sin(1.7 * t)
        lean = lerp(0, 1, io(t, A, A + .5)); return Matrix.Translation((sh, -hop * .8 + 1.2 * kick - 7 * go, -2.0 + .35 * hop + fl - 30 * go)) @ Matrix.Rotation(rad(turns(t) + lean * 5 * math.sin(1.1 * t) + 8 * sh), 4, 'Z') @ Matrix.Rotation(rad(-4 * lean + 40 * go), 4, 'X') @ Matrix.Rotation(rad(6 * sh + 3 * lean * math.sin(.8 * t + 1)), 4, 'Y')
    bake_mats(G, [f(t) for t in TT])

# ── juice ──
def free(rnd, y0, y1, seen, top=9.5):      # a place beside the phone, never over its page nor over the words, from where the camera stands meanwhile: seen = [(azimuth, elevation, distance)…]
    V = []
    for az, el, d in seen: a, e = rad(az), rad(el); p = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d + Vector((0, 0, -.8)); V.append((p, (Vector((0, 0, -.8)) - p).to_track_quat('-Z', 'Y').inverted()))
    while True:
        P = Vector((rnd.uniform(-12, 12), rnd.uniform(y0, y1), rnd.uniform(-15, top + 2))); ok = True
        for p, q in V:
            c = q @ (P - p); k = 40 / max(5, -c.z); x, z = c.x * k, c.y * k
            if (abs(x) < 4.6 and abs(z + 1.2) < 8.7) or z > top + 1.5: ok = False; break
        if ok: return P
def seedmesh(n):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); rnd = random.Random(n); pl = [(Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized(), rnd.uniform(.74, .90)) for _ in range(9)]
    for v in bm.verts:
        d = v.co.normalized(); r = 1.
        for q, h in pl: c = d.dot(q); r = min(r, h / c) if c > .05 else r
        v.co = d * lerp(r, 1, .22); z = v.co.z; w = .62 * (1 - .42 * max(0, z) ** 1.6); v.co = Vector((v.co.x * w, v.co.y * w * .86, z))
    for _ in range(3): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    me = D.meshes.new(f'seed{n}'); bm.to_mesh(me); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return me
SEEN1 = [(-13, -5, 44), (-19, -7, 41), (-25, -9, 38)]; SEEN2 = [(-12, 15, 43), (-23, 9, 38)]
def juice():
    m = mat('aril', '#d1001f', rough=.04, coat=1., coat_rough=.02, trans=.62, ior=1.38); b = bsdf(m); b.inputs['Subsurface Weight'].default_value = .5; b.inputs['Subsurface Radius'].default_value = (1., .12, .08); b.inputs['Subsurface Scale'].default_value = .35; b.inputs['Emission Color'].default_value = lin('#ff0a26'); b.inputs['Emission Strength'].default_value = .10; M = [seedmesh(k) for k in range(5)]; [x.materials.append(m) for x in M]; rnd = random.Random(4)
    fade = lambda t: in3((t - B + .02) / .40)
    def fly(o, p0, p1, s, r0, w, late=0.):
        ax = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized(); dr = Vector((rnd.uniform(-.5, .5), -rnd.uniform(.2, .9), rnd.uniform(-.5, .1)))
        def f(t):
            u = t - A - late
            if u < 0 or t > B + .55: return HID
            q = .90 * (1 - math.exp(-u / .13)) + .10 * (1 - math.exp(-u / 1.3)); p = p0.lerp(p1, q) + dr * u * .55 + Vector((0, 0, 1.3 * math.exp(-u / .5) * math.sin(5 * u) * .3)); g = fade(t); w1 = ex(u, 1.47 + .010 * (p1.x ** 2 + p1.z ** 2) ** .5, .32) * math.sin(4.6 * (u - 1.47 - .010 * (p1.x ** 2 + p1.z ** 2) ** .5)); p += Vector((p1.x, -3, p1.z + 2)) * .26 * w1 + Vector((-34 * g, 6 * g, 5 * g)); return Matrix.Translation(p) @ Quaternion(ax, r0 + w * (u * .5 + 2.2 * (1 - math.exp(-u / .25)))).to_matrix().to_4x4() @ Matrix.Scale(s * smooth(u / .05 + .1), 4)
        bake_mats(o, [f(t) for t in TT])
    for k in range(250):
        near = k % 12 == 0; p1 = free(rnd, -19, -12, SEEN1) if near else free(rnd, -8, 7, SEEN1, 12.); o = add(f'aril{k}', M[k % 5]); o.data.materials or o.data.materials.append(m); fly(o, Vector((rnd.uniform(-2.9, 2.9), -.6, rnd.uniform(-8, 4.5))), p1, rnd.uniform(.50, .78), rnd.uniform(0, 6), rnd.uniform(-2.4, 2.4), rnd.uniform(0, .07) ** 1)
    for n, (p1, s, r0, w) in enumerate([((-7.6, -3.5, -10.2), 1., .5, .5), ((7.3, 2.5, 4.4), .92, 2.2, -.45)]): o = real.scan('food_pomegranate_01', width=5.6); hold = empty(f'pomh{n}'); o.parent = hold; o.location = (0, 0, -o['h'] / 2); fly(hold, Vector((0, .5, -2)), Vector(p1), s, r0, w, .03)

# ── silk ──
def sheet(name, m, nu, nv, fn, times):
    """A cloth given by fn(t, u, v) → (nu, nv, 3); its shapes follow each other."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); F = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]; S_ = [fn(t, u, v).reshape(-1, 3) for t in times]; me = D.meshes.new(name); me.from_pydata(S_[0].tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); l = me.uv_layers.new(name='UVMap'); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); l.data.foreach_set('uv', np.stack([u.ravel()[vi] * 12, v.ravel()[vi]], 1).ravel()); o = add(name, me, [m])
    for i, p in enumerate(S_): kb = o.shape_key_add(name=str(i), from_mix=False); kb.data.foreach_set('co', np.asarray(p, np.float32).ravel()); kb.interpolation = 'KEY_LINEAR'
    K = o.data.shape_keys; K.use_relative = False; fr = np.array([b.frame for b in K.key_blocks]); bake(K, 'eval_time', np.interp(TT, times, fr)); bake(o, 'hide_render', ((TT < times[0] - .001) | (TT > times[-1] + .001)).astype(float)); return o
def satin_(name, col, back_col):
    m = mat(name, col, rough=.30, sheen=.25, aniso=.55, spec=.7); nt = NT(m.node_tree); b = bsdf(m); g = nt.n('NewGeometry'); c = nt.mix(g.outputs['Backfacing'], lin(col), lin(back_col)); nt.link(c, b.inputs['Base Color']); b.inputs['Metallic'].default_value = .25; return m
def silk():
    times = np.linspace(B - .02, C + .52, 44)
    def rib(ph, turns_, w, R, z0, z1, sgn, late, pw):
        def f(t, u, v):
            q = t - B - late; grow = max(.001, out3(q / .95)); gone = in3((t - C + .02) / .48); s = u * grow; a = ph + sgn * (turns_ * 2 * math.pi * s + .55 * q); r = R * (1 + .16 * np.sin(3.1 * a + 1.3 * q) + .05 * np.sin(9 * s * turns_ + 3 * q)); z = z0 + (z1 - z0) * s ** pw + 1.0 * np.sin(2 * a + 1.7 * q) + .5 * np.sin(5 * s * turns_ * 2 + 2.4 * q); wd = w * np.minimum(1, (1 - u) * 6 + .02) ** .6 * (.86 + .14 * np.sin(4 * a - q)); tw = .55 * np.sin(1.6 * a + .9 * q + ph)
            fold = .34 * np.sin(v * 5.2 + 3 * np.sin(1.4 * a + q)) * np.sin(2.3 * a + 1.1 * q) + .16 * np.sin(v * 9 - 2.6 * a + 2 * q); rr = r + fold + v * wd * np.sin(tw); x = rr * np.cos(a); y = .80 * rr * np.sin(a); zz = z + v * wd * np.cos(tw) + .22 * np.cos(v * 4 + a * 2); return np.stack([x + 36 * gone, y - 3 * gone, zz + 6 * gone * s], -1)
        return f
    sheet('silkA', satin_('sA', '#046b50', '#0a8f6c'), 420, 40, rib(-1.9, 1.62, 1.75, 6.4, -18., 12.5, 1, 0., 1.7), times); sheet('silkB', satin_('sB', '#d9b06c', '#b98a44'), 380, 26, rib(.9, 1.35, .72, 7.6, 11.5, -10., -1, .10, 1.), times)

# ── water ──
def water():
    gl = D.materials.new('water'); gl.use_nodes = True; b = bsdf(gl)
    for k, v in (('Transmission Weight', 1.), ('Roughness', 0.), ('IOR', 1.33), ('Base Color', (.90, .97, 1., 1.)), ('Coat Weight', .3)): b.inputs[k].default_value = v
    times = np.linspace(C - .02, Q + .46, 46); nu, nv = 300, 30; u = np.arange(nu) / nu * 2 * math.pi; v = np.arange(nv) / nv * 2 * math.pi; U, V_ = np.meshgrid(u, v, indexing='ij'); F = [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu) for j in range(nv)]
    def ring(name, R, r, ph, sp, tilt, z, late):
        S_ = []
        for t in times:
            q = max(0., t - C - late); g = back(q / .62, 1.5) if q > 0 else .001; gone = in3((t - Q + .04) / .42); a = U + sp * q; n = 1 + .34 * np.sin(3 * U + 2.1 * q + ph) + .22 * np.sin(5 * U - 3.2 * q + V_) + .12 * np.sin(9 * U + 4.1 * q - 2 * V_ + ph) + .10 * np.sin(14 * U - 5 * q + 3 * V_); rr = r * n * min(1, .25 + q * 2.6) * (1 - .8 * gone); wob = .5 * np.sin(2 * U + 1.6 * q + ph) + .22 * np.sin(5 * U - 2.7 * q); RR = R * max(.02, g) * (1 + 2.4 * gone) + 1.5 * ex(q, 1.40, .35) * math.sin(5 * max(0, q - 1.40)) + .55 * np.sin(3 * U - 1.9 * q + ph) + rr * np.cos(V_); x, y, zz = RR * np.cos(a), .82 * RR * np.sin(a), rr * np.sin(V_) + wob; c, s = math.cos(tilt + .10 * math.sin(1.3 * q)), math.sin(tilt + .10 * math.sin(1.3 * q)); S_.append(np.stack([x * c - zz * s, y, x * s + zz * c + z], -1).reshape(-1, 3))
        me = D.meshes.new(name); me.from_pydata(S_[0].tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = add(name, me, [gl]); o.visible_shadow = False
        for i, p in enumerate(S_): kb = o.shape_key_add(name=str(i), from_mix=False); kb.data.foreach_set('co', np.asarray(p, np.float32).ravel()); kb.interpolation = 'KEY_LINEAR'
        K = o.data.shape_keys; K.use_relative = False; fr = np.array([k.frame for k in K.key_blocks]); bake(K, 'eval_time', np.interp(TT, times, fr)); bake(o, 'hide_render', ((TT < C + late) | (TT > Q + .42)).astype(float))
    ring('w1', 7.4, .95, 0., 1.5, .30, -1.6, .10); ring('w2', 6.6, .42, 2., -2.0, -.42, -3.2, .22)
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); me = D.meshes.new('dropl'); bm.to_mesh(me); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(gl); rnd = random.Random(9)
    for k in range(80):
        o = add(f'dropl{k}', me); o.visible_shadow = False; p1 = free(rnd, -13, 6, SEEN2); s = .10 + .52 * rnd.random() ** 3; a0 = rnd.uniform(0, 6.28); p0 = Vector((3 * math.cos(a0), 3 * math.sin(a0), -2)); late = .08 + .15 * rnd.random(); f0 = rnd.uniform(5, 9)
        def f(t):
            q = t - C - late
            if q < 0 or t > Q + .46: return HID
            g = in3((t - Q + .06) / .42); p = p0.lerp(p1, .88 * (1 - math.exp(-q / .16)) + .12 * (1 - math.exp(-q / 1.4))); p = p + Vector((p.x * .9, -6, p.z * .8)) * g + Vector((0, 0, .5 * math.sin(.9 * q + a0))); w = .22 * math.exp(-q / .8) * math.sin(f0 * q * 1.6) + .05 * math.sin(3 * q + a0); return Matrix.Translation(p) @ Matrix.Diagonal((s * (1 + w), s * (1 + w), s * (1 - 1.6 * w), 1)) if s else HID
        bake_mats(o, [f(t) for t in TT])

def name_():
    lg = mat('logog', '#ffd592', rough=.24, metal=.55, coat=.5, emit='#ffb95a', emit_power=.30); gd = mat('logos', '#c98d3c', rough=.2, metal=1.); G = sorted(real.polys_of(logo_=True, w=10.3), key=lambda q: q.centroid.x); from shapely import affinity
    for n, S in enumerate(G):
        c = S.centroid; q = affinity.translate(S, -c.x, -c.y).simplify(.003); loops = [list(l.coords)[:-1] for l in [q.exterior, *q.interiors] if Polygon(l).area > .003]; o = add(f'g{n}', curve_mesh(f'g{n}', loops, 1.1, .035, 3), [lg, gd]); shade(o, 30); nm = np.empty(len(o.data.polygons) * 3); o.data.polygons.foreach_get('normal', nm); o.data.polygons.foreach_set('material_index', (np.abs(nm.reshape(-1, 3)[:, 2]) <= .9).astype(np.int32)); t0 = E + .10 + .035 * n
        def f(t):
            if t < t0: return HID
            u = up(t, t0, .52, 1.6); v = clamp((t - t0) / .52); return Matrix.Translation((c.x * 1.3, lerp(9, -1, u), c.y * 1.3 - .4)) @ Matrix.Rotation(rad(-120 * (1 - out3(v))), 4, 'Z') @ X90 @ Matrix.Scale(1.3 * max(.02, u), 4)
        bake_mats(o, [f(t) for t in TT])

def light():
    world('#ffffff', .25, hdri='studio_small_09_2k.hdr', hdri_power=.42)
    area('key', (-19, -26, 24), (4, 4), 17000, look=(0, 4, -1), color='#fff1e0', glossy=False); area('fill', (22, -20, -6), (12, 22), 3400, look=(0, 4, 0), color='#dfe8ff', glossy=False)
    panel('pl', (-13, -11, 2), (2.6, 34), 5., look=(0, 0, 0)); panel('pr', (14, -8, 0), (2.0, 34), 4., look=(0, 0, 0)); panel('pt', (0, -12, 22), (26, 5), 3.2, look=(0, 0, 0))

def shot():
    # (time, azimuth, elevation, distance, look x, z)
    K = [(0, 7, -4, 32, 0, -.6), (1.5, -5, 3, 37.5, 0, -.4), (A - .05, -2, 1, 30, 0, -1.0), (A + .30, -13, -5, 44, 0, -.7), (A + 1.45, -19, -7, 41, 0, -.8), (B - .10, -25, -9, 38, 0, -.9), (B + .46, 17, 9, 43, 0, -.7), (C - .10, 27, 11, 38, 0, -.9), (C + .48, -12, 15, 43.5, 0, -.7), (Q - .08, -23, 9, 38, 0, -.9), (Q + .16, 0, 2, 43, 0, -.7), (E - .10, 3, 0, 32, 0, -1.2), (E + .55, -7, 4, 43, 0, .4), (DUR, 3, 1, 37, 0, .4)]; T_ = np.array([k[0] for k in K]); from scipy.interpolate import PchipInterpolator as P_; f = P_(T_, np.array([k[1:] for k in K], float)); V = f(np.clip(TT, 0, DUR)); r = 8; w = np.exp(-.5 * (np.arange(-r, r + 1) / 3.) ** 2); w /= w.sum(); V = np.stack([np.convolve(np.pad(V[:, k], r, mode='edge'), w, 'valid') for k in range(5)], 1)
    c = D.cameras.new('cam'); o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = 50; c.clip_start = .05; c.clip_end = 400; ms = []; SH = [(t0 + d * .9, .10) for t0, _, d in TURNS[:3]] + [(A, .55), (B + .45, .18), (C + .12, .24), (A + 1.5, .12), (C + 1.5, .12), (Q + .26, .16), (Q + .62, .16), (Q + .98, .16), (E + .5, .30)]
    for t, (az, el, d, x, z) in zip(TT, V):
        a, e = rad(az), rad(el); g = Vector((x, 0, z)); p = g + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d; s = sum(k * math.exp(-(t - h) / .12) * math.sin(54 * (t - h)) for h, k in SH if t >= h); g = g + Vector((.5 * s, 0, s)); ms.append(Matrix.LocRotScale(p, (g - p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), rad(1.1 * s)), None))
    bake_mats(o, ms); c.dof.use_dof = True; bake(c, 'dof.focus_distance', V[:, 2] - .6); c.dof.aperture_fstop = .16; S = bpy.context.scene; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 1. if '--prev' in sys.argv else .5

PARTS = dict(wall=wall, phone=phone_, juice=juice, silk=silk, water=water, name=name_, light=light, shot=shot)
def build(): bpy.context.scene.world = None; [f() for f in PARTS.values()]; S = bpy.context.scene; S.cycles.transmission_bounces = 6; S.cycles.max_bounces = 8
if __name__ == '__main__': run(build, DUR, samples=16, exposure=.04, bounces=6)
