"""m18: one site, every screen. A phone shows a page made for a computer, tiny; the page's own blocks burst out of the glass, grow and find their places again; the same blocks fly on to a tablet and to a laptop; one edit,
and all three change at once; elyaweb. Units: centimetres, z up, the camera looks along +y. The page is pages.cjs, one responsive page.   .venv3d/bin/python show.py --out media/DIR [--list frames] [--width 360] [--samples 12]   (60 to the second)"""
import os, sys, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from lib import *
import lib, bpy, numpy as np; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); UI = HERE + '/media/ui/'; R = json.load(open(UI + 'rects.json')); DUR = 15.2; N = round(DUR * FPS) + 2; TT = [i / FPS for i in range(N)]
T = dict(burst=1.46, tab=4.30, lap=6.36, ed1=9.62, ed2=10.92, out=12.2, logo=12.85); ORDER = ['he', 'hd', 'lo', 'me', 'ct', 'p1', 'p2', 's1', 'p3', 's2', 'p4', 's3']
io = lambda t, a, b: smoother((t - a) / (b - a)); up = lambda t, a, d=.42, k=1.5: back((t - a) / d, k); ex = lambda t, a, k: math.exp(-(t - a) / k) if t >= a else 0.
def frame_of(pos, yaw, lean): return Matrix.Translation(pos) @ Matrix.Rotation(rad(yaw), 4, 'Z') @ Matrix.Rotation(rad(90 - lean), 4, 'X')
#          px, px, cm per px, where the middle of the glass is, corner of the glass
PL = 15.; DEV = dict(P=dict(w=390, h=844, k=.0175, M=frame_of((9.2, -15., 8.35), -9, 9), r=.95), T=dict(w=820, h=1093, k=.0186, M=frame_of((-6.6, -10.5, 11.35), 9, 9), r=.62), D=dict(w=1440, h=900, k=.0222, M=frame_of((0, 20., PL + 1.2 + 10.7), 0, 10), r=.35)); ED = dict(D=0., T=.16, P=.26)
def attr(nt, n): return nt.n('Attribute', _attribute_type='OBJECT', _attribute_name=n).outputs['Fac']
def tex(nt, f): return nt.n('TexImage', _image=D.images.load(f, check_existing=True), _extension='EXTEND', _interpolation='Cubic').outputs[0]
def edit(nt, v, names): a, b, c = [tex(nt, UI + n + '.png') for n in names]; f = nt.math('MINIMUM', nt.math('MAXIMUM', v, 0.), 1.); g = nt.math('MINIMUM', nt.math('MAXIMUM', nt.math('SUBTRACT', v, 1.), 0.), 1.); return nt.mix(g, nt.mix(f, a, b), c)
def lit(name, names, power=.98, rough=.30, coat=.35):
    m = mat(name, rough=rough, coat=coat, coat_rough=.05); nt = NT(m.node_tree); b = bsdf(m); c = edit(nt, attr(nt, 'ed'), names); nt.link(nt.mix(.62, c, (0, 0, 0, 1)), b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); nt.link(nt.math('MULTIPLY', nt.math('ADD', 1., nt.math('MULTIPLY', .55, nt.math('MINIMUM', nt.math('MAXIMUM', nt.math('SUBTRACT', attr(nt, 'ed'), 1.), 0.), 1.))), power), b.inputs['Emission Strength']); return m

def tile(name, dev, key, m, back_, depth=.30, rect=None, k=None):
    """A block of the page as a solid: its face and its edges carry the page's own picture."""
    q = DEV[dev]; k = k or q['k']; x, y, w, h = rect or R[dev][key]; rr = {'P': 15, 'T': 18, 'D': 20}[dev]; me = curve_mesh(name, [rrect(w * k, h * k, rr * k, 7, 2.0)], depth, .035); o = add(name, me, [m, back_]); shade(o, 35)
    n = len(me.polygons); nm = np.empty(n * 3); me.polygons.foreach_get('normal', nm); me.polygons.foreach_set('material_index', (nm.reshape(-1, 3)[:, 2] < -.9).astype(np.int32)); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); e = 1.6
    uv = me.uv_layers.new(name='UVMap'); u = (x + w / 2 + co[li, 0] / k * (w - 2 * e) / w) / q['w']; v = 1 - (y + h / 2 - co[li, 1] / k * (h - 2 * e) / h) / q['h']; uv.data.foreach_set('uv', np.stack([u, v], 1).ravel()); o['ed'] = 0.; return o
def slot(dev, key, z=0., tiny=False):
    """Where a block sits on a device: its matrix and its size. tiny: the computer's page squeezed into the phone."""
    if tiny: q = DEV['P']; k = q['k'] * 390 / 1440; x, y, w, h = R['D'][key]; u, v = (x + w / 2 - 720) * k, (q['h'] / 2) * q['k'] - (y + h / 2 + 150) * k
    else: q = DEV[dev]; k = q['k']; x, y, w, h = R[dev][key]; u, v = (x + w / 2 - q['w'] / 2) * k, (q['h'] / 2 - y - h / 2) * k
    return q['M'] @ Matrix.Translation((u, v, z)), (w * k, h * k)
HID = Matrix.Translation((0, 0, -60)) @ Matrix.Diagonal((.001, .001, .001, 1))
def pose(m, dims, base): return m @ Matrix.Diagonal((dims[0] / base[0], dims[1] / base[1], 1, 1))

class Fly:
    """One block from slot A to slot B: out of the glass, over in an arc with a turn, down into its new place."""
    def __init__(s, A, B, t0, dur, lift, side, spin, axis, drop=.055): s.A, s.B, s.t0, s.dur, s.lift, s.side, s.spin, s.axis, s.drop = A, B, t0, dur, lift, side, spin, axis, drop
    def at(s, t):
        (Ma, da), (Mb, db) = s.A, s.B; u = clamp((t - s.t0) / s.dur); g = smoother(u) * .35 + smooth(u) * .65; pa, qa, _ = Ma.decompose(); pb, qb, _ = Mb.decompose(); na, nb = Ma.to_3x3() @ Vector((0, 0, 1)), Mb.to_3x3() @ Vector((0, 0, 1)); w = math.sin(math.pi * u) ** .8 if 0 < u < 1 else 0.
        p = pa.lerp(pb, g) + na.lerp(nb, g) * s.lift * w + s.side * w; q = qa.slerp(qb, g) @ Quaternion(s.axis, 2 * math.pi * s.spin * smoother(u)); d = [lerp(a, b, smoother((u - .12) / .7)) for a, b in zip(da, db)]; swell = 1 + .05 * w; return Matrix.Translation(p) @ q.to_matrix().to_4x4(), (d[0] * swell, d[1] * swell), u

def bump(t, dev, key):       # a block that is edited jumps a little out of the glass
    x, y, w, h = R[dev][key]; q = DEV[dev]; d = ED[dev] + .22 * (abs(x + w / 2 - q['w'] / 2) / q['w'] + (y + h / 2) / q['h']); return sum(.75 * math.sin(math.pi * clamp((t - T[e] - d) / .42)) for e in ('ed1', 'ed2')), io(t, T['ed1'] + d + .02, T['ed1'] + d + .20) + io(t, T['ed2'] + d + .02, T['ed2'] + d + .20)

def build():
    bpy.context.scene.world = None; stage(); devices(); blocks(); light(); shot()

def stage():
    f = mat('floor', '#0b0608', rough=.16, spec=.5); nt = NT(f.node_tree); b = bsdf(f); z = nt.n('SeparateXYZ', Vector=nt.n('NewGeometry').outputs['Position']).outputs[2]; u = nt.n('MapRange', Value=z, From__Min=.05, From__Max=9., _interpolation_type='SMOOTHSTEP').outputs[0]
    nt.link(nt.mix(u, lin('#0b0608'), lin('#5a3026')), b.inputs['Base Color']); nt.link(nt.n('MapRange', Value=u, To__Min=.15, To__Max=.9).outputs[0], b.inputs['Roughness']); nt.link(nt.n('MapRange', Value=u, To__Min=.5, To__Max=.05).outputs[0], b.inputs['Specular IOR Level']); o = cove(f, w=420, front=-160, back_=95, r=40, h=150)
    st = mat('plinth', '#2b1c1a', rough=.42, spec=.4, coat=.25, coat_rough=.2, grain=[.8, .08]); rbox('plinth', (42, 27, PL), .35, 4, st, (0, 9.5, PL / 2))

def glass(name, dev, m):
    q = DEV[dev]; w, h = q['w'] * q['k'], q['h'] * q['k']; P = rrect(w, h, q['r'], 16); me = D.meshes.new(name); me.from_pydata([(x, y, 0) for x, y in P], [], [tuple(range(len(P)))]); o = add(name, me, [m]); uv_plane(o, w, h); o.matrix_world = q['M'] @ Matrix.Translation((0, 0, .012)); o['ed'] = 0.; return o
def devices():
    al = mat('al', '#4a4340', rough=.26, metal=1., grain=[3., .04]); gl = mat('bez', '#030203', rough=.05, coat=1.); kb = mat('kb', '#0a0808', rough=.5); br = gold('stand', rough=.24)
    for d, b, th in (('P', .20, .80), ('T', .55, .62)):
        q = DEV[d]; w, h = q['w'] * q['k'] + 2 * b, q['h'] * q['k'] + 2 * b
        for nm, dw, dz, m, bv in (('body', .14, -th / 2 - .03, al, .15), ('front', 0., -.05, gl, .04)): o = slab(d + nm, w + dw, h + dw, th if nm == 'body' else .1, q['r'] + b + dw / 2, bv, m, n=18); o.matrix_world = q['M'] @ Matrix.Translation((0, 0, dz))
        c = q['M'] @ Vector((0, -h / 2 - .02, -th * .6)); s = rbox(d + 'st', (w * .46, 3.4, .7), .16, 4, br, (c.x, c.y + .9, .35)); s.rotation_euler = (0, 0, rad(9 if d == 'T' else -9))
    s = slab('Pisle', 1.85, .50, .012, .249, .003, mat('isle', '#010101', rough=.1)); s.matrix_world = DEV['P']['M'] @ Matrix.Translation((0, 422 * .0175 - .48, .02))
    q = DEV['D']; w, h = 1440 * q['k'], 900 * q['k']; o = slab('lid', w + 1.1, h + 1.5, .42, .9, .12, al, n=16); o.matrix_world = q['M'] @ Matrix.Translation((0, -.12, -.27)); o = slab('lidg', w + .85, h + 1.22, .08, .8, .02, gl, n=16); o.matrix_world = q['M'] @ Matrix.Translation((0, -.12, -.045))
    hy = 20. - 1.9; slab('base', w + 1.1, 21.5, .85, .95, .22, al, loc=(0, hy - 10.4, PL + .45)); slab('well', w * .86, 9.6, .05, .3, 0, kb, loc=(0, hy - 6.6, PL + .86)); slab('pad', 11.8, 7.2, .04, .4, .01, mat('padm', '#544c48', rough=.22, metal=1.), loc=(0, hy - 16.3, PL + .87)); bm = bmesh.new()
    for r in range(6):
        n = 14; kw = w * .84 / n
        for c in range(n):
            if r == 5 and 4 <= c <= 8:
                if c > 4: continue
                ww, x = kw * 5, -w * .42 + kw * 6.5
            else: ww, x = kw, -w * .42 + kw * (c + .5)
            vs = bmesh.ops.create_cube(bm, size=1)['verts']; bmesh.ops.scale(bm, vec=(ww - .22, 1.36, .16), verts=vs); bmesh.ops.translate(bm, vec=(x, hy - 2.6 - r * 1.58, PL + .94), verts=vs)
    me = D.meshes.new('keys'); bm.to_mesh(me); bm.free(); ko = add('keys', me, [mat('key', '#131010', rough=.42)]); bv = ko.modifiers.new('b', 'BEVEL'); bv.width = .05; bv.segments = 2
    # the pages behind the blocks
    for d in 'PTD':
        m = lit(d + '-page', [f'{d}-base', f'{d}-base', f'{d}-baseK'], power=.62, rough=.10, coat=1.); nt = NT(m.node_tree); b = bsdf(m); c = b.inputs['Base Color'].links[0].from_socket
        if d == 'P':
            uv = nt.n('UVMap'); mp = nt.n('Mapping', Vector=uv.outputs[0], Scale=(1, 844 * 1440 / 390 / 3116, 1), Location=(0, 1 - 844 * 1440 / 390 / 3116, 0)); im = nt.n('TexImage', _image=D.images.load(UI + 'tiny.png'), _extension='EXTEND', _interpolation='Cubic'); nt.link(mp.outputs[0], im.inputs[0]); c = nt.mix(attr(nt, 'on'), im.outputs[0], c); nt.link(c, b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color'])
        g = glass(d + 'glass', d, m); on = {'P': -1, 'T': T['tab'] + .35, 'D': T['lap'] + .35}[d]; nt.link(nt.math('MULTIPLY', attr(nt, 'pw'), .70), b.inputs['Emission Strength'])
        dk = nt.mix(nt.math('MULTIPLY', attr(nt, 'pw'), .35), (.004, .003, .003, 1), c); nt.link(dk, b.inputs['Base Color'])
        for k, fn in (('pw', lambda t, on=on: io(t, on, on + .3)), ('on', lambda t: io(t, T['burst'] + .16, T['burst'] + .5)), ('ed', lambda t, d=d: io(t, T['ed1'] + ED[d], T['ed1'] + ED[d] + .3) + io(t, T['ed2'] + ED[d] + .05, T['ed2'] + ED[d] + .40))): g[k] = 0.; bake(g, f'["{k}"]', np.array([fn(t) for t in TT]))

def blocks():
    F = {d: lit(d + '-face', [f'{d}-full', f'{d}-green', f'{d}-dark']) for d in 'PTD'}; F0 = F['D']; bk = mat('back', '#2e1a14', rough=.28, coat=.7); rnd = random.Random(4); Z = .16
    def put(o, fn): o.rotation_mode = 'QUATERNION'; bake_mats(o, [fn(t) for t in TT])
    def eds(o, dev, key): bake(o, '["ed"]', np.array([bump(t, dev, key)[1] for t in TT]))
    for i, k in enumerate(ORDER):
        ax = [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((1, .4, 0)).normalized()][i % 3]; sg = 1 if i % 2 else -1; sp = 0. if k in ('he', 'hd') else sg * 1.; sz = lambda d: (R[d][k][2] * DEV[d]['k'], R[d][k][3] * DEV[d]['k'])
        # 1 out of the tiny page, into the phone's own page
        A, B = slot('P', k, .03, True), slot('P', k, Z); c = A[0].translation - DEV['P']['M'].translation; out = Vector((c.x * 2.2 + sg * .8, 0, (A[0].translation.z - 11.5) * 1.1)); f1 = Fly(A, B, T['burst'] + .045 * i, .98 + .02 * i, 7.5 + 2.2 * rnd.random(), out, sp, ax)
        # 2 the phone keeps its page; a copy goes to the tablet    3 and on to the laptop
        f2 = Fly(slot('P', k, Z), slot('T', k, Z), T['tab'] + .05 * i, 1.12, 7. + 3 * rnd.random(), Vector((sg * 1.5, 0, 3.5 + 2 * rnd.random())), sp, ax); f3 = Fly(slot('T', k, Z), slot('D', k, Z), T['lap'] + .05 * i, 1.20, 5. + 3 * rnd.random(), Vector((sg * 2., 0, 4. + 3 * rnd.random())), -sp, ax)
        home = lambda d, t: slot(d, k, Z + bump(t, d, k)[0]); half = .5
        o = tile(f'a-{k}', 'D', k, F0, bk, .10); D0 = sz('D')           # the computer's block, squeezed
        def fa(t): M, d, u = f1.at(t); return pose(M, d, D0) if u < half else HID
        put(o, fa)
        o = tile(f'p-{k}', 'P', k, F['P'], bk); DP = sz('P'); eds(o, 'P', k)
        def fp(t):
            M, d, u = f1.at(t)
            if u < half: return HID
            return pose(M, d, DP) if u < 1 else pose(*home('P', t), DP) @ Matrix.Translation((0, 0, -.10 * ex(t, f1.t0 + f1.dur, .07) * math.cos(38 * (t - f1.t0 - f1.dur))))
        put(o, fp)
        o = tile(f'q-{k}', 'P', k, F['P'], bk)
        def fq(t): M, d, u = f2.at(t); return pose(M, d, DP) if 0 < u < half else HID
        put(o, fq)
        o = tile(f't-{k}', 'T', k, F['T'], bk); DT = sz('T'); eds(o, 'T', k)
        def ft(t): M, d, u = f2.at(t); return HID if u < half else pose(M, d, DT) if u < 1 else pose(*home('T', t), DT)
        put(o, ft)
        o = tile(f'u-{k}', 'T', k, F['T'], bk)
        def fu(t): M, d, u = f3.at(t); return pose(M, d, DT) if 0 < u < half else HID
        put(o, fu)
        o = tile(f'd-{k}', 'D', k, F['D'], bk); DD = sz('D'); eds(o, 'D', k)
        def fd(t): M, d, u = f3.at(t); return HID if u < half else pose(M, d, DD) if u < 1 else pose(*home('D', t), DD)
        put(o, fd)
    G, ls = lib.logo('brand', 8.2, 1.3, .07, [gold('brand', rough=.24, emit='#e0a04a', emit_power=.38)]); a = T['logo']
    put_ = [Matrix.Translation((0, 26, 27.5 + 14.5 * out3((t - a + .25) / .95))) for t in TT]; bake_mats(G, put_)

def light():
    w = world('#2a1a22', .12); area('key', (-46, -52, 74), (46, 30), 95000, look=(0, 0, 14), color='#ffe9d2').visible_glossy = False; area('fill', (62, -40, 26), (20, 50), 16000, look=(0, 0, 12), color='#ffcfa6').visible_glossy = False; a = area('rim', (0, 62, 60), (90, 12), 150000, look=(0, 0, 14), color='#ffb27a'); a.visible_glossy = False
    g = area('halo', (0, 34, 3), (70, 6), 170000, look=(0, 95, 46), color='#e0693a'); g.visible_glossy = False
    s = D.lights.new('glow', 'SPOT'); s.color = (1., .36, .16); s.spot_size = rad(64); s.spot_blend = 1.; s.shadow_soft_size = 6; so = D.objects.new('glow', s); bpy.context.collection.objects.link(so); so.location = (0, 34, 30); so.rotation_euler = (Vector((0, 95, 50)) - Vector((0, 34, 30))).to_track_quat('-Z', 'Y').to_euler(); so.visible_glossy = False; bake(s, 'energy', np.array([90000. * (1 + 1.3 * io(t, T['out'], T['out'] + 1.2)) for t in TT]))
    panel('sL', (-58, -18, 42), (16, 66), 2.0, look=(0, 0, 14), color='#fff1e0'); panel('sR', (60, -6, 34), (9, 70), 1.7, look=(0, 0, 14), color='#ffd9b0'); panel('sT', (0, -30, 88), (60, 20), 1.0, look=(0, 0, 14), color='#fff4e6')

def shot():
    P, Tb, La = (DEV[d]['M'].translation for d in 'PTD')
    # from, to, aim at both ends, azimuth, elevation, distance
    ST = [(0., 1.22, (P.x - .5, P.y, 13.2), (P.x, P.y, 9.6), -34, -16, 20, 9, 9.5, 26.5), (1.75, 4.05, (P.x, P.y, 9.7), (P.x, P.y, 9.6), -12, -2, 8, 7, 28.5, 27.), (5.25, 6.25, (Tb.x, Tb.y, 13.0), (Tb.x, Tb.y, 13.2), 22, 14, 8, 7, 39, 38.), (7.35, 8.35, (La.x - 1., La.y, 26.), (La.x, La.y, 26.5), -34, -24, 12, 10, 56, 58), (9.35, 11.9, (0, 0, 23.), (0, 0, 23.), -7, 6, 8, 7, 98, 94), (12.9, 15.2, (0, 0, 25.6), (0, 0, 26.), 4, 0, 6, 5, 100, 97)]
    def at(S, t): a, b, p0, p1, z0, z1, e0, e1, d0, d1 = S; u = max(-.3, min(1.3, (t - a) / (b - a))); u = lerp(u, smooth(u), .5 if S is ST[0] else 0.); return [*Vector(p0).lerp(Vector(p1), u), lerp(z0, z1, u), lerp(e0, e1, u), lerp(d0, d1, u)]
    V = []
    for t in TT:
        i = max([k for k in range(len(ST)) if t >= ST[k][0]] or [0]); v = at(ST[i], t)
        if i + 1 < len(ST) and t > ST[i][1]: v2 = at(ST[i + 1], t); u = smoother((t - ST[i][1]) / (ST[i + 1][0] - ST[i][1])); v = [lerp(a, b, u) for a, b in zip(v, v2)]
        V.append(v)
    c = D.cameras.new('cam'); o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_width = 36; c.clip_end = 900; c.clip_start = .1; c.lens = 50; loc, q = [], []
    for k, (x, y, z, az, el, d) in enumerate(V):
        t = TT[k]; sh = sum(a * math.exp(-(t - h) / .13) * math.sin(58 * (t - h)) for h, a in ((T['burst'], .16), (T['ed1'], .10), (T['ed2'], .10)) if t >= h); a = Vector((x, y, z + sh)); e = a + Vector((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))) * d; loc.append(e); q.append((a - e).to_track_quat('-Z', 'Y'))
    o.rotation_mode = 'QUATERNION'; bake(o, 'location', np.array(loc)); bake(o, 'rotation_quaternion', np.array(q)); c.dof.use_dof = True; bake(c, 'dof.focus_distance', np.array([v[5] for v in V])); bake(c, 'dof.aperture_fstop', np.array([.05 / (.30 + .25 * smooth((v[5] - 30) / 50)) for v in V])); S = bpy.context.scene; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 1. if '--prev' in sys.argv else .5

if __name__ == '__main__': run(build, DUR, samples=16, look='AgX', contrast='Medium High Contrast', exposure=.15, bounces=4, quality='BALANCED')
