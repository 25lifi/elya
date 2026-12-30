"""m21: one take over a phone that lies on a dark table, and what is on its page comes out. Coffee falls onto the glass of the phone and throws up a crown; a tumbler rises out of the page and catches it («رايق», a coffee shop,
made up); ice and milk by a tap; the page turns over tile by tile, roses push up through it and open («ندى», flowers, made up); a colour by a tap, an order by a tap; then both at once, and elyaweb. Units: centimetres; the page lies on
z = 0, its top is +y.   .venv3d/bin/python show.py --out media/DIR [--frames a,b,step] [--scale 33] [--samples 16]      (60 to the second)"""
import os, sys, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from lib import *
import lib, bpy, numpy as np; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
from mathutils import Vector, Matrix, Euler
import flowers
HERE = os.path.dirname(os.path.abspath(__file__)); UI = HERE + '/media/ui/'; TX = '/home/user/clip-studio/assets/tex/'; L = json.load(open(HERE + '/layout.json')); s = 6.75 / 390; DUR = 15.4; N = round(DUR * FPS) + 2; TT = [i / FPS for i in range(N)]
T = dict(hit=.06, glass=1.28, ice=3.36, milk=4.18, askA=5.30, turn=5.86, grow=6.50, color=8.72, ask=10.10, order=10.34, back=11.72, all=12.35, pour=13.55, logo=12.75)
px = lambda x, y: ((x - 195) * s, (422 - y) * s); io = lambda t, a, b: smoother((t - a) / (b - a)); up = lambda t, a, d=.42, k=1.5: back((t - a) / d, k); ex = lambda t, a, k: math.exp(-(t - a) / k) if t >= a else 0.
press = lambda t, a, d=.20: -d * ex(t, a, .14) * smooth((t - a) / .05)
CUP = Vector((*px(*L['cup']), 0)); CUP2 = Vector((0, 3.55, 0)); RI, RO, HG = 1.36, 1.47, 5.1                    # the tumbler: inside, outside, height

def attr(nt, n): a = nt.n('Attribute', _attribute_type='OBJECT', _attribute_name=n); return a.outputs['Fac']
def geo(nt, n): a = nt.n('Attribute', _attribute_type='GEOMETRY', _attribute_name=n); return a.outputs['Fac']
def tex(nt, f): return nt.n('TexImage', _image=D.images.load(f, check_existing=True), _extension='EXTEND', _interpolation='Cubic').outputs[0]
def lit(name, imgs, keys=(), rough=.2, coat=1., glow=.5):
    """A printed, lit face: imgs mixed one after the other by the object's own values keys."""
    m = mat(name, rough=rough, coat=coat, coat_rough=.04); nt = NT(m.node_tree); b = bsdf(m); c = tex(nt, UI + imgs[0] + '.png')
    for k, f in zip(keys, imgs[1:]): c = nt.mix(attr(nt, k), c, tex(nt, UI + f + '.png'))
    nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; m.cycles.emission_sampling = 'NONE'; return m
def move(o, fn):       # fn(t) → (x, y, z, rx, ry, rz, scale)
    o.rotation_mode = 'XYZ'; a = np.array([fn(t) for t in TT], float); bake(o, 'location', a[:, :3]); bake(o, 'rotation_euler', a[:, 3:6]); np.ptp(a[:, 6]) > 1e-6 and bake(o, 'scale', np.repeat(a[:, 6:7], 3, 1))
def prop(o, k, fn): o[k] = 0.; bake(o, f'["{k}"]', np.array([fn(t) for t in TT]))
def mesh(name, v, f, uv=None, **at):
    me = D.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); f = np.asarray(f, np.int32); k = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype=np.int32) * k); me.update()
    if uv is not None: u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.asarray(uv, np.float32)[f.ravel()].ravel())
    for n, a in at.items(): x = me.attributes.new(n, 'FLOAT', 'POINT'); x.data.foreach_set('value', np.asarray(a, np.float32))
    me.polygons.foreach_set('use_smooth', [True] * len(f)); return me
def morph(o, shapes, fn):
    """The mesh passes through a list of shapes (k, n, 3); fn(t) → where between 0 and 1. Straight between two neighbours, so motion blur is right."""
    for i, p in enumerate(shapes): kb = o.shape_key_add(name=str(i), from_mix=False); kb.data.foreach_set('co', np.asarray(p, np.float32).ravel()); kb.interpolation = 'KEY_LINEAR'
    K = o.data.shape_keys; K.use_relative = False; fr = np.array([b.frame for b in K.key_blocks]); bake(K, 'eval_time', np.array([np.interp(clamp(fn(t)) * (len(fr) - 1), np.arange(len(fr)), fr) for t in TT]))

def build():
    bpy.context.scene.world = None; table(); phone_(); tiles(); names(); keys(); coffee(); cup(); roses(); order(); light(); shot()

def table():
    m = mat('table', rough=.6, spec=.35); nt = NT(m.node_tree); b = bsdf(m); mp = nt.n('Mapping', Vector=nt.n('TexCoord').outputs['Object'], Scale=(.026, .026, .026), Rotation=(0, 0, rad(86))).outputs[0]; im = lambda f, cs='sRGB': (lambda x: (setattr(x.image.colorspace_settings, 'name', cs), nt.link(mp, x.inputs[0]), x.outputs[0])[2])(nt.n('TexImage', _image=D.images.load(TX + 'smoked_walnut_veneer/' + f)))
    nt.link(nt.n('HueSaturation', Saturation=.95, Value=.115, Color=im('diff.jpg')).outputs[0], b.inputs['Base Color']); nt.link(im('rough.jpg', 'Non-Color'), b.inputs['Roughness']); nm = nt.n('NormalMap', Color=im('nor.jpg', 'Non-Color'), Strength=.5); nt.link(nm.outputs[0], b.inputs['Normal'])
    me = D.meshes.new('table'); me.from_pydata([(-90, -60, 0), (90, -60, 0), (90, 140, 0), (-90, 140, 0)], [], [(0, 1, 2, 3)]); add('table', me, [m]).location = (0, 0, -.84)

def phone_():
    ti = mat('ti', '#6d6058', rough=.28, metal=1.); gl = mat('bezel', '#040305', rough=.05, coat=1., coat_rough=.02)
    slab('body', 7.24, 15.09, .80, 1.12, .16, ti, loc=(0, 0, -.425), n=20); slab('front', 7.10, 14.95, .10, 1.06, .045, gl, loc=(0, 0, -.052), n=20)
    slab('isle', 1.95, .52, .012, .259, .003, mat('isle', '#020203', rough=.08), loc=(0, px(0, 27)[1], .010)); slab('lens', .22, .22, .012, .109, .002, mat('lens', '#0b1030', rough=.04, coat=1.), loc=(.68, px(0, 27)[1], .014))
    for x, y, h in ((3.64, 2.6, 1.7), (-3.64, 3.6, .55), (-3.64, 2.35, 1.05), (-3.64, 1.05, 1.05)): rbox(f'btn{y}', (.09, h, .30), .035, 3, ti, (x, y, -.42))

# ── the page: a field of glass tiles, a shop on each side ──
WAVE = lambda d, u, v, g: math.exp(-((d - v * u) / g) ** 2) if u > 0 else 0.
def tiles():
    from shapely.geometry import Polygon, box
    fr = lit('front', ['A', 'C'], ['last'], rough=.22, coat=.18, glow=.5); bk = lit('back', ['B', 'B2'], ['tint'], rough=.22, coat=.18, glow=.5); sd = mat('edge', '#4a4038', rough=.25, coat=.6); page = Polygon(rrect(6.75, 844 * s, .92, 20)); nx, ny = L['cols'], L['rows']; w, h = 390 / nx, 844 / ny; dp = .10; g = .002
    def one(r, q, X, Y, P, sd_):
        o = add(f't{r}-{q}{sd_}', curve_mesh(f't{r}-{q}{sd_}', [[((a - X) * (-1 if sd_ < 0 else 1), b - Y) for a, b in (P.exterior.coords[:-1] if sd_ >= 0 else P.exterior.coords[-2::-1])]], dp, .0025, 1), [fr, sd, bk]); me = o.data; k = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', k); nz = k.reshape(-1, 3)[:, 2]; mi = np.where(nz > .95, 0, np.where(nz < -.95, 2, 1)).astype(np.int32); me.polygons.foreach_set('material_index', mi)
        u = me.uv_layers.new(name='UVMap'); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); side = np.repeat(np.where(mi == 2, -1., 1.), lt)
        u.data.foreach_set('uv', np.stack([((q + .5) * w + side * co[:, 0] / s) / 390, 1 - ((r + .5) * h - co[:, 1] / s) / 844], 1).ravel()); o['last'] = 0.; o['tint'] = 0.
        d = math.hypot(X - CUP.x, Y - CUP.y); a1 = T['turn'] - .13 + .050 * (Y + 7.3) / 1. * .72 + .035 * abs(X) * .5; a2 = T['back'] + .034 * (7.3 - Y) + .02 * abs(X); dc = math.hypot(X - DOT.x, Y - DOT.y); d2 = math.hypot(X - CUP2.x, Y - CUP2.y)
        def f(t, X=X, Y=Y, d=d, a1=a1, a2=a2, dc=dc, d2=d2):
            u = t - T['hit']; z = .30 * WAVE(d, u, 7.5, .75) * math.exp(-u * .9) + .20 * WAVE(d, u - .30, 6., .7) + .15 * WAVE(d, u - .62, 5., .7); z += .24 * WAVE(d, t - T['glass'], 7., .8) + .10 * WAVE(d, t - T['ice'] - .24, 8., .6) + .10 * WAVE(d, t - T['milk'] - .22, 8., .6) + .20 * WAVE(dc, t - T['color'], 9., .8) + .26 * WAVE(d2, t - T['all'], 8., .8) + .16 * WAVE(d2, t - T['pour'] - .3, 7., .8)
            if t < T['hit'] + 3: z -= .10 * smooth(1 - d / 1.3) * ex(t, T['hit'], .30)
            k1, k2 = io(t, a1, a1 + .46), io(t, a2, a2 + .46); lift = .62 * (math.sin(math.pi * k1) + math.sin(math.pi * k2)); return (X, Y, -dp / 2 + .014 + z + lift, 0, math.pi * (k1 + k2), 0, 1 if not sd_ or (sd_ > 0) == (math.cos(math.pi * (k1 + k2)) >= 0) else .0001)
        move(o, f); prop(o, 'last', lambda t: 1. if t > 9 else 0.); prop(o, 'tint', lambda t, dc=dc: smooth((t - T['color'] - .02 - dc / 9.) / .16))
    for r in range(ny):
        for q in range(nx):
            X, Y = px((q + .5) * w, (r + .5) * h); P = page.intersection(box(X - w * s / 2 + g, Y - h * s / 2 + g, X + w * s / 2 - g, Y + h * s / 2 - g))
            if P.is_empty: continue
            cor = P.area < .985 * (w * s - 2 * g) * (h * s - 2 * g)
            for sd_ in ((1, -1) if cor else (0,)): one(r, q, X, Y, P, sd_)
DOT = Vector((*px(*L['dots'][1]), 0))

def names():      # the shops' names, solid, lying in the page
    cream = mat('cream', '#f6f3e4', rough=.28, coat=.6, emit='#f6f3e4', emit_power=.10); rose = mat('namB', '#ffe9e4', rough=.28, coat=.6, emit='#ffe9e4', emit_power=.12)
    G, ls = lib.word('nameA', 'رايق', 5.4, .30, .03, [cream], 700, fit=5.6); move(G, lambda t: (0, CUP.y + 2.15, -.62 + .60 * up(t, .30, .5) - .9 * io(t, T['turn'] - .15, T['turn'] + .22) if t < 7 else -3, rad(-90), 0, 0, 1))
    G, ls = lib.word('nameB', 'ندى', 4.6, .26, .03, [rose], 700, fit=4.4); move(G, lambda t: (0, 4.55, -.62 + .62 * up(t, T['turn'] + .78, .5) - .9 * io(t, T['back'] - .1, T['back'] + .25) if 6 < t < 13 else -3, rad(-90), 0, 0, 1))

def ring(name, x, y, t0, size=1.6, z=.03, col='#ffd58a'):
    m = mat('r-' + name, col, emit=col, emit_power=2.2); nt = NT(m.node_tree); nt.link(attr(nt, 'vis'), bsdf(m).inputs['Alpha']); n = 72; me = D.meshes.new(name); me.from_pydata([(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0) for r in (.88, 1.) for k in range(n)], [], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]); o = add(name, me, [m]); o.visible_shadow = False
    move(o, lambda t: (x, y, z if 0 <= t - t0 < .42 else -.6, 0, 0, 0, .15 + size * out3((t - t0) / .42))); prop(o, 'vis', lambda t: .9 * (1 - smooth((t - t0) / .42)) if t >= t0 else 0.)

def key(name, rect, img, r, depth, side, sel=None, glow=.16):
    x, y, w, h = rect; m = lit('m-' + name, [img] + ([sel] if sel else []), ['sel'] if sel else [], rough=.3, coat=.6, glow=glow); o = add(name, curve_mesh(name, [rrect(w * s, h * s, r * s, 12)], depth, .035), [m, mat('s-' + name, side, rough=.35, coat=.5)]); shade(o, 30); me = o.data; me.transform(Matrix.Translation((0, 0, -depth / 2)))
    k = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', k); me.polygons.foreach_set('material_index', np.where(k.reshape(-1, 3)[:, 2] > .95, 0, 1).astype(np.int32)); uv_plane(o, w * s, h * s); o['sel'] = 0.; return o, *px(x + w / 2, y + h / 2)
def keys():
    out = lambda t: io(t, T['turn'] - .32, T['turn'] - .02)
    for i, rc in enumerate(L['keysA']):
        o, X, Y = key(f'kA{i}', rc, f'k{i}', 26, .62, '#e4ddc9', f'k{i}s'); a = 1.95 + .08 * i; hit = (T['ice'], T['milk'], 99)[i]; move(o, lambda t, X=X, Y=Y, a=a, hit=hit: (X, Y, (-.72 + 1.12 * up(t, a, .45) + press(t, hit, .26) - 1.2 * out(t)) if t < 7 else -3, 0, 0, 0, 1)); prop(o, 'sel', lambda t, hit=hit: smooth((t - hit) / .08))
        if i < 2: ring(f'rA{i}', X, Y, hit + .02, 1.5, .44)
    o, X, Y = key('ctaA', L['ctaA'], 'ctaA', 29, .62, '#c9954a'); move(o, lambda t: (X, Y, (-.72 + 1.12 * up(t, 2.2, .45) + press(t, T['askA'], .24) - 1.2 * out(t)) if t < 7 else -3, 0, 0, 0, 1)); ring('rcA', X, Y, T['askA'] + .02, 2.0, .44)
    for i, (x, y) in enumerate(L['dots']):
        c = ('#c1081f', '#f4a3b2', '#f7b483')[i]; m = mat(f'dot{i}', c, rough=.25, coat=1., emit=c, emit_power=.12); rm = mat(f'dotr{i}', '#fff3ec', rough=.3, coat=.6); g = empty(f'dot-{i}'); X, Y = px(x, y); a = T['turn'] + .85 + .07 * i; lathe(f'dc{i}', [(0, .30), (.36, .30), (.42, .27), (.44, .2), (.44, -.4)], m, 64, parent=g); lathe(f'dr{i}', [(.50, -.4), (.50, .24), (.53, .28), (.58, .28), (.61, .24), (.61, -.4)], rm, 64, parent=g)
        move(g, lambda t, X=X, Y=Y, a=a, i=i: (X, Y, (-.8 + .9 * up(t, a, .45) + (press(t, T['color'], .2) if i == 1 else 0) + (.10 * up(t, T['color'] + .1, .3) if i == 1 else 0) - 1.2 * io(t, T['back'] - .3, T['back'])) if t > 6 else -3, 0, 0, 0, 1))
    ring('rdot', DOT.x, DOT.y, T['color'] + .02, 1.9, .3, '#ffb9c6')
    o, X, Y = key('ctaB', L['ctaB'], 'ctaB', 29, .62, '#e8b9ae', 'ctaB2'); move(o, lambda t: (X, Y, (-.72 + 1.12 * up(t, T['turn'] + 1.05, .45) + press(t, T['ask'], .28) - 1.2 * io(t, T['back'] - .3, T['back'])) if t > 6 else -3, 0, 0, 0, 1)); prop(o, 'sel', lambda t: smooth((t - T['color'] - .5) / .2)); ring('rcB', X, Y, T['ask'] + .02, 2.2, .44, '#ffb9c6')

# ── coffee ──
def liquid(name, dark, thin, rough=.03):
    m = mat(name, dark, rough=rough, coat=1., coat_rough=.0, spec=.6); nt = NT(m.node_tree); b = bsdf(m); c = nt.mix(geo(nt, 'thin'), lin(dark), lin(thin)); nt.link(c, b.inputs['Base Color']); tr = nt.n('BsdfTranslucent', Color=c); mx = nt.n('MixShader', Fac=nt.math('MULTIPLY', geo(nt, 'thin'), .45)); nt.link(b.outputs[0], mx.inputs[1]); nt.link(tr.outputs[0], mx.inputs[2]); o = [x for x in nt.nt.nodes if x.type == 'OUTPUT_MATERIAL'][0]; nt.link(mx.outputs[0], o.inputs[0]); return m
KN = 48; NA = 260
def crownAt(k, a, f, o):      # the sheet of liquid thrown up where something goes through the surface: k = its life, f = 0 at the foot, 1 at the rim
    R = o['r0'] + o['r1'] * math.sqrt(k); h = o['h'] * math.sin(math.pi * min(1, k * .93 + .05)) ** .9 * (1 - .35 * k); w = .5 + .5 * np.sin(a * o['n'] + 1.2 * np.sin(a * 3)); n = .75 + .28 * np.sin(a * 2 + 1) + .14 * np.sin(a * 5 + 2); u = h * n * (f + .44 * w * w * f ** 4 + .10 * w ** 6 * f ** 8); q = R * (1 + .07 * np.sin(a * 3 + 1)) * (1 + o['fl'] * f * f * (1 - .3 * k)) + .06 * np.sin(a * 9 + 2 * f) * f; return np.stack([np.cos(a) * q, np.sin(a) * q, u + .02 + 0 * q], -1), w
def crown(name, m, o, at, fn, show):
    a = np.arange(NA) / NA * 2 * math.pi; rows = []; S_ = []
    for k in np.linspace(.001, 1, KN):
        P = []; foot, w = crownAt(k, a, 0., o); r0 = np.linalg.norm(foot[:, :2], axis=1)
        for j in range(7): u = j / 7; e = foot.copy(); e[:, :2] *= u; e[:, 2] = (.030 + .035 * np.sin(u * 14 - k * 20) * u) * (1 - .4 * k) + .02 * (u > .8); P.append(e)
        for j in range(22): P.append(crownAt(k, a, (j / 21) ** .8, o)[0])
        rim, w = crownAt(k, a, 1., o); T_ = np.roll(rim, -1, 0) - np.roll(rim, 1, 0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; O_ = np.stack([np.cos(a), np.sin(a), 0 * a], 1); O_ -= (O_ * T_).sum(1)[:, None] * T_; O_ /= np.linalg.norm(O_, axis=1)[:, None]; B_ = np.cross(T_, O_); rb = (.040 + .055 * w ** 3) * o.get('bead', 1) * (1 - .4 * k)
        for j in range(9): g = j / 8 * 2 * math.pi; P.append(rim + (O_ * math.cos(g) + B_ * math.sin(g)) * rb[:, None])
        S_.append(np.concatenate(P))
    nr = 7 + 22 + 9; F = [(i * NA + j, i * NA + (j + 1) % NA, (i + 1) * NA + (j + 1) % NA, (i + 1) * NA + j) for i in range(nr - 1) if i != 28 for j in range(NA)]; th = np.concatenate([np.full(NA, .5)] * 7 + [np.full(NA, .25 + .75 * (j / 21) ** 1.5) for j in range(22)] + [np.full(NA, .55)] * 9); ob = add(name, mesh(name, S_[0], F, thin=th), [m]); morph(ob, S_, fn); a0, a1 = show
    move(ob, lambda t: (at.x, at.y, (at.z if not callable(o.get('z')) else o['z'](t)) if a0 <= t <= a1 else -9, 0, 0, 0, 1)); return ob
def drops(name, m, o, at, fn, tm, per=3, r=.085, g=None, seed=3):
    """Drops that leave the rim's points while it rises, with the rim's own speed, and fall. Time runs as fn does: slow where the crown is slow."""
    rnd = random.Random(seed); w = lambda x: np.sin(x * o['n'] + 1.2 * np.sin(x * 3)); A = np.arange(1440) / 1440 * 2 * math.pi; W = w(A); tips = A[(W > np.roll(W, 1)) & (W >= np.roll(W, -1))]; g = g or 8 * o['h'] * 1.15; me = mesh('dr-' + name, *ball(), thin=np.full(26, .15) if 0 else np.full(len(ball()[0]), .12)); K = np.array([fn(t) for t in TT])
    for i in range(len(tips) * per):
        a = tips[i // per] + (rnd.random() - .5) * .12; k = .10 + .42 * ((i % per) + rnd.random() * .8) / per; p = Vector(crownAt(k, np.array([a]), 1., o)[0][0]); v = (Vector(crownAt(k + .01, np.array([a]), 1., o)[0][0]) - p) / .01 * (.8 + .5 * rnd.random()); v += Vector([(rnd.random() - .5) * 1.6 for _ in range(3)]); rr = r * (.35 + .95 * rnd.random() ** 2); d = add(f'{name}{i}', me, [m] if not me.materials else []); L_ = []
        for t, kk in zip(TT, K):
            u = kk - k; q = p + v * u + Vector((0, 0, -.5 * g * u * u)); on = u > 0 and tm[0] <= t <= tm[1] and q.z > -.05; vz = v.z - g * u; L_.append((at.x + q.x, at.y + q.y, at.z + q.z if on else -9, rr * smooth(u / .03) if on else .0001, min(1.7, 1 + abs(vz) * .05)))
        L_ = np.array(L_); bake(d, 'location', L_[:, :3]); bake(d, 'scale', np.stack([L_[:, 3] / np.sqrt(L_[:, 4]), L_[:, 3] / np.sqrt(L_[:, 4]), L_[:, 3] * L_[:, 4]], 1))
def ball(n=14, m=9):
    v = [(math.sin(math.pi * i / m) * math.cos(2 * math.pi * j / n), math.sin(math.pi * i / m) * math.sin(2 * math.pi * j / n), math.cos(math.pi * i / m)) for i in range(m + 1) for j in range(n)]; return v, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m) for j in range(n)]
def rope(name, m, x, y, r, length, fn, seed=0., lump=.10):
    """A liquid falling in a rope: thin, uneven, its lumps fall with it. fn(t) → how far its head has come down (its z)."""
    ny, na = int(length * 7), 28; v, th = [], []
    for i in range(ny + 1):
        u = i / ny; z = u * length; e = math.sqrt(clamp(z / .5)) * clamp((length - z) / 4.5) ** .75
        for j in range(na): a = 2 * math.pi * j / na; q = z * 1.1 + seed; w = r * (1 + lump * math.sin(q * 1.3 + a * 2) + lump * .8 * math.sin(q * 2.7 - a) + lump * .5 * math.sin(q * 5.1 + a * 3)) * e * (.82 + .30 * smooth(1 - z / 2.2)); v.append((.06 * math.sin(z * .9 + seed) + math.cos(a) * w, .05 * math.sin(z * .7 + 2 + seed) + math.sin(a) * w, z)); th.append(.05)
    o = add(name, mesh(name, v, [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(ny) for j in range(na)], thin=th), [m]); move(o, lambda t: (x, y, fn(t), 0, 0, 0, 1)); return o
KT = np.array([[-1, .0], [.06, .0], [.20, .22], [.36, .36], [.60, .455], [.95, .56], [1.20, .68], [1.45, .84], [1.66, 1.]])      # the crown's life in the film's time: thrown up at once, then hanging, then gone
CR = dict(r0=.55, r1=2.05, h=3.3, n=13, fl=.42)
def smoothk():
    from scipy.interpolate import PchipInterpolator as P_; f = P_(KT[:, 0], KT[:, 1]); return lambda t: float(f(min(t, 1.66)))
def coffee():
    K = smoothk(); cf = liquid('coffee', '#160702', '#74380f'); D.materials['coffee']['x'] = 1; z = lambda t: .0 - .5 * io(t, 1.42, 1.66)
    c = crown('crown', cf, dict(CR, z=z), CUP, K, (T['hit'], 1.66)); bake(c, 'scale', np.array([(lerp(1, .50, io(t, 1.25, 1.66)),) * 2 + (1,) for t in TT])); drops('dc', cf, CR, CUP, K, (T['hit'], 2.3), 4, .115)
    rope('fall', cf, CUP.x, CUP.y, .27, 40., lambda t: (.6 - 15 * t if t < 3.2 else -48) if t < .10 else (-.9 - 13.2 * (t - .1) if t < 3.3 else -48), .4)
    c2 = dict(r0=.30, r1=.85, h=1.5, n=9, fl=.5, bead=.7); K2 = lambda t: clamp((t - T['pour'] - .36) / .62)
    rope('fall2', cf, CUP2.x, CUP2.y, .22, 60., lambda t: 4 - 26 * (t - T['pour'] - .3) if t > T['pour'] - .4 else 60, 2.2)

def cup():
    G = empty('cup'); r = .55; lv = lambda t: .42 + 3.15 * io(t, 1.60, 3.15) * 1. + .28 * io(t, T['ice'] + .22, T['ice'] + .55) + .30 * io(t, T['milk'] + .2, T['milk'] + 1.0) if t < 8 else 4.05 + .22 * io(t, T['pour'] + .3, 15.4)
    rise = lambda t: -5.6 + 5.6 * up(t, T['glass'], .62, 1.1) - 5.8 * in3((t - T['turn'] + .30) / .42) if t < 8 else -5.6 + 5.6 * up(t, T['all'], .7, 1.1)
    move(G, lambda t: (*(CUP if t < 8 else CUP2).xy, rise(t), 0, 0, 0, 1))
    gl = D.materials.new('glass'); gl.use_nodes = True; nt = NT(gl.node_tree); b = bsdf(gl); b.inputs['Transmission Weight'].default_value = 1; b.inputs['Roughness'].default_value = 0; b.inputs['IOR'].default_value = 1.46; b.inputs['Base Color'].default_value = (.97, .985, .98, 1); b.inputs['Coat Weight'].default_value = .4
    prof = [(0, .02), (.6, .015), (RO - .16, .0), (RO - .05, .03), (RO, .12), (RO, HG - .05), (RO - .015, HG - .012), ((RO + RI) / 2, HG), (RI + .015, HG - .012), (RI, HG - .05), (RI, .60), (RI - .06, .46), (RI - .22, .40), (.5, .385), (0, .38)]; o = lathe('tumbler', prof, gl, 128, parent=G); o.visible_shadow = False
    # what is in it: coffee, with milk that sinks through it in clouds. The picture is drawn in the glass's own space, so it stays put while the level rises
    m = mat('drink', '#1b0802', rough=.16, coat=.25, coat_rough=.12, spec=.4); nt = NT(m.node_tree); b = bsdf(m); P = nt.n('TexCoord', _object=G).outputs['Object']; tv = nt.n('Value').outputs[0]; bake(m.node_tree, tv.path_from_id('default_value'), np.array([(t - T['milk']) * .55 if t < 8 else 1.6 + (t - 12) * .10 for t in TT])); fv = nt.n('Value').outputs[0]; bake(m.node_tree, fv.path_from_id('default_value'), np.array([(4.6 - 6.2 * out3((t - T['milk'] - .25) / 1.7) if t > T['milk'] + .2 else 9.) if t < 8 else -2. for t in TT]))
    cm = nt.n('CombineXYZ', Z=tv).outputs[0]; add_ = nt.n('VectorMath', _operation='ADD', i0=P, i1=cm).outputs[0]; w1 = nt.n('TexNoise', Vector=add_, Scale=.75, Detail=3.).outputs['Color']; wp = nt.n('VectorMath', _operation='MULTIPLY_ADD', i0=w1, i1=(2.6, 2.6, 3.4), i2=P).outputs[0]; n1 = nt.n('TexNoise', Vector=nt.n('VectorMath', _operation='ADD', i0=wp, i1=cm).outputs[0], Scale=.62, Detail=7., Roughness=.56, Distortion=.6).outputs[0]
    Z = nt.n('SeparateXYZ', Vector=P).outputs[2]; fr = nt.n('MapRange', Value=nt.math('SUBTRACT', nt.math('MULTIPLY_ADD', n1, 2.6, Z), nt.math('ADD', fv, 1.3)), From__Min=-.25, From__Max=.35, _interpolation_type='SMOOTHSTEP').outputs[0]; ml = nt.math('MULTIPLY', nt.n('MapRange', Value=nt.math('MULTIPLY_ADD', nt.math('SUBTRACT', 2.2, Z), .055, n1), From__Min=.40, From__Max=.68, _interpolation_type='SMOOTHSTEP').outputs[0], fr); hv = nt.n('Value').outputs[0]; bake(m.node_tree, hv.path_from_id('default_value'), np.array([.0 if t < 8 else .20 for t in TT])); ml = nt.math('ADD', ml, hv, clamp=True)
    col = nt.ramp(ml, [(0, lin('#1a0702')), (.22, lin('#4a1d08')), (.50, lin('#a5622b')), (.78, lin('#e5bd8d')), (1, lin('#f8ead4'))]); nt.link(col, b.inputs['Base Color']); nt.link(col, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .06
    d = lathe('drink', [(0, 0), (RI - .22, 0), (RI - .05, .06), (RI + .004, .2), (RI + .004, .985), (RI - .02, 1.), (RI - .10, .985), (0, .98)], m, 96); d.parent = G; bake(d, 'location', np.array([(0, 0, .40) for t in TT])); bake(d, 'scale', np.array([(1, 1, max(.02, lv(t) - .40)) for t in TT])); on = np.array([(0 if (1.45 < t < 8) or t > 12 else 1) for t in TT]); bake(d, 'hide_render', on)
    ice = mat('ice', '#ffffff', rough=.08, trans=.92, ior=1.31, bump=(2.4, .35), coat=.6); nt = NT(ice.node_tree); nz = nt.n('TexNoise', Vector=nt.n('TexCoord').outputs['Object'], Scale=1.7, Detail=4.).outputs[0]; nt.link(nt.math('MULTIPLY', nt.n('MapRange', Value=nz, From__Min=.42, From__Max=.70).outputs[0], .9), bsdf(ice).inputs['Subsurface Weight']) if 0 else nt.link(nt.math('SUBTRACT', 1., nt.n('MapRange', Value=nz, From__Min=.46, From__Max=.72, To__Max=.55).outputs[0]), bsdf(ice).inputs['Transmission Weight'])
    for i, (x, y, rz, tx, ty, dl) in enumerate(((-.48, -.34, 20, 14, -10, 0), (.52, -.10, 64, -16, 12, .09), (-.02, .62, 110, 12, 16, .19))):
        o = rbox(f'ice{i}', (1.0, 1.0, .92), .17, 5, ice, parent=G); shade(o, 60); a = T['ice'] + .24 + dl
        def f(t, x=x, y=y, rz=rz, tx=tx, ty=ty, a=a, i=i):
            if t < 8: z = lv(t) + .06 + .10 * math.sin(3.1 * (t - a) + i) * (.35 + ex(t, a, .5)) if t >= a else lv(t) + .06 + 16 * (a - t) + 20 * (a - t) ** 2; q = max(0, a - t); return (x, y, z if t > T['ice'] - .15 else 30, rad(tx) + q * 5, rad(ty) + q * 4, rad(rz) + .10 * (t - a), 1)
            return (x, y, lv(t) + .06 + .05 * math.sin(2.6 * t + i), rad(tx), rad(ty), rad(rz) + .12 * t, 1)
        move(o, f)
    cf = D.materials['coffee']; mk = liquid('milk', '#f6e9d6', '#ffffff', .12)
    for nm, mt, at0, h, n_ in (('i', cf, T['ice'] + .24, 1.5, 9), ('j', cf, T['ice'] + .40, 1.2, 8), ('m', mk, T['milk'] + .24, 1.0, 9)): drops('ds' + nm, mt, dict(r0=.25, r1=.55, h=h, n=n_, fl=.3), CUP + Vector((0, 0, 3.75)), lambda t, a=at0: clamp((t - a) / .85) * 1.2 if t > a else 0., (at0, at0 + .9), 2, .075, seed=n_)
    rope('milkfall', mk, CUP.x + .30, CUP.y - .15, .17, 14., lambda t: (4 - 18 * (t - T['milk'] - .22)) if T['milk'] - .6 < t < 6 else 60, 1.1, .07)
    drops('dp', cf, dict(r0=.25, r1=.7, h=1.9, n=10, fl=.4), CUP2 + Vector((0, 0, 4.1)), lambda t: (t - T['pour'] - .36) / 1.5 if t > T['pour'] + .36 else 0., (T['pour'] + .36, 15.4), 3, .085, seed=8)

# ── roses ──
def stem(f, r=.045, h=2.2, n=9, m=10):
    """A stalk under the flower, part of the same mesh: (points, faces, zeros for the petal values)."""
    v = [(r * (1 + .9 * max(0, 1 - i / 1.2)) * math.cos(2 * math.pi * j / n), r * (1 + .9 * max(0, 1 - i / 1.2)) * math.sin(2 * math.pi * j / n), .04 - h * i / m) for i in range(m + 1) for j in range(n)]; b = len(f.p); return np.array(v), np.array([(b + i * n + j, b + (i + 1) * n + j, b + (i + 1) * n + (j + 1) % n, b + i * n + (j + 1) % n) for i in range(m) for j in range(n)])
def petal_mat():
    m = mat('petal', rough=.42, spec=.35, sheen=.35); nt = NT(m.node_tree); b = bsdf(m); v, sh, kd = geo(nt, 'pv'), geo(nt, 'ps'), geo(nt, 'kind'); c = attr(nt, 'c'); q = attr(nt, 'warm')
    red = nt.mix(nt.math('MULTIPLY_ADD', v, .55, nt.math('MULTIPLY', sh, .45), clamp=True), lin('#2e000c'), lin('#a8022c')); pk = nt.mix(nt.math('MULTIPLY_ADD', v, .60, nt.math('MULTIPLY', sh, .40), clamp=True), lin('#e2647f'), lin('#fbc6cd')); pc = nt.mix(nt.math('MULTIPLY_ADD', v, .60, nt.math('MULTIPLY', sh, .40), clamp=True), lin('#ee8a5a'), lin('#fde0c6')); pk = nt.mix(q, pk, pc); col = nt.mix(c, red, pk); col = nt.mix(nt.n('MapRange', Value=v, From__Min=.86, From__Max=1., To__Max=.22).outputs[0], col, (1, .9, .9, 1)) if 0 else col; col = nt.mix(kd, col, lin('#35682a'))
    nz = nt.n('TexNoise', Vector=nt.n('CombineXYZ', X=nt.math('MULTIPLY', geo(nt, 'pu'), 26.), Y=nt.math('MULTIPLY', v, 3.), Z=nt.math('MULTIPLY', sh, 9.)).outputs[0], Scale=1., Detail=4.).outputs[0]; bp = nt.n('Bump', Height=nz, Strength=.22, Distance=.03); nt.link(bp.outputs[0], b.inputs['Normal']); nt.link(col, b.inputs['Base Color']); b.inputs['Sheen Tint'].default_value = (1, .7, .7, 1)
    tr = nt.n('BsdfTranslucent', Color=nt.n('HueSaturation', Saturation=1.15, Value=1.5, Color=col).outputs[0]); mx = nt.n('MixShader', Fac=.34); nt.link(b.outputs[0], mx.inputs[1]); nt.link(tr.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], [x for x in nt.nt.nodes if x.type == 'OUTPUT_MATERIAL'][0].inputs[0]); return m
BED = [(0, .15, 2.05, 1.0, 0, 0), (-2.15, 2.0, 1.45, .9, 1, .07), (2.1, 1.95, 1.5, .8, 2, .10), (-2.35, -1.45, 1.36, .75, 2, .12), (2.35, -1.5, 1.32, .7, 1, .15), (.1, 3.2, 1.25, .8, 1, .16), (-.95, -2.75, 1.08, .55, 1, .20), (1.15, -2.85, 1.12, .5, 2, .22), (-3.15, .35, 1.05, .5, 2, .20), (3.2, .3, 1.0, .5, 1, .22), (-3.1, 3.9, .95, .55, 2, .26), (3.0, 3.85, 1.0, .5, 1, .24)]
def roses():
    m = petal_mat(); base = [flowers.rose(.8, 38, 5), flowers.rose(.6, 32, 9), flowers.rose(.6, 30, 12)]; KS = 14; st = [stem(f) for f in base]; sh = [[np.concatenate([f.at(k / (KS - 1), .3 + i), st[i][0]]) for k in range(KS)] for i, f in enumerate(base)]; lf = flowers.leaf(); lsh = [lf.at(k / 5) for k in range(6)]; gm = mat('stem', '#2a5222', rough=.5); rnd = random.Random(4)
    for i, (x, y, k, zb, w, dl) in enumerate(BED):
        b = 0 if i == 0 else 1 + i % 2; f = base[b]; o = add(f'rose{i}', mesh(f'rose{i}', sh[b][0], np.concatenate([f.F, st[b][1]]), None, pu=np.r_[f.uv[:, 0], 0 * st[b][0][:, 0]], pv=np.r_[f.uv[:, 1], .3 + 0 * st[b][0][:, 0]], ps=np.r_[f.s, .5 + 0 * st[b][0][:, 0]], kind=np.r_[(f.kind > .5).astype(float), 1 + 0 * st[b][0][:, 0]]), [m]); a = T['grow'] + dl * 2.6 + (.0 if i else -.05); full = .97 if i == 0 else .74 + .18 * rnd.random(); morph(o, sh[b], lambda t, a=a, full=full: full * (.02 + .98 * smoother((t - a - .22) / 1.05)) + .03 * io(t, 9, 14)); d = Vector((x, y, 0)); r = d.length; tl = .34 * min(1, r / 2.6); az = math.atan2(y, x) if i else -1.3; tl = tl if i else .16; o['warm'] = float(w == 2) * .9 + (.25 if w == 1 else 0); spin = rnd.random() * 6.28; dd = (d - DOT).length
        side = rnd.random() * 6
        def f_(t, x=x, y=y, k=k, zb=zb, a=a, tl=tl, az=az, spin=spin, side=side, i=i):
            u = up(t, a, .55, 1.3); g = 0; sw = .035 * math.sin(1.9 * t + side) * smooth((t - a) / .5); gx = 1.0 - (.0 if t < 11.9 else 0); shift = 0.
            if i == 5: g = io(t, T['back'] - .05, T['all']) * 4.2                      # the one that stands where the coffee comes back
            q = Matrix.Rotation(az, 3, 'Z') @ Matrix.Rotation(tl * u + sw, 3, 'Y') @ Matrix.Rotation(-az + spin + .10 * (t - a), 3, 'Z'); e = q.to_euler('XYZ', Euler((0, 0, spin))) if 0 else q.to_quaternion(); return (x + math.cos(az) * .25 * u * (i > 0), y + math.sin(az) * .25 * u * (i > 0), -2.6 + (2.6 + zb * .62 * k) * u - g, e, k * (.42 + .58 * smooth((t - a) / .7)))
        R_ = [f_(t) for t in TT]; o.rotation_mode = 'QUATERNION'; bake(o, 'location', np.array([q[:3] for q in R_])); Q = np.array([tuple(q[3]) for q in R_]); 
        for j in range(1, len(Q)): Q[j] *= 1 if Q[j] @ Q[j - 1] >= 0 else -1
        bake(o, 'rotation_quaternion', Q); bake(o, 'scale', np.repeat(np.array([[q[4]] for q in R_]), 3, 1)); prop(o, 'c', lambda t, dd=dd: smooth((t - T['color'] - .04 - dd / 9.) / .22)); bake(o, 'hide_render', np.array([0 if t > a - .1 else 1 for t in TT]))
        for j in range(3 if i else 5):          # leaves around its foot
            q = add(f'leaf{i}-{j}', mesh(f'leaf{i}-{j}', lsh[0], lf.F, lf.uv, pu=lf.uv[:, 0], pv=lf.uv[:, 1], ps=lf.s, kind=np.ones(len(lf.p))), [m]); q['c'] = q['warm'] = 0.; al = az + (j - 1) * .85 + rnd.uniform(-.3, .3) if i else j * 1.257 + .5; aa = a + .16 + .05 * j; kk = k * rnd.uniform(.85, 1.15); morph(q, lsh, lambda t, aa=aa: smooth((t - aa) / .8)); rr = (.30 if i == 0 else .46) * k
            move(q, lambda t, al=al, aa=aa, kk=kk, x=x, y=y, zb=zb, k=k, rr=rr, i=i: (x + math.cos(al) * rr, y + math.sin(al) * rr, -2.4 + (2.4 + (.12 + (.34 if i == 0 else .10) * (j % 2)) * zb * k) * up(t, aa, .5, 1.1) - (io(t, T['back'] - .05, T['all']) * 4.2 if i == 5 else 0), 0, .10 * math.sin(1.7 * t + al), al, kk * smooth((t - aa) / .4) + .001))
    pf = flowers.Flower([dict(phi=0, r0=0, L=1, W=.52, seed=.4, s=.8, drop=.2, tip=.02, ruf=.03, T0=[40, 20, 20, .5], T1=[62, 34, 40, .55], nu=8, nv=10)]); pp = pf.at(1.); pp -= pp.mean(0); pm = mesh('loose', pp, pf.F, pf.uv, pu=pf.uv[:, 0], pv=pf.uv[:, 1], ps=pf.s, kind=np.zeros(len(pp)))
    for i in range(46):          # petals: some thrown when the order goes, more when everything comes together
        late = i >= 16; o = add(f'p{i}', pm, [m] if not pm.materials else []); o['c'] = 1.; o['warm'] = .9 * (rnd.random() < .4); t0 = (T['all'] + .1 + rnd.random() * .5) if late else T['order'] - .02 + rnd.random() * .12; a = rnd.uniform(-.25, 3.39) if late else rnd.uniform(.1, 3.04); v = rnd.uniform(3, 9.5) if late else rnd.uniform(2, 5.5); vz = rnd.uniform(8, 17) if late else rnd.uniform(5, 10); w = [rnd.uniform(-3.4, 3.4) for _ in range(3)]; k = rnd.uniform(.34, .62); bx, by = (rnd.uniform(-2.4, 2.4), rnd.uniform(-.5, 3.4)) if late else (rnd.choice((-1, 1)) * rnd.uniform(1.6, 3.0), -2.6); ph = rnd.random() * 6
        def g(t, a=a, v=v, vz=vz, w=w, k=k, t0=t0, bx=bx, by=by, ph=ph, late=late):
            u = t - t0
            if u < 0 or (not late and t > 12.6): return (0, 0, -9, 0, 0, 0, k)
            e = 1 - math.exp(-u * 1.7); z = 1.6 + vz * (1 - math.exp(-u * 1.5)) / 1.5 - 3.2 * (u - (1 - math.exp(-u * 1.5)) / 1.5) * 1.15; x, y = bx + math.cos(a) * v * e + .5 * math.sin(1.9 * u + ph), by + math.sin(a) * v * e + .4 * math.cos(1.6 * u + ph); fl = -.70; q = smooth((z - fl) / 1.2); u2 = u if z > fl else u; return (x, y, max(z, fl), w[0] * u * q, w[1] * u * q, w[2] * u, k)
        move(o, g)

def order():
    w, h = 330, 88; m = lit('m-order', ['order'], glow=.30, rough=.3, coat=.6); o = add('order', curve_mesh('order', [rrect(w * s, h * s, 22 * s, 12)], .16, .03), [m, mat('s-order', '#f3cfc6', rough=.35, coat=.4)]); shade(o, 30); me = o.data; k = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', k); me.polygons.foreach_set('material_index', np.where(k.reshape(-1, 3)[:, 2] > .95, 0, 1).astype(np.int32)); uv_plane(o, w * s, h * s); Y = px(0, L['ctaB'][1] + 29)[1]; a = T['order']; go = lambda t: io(t, T['back'] - .12, T['back'] + .30)
    move(o, lambda t: (0, Y + .3 + 1.5 * up(t, a, .5, 1.1) - 1.2 * go(t), -.8 if t < a - .01 or t > T['back'] + .32 else .3 + 3.0 * up(t, a, .5, 1.4) + .05 * math.sin(2.2 * (t - a)) - 3.4 * go(t), rad(46) * up(t, a, .5) * (1 - go(t)), 0, 0, max(.001, (.3 + .7 * up(t, a, .4, 1.5)) * (1 - .75 * go(t))) if a - .01 <= t < T['back'] + .32 else .001))

def light():
    GR, RD, PK, PL = '#8fd06a', '#ff3a4e', '#ffb0ac', '#b27dff'
    k = area('key', (-14, -4, 17), (9, 9), 5200, look=(0, 0, 1), color='#ffe6c8'); r = area('rim', (13, 21, 9), (7, 12), 6200, look=(0, 0, 1.5), color='#ffd2a0'); r2 = area('rim2', (-15, 18, 6), (5, 10), 2600, look=(0, 0, 1.5), color='#ffc8b8')
    col = track([[0, *lin(GR)[:3]], [5.9, *lin(GR)[:3]], [6.7, *lin(RD)[:3]], [8.8, *lin(RD)[:3]], [9.4, *lin(PK)[:3]], [11.7, *lin(PK)[:3]], [12.5, *lin(PL)[:3]], [15.4, *lin(PL)[:3]]], DUR, .08)
    for n, lc, sz, p in (('wash', (0, 30, 10), (46, 14), 5200), ('fill', (16, -16, 10), (10, 10), 900)): a = area(n, lc, sz, p, look=(0, 6, -1), color='#ffffff'); bake(a.data, 'color', col)
    for n, lc, sz, st in (('soft1', (-13, -3, 13), (5, 15), 3.6), ('soft2', (15, 7, 11), (3.4, 16), 4.2), ('soft3', (0, 26, 17), (22, 6), 2.6)): panel(n, lc, sz, st, look=(0, 0, 1.5), color='#fff1df', fall=.5)
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = NT(w.node_tree); bg = nt.nt.nodes['Background']; et = nt.n('TexEnvironment', _image=D.images.load('/home/user/clip-studio/assets/hdri/studio_small_09_2k.hdr')); mp = nt.n('Mapping', Vector=nt.n('TexCoord').outputs['Generated'], Rotation=(0, 0, rad(70))); nt.link(mp.outputs[0], et.inputs[0]); nt.link(et.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .16

def shot():
    G, ls = lib.logo('brand', 2.05, .42, .03, [gold('brand', rough=.24, emit='#c8862e', emit_power=.22)]); move(G, lambda t: (0, -6.1, -2.9 + 3.25 * up(t, T['logo'], .75, 1.3), rad(-90) * (1 - .52 * up(t, T['logo'], .75, 1.3)), 0, 0, 1))
    # stations: from, to, aim (x, y, z) at both ends, azimuth, elevation, distance (both ends), focal length
    ST = [(0., 1.10, (0, .1, 1.35), (0, .1, 1.7), 30, 14, 15, 19, 13.2, 14.4, 50), (1.75, 2.95, (0, .3, 2.1), (0, .1, 2.2), 6, -4, 21, 25, 15.2, 16.4, 50), (3.45, 5.35, (.1, -.85, 1.6), (.2, -.65, 1.75), -10, -18, 31, 29, 22., 20.8, 50), (5.95, 6.45, (0, -.2, .6), (0, 0, .8), -8, 4, 42, 38, 25.5, 24., 50), (7.05, 8.25, (0, .1, 1.5), (0, .2, 1.7), 20, 10, 25, 30, 12.6, 13.6, 50), (8.65, 9.75, (0, -.9, .9), (0, -.7, 1.0), 4, -6, 38, 39, 21., 20.4, 50), (10.05, 11.55, (0, -2.7, 1.3), (0, -2.3, 1.6), -10, 2, 33, 35, 16.4, 17.2, 50), (12.75, 15.4, (0, .1, .9), (0, .35, 1.2), 8, 1, 45, 41, 27.8, 26.6, 50)]
    def at(S, t):
        a, b, p0, p1, z0, z1, e0, e1, d0, d1, f = S; u = (t - a) / (b - a); u = max(-.35, min(1.35, u)); p = Vector(p0).lerp(Vector(p1), u); return [*p, lerp(z0, z1, u), lerp(e0, e1, u), lerp(d0, d1, u), f]
    R = []
    for t in TT:
        i = max([k for k in range(len(ST)) if t >= ST[k][0]] or [0]); v = at(ST[i], t)
        if i + 1 < len(ST) and t > ST[i][1]: v2 = at(ST[i + 1], t); u = smoother((t - ST[i][1]) / (ST[i + 1][0] - ST[i][1])); v = [lerp(a, b, u) for a, b in zip(v, v2)]
        R.append(v)
    c = D.cameras.new('cam'); o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_width = 36; c.clip_end = 900; c.clip_start = .1; loc, q = [], []
    for k, (x, y, z, az, el, d, f) in enumerate(R):
        t = TT[k]; sh = sum(a * math.exp(-(t - h) / .11) * math.sin(62 * (t - h)) for h, a in ((T['hit'], .06), (T['glass'] + .3, .03), (T['ask'], .02), (T['all'] + .4, .05)) if t >= h); a = Vector((x, y, z + sh)); e = a + Vector((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))) * d; loc.append(e); q.append((a - e).to_track_quat('-Z', 'Y'))
    o.rotation_mode = 'QUATERNION'; bake(o, 'location', np.array(loc)); bake(o, 'rotation_quaternion', np.array(q)); c.lens = 50; c.dof.use_dof = True; bake(c, 'dof.focus_distance', np.array([r[5] - (.9 if 6.9 < TT[i] < 8.3 else .3) for i, r in enumerate(R)])); ap = [lerp(.30, .46, io(t, 11.8, 13)) for t in TT]; bake(c, 'dof.aperture_fstop', np.array([.05 / a for a in ap])); c.dof.aperture_blades = 0
    S = bpy.context.scene; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 1. if '--prev' in sys.argv else .5

lib.TRANSP = 6
if __name__ == '__main__': run(build, DUR, samples=16, look='AgX', contrast='Medium High Contrast', exposure=.15, bounces=8, quality='BALANCED')
