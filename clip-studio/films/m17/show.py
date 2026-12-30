"""m17: one take over a phone that lies in the sun from morning to night. The page on it («صنعة», home services, made up) is a field of real tiles; every feature of the site rises out of the glass and works:
booking, filter, two languages, the way to the shop, an order at 2:14 at night; then the whole site, and elyaweb in the first light. Units: centimetres; the page lies on z = 0, its top is +y.
  .venv3d/bin/python show.py --out media/DIR [--frames a,b,step] [--scale 33] [--samples 16]      (60 to the second)"""
import os, sys, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from lib import *
import lib, bpy, numpy as np; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); UI = HERE + '/media/ui/'; TX = '/home/user/clip-studio/assets/tex/'; L = json.load(open(HERE + '/layout.json')); CARDS = json.load(open(UI + 'cards.json')); s = 6.75 / 390; DUR = 15.4; N = round(DUR * FPS) + 2; TT = [i / FPS for i in range(N)]
T = dict(day=1.50, times=1.62, time=2.18, booked=2.42, chip=3.98, lang=5.85, map=7.55, route=8.05, pin=8.80, dusk=9.15, cta=10.20, order=10.62, out=11.65, dawn=12.55, logo=13.25)
px = lambda x, y: ((x - 195) * s, (422 - y) * s); io = lambda t, a, b: smoother((t - a) / (b - a)); up = lambda t, a, d=.42, k=1.5: back((t - a) / d, k); ex = lambda t, a, k: math.exp(-(t - a) / k) if t >= a else 0.
NIGHT = lambda t: io(t, T['dusk'], T['dusk'] + .75) * (1 - io(t, T['dawn'], T['dawn'] + .95))
VIO, VIO2 = '#4c1fb8', '#7a48ea'; NV = []          # (material, socket, function): everything that follows the hour

def hour(m, fn): v = m.node_tree.nodes.new('ShaderNodeValue'); NV.append((m, v.outputs[0], fn)); return v.outputs[0]
def attr(nt, n): a = nt.n('Attribute', _attribute_type='OBJECT', _attribute_name=n); return a.outputs['Fac']
def tex(nt, f): return nt.n('TexImage', _image=D.images.load(f, check_existing=True), _extension='EXTEND', _interpolation='Cubic').outputs[0]
def face(name, day, night, sel=None, rough=.30, coat=.5, glow=(.10, .95)):
    """The printed, lit face of a tile."""
    m = mat(name, rough=rough, coat=coat, coat_rough=.06); nt = NT(m.node_tree); b = bsdf(m); n = hour(m, NIGHT); c = nt.mix(n, tex(nt, day), tex(nt, night)) if night else tex(nt, day)
    if sel: c = nt.mix(attr(nt, 'sel'), c, tex(nt, sel))
    nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); e = nt.math('MULTIPLY_ADD', n, glow[1] - glow[0], glow[0]); nt.link(nt.math('MULTIPLY_ADD', attr(nt, 'sel'), .25, e), b.inputs['Emission Strength']); return m
def solid(name, day, night, sel=None, rough=.35, coat=.4, glow=(.0, .25), metal=0.):
    m = mat(name, rough=rough, coat=coat, coat_rough=.08, metal=metal); nt = NT(m.node_tree); b = bsdf(m); n = hour(m, NIGHT); c = nt.mix(n, lin(day), lin(night))
    if sel: c = nt.mix(attr(nt, 'sel'), c, lin(sel))
    nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); nt.link(nt.math('MULTIPLY_ADD', n, glow[1] - glow[0], glow[0]), b.inputs['Emission Strength']); return m

# ── a tile: a solid with its face cut out of the page's own picture ──
def faces(o, rect, back_rect=None):
    me = o.data; k = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', k); nz = k.reshape(-1, 3)[:, 2]; mi = np.where(nz > .95, 0, np.where(nz < -.95, 2 if back_rect else 1, 1)).astype(np.int32); me.polygons.foreach_set('material_index', mi)
    u = me.uv_layers.new(name='UVMap'); x, y, w, h = rect
    for p in me.polygons:
        if mi[p.index] == 1: continue
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if mi[p.index] == 0: u.data[li].uv = ((x + w / 2 + v.x / s) / 390, 1 - (y + h / 2 - v.y / s) / 844)
            else: bx, by, bw, bh = back_rect; u.data[li].uv = ((bx + bw / 2 - v.x / s) / 390, 1 - (by + bh / 2 - v.y / s) / 844)
def tile(name, rect, depth, r, mats, back_rect=None, bevel=.022, top0=True):
    x, y, w, h = rect; me = curve_mesh(name, [rrect(w * s, h * s, r * s, 8)], depth, bevel); top0 and me.transform(Matrix.Translation((0, 0, -depth / 2))); o = add(name, me, mats); shade(o, 30); faces(o, rect, back_rect); X, Y = px(x + w / 2, y + h / 2); o['home'] = (X, Y); o['sel'] = 0.; return o
def card(name, r=14, depth=.10):
    w, h = CARDS[name]; m = face('m-' + name, UI + f'c-{name}.png', None, glow=(.22, .22) if name != 'order' else (.5, .9)); sd = mat('s-' + name, '#241433' if name == 'order' else VIO if name == 'time1s' else '#efe8dc', rough=.35, coat=.4); o = add(name, curve_mesh(name, [rrect(w * s, h * s, r * s, 10)], depth, .02), [m, sd]); shade(o, 30); o['sel'] = 0.; me = o.data
    k = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', k); me.polygons.foreach_set('material_index', np.where(k.reshape(-1, 3)[:, 2] > .95, 0, 1).astype(np.int32)); uv_plane(o, w * s, h * s); return o
def move(o, fn):       # fn(t) → (x, y, z, rx, ry, rz, scale)
    o.rotation_mode = 'XYZ'; a = np.array([fn(t) for t in TT], float); bake(o, 'location', a[:, :3]); bake(o, 'rotation_euler', a[:, 3:6]); np.ptp(a[:, 6]) > 1e-6 and bake(o, 'scale', np.repeat(a[:, 6:7], 3, 1))
def prop(o, k, fn): o[k] = 0.; bake(o, f'["{k}"]', np.array([fn(t) for t in TT]))

def build():
    bpy.context.scene.world = None; table(); phone_(); page(); keys(); services(); words(); streets(); buttons(); light(); shot()
    for m, k, fn in NV: bake(m.node_tree, k.path_from_id('default_value'), np.array([fn(t) for t in TT]))

def table():
    m = mat('table', rough=.6, spec=.35); nt = NT(m.node_tree); b = bsdf(m); mp = nt.n('Mapping', Vector=nt.n('TexCoord').outputs['Object'], Scale=(.026, .026, .026), Rotation=(0, 0, rad(86))).outputs[0]; im = lambda f, cs='sRGB': (lambda x: (setattr(x.image.colorspace_settings, 'name', cs), nt.link(mp, x.inputs[0]), x.outputs[0])[2])(nt.n('TexImage', _image=D.images.load(TX + 'smoked_walnut_veneer/' + f)))
    nt.link(nt.n('HueSaturation', Saturation=.84, Value=.24, Color=im('diff.jpg')).outputs[0], b.inputs['Base Color']); nt.link(im('rough.jpg', 'Non-Color'), b.inputs['Roughness']); nm = nt.n('NormalMap', Color=im('nor.jpg', 'Non-Color'), Strength=.5); nt.link(nm.outputs[0], b.inputs['Normal'])
    me = D.meshes.new('table'); me.from_pydata([(-90, -60, 0), (90, -60, 0), (90, 140, 0), (-90, 140, 0)], [], [(0, 1, 2, 3)]); add('table', me, [m]).location = (0, 0, -.84)

def phone_():
    ti = mat('ti', '#5d5862', rough=.28, metal=1.); gl = mat('bezel', '#040305', rough=.05, coat=1., coat_rough=.02)
    slab('body', 7.24, 15.09, .80, 1.12, .16, ti, loc=(0, 0, -.425), n=20); slab('front', 7.10, 14.95, .10, 1.06, .045, gl, loc=(0, 0, -.052), n=20)
    slab('isle', 1.95, .52, .012, .259, .003, mat('isle', '#020203', rough=.08), loc=(0, px(0, 27)[1], .006)); slab('lens', .22, .22, .012, .109, .002, mat('lens', '#0b1030', rough=.04, coat=1.), loc=(.68, px(0, 27)[1], .010))
    for x, y, h in ((3.64, 2.6, 1.7), (-3.64, 3.6, .55), (-3.64, 2.35, 1.05), (-3.64, 1.05, 1.05)): rbox(f'btn{y}', (.09, h, .30), .035, 3, ti, (x, y, -.42))

def page():
    m = face('page', UI + 'baseL.png', UI + 'baseD.png', rough=.16, coat=1., glow=(.10, .75)); nt = NT(m.node_tree); b = bsdf(m); old = b.inputs['Base Color'].links[0].from_socket; v = hour(m, lambda t: 1. if T['lang'] + .3 < t < 8.7 else 0.); c = nt.mix(v, old, tex(nt, UI + 'baseE.png')); nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color'])
    me = D.meshes.new('page'); P = rrect(6.75, 844 * s, .92, 20); me.from_pydata([(x, y, 0) for x, y in P], [], [tuple(range(len(P)))]); o = add('page', me, [m]); uv_plane(o, 6.75, 844 * s); o['sel'] = 0.; o.location = (0, 0, .0005)

def ring(name, x, y, t0, size=1.6, z=.03):
    m = mat('r-' + name, VIO2, emit=VIO2, emit_power=1.4); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 1; nt = NT(m.node_tree); nt.link(attr(nt, 'vis'), bsdf(m).inputs['Alpha']); me = D.meshes.new(name); n = 72; me.from_pydata([(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0) for r in (.86, 1.) for k in range(n)], [], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]); o = add(name, me, [m]); o.visible_shadow = False
    move(o, lambda t: (x, y, z if 0 <= t - t0 < .6 else -.4, 0, 0, 0, .15 + size * out3((t - t0) / .55))); prop(o, 'vis', lambda t: .85 * (1 - smooth((t - t0) / .55)) if t >= t0 else 0.)

FACE = lambda: [D.materials['tile'], D.materials['side'], D.materials['tileE']]
def keys():
    face('tile', UI + 'tileL.png', UI + 'tileD.png', UI + 'tileS.png'); solid('side', '#efe7da', '#1d1129', VIO, glow=(.02, .10)); face('tileE', UI + 'tileE.png', None, rough=.30)
    d = L['days']; pick = (1, 4); PX, PY = px(d['x'] + (6 - pick[1]) * d['px'] + d['w'] / 2, d['y'] + pick[0] * d['py'] + d['h'] / 2)       # Thursday the 21st
    for r in range(3):
        for q in range(7):
            o = tile(f'k{r}{q}', [d['x'] + (6 - q) * d['px'], d['y'] + r * d['py'], d['w'], d['h']], .78, 9, FACE()[:2]); X, Y = o['home']; hit = (r, q) == pick; dist = math.hypot(X - 2.6, Y + 4.3); dp = math.hypot(X - PX, Y - PY)
            def h(t, dist=dist, hit=hit, dp=dp):
                rise = .20 * (1 - io(t, 3.05, 3.5)); w = sum(a * math.exp(-((dist - v * (t - t0)) / g) ** 2) for a, v, t0, g in ((.62, 6.6, -.20, .95), (.46, 6.6, .42, .85))); z = .05 + rise + w
                if hit: z += -.20 * ex(t, T['day'], .13) * smooth((t - T['day']) / .05) + .16 * up(t, T['day'] + .12, .3) * (1 - io(t, 3.0, 3.4))
                elif t > T['day']: z -= .17 * smooth((t - T['day'] - dp * .035) / .16) * (1 - io(t, 3.05, 3.5)); z += .10 * math.exp(-((dp - 9 * (t - T['day'])) / .55) ** 2)
                z += .20 * sum(math.exp(-((dist - 7 * (t - t0)) / .9) ** 2) for t0 in (12.0,)); return z
            move(o, lambda t, h=h, X=X, Y=Y: (X, Y, h(t), 0, 0, 0, 1)); prop(o, 'sel', (lambda t: smooth((t - T['day'] - .02) / .10)) if hit else (lambda t: 0.))
    X, Y = PX, PY; ring('ring-day', X, Y, T['day'] + .03, 2.2, .06)
    for i in range(3):       # three hours come up over the days
        for nm in ([f'time{i}'] + (['time1s'] if i == 1 else [])):
            o = card(nm, 15, .13); a = T['times'] + .07 * i; x1, y1, z1 = 1.95 - 1.95 * i, -1.20, 1.15; sel = nm == 'time1s'
            def f(t, a=a, x1=x1, sel=sel, i=i):
                u = up(t, a, .40, 1.3); v = smooth((t - a) / .3); g = io(t, T['booked'] - .06, T['booked'] + .16); q = .22 * ex(t, T['time'], .12) * smooth((t - T['time']) / .04) if i == 1 else 0; k = .30 + .70 * v; on = T['time'] <= t if sel else (i != 1 or t < T['time']); return (lerp(X, x1, u) * (1 - g if i != 1 else 1), lerp(Y, y1, u), (-.6 if t < a or not on else lerp(.2, z1, u) - q) , rad(-7) * (1 - v), 0, 0, max(.001, k * (1 - g)) if on and t >= a else .001)
            move(o, f)
    ring('ring-time', 0, -1.2, T['time'] + .03, 1.3, 1.23); o = card('booked', 16, .13)
    move(o, lambda t: (0, -1.75 + .5 * (1 - up(t, T['booked'], .4)), -.6 if t < T['booked'] - .02 or t > 3.75 else 1.35 + .35 * up(t, T['booked'], .45, 1.4) - 2.2 * in3((t - 3.32) / .34), rad(9) * (1 - up(t, T['booked'], .45)), 0, 0, max(.001, (.25 + .75 * up(t, T['booked'], .36, 1.6)) * (1 - .3 * io(t, 3.35, 3.65)))))

def services():
    IC = json.load(open(HERE + '/media/icons.json')); im = solid('icon', VIO, '#a87cf6', '#ffffff', rough=.22, coat=.8, glow=(.05, .55)); names = ['fan', 'bulb', 'tap', 'fridge', 'socket', 'flame']; keep = (0, 3); th = .17
    def icon(nm, size, par, dn):
        root = empty('i-' + nm + dn, parent=par)
        for j, q in enumerate(IC[nm]): lp = [[(x * size, y * size) for x, y in l] for l in [q['pts'], *q['holes']]]; o = add(f'i-{nm}-{j}{dn}', letter(f'i-{nm}-{j}{dn}', lp, .11, .018, 3), [im], root); shade(o, 30); o['sel'] = 0.; yield root, o
    for i, r in enumerate(L['svc']):
        x, y, w, h = r; br = [390 - x - w, y, w, h]; o = tile(f'v{i}', r, th, 13, FACE(), br, top0=False); X, Y = o['home']; X2 = -X; kp = i in keep; xf = 1.55 if i == 0 else -1.55; wv = .06 * (abs(X + 2.2) / 1.1) + .05 * (i // 3)
        def f(t, X=X, Y=Y, X2=X2, kp=kp, xf=xf, i=i, wv=wv):
            z0 = .06 - th / 2 + .02; ri = .30 * up(t, 3.40 + .05 * (i % 3) + .04 * (i // 3), .42) * (1 - io(t, 7.1, 7.5)); a = T['chip'] + .06 + .035 * i; g = io(t, a, a + .42) * (1 - io(t, T['lang'] - .15, T['lang'] + .05)); x, y, z, k = X, Y, z0 + ri, 1.
            if kp: x, y, z, k = lerp(X, xf, g), lerp(Y, .72, g), z + .55 * g + .5 * math.sin(math.pi * clamp(g)) * .4, 1 + .52 * g
            else: z -= .75 * g
            fl = T['lang'] + .10 + wv; u = io(t, fl, fl + .55); on = t < 8.7; ry = math.pi * u if on else 0.; x = lerp(x, X2, u) if on else X; z += 1.15 * math.sin(math.pi * u) if on else 0.; y = lerp(y, Y, u) if on else Y; k = lerp(k, 1, u); return (x, y, z, 0, ry, 0, k)
        move(o, f); prop(o, 'sel', (lambda t: smooth((t - T['chip'] - .15) / .25) * (1 - io(t, T['lang'] - .1, T['lang'] + .15))) if kp else (lambda t: 0.))
        for dn in 'ab':
            for root, ob in icon(names[i], .92, o, dn):
                sg = 1 if dn == 'a' else -1; root.location = (-.38, .20, sg * (th / 2 + .055)) if dn == 'a' else (-.38, .20, -(th / 2 + .055)); root.rotation_euler = (0, 0 if dn == 'a' else math.pi, 0)
                if kp and dn == 'a': prop(ob, 'sel', lambda t: smooth((t - T['chip'] - .15) / .25) * (1 - io(t, T['lang'] - .1, T['lang'] + .15)))
            if names[i] == 'fan': root.rotation_mode = 'XYZ'; sp = np.cumsum([6. + 16 * io(t, 4.1, 4.7) - 14 * io(t, 6., 7.) for t in TT]) / FPS; bake(root, 'rotation_euler', np.stack([np.zeros(N), np.full(N, 0. if dn == 'a' else math.pi), -sp if dn == 'a' else sp], 1))
    for i, r in enumerate(L['chips']):
        x, y, w, h = r; o = tile(f'c{i}', r, .6, 16.5, FACE()[:2]); e = tile(f'e{i}', [390 - x - w, y, w, h], .6, 16.5, [D.materials['tileE'], D.materials['side']]); X, Y = o['home']; X2 = e['home'][0]; wv = .05 * i
        def z(t, i=i): return .05 + .22 * up(t, 3.45 + .05 * i, .4) * (1 - io(t, 7.1, 7.5)) - (.22 * ex(t, T['chip'], .14) * smooth((t - T['chip']) / .05) if i == 1 else 0)
        u = lambda t, wv=wv: io(t, T['lang'] + .12 + wv, T['lang'] + .52 + wv) if t < 8.7 else 0.
        move(o, lambda t, X=X, X2=X2, Y=Y, u=u, z=z: (lerp(X, X2, u(t)), Y, z(t) - .75 * smooth(u(t) * 2.), 0, 0, 0, 1)); move(e, lambda t, X=X, X2=X2, Y=Y, u=u, z=z: (lerp(X, X2, u(t)), Y, z(t) - .75 * (1 - smooth(u(t) * 2 - 1)), 0, 0, 0, 1))
        prop(o, 'sel', (lambda t: 1 - smooth((t - T['chip']) / .12) * (1 - io(t, T['lang'] - .1, T['lang'] + .1))) if i == 0 else (lambda t: smooth((t - T['chip']) / .12) * (1 - io(t, T['lang'] - .1, T['lang'] + .1))) if i == 1 else (lambda t: 0.))
    X, Y = px(L['chips'][1][0] + 40, L['chips'][1][1] + 17); ring('ring-chip', X, Y, T['chip'] + .03, 1.5, .1)

def words():
    ink = solid('ink', '#1c1226', '#f4ecdf', rough=.25, coat=.8, glow=(.0, .75)); vi = solid('inkv', VIO, '#a981f7', rough=.2, coat=.9, glow=(.05, .8))
    def line(nm, text, size, y, m, en, d0):
        root, ls = word(nm, text, size, .09, .010, [m], 700, split=en); W = root['w']; root.rotation_euler = (rad(-90), 0, 0); xe = px(374, 0)[0]; root.location = (-xe + W / 2 if en else xe - W / 2, px(0, y)[1], 0)
        for i, o in enumerate(ls):
            q0 = o.location.copy(); k = i / max(1, len(ls) - 1); k = k if en else 1 - k; dn = T['lang'] + .04 + d0 + .12 * k; uq = T['lang'] + .34 + d0 + .22 * k
            def f(t, q0=q0, dn=dn, uq=uq):
                hi = .046 + .00 * up(t, 5.35 + .1 * d0, .5) * (1 - io(t, 7.1, 7.5)); on = t < 8.7
                h = (hi if not en else -.4) if not on else (lerp(hi, -.20, smooth((t - dn) / .20)) if not en else lerp(-.20, hi, up(t, uq, .34, 1.7))); return h
            a = np.array([(q0.x, -f(t), q0.z) for t in TT]); bake(o, 'location', a)
    line('hd1', 'بيتك بيد', .80, 160, ink, 0, 0.); line('hd2', 'أهل الصنعة', .80, 206, vi, 0, .06); line('he1', 'Your home,', .62, 160, ink, 1, 0.); line('he2', 'in good hands', .62, 203, vi, 1, .08)
    r = L['toggle']; o = tile('toggle', r, .6, 19, FACE()[:2]); e = tile('toggleE', [390 - r[0] - r[2], *r[1:]], .6, 19, [D.materials['tileE'], D.materials['side']]); X, Y = o['home']; X2 = -X; hz = lambda t: .05 + .22 * up(t, 5.3, .45) * (1 - io(t, 7.1, 7.5)); th = add('thumb', curve_mesh('thumb', [rrect(48 * s - .10, 38 * s - .10, (38 * s - .1) / 2 - .001, 10)], .09, .02), [solid('thumb', '#6a35d0', '#8a55f0', rough=.18, coat=1., glow=(.1, .9))]); shade(th, 30)
    u = lambda t: io(t, T['lang'] + .30, T['lang'] + .80) if t < 8.7 else 0.; move(o, lambda t: (lerp(X, X2, u(t)), Y, hz(t), 0, 0, 0, 1)); move(e, lambda t: (0, 0, -3, 0, 0, 0, 1))
    move(th, lambda t: (lerp(X, X2, u(t)) + (24 * s) * (1 - 2 * (back((t - T['lang'] + .02) / .26, 1.2) if t < 8.7 else 0.)), Y, hz(t) + .035, 0, 0, 0, 1))
    for nm, tx, dx in (('tA', 'ع', 1), ('tE', 'EN', -1)):
        root, ls = word(nm, tx, .42 if dx > 0 else .30, .05, .004, [mat('w-' + nm, '#ffffff', rough=.3, emit='#ffffff', emit_power=.15)], 700); root.rotation_mode = 'XYZ'; oy = (-.075 if dx > 0 else -.105)
        lit = (lambda t: 1 - smooth((t - T['lang'] - .02) / .12) if t < 8.7 else 1.) if dx > 0 else (lambda t: smooth((t - T['lang'] - .08) / .12) if t < 8.7 else 0.)
        bake(root, 'location', np.array([(lerp(X, X2, u(t)) + 24 * s * dx, Y + oy, hz(t) + (.10 if lit(t) > .5 else -.2)) for t in TT])); root.rotation_euler = (rad(-90), 0, 0)

def glaze(m):
    nt = NT(m.node_tree); b = bsdf(m); g = nt.n('NewGeometry'); p = nt.n('SeparateXYZ', Vector=g.outputs['Position']); q = nt.n('SeparateXYZ', Vector=g.outputs['True Normal']); M = nt.math; ab = lambda v: M('ABSOLUTE', v)
    u = M('MULTIPLY', M('ADD', M('MULTIPLY', p.outputs[0], ab(q.outputs[1])), M('MULTIPLY', p.outputs[1], ab(q.outputs[0]))), 13.); v = M('MULTIPLY', M('SUBTRACT', p.outputs[2], .07), 12.5); band = lambda x, lo, hi: M('MULTIPLY', M('GREATER_THAN', M('FRACT', x), lo), M('LESS_THAN', M('FRACT', x), hi))
    win = M('MULTIPLY', M('MULTIPLY', band(u, .24, .76), band(v, .24, .80)), M('LESS_THAN', ab(q.outputs[2]), .4)); win = M('MULTIPLY', win, M('GREATER_THAN', p.outputs[2], .09)); cell = nt.n('CombineXYZ', X=M('FLOOR', u), Y=M('FLOOR', v), Z=M('MULTIPLY', nt.n('ObjectInfo').outputs['Random'], 40.)); lit = M('MULTIPLY', win, M('GREATER_THAN', nt.n('TexWhiteNoise', Vector=cell.outputs[0]).outputs['Value'], .42))
    c = b.inputs['Base Color'].links[0].from_socket; n = hour(m, NIGHT); nt.link(nt.mix(M('MULTIPLY', win, .62), c, lin('#5a4d78')), b.inputs['Base Color']); nt.link(nt.mix(lit, c, lin('#ffb45e')), b.inputs['Emission Color']); nt.link(M('MULTIPLY', n, M('MULTIPLY_ADD', lit, 3.2, .16)), b.inputs['Emission Strength'])

def streets():
    from shapely.geometry import Polygon, LineString, box as sbox, Point; from shapely.ops import unary_union
    from shapely import affinity
    x, y, w, h = L['map']; X, Y = px(x + w / 2, y + h / 2); W, H = w * s, h * s; o = tile('map', L['map'], .6, 14, [solid('ground', '#ddd3c4', '#160c21', rough=.5, coat=.1, glow=(0, .15)), D.materials['side']]); move(o, lambda t: (X, Y, .05, 0, 0, 0, 1)); rnd = random.Random(5)
    R = Polygon(rrect(W - .10, H - .10, .2, 8)); roads = [([(-3.3, -.42), (-1.6, -.50), (-.7, -.22), (.6, -.30), (1.5, .02), (3.3, .10)], .15), ([(-1.62, -1.2), (-1.35, .10), (-1.0, 1.2)], .11), ([(1.42, -1.2), (1.55, .10), (1.25, 1.2)], .11), ([(-3.3, .36), (-1.25, .48), (.1, .40), (1.42, .60), (3.3, .66)], .085), ([(.02, -1.2), (.12, .40), (.0, 1.2)], .085), ([(-2.5, -1.2), (-2.3, 1.2)], .06), ([(2.35, -1.2), (2.45, 1.2)], .06), ([(-.62, -.25), (-.55, .45)], .05), ([(.78, -.25), (.84, .5)], .05), ([(-3.3, -.75), (3.3, -.66)], .055)]
    net = unary_union([LineString(p).buffer(b, cap_style=2, join_style=1) for p, b in roads]); lots = R.difference(net); B = solid('block', '#fbf7f0', '#33204a', rough=.55, coat=.1, glow=(.0, .12)); glaze(B); G = solid('park', '#b9c4a2', '#24331f', rough=.8, coat=0, glow=(0, .1)); Z0 = .05; bl = []
    def cut(p, d=0):
        x0, y0, x1, y1 = p.bounds
        if p.area < .10 or d > 5: return [p]
        v = (x1 - x0) > (y1 - y0) * .9; c = lerp(x0, x1, rnd.uniform(.38, .62)) if v else lerp(y0, y1, rnd.uniform(.38, .62)); a, b = (sbox(x0 - 1, y0 - 1, c - .012, y1 + 1), sbox(c + .012, y0 - 1, x1 + 1, y1 + 1)) if v else (sbox(x0 - 1, y0 - 1, x1 + 1, c - .012), sbox(x0 - 1, c + .012, x1 + 1, y1 + 1)); out = []
        for q in (p.intersection(a), p.intersection(b)): out += [z for g in (q.geoms if hasattr(q, 'geoms') else [q]) if g.geom_type == 'Polygon' and g.area > .006 for z in cut(g, d + 1)]
        return out
    pin = (1.98, .36); way = [(-2.42, -.72), (-2.40, -.46), (-1.62, -.50), (-.7, -.22), (.1, -.265), (.6, -.30), (1.50, .03), (1.44, .60), (1.98, .625)]; path = LineString(way)
    for g in (lots.geoms if hasattr(lots, 'geoms') else [lots]):
        g = g.buffer(-.02)
        if g.is_empty: continue
        for g in (g.geoms if hasattr(g, 'geoms') else [g]):
            c = g.centroid
            if abs(c.x + .95) < .35 and c.y < -.4 and g.area > .15: bl.append((g, .035, G)); continue
            for q in cut(g): d = path.distance(q.centroid); bl.append((q, rnd.uniform(.10, .26) + .42 * rnd.random() ** 2.2 * smooth((d - .12) / .5) + (.25 if q.area > .05 and rnd.random() < .18 and d > .4 else 0), B)); bl[-1] = (q, bl[-1][1] * (.36 if path.interpolate(path.project(q.centroid)).y > q.centroid.y else 1.12), B)
    for i, (q, hh, m) in enumerate(bl):
        c = q.centroid; q2 = q.buffer(-.012).simplify(.004)
        if q2.is_empty or q2.geom_type != 'Polygon': continue
        me = curve_mesh(f'b{i}', [[(a - c.x, b - c.y) for a, b in q2.exterior.coords[:-1]]], 1., .010, 2); me.transform(Matrix.Translation((0, 0, .5))); ob = add(f'b{i}', me, [m]); shade(ob, 30); ob['sel'] = 0.; ob.location = (X + c.x, Y + c.y, Z0); dl = .055 * (c.x + 3.1) + .05 * rnd.random()
        zz = np.array([max(.004, hh * (.05 + .95 * up(t, T['map'] + dl, .5, 1.6))) for t in TT]); bake(ob, 'scale', np.stack([np.ones(N), np.ones(N), zz], 1))
    fine = []; P = [Vector((a, b)) for a, b in way]           # the way: its corners rounded
    for i, p in enumerate(P):
        if i in (0, len(P) - 1): fine.append(p); continue
        a, b = (P[i - 1] - p), (P[i + 1] - p); r = min(.16, a.length * .45, b.length * .45); A, C = p + a.normalized() * r, p + b.normalized() * r; fine += [A.lerp(p, u).lerp(p.lerp(C, u), u) for u in np.linspace(0, 1, 9)]
    rm = mat('route', VIO, rough=.25, coat=1., emit='#7c45ee', emit_power=.9); hour_e = hour(rm, lambda t: .55 + 2.2 * NIGHT(t)); rm.node_tree.links.new(hour_e, bsdf(rm).inputs['Emission Strength']); tb = tube('route', [(X + p.x, Y + p.y, Z0 + .045) for p in fine], .046, rm, res=5); cu = tb.data; cu.bevel_factor_mapping_end = 'SPLINE'; bake(cu, 'bevel_factor_end', np.array([max(1e-4, io(t, T['route'], T['pin'] - .02)) for t in TT])); prop(tb, 'sel', lambda t: 0.); bake(tb, 'location', np.array([(0, 0, 0 if t > T['route'] else -.5) for t in TT]))
    pr = [(0, 0), (.02, .03), (.07, .17), (.15, .36), (.215, .52), (.235, .64), (.215, .755), (.15, .85), (.07, .895), (0, .905)]; pm = mat('pin', VIO, rough=.12, coat=1., emit=VIO2, emit_power=.25); p = lathe('pin', pr, pm, 48); e = lathe('pin-eye', [(0, 0), (.095, 0), (.095, .02), (0, .02)], mat('eye', '#ffffff', rough=.3, emit='#ffffff', emit_power=.4), 32); e.parent = p; e.location = (0, -.226, .64); e.rotation_euler = (rad(90), 0, 0)
    px_, py_ = X + pin[0], Y + pin[1] + .26; drop = lambda t: Z0 + .03 + (8.5 * (1 - clamp((t - T['pin'] + .40) / .40) ** 2) if t < T['pin'] else .32 * abs(math.sin((t - T['pin']) * 11)) * ex(t, T['pin'], .16)); move(p, lambda t: (px_, py_, drop(t), 0, 0, 0, 1.25)); ring('ring-pin', px_, py_, T['pin'], 1.1, Z0 + .03)

def buttons():
    o = tile('cta', L['cta'], .78, 22.5, FACE()[:2]); X, Y = o['home']; move(o, lambda t: (X, Y, .07 + .24 * up(t, 9.7, .5) * (1 - io(t, 11.7, 12.3)) - .24 * ex(t, T['cta'], .16) * smooth((t - T['cta']) / .05), 0, 0, 0, 1)); prop(o, 'sel', lambda t: 1.); ring('ring-cta', X, Y, T['cta'] + .03, .95, .36)
    o = card('order', 20, .15); a = T['order']; go = lambda t: io(t, 12.35, 12.85); move(o, lambda t: (0, Y + .4 + 2.2 * up(t, a, .5, 1.1) - 1.6 * go(t), -.6 if t < a - .01 or t > 12.86 else .35 + 1.75 * up(t, a, .5, 1.5) + .05 * math.sin(2.2 * (t - a)) - 2.0 * go(t), rad(24) * up(t, a, .5) * (1 - go(t)), 0, 0, max(.001, (.3 + .7 * up(t, a, .4, 1.5)) * (1 - .75 * go(t))) if a - .01 <= t < 12.86 else .001))

def light():
    K = track([[0, -52, 40, 7.2, 1., .90, .76], [3.4, -18, 60, 6.7, 1., .95, .88, 'io'], [6.6, 34, 40, 7.0, 1., .86, .68, 'io'], [8.4, 60, 23, 10.5, 1., .62, .34, 'io'], [9.7, 70, 5, .0, 1., .38, .16, 'in'], [12.2, -78, 9, .0, 1., .66, .42, 'lin'], [13.4, -60, 24, 6.7, 1., .80, .58, 'out'], [15.4, -54, 29, 7.2, 1., .86, .68, 'lin']], DUR, .06)
    l = D.lights.new('sun', 'SUN'); l.angle = rad(1.3); o = D.objects.new('sun', l); bpy.context.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; q = []
    for az, el, *_ in K: d = Vector((math.sin(rad(az)) * math.cos(rad(el)), .42 * math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))); q.append(d.to_track_quat('Z', 'Y'))
    bake(o, 'rotation_quaternion', np.array(q)); bake(l, 'energy', K[:, 2]); bake(l, 'color', K[:, 3:6])
    ml = D.lights.new('moon', 'SUN'); ml.angle = rad(1.6); ml.color = (.42, .52, 1.); mo = D.objects.new('moon', ml); bpy.context.collection.objects.link(mo); mo.rotation_euler = Vector((-.62, .55, .72)).to_track_quat('Z', 'Y').to_euler(); bake(ml, 'energy', np.array([.62 * NIGHT(t) for t in TT]))
    lp = area('lamp', (17, 26, 9), (5, 5), 1., look=(2, 4, -.8), color='#ff9a48'); bake(lp.data, 'energy', np.array([5200 * NIGHT(t) for t in TT])); sg = area('screen', (0, 0, 2.2), (6., 13.5), 1., look=(0, 0, -5), color='#7d55e6'); sg.visible_glossy = False; bake(sg.data, 'energy', np.array([26 * NIGHT(t) for t in TT]))
    pn = panel('sky', (0, 46, 44), (46, 24), .55, look=(0, 9, 0), color='#fff0d8', fall=.6); bake(pn, 'location', np.array([(0, 46, 44 if t > 12.7 else 900) for t in TT]))
    g = mat('gobo', '#000000', rough=1)                       # a window between the sun and the table
    for i in range(-14, 15):
        for sz, lc in (((1.5, 700, .1), (i * 13. + 2., 0, 34)), ((700, 1.5, .1), (0, i * 22. + 20.5, 34))): b = rbox(f'gb{i}{sz[0]}', sz, 0, 1, g, lc); b.visible_camera = b.visible_glossy = b.visible_diffuse = b.visible_transmission = False
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = NT(w.node_tree); bg = nt.nt.nodes['Background']; et = nt.n('TexEnvironment', _image=D.images.load('/home/user/clip-studio/assets/hdri/studio_small_09_2k.hdr')); mp = nt.n('Mapping', Vector=nt.n('TexCoord').outputs['Generated'], Rotation=(0, 0, rad(70))); nt.link(mp.outputs[0], et.inputs[0]); nt.link(et.outputs[0], bg.inputs[0]); day = nt.n('Value').outputs[0]
    nt.link(nt.mix(day, lin('#223a9a'), (1, .97, .93, 1)), nt.n('Mix', _data_type='RGBA', _blend_type='MULTIPLY', i0=1.).inputs[6]) if 0 else None; mu = nt.n('Mix', _data_type='RGBA', _blend_type='MULTIPLY', i0=1.); nt.link(et.outputs[0], mu.inputs[6]); nt.link(nt.mix(day, (.16, .26, .85, 1), (1, .97, .93, 1)), mu.inputs[7]); nt.link(mu.outputs[2], bg.inputs[0])
    D_ = [1 - NIGHT(t) for t in TT]; bake(w.node_tree, day.path_from_id('default_value'), np.array(D_)); bake(w.node_tree, bg.inputs[1].path_from_id('default_value'), np.array([.055 + .27 * d for d in D_]))

def shot():
    G, ls = lib.logo('brand', 3.4, .5, .035, [gold('brand', rough=.26, emit='#c8862e', emit_power=.24)]); move(G, lambda t: (0, 9.0, -.86 + .25 - .9 * (1 - out3((t - T['logo'] + .15) / .8)), rad(-90), 0, 0, 1))
    # stations: from, to, aim (x, y, z) at both ends, azimuth, elevation, distance, focal length
    ST = [(0., 1.25, (.9, -3.5, .25), (.35, -3.0, .3), 34, 21, 27, 26, 9.2, 10.6, 50), (1.55, 3.1, (0, -2.05, .55), (0, -1.95, .75), 9, 3, 39, 41, 16.6, 16.0, 50), (3.75, 5.05, (0, .95, .4), (0, 1.0, .4), -13, -19, 41, 43, 16.6, 16.2, 50), (5.55, 7.0, (0, 3.35, .2), (0, 3.2, .2), 9, 15, 44, 42, 17.2, 16.6, 50), (7.7, 9.15, (.2, -5.0, .25), (.5, -5.0, .3), -30, -20, 31, 28, 13.2, 12.4, 50), (10.05, 11.6, (0, -4.6, 1.0), (0, -4.2, 1.1), -4, 2, 33, 36, 16.8, 18.0, 50), (13.0, 15.4, (0, 2.7, .1), (0, 3.0, .1), 8, 2, 50, 47, 34.5, 33., 50)]
    def at(S, t):
        a, b, p0, p1, z0, z1, e0, e1, d0, d1, f = S; u = (t - a) / (b - a); u = max(-.35, min(1.35, u)); p = Vector(p0).lerp(Vector(p1), u); return [*p, lerp(z0, z1, u), lerp(e0, e1, u), lerp(d0, d1, u), f]
    R = []
    for t in TT:
        i = max([k for k in range(len(ST)) if t >= ST[k][0]] or [0]); v = at(ST[i], t)
        if i + 1 < len(ST) and t > ST[i][1]: v2 = at(ST[i + 1], t); u = smoother((t - ST[i][1]) / (ST[i + 1][0] - ST[i][1])); v = [lerp(a, b, u) for a, b in zip(v, v2)]
        R.append(v)
    c = D.cameras.new('cam'); o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_width = 36; c.clip_end = 900; c.clip_start = .1; loc, q = [], []
    for k, (x, y, z, az, el, d, f) in enumerate(R):
        t = TT[k]; sh = sum(a * math.exp(-(t - h) / .11) * math.sin(62 * (t - h)) for h, a in ((T['pin'], .05), (T['cta'], .02), (T['day'], .015)) if t >= h); a = Vector((x, y, z + sh)); e = a + Vector((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))) * d; loc.append(e); q.append((a - e).to_track_quat('-Z', 'Y'))
    o.rotation_mode = 'QUATERNION'; bake(o, 'location', np.array(loc)); bake(o, 'rotation_quaternion', np.array(q)); c.lens = 50; c.dof.use_dof = True; bake(c, 'dof.focus_distance', np.array([r[5] for r in R])); ap = [.34 if t < 11.6 else lerp(.34, .5, io(t, 11.6, 13)) for t in TT]; bake(c, 'dof.aperture_fstop', np.array([.05 / a for a in ap])); c.dof.aperture_blades = 0
    S = bpy.context.scene; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 1. if '--prev' in sys.argv else .5

if __name__ == '__main__': run(build, DUR, samples=16, look='AgX', contrast='Medium High Contrast', exposure=.22, bounces=4, quality='BALANCED')
