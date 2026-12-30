"""m19: how many messages before one order? A phone fills up with questions until it is packed; the site comes forward from behind and throws them all out, answers the ones that matter in place,
the customer chooses, and one ready order comes out; elyaweb. Units: centimetres, z up, the camera looks along +y, the phone's glass is the plane y = 0.   First dish.py, pages.cjs, sim.py.   .venv3d/bin/python show.py --out media/DIR [--list frames] [--width 360] [--samples 12]   (60 to the second)"""
import os, sys, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from lib import *
import lib, bpy, numpy as np; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); from geo import *
UI = HERE + '/media/ui/'; R = json.load(open(UI + 'rects.json')); B = R['page']; N = round(DUR * FPS) + 2; TT = [i / FPS for i in range(N)]; M0 = Matrix.Translation((0, 0, CZ)) @ Matrix.Rotation(rad(90), 4, 'X'); Z = .15; KC = .0185
io = lambda t, a, b: smoother((t - a) / (b - a)); up = lambda t, a, d=.42, k=1.5: back((t - a) / d, k); ex = lambda t, a, k: math.exp(-(t - a) / k) if t >= a else 0.
HID = Matrix.Translation((0, 0, -90)) @ Matrix.Diagonal((.001, .001, .001, 1)); QA = [('av', 'متوفر؟', -1), ('dl', 'كم يوم التوصيل؟', 1), ('mp', 'وين محلكم؟', -1), ('hr', 'متى تفتحون؟', 1), ('sw', 'فيه لون ثاني؟', -1)]; qt_ = lambda i: T['q0'] + T['qs'] * i
def attr(nt, n): return nt.n('Attribute', _attribute_type='OBJECT', _attribute_name=n).outputs['Fac']
def tex(nt, f): return nt.n('TexImage', _image=D.images.load(UI + f + '.png', check_existing=True), _extension='EXTEND', _interpolation='Cubic').outputs[0]
def lit(name, names, power=.95, rough=.30, coat=.35, pw=False):
    m = mat(name, rough=rough, coat=coat, coat_rough=.05); nt = NT(m.node_tree); b = bsdf(m); v = attr(nt, 'ed'); c = tex(nt, names[0])
    for i, n in enumerate(names[1:]): c = nt.mix(nt.math('MINIMUM', nt.math('MAXIMUM', nt.math('SUBTRACT', v, float(i)), 0.), 1.), c, tex(nt, n))
    nt.link(nt.mix(nt.math('SUBTRACT', 1., nt.math('MULTIPLY', attr(nt, 'pw'), .38)) if pw else .62, c, (.004, .012, .013, 1)), b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); nt.link(nt.math('MULTIPLY', attr(nt, 'pw'), power), b.inputs['Emission Strength']) if pw else setattr(b.inputs['Emission Strength'], 'default_value', power); return m
def outline(w, h, r, small=None):
    if small is None: return rrect(w, h, r, 9, 2.0)
    P = []
    for cx, cy, a0, q in ((w / 2, -h / 2, -90, small), (w / 2, h / 2, 0, r), (-w / 2, h / 2, 90, r), (-w / 2, -h / 2, 180, r)):
        sx, sy = (1 if cx > 0 else -1), (1 if cy > 0 else -1)
        for i in range(10): a = rad(a0 + 10 * i); P.append((cx - sx * q + q * math.cos(a), cy - sy * q + q * math.sin(a)))
    return P
def solid(name, rect, sheet, k, depth, r, m, back_, both=False, small=None, bev=.035):
    """A block that carries its own piece of a picture on its face and edges (both: on its back too, readable from there)."""
    x, y, w, h = rect; me = curve_mesh(name, [outline(w * k, h * k, r, small)], depth, bev); o = add(name, me, [m, back_]); shade(o, 35); n = len(me.polygons); nm = np.empty(n * 3); me.polygons.foreach_get('normal', nm); bk = nm.reshape(-1, 3)[:, 2] < -.9
    if not both: me.polygons.foreach_set('material_index', bk.astype(np.int32))
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); ls = np.empty(n, np.int32); me.polygons.foreach_get('loop_start', ls); lt = np.empty(n, np.int32); me.polygons.foreach_get('loop_total', lt); flip = np.repeat(bk, lt) if both else np.zeros(len(li), bool); e = 1.6
    uv = me.uv_layers.new(name='UVMap'); X = np.where(flip, -co[li, 0], co[li, 0]); u = (x + w / 2 + X / k * (w - 2 * e) / w) / sheet[0]; v = 1 - (y + h / 2 - co[li, 1] / k * (h - 2 * e) / h) / sheet[1]; uv.data.foreach_set('uv', np.stack([u, v], 1).ravel()); o['ed'] = 0.; o['pw'] = 1.; return o
def dims(k, s=K): return B[k][2] * s, B[k][3] * s
def slot(k, z=Z): x, y, w, h = B[k]; return M0 @ Matrix.Translation(((x + w / 2 - 195) * K, (422 - y - h / 2) * K, z))
def scaled(m, d, base): return m @ Matrix.Diagonal((d[0] / base[0], d[1] / base[1], 1, 1))

def build(): bpy.context.scene.world = None; stage(); phone_(); messages(); page(); order(); light(); shot()

def stage():
    w = mat('wall', '#0e3339', rough=.75, spec=.2); cove(w, w=420, front=-200, back_=70, r=50, h=170, z=-70)
    st = tex_mat('stone', 'concrete_wall_008', .06, tint='#5c8fa0', rough_mul=.8, bump=.35, coat=.1); (ry, rz), L = ramp(); a = rad(RAMP); y1, z1 = ry - math.cos(a) * L, rz - math.sin(a) * L; W2 = 8.6; P = [(3.6, rz), (ry, rz), (y1, z1), (y1, -60), (3.6, -60)]
    me = D.meshes.new('plinth'); vs = [(s * W2, y, z) for s in (-1, 1) for y, z in P]; me.from_pydata(vs, [], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)]); me.update(); o = add('plinth', me, [st]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); b = o.modifiers.new('b', 'BEVEL'); b.width = .09; b.segments = 3
    # the name on the face of the plinth
    G, ls = lib.logo('brand', 2.35, .22, .03, [gold('brandm', rough=.22, emit='#f0ab4a', emit_power=.34)]); a = T['logo']; bake_mats(G, [Matrix.Translation((0, y1 - .13 + .5 * (1 - out3((t - a) / .7)), -2.55)) for t in TT])

def phone_():
    fr = mat('frame', '#59605e', rough=.24, metal=1., grain=[3., .04]); inn = mat('inner', '#0a1d20', rough=.35, coat=.4); r = .95; b = .24; H = DEEP + .55
    ring = add('ring', curve_mesh('ring', [rrect(GW + 2 * b, GH + 2 * b, r + b, 18), rrect(GW, GH, r, 18)], H, .06), [fr, inn]); shade(ring, 35); me = ring.data; n = len(me.polygons); c = np.empty(n * 3); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3); nm = np.empty(n * 3); me.polygons.foreach_get('normal', nm); nm = nm.reshape(-1, 3); inside = (np.abs(nm[:, 2]) < .5) & ((np.abs(c[:, 0]) < GW / 2 + .02) & (np.abs(c[:, 1]) < GH / 2 + .02)); me.polygons.foreach_set('material_index', inside.astype(np.int32)); ring.matrix_world = M0 @ Matrix.Translation((0, 0, -H / 2 + .05))
    k = slab('backp', GW + .3, GH + .3, .2, r + .1, .04, fr); k.matrix_world = M0 @ Matrix.Translation((0, 0, -H + .05))
    # a line of light around the inside, near the glass
    led = mat('led', '#000000', emit='#d9f6f2', emit_power=1.); q = add('led', curve_mesh('led', [rrect(GW - .01, GH - .01, r, 18), rrect(GW - .09, GH - .09, r - .04, 18)], .09, 0), [led]); q.matrix_world = M0 @ Matrix.Translation((0, 0, -DEEP + .32)); bake_sock(led, bsdf(led).inputs['Emission Strength'], np.array([4.5 * (1 - io(t, T['push'], T['push'] + .3)) for t in TT]))
    for i, (loc, sz, pw) in enumerate((((0, DEEP * .5, CZ + GH / 2 - .1), (GW * .8, DEEP * .6), 260), ((-GW / 2 + .06, DEEP * .75, CZ), (.4, GH * .8), 150), ((GW / 2 - .06, DEEP * .75, CZ), (.4, GH * .8), 150))):
        a = area(f'in{i}', loc, sz, pw, look=(0, DEEP * .5, CZ), color='#d5f3ef'); a.visible_glossy = False; bake(a.data, 'energy', np.array([pw * (1 - io(t, T['push'], T['push'] + .35)) for t in TT]))
    s = slab('isle', 1.85, .50, .012, .249, .003, mat('isle', '#010101', rough=.1)); bake_mats(s, [M0 @ Matrix.Translation((0, 422 * K - .48, .05)) if t > T['push'] + .30 else HID for t in TT])      # the messages stay readable up to the top
    g = mat('glass'); nt = NT(g.node_tree); o = [n for n in g.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0]; lw = nt.n('LayerWeight', Blend=.32).outputs['Fresnel']; tr = nt.n('BsdfTransparent'); gs = nt.n('BsdfGlossy', Roughness=.03); mx = nt.n('MixShader'); nt.link(nt.math('MULTIPLY', nt.math('MULTIPLY', lw, .55), attr(nt, 'on')), mx.inputs[0]); nt.link(tr.outputs[0], mx.inputs[1]); nt.link(gs.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], o.inputs[0])
    P = rrect(GW, GH, r, 16); me = D.meshes.new('glass'); me.from_pydata([(x, y, 0) for x, y in P], [], [tuple(range(len(P)))]); go = add('glass', me, [g]); go.visible_shadow = False; go['on'] = 1.; bake(go, '["on"]', np.array([1. if t < T['push'] - .02 else 0. for t in TT])); bake_mats(go, [M0 if t < T['push'] - .01 else HID for t in TT])

def bub_mat():
    m = mat('msg', rough=.30, coat=.55, coat_rough=.10); nt = NT(m.node_tree); b = bsdf(m); c = tex(nt, 'bubs'); nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .10; return m
def bub(name, k, m): q = R['bubs'][k]; return solid(name, q, R['bubsSize'], KB, BD, .40, m, m, True, .09, .06)
def messages():
    d = np.load(HERE + '/media/sim.npz'); P, born, kind = d['pose'], d['born'], d['kind']; m = bub_mat()
    for i in range(len(born)):
        o = bub(f'm{i}', int(kind[i]), m); L = []; gone = False
        for f, t in enumerate(TT):
            if f >= len(P) or t < born[i] or gone: L.append(HID); continue
            p = P[f, i]; gone = p[2] < -16; s = max(.02, up(t, born[i], .16, 2.2)); L.append(Matrix.Translation(p[:3].tolist()) @ Quaternion(p[3:].tolist()).to_matrix().to_4x4() @ Matrix.Scale(s, 4))
        bake_mats(o, L)
    # five of them come back, land on the page and turn over: the answer is on the other side
    W = [w[0] for w in R['words']]; F = lit('ans', ['s0', 's1'], pw=False); bk = mat('backs', '#c9ccbf', rough=.35)
    for i, (k, s, sd) in enumerate(QA):
        n = len(W) - 1 - W[::-1].index(s); t0 = qt_(i); bd = (R['bubs'][n][2] * KB, R['bubs'][n][3] * KB); td = dims(k); S = slot(k, 0); c = S.translation; A = Vector((sd * 8.5, -9.5, c.z - 6.5)); o = bub('q' + k, n, m); a = solid('a' + k, B[k], (390, 844), K, .28, 15 * K, F, bk); X0 = Matrix.Rotation(rad(90), 4, 'X')
        def path(t):
            u = clamp((t - t0) / .50); g = out3(u) * .75 + smoother(u) * .25; e = (c + Vector((0, -1.05, 0))); mid = Vector((sd * 3.4, -5.2, c.z + 1.8)); p = A * (1 - g) ** 2 + mid * 2 * g * (1 - g) + e * g * g; f = io(t, t0 + .60, t0 + .94); p.y = lerp(p.y, -Z, io(t, t0 + .74, t0 + .98)); p.y -= .9 * math.sin(math.pi * f)
            r = Matrix.Rotation(rad(sd * 42 * (1 - g)), 4, 'Z') @ Matrix.Rotation(rad(-24 * (1 - g)), 4, 'X') @ X0 @ Matrix.Rotation(rad(sd * -16 * (1 - g)), 4, 'Z') @ Matrix.Rotation(math.pi * f, 4, 'X'); w = smoother((f - .1) / .8); return p, r, (lerp(bd[0], td[0], w), lerp(bd[1], td[1], w)), f
        def fq(t):
            if t < t0: return HID
            p, r, dd, f = path(t); return HID if f >= .5 else scaled(Matrix.Translation(p) @ r, dd, bd)
        def fa(t):
            if t < t0: return HID
            p, r, dd, f = path(t)
            if f < .5: return HID
            if t > t0 + 1.0: return slot(k) @ Matrix.Translation((0, 0, press(t, k)))
            return scaled(Matrix.Translation(p) @ r @ Matrix.Rotation(math.pi, 4, 'X'), dd, td)
        bake_mats(o, [fq(t) for t in TT]); bake_mats(a, [fa(t) for t in TT]); bake(a, '["ed"]', np.array([io(t, T['pick'] + .06, T['pick'] + .2) if k == 'sw' else 0. for t in TT]))

def press(t, k):      # a touch: down, back up, a small overshoot
    h = {'sw': [T['pick']], 'qt': [T['qty']], 'ct': [T['send']]}.get(k, []); j = {'he': [(T['pick'] + .10, .42)], 'cb': [(T['add'], .5)], 'ct': [(T['add'] + .16, .35)]}.get(k, [])
    return sum(-.20 * math.sin(math.pi * clamp((t - a + .08) / .26)) for a in h) + sum(v * math.sin(math.pi * clamp((t - a) / .38)) for a, v in j)
def page():
    base = slab('board', GW - .03, GH - .03, .10, .93, .012, None); base.data.materials.append(lit('board', ['base'], power=.60, rough=.12, coat=.9, pw=True)); uv_plane(base, GW, GH); pw = lambda t: .015 + .985 * io(t, T['push'] - .04, T['push'] + .26); base['pw'] = 1.; base['ed'] = 0.; bake(base, '["pw"]', np.array([pw(t) for t in TT])); bake_mats(base, [M0 @ Matrix.Translation((0, 0, -piston(t) - .05)) for t in TT])
    F = lit('blk', ['s0', 's1', 's2'], pw=True); bk = mat('backb', '#c9ccbf', rough=.35)
    for i, k in enumerate(['lo', 'me', 'he', 'nm', 'qt', 'cb', 'ct']):
        o = solid('k' + k, B[k], (390, 844), K, .28, 15 * K, F, bk); late = {'qt': 6.36, 'cb': 6.46, 'ct': 6.56}.get(k)
        def fn(t):
            if late: return HID if t < late else slot(k, lerp(-.6, Z, up(t, late, .45, 2.)) + press(t, k))
            a = T['push'] + .02 + .045 * i; return HID if t < a else slot(k, Z - piston(t) + press(t, k) - .45 * (1 - up(t, a, .32, 1.8)))
        bake_mats(o, [fn(t) for t in TT]); bake(o, '["pw"]', np.array([pw(t) for t in TT]))
        e = {'he': lambda t: io(t, T['pick'] + .10, T['pick'] + .34), 'qt': lambda t: io(t, T['qty'] + .05, T['qty'] + .12), 'cb': lambda t: io(t, T['add'] + .04, T['add'] + .16), 'ct': lambda t: io(t, T['add'] + .2, T['add'] + .36) + io(t, T['send'] + .10, T['send'] + .22)}.get(k); bake(o, '["ed"]', np.array([e(t) for t in TT])) if e else None

def order():
    """The ready order: the button's own copy leaves the page, turns once and has become one clear message."""
    F = lit('ordb', ['s1'], pw=False); C = lit('card', ['card'], power=.80, rough=.32); bk = mat('cb', '#c99a4a', rough=.3, coat=.4); ct = solid('oc', B['ct'], (390, 844), K, .28, 15 * K, F, bk); cw, ch = R['card']; cd = solid('card', (0, 0, cw, ch), (cw, ch), KC, .34, .62, C, bk, small=.12); d0, d1 = dims('ct'), (cw * KC, ch * KC); t0 = T['card']; S = slot('ct').translation; E1 = Vector((0, -7.4, 8.7)); E2 = Vector((2.5, -3.9, 4.9)); X0 = Matrix.Rotation(rad(90), 4, 'X')
    def at(t):
        u = clamp((t - t0) / 1.02); g = smoother(u) * .5 + out3(u) * .5; w = math.sin(math.pi * u); p = S.lerp(E1, g) + Vector((0, -2.6 * w, 0)); v = io(t, T['out'], T['out'] + .95); p = p.lerp(E2, v); fl = .10 * math.sin(2.1 * (t - t0)) * g; p.z += fl; s = lerp(1., .64, v); yaw = lerp(5 * g, -13, v) + 1.6 * math.sin(1.7 * (t - t0)); r = Matrix.Rotation(rad(yaw), 4, 'Z') @ X0 @ Matrix.Rotation(-math.pi * smoother(u), 4, 'X'); q = smoother((u - .1) / .55); return p, r, (lerp(d0[0], d1[0], q) * s, lerp(d0[1], d1[1], q) * s), u, s
    def f0(t):
        if t < t0: return HID
        p, r, d, u, s = at(t); return scaled(Matrix.Translation(p) @ r, d, d0) if smoother(u) < .5 else HID
    def f1(t):
        if t < t0: return HID
        p, r, d, u, s = at(t); return HID if smoother(u) < .5 else Matrix.Translation(p) @ r @ Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Diagonal((d[0] / d1[0], d[1] / d1[1], s, 1))
    bake_mats(ct, [f0(t) for t in TT]); bake_mats(cd, [f1(t) for t in TT])

def light():
    world('#16343a', .22); a = area('key', (-26, -34, 40), (24, 18), 24000, look=(0, 0, 8), color='#fff0dc'); a.visible_glossy = False; a = area('fill', (30, -30, 10), (12, 30), 5200, look=(0, 0, 8), color='#bfe6e4'); a.visible_glossy = False; a = area('rim', (18, 22, 30), (10, 26), 12000, look=(0, 0, 8), color='#ffd7a0'); a.visible_glossy = False
    s = D.lights.new('glow', 'SPOT'); s.color = (.20, .72, .74); s.spot_size = rad(62); s.spot_blend = 1.; s.shadow_soft_size = 8; so = D.objects.new('glow', s); bpy.context.collection.objects.link(so); so.location = (0, 16, 6); so.rotation_euler = (Vector((0, 70, 12)) - Vector((0, 16, 6))).to_track_quat('-Z', 'Y').to_euler(); so.visible_glossy = False; bake(s, 'energy', np.array([330000. * (1 + .5 * io(t, T['out'], T['out'] + 1.2)) for t in TT]))
    a = area('face', (-20, -26, -2), (6, 14), 8500, look=(3, -3.2, -4), color='#fff6ea'); a.visible_glossy = False
    panel('sL', (-24, -20, 18), (7, 34), 2.2, look=(0, 0, 8), color='#fff4e2'); panel('sR', (26, -10, 14), (5, 34), 1.8, look=(0, 0, 8), color='#d5f3f1'); panel('sT', (0, -18, 38), (26, 9), 1.1, look=(0, 0, 8), color='#ffffff')

def shot():
    # from, to, aim at both ends, azimuth, elevation, distance
    ST = [(0., 2.40, (-.5, .4, 4.1), (0, .3, 10.), -24, -7, 16, 3, 10.5, 28.), (2.95, 3.55, (0, -.6, 10.2), (0, -.5, 10.3), -4, 6, 2, 4, 28.5, 26.), (3.95, 6.30, (.1, -.4, 10.5), (0, -.3, 10.3), 14, -10, 5, 7, 24., 22.6), (6.85, 8.75, (0, -.2, 10.0), (0, -.2, 5.2), -13, 9, 6, 8, 23.6, 17.5), (9.65, 11.55, (0, -6., 10.1), (0, -6., 10.), 11, 3, 4, 3, 19.7, 18.9), (12.55, 14.8, (0, -1., 5.7), (0, -1., 5.6), -6, 0, 5, 4, 44, 42.5)]
    def at(S, t): a, b, p0, p1, z0, z1, e0, e1, d0, d1 = S; u = max(-.3, min(1.3, (t - a) / (b - a))); u = lerp(u, smooth(u), .5 if S is ST[0] else 0.); return [*Vector(p0).lerp(Vector(p1), u), lerp(z0, z1, u), lerp(e0, e1, u), lerp(d0, d1, u)]
    V = []
    for t in TT:
        i = max([k for k in range(len(ST)) if t >= ST[k][0]] or [0]); v = at(ST[i], t)
        if i + 1 < len(ST) and t > ST[i][1]: v2 = at(ST[i + 1], t); u = smoother((t - ST[i][1]) / (ST[i + 1][0] - ST[i][1])); v = [lerp(a, b, u) for a, b in zip(v, v2)]
        V.append(v)
    c = D.cameras.new('cam'); o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_width = 36; c.clip_end = 900; c.clip_start = .1; c.lens = 50; loc, q = [], []
    for k, (x, y, z, az, el, d) in enumerate(V):
        t = TT[k]; sh = sum(a * math.exp(-(t - h) / .14) * math.sin(56 * (t - h)) for h, a in ((T['push'] + .06, .20), (T['send'], .05)) if t >= h); a = Vector((x, y, z + sh)); e = a + Vector((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))) * d; loc.append(e); q.append((a - e).to_track_quat('-Z', 'Y'))
    o.rotation_mode = 'QUATERNION'; bake(o, 'location', np.array(loc)); bake(o, 'rotation_quaternion', np.array(q)); c.dof.use_dof = True; bake(c, 'dof.focus_distance', np.array([v[5] for v in V])); bake(c, 'dof.aperture_fstop', np.array([.05 / (.16 + .20 * smooth((v[5] - 14) / 30)) for v in V])); S = bpy.context.scene; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 1. if '--prev' in sys.argv else .5

if __name__ == '__main__': run(build, DUR, samples=16, look='AgX', contrast='Medium High Contrast', exposure=.28, bounces=4, quality='BALANCED')
