"""m25 cake: the hero of the page. A layered cake (crunch, pistachio sponge, vanilla mousse, caramel) under a caramel pour; it opens into its layers. Centimetres, z up, the camera looks along +y. Made here from numbers, no model.
.venv3d/bin/python cake.py --out media/cake --alpha --width 1600 --height 1000 --list 0 --shot pour|open|whole"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import lib; from lib import *; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import bpy, numpy as np; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt, gaussian_filter; from real import fbm, vnoise
HERE = os.path.dirname(os.path.abspath(__file__)); arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
R = 3.9; rng = np.random.default_rng(11); TAU = 2 * math.pi
#        name     height  kind
LAY = [('crunch', .52), ('sponge1', .92), ('mousse1', .55), ('caramel', .34), ('sponge2', .92), ('mousse2', .80)]
Z0 = np.concatenate([[0], np.cumsum([h for _, h in LAY])]); TOP = Z0[-1]


# ── shapes ─────────────────────────────────────────────────────────────────────
def shell(R, h, e, nth, ds):
    """A disc's skin as a grid: along the arc from the middle of the top, over the rounded edge (e), down the side and to the middle of the bottom."""
    P = [(0, h)]; f = lambda a, b: max(2, int(abs(b - a) / ds)); P += [(x, h) for x in np.linspace(0, R - e, f(0, R - e) // 2)[1:]]; P += [(R - e + e * math.sin(a), h - e + e * math.cos(a)) for a in np.linspace(0, math.pi / 2, max(4, int(e * 1.6 / ds)))[1:]]
    P += [(R, z) for z in np.linspace(h - e, e, f(h, 2 * e))[1:]]; P += [(R - e + e * math.cos(a), e - e * math.sin(a)) for a in np.linspace(0, math.pi / 2, max(4, int(e * 1.6 / ds)))[1:]]; P += [(x, 0) for x in np.linspace(R - e, 0, 12)[1:]]
    P = np.array(P); d = np.gradient(P, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; n = -n if n[0, 1] < 0 else n; th = np.linspace(0, TAU, nth, endpoint=False); return P, n, th
def fill_grid(me, V, see=None):
    """V: rows × columns × 3, closed round the columns; see: which points are there (the rest is left open)."""
    a, b, _ = V.shape; mt = me.materials[0] if len(me.materials) else None; me.clear_geometry(); i = np.arange(a * b).reshape(a, b); j = np.roll(i, -1, 1); q = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)
    if see is not None: q = q[see.reshape(-1)[q].all(1)]
    me.vertices.add(a * b); me.vertices.foreach_set('co', V.reshape(-1).astype(np.float32)); me.loops.add(len(q) * 4); me.loops.foreach_set('vertex_index', q.reshape(-1).astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, len(q) * 4, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(q), 4, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.update(calc_edges=True)
def grid_mesh(name, V, mats, smooth_=True): me = D.meshes.new(name); fill_grid(me, V); return add(name, me, mats, smooth_=smooth_)
def place_grid(P, n, th, d, wob=0):
    r = P[:, 0][:, None] + n[:, 0][:, None] * d + wob; z = P[:, 1][:, None] + n[:, 1][:, None] * d; return np.stack([r * np.cos(th), r * np.sin(th), np.broadcast_to(z, r.shape)], -1)
def disc(name, R, h, e, mats, relief, nth=900, ds=.03, wob=.035, seed=1):
    P, n, th = shell(R, h, e, nth, ds); V = place_grid(P, n, th, np.zeros((len(P), nth))); fade = np.clip(P[:, 0] / .6, 0, 1)[:, None]; w = (fbm(np.cos(th) * 1.6 + 9 * seed, np.sin(th) * 1.6, 3, seed) - .5) * 2 * wob
    return grid_mesh(name, place_grid(P, n, th, relief(V) * fade, w * fade), mats)

def pores(V, count, lo, hi, depth, seed):
    """Little open bubbles, as in a cut sponge."""
    g = np.random.default_rng(seed); F = V.reshape(-1, 3); pick = F[g.integers(0, len(F), count)] + g.normal(0, .02, (count, 3)); rad_ = lo * (hi / lo) ** (g.random(count) ** 2.2); d, i = cKDTree(pick).query(F, k=4, distance_upper_bound=hi * 1.3); i = np.minimum(i, count - 1); u = np.clip(1 - (d / rad_[i]) ** 2, 0, 1); k = (np.sqrt(u) * rad_[i]).max(1); return -(k * depth).reshape(V.shape[:2])
def crumb(V, seed, amp=.05): x, y, z = V[..., 0], V[..., 1], V[..., 2]; return (fbm(x * 3.1 + z * 2.3, y * 3.1 - z * 1.7, 5, seed) - .5) * 2 * amp

# ── matter ─────────────────────────────────────────────────────────────────────
def sss(m, w, radius, scale): I = bsdf(m).inputs; I['Subsurface Weight'].default_value = w; I['Subsurface Radius'].default_value = radius; I['Subsurface Scale'].default_value = scale; return m
def sponge_mat():
    m = mat('sponge', '#a39a55', rough=.82, spec=.25, sheen=.25); nt = NT(m.node_tree); b = bsdf(m); o = nt.n('TexCoord').outputs['Object']; nz = nt.n('TexNoise', Vector=o, Scale=2.2, Detail=8., Roughness=.62).outputs[0]; fine = nt.n('TexNoise', Vector=o, Scale=16., Detail=5.).outputs[0]
    c = nt.ramp(nz, [(.30, lin('#84803a')), (.52, lin('#a79e58')), (.72, lin('#c4b47c'))]); z = nt.n('SeparateXYZ', Vector=o).outputs[2]; e = nt.math('MINIMUM', z, nt.math('SUBTRACT', .92, z)); crust = nt.n('MapRange', Value=nt.math('ADD', e, nt.math('MULTIPLY', nt.math('SUBTRACT', fine, .5), .10)), From__Min=.0, From__Max=.13, To__Min=1., To__Max=0., _interpolation_type='SMOOTHSTEP').outputs[0]
    cav = nt.n('MapRange', Value=nt.n('NewGeometry').outputs['Pointiness'], From__Min=.40, From__Max=.50, To__Min=.55, To__Max=0.).outputs[0]; c = nt.mix(nt.math('MULTIPLY', crust, .75), c, lin('#8a5a24')); c = nt.mix(cav, c, lin('#5c5220')); nt.link(c, b.inputs['Base Color'])
    bp = nt.n('Bump', Height=fine, Strength=.5, Distance=.03); nt.link(bp.outputs[0], b.inputs['Normal']); return sss(m, .35, (.5, .4, .12), .12)
def caramel_mat(name='glaze', col='#6e2c03', rough=.04, w=.16):
    m = mat(name, col, rough=rough, coat=1., coat_rough=.02, spec=.6); return sss(m, w, (1., .30, .04), .5)
def nut_mat():
    """A roasted hazelnut under a thin coat of caramel: brown skin with pale lines from the tip down."""
    m = mat('nut', '#7c3a10', rough=.26, coat=.9, coat_rough=.05, spec=.5); nt = NT(m.node_tree); b = bsdf(m); o = nt.n('TexCoord').outputs['Object']; sp = nt.n('SeparateXYZ', Vector=o); an = nt.math('ARCTAN2', sp.outputs[1], sp.outputs[0]); v = nt.n('CombineXYZ', X=nt.math('MULTIPLY', nt.math('COSINE', an), 2.4), Y=nt.math('MULTIPLY', nt.math('SINE', an), 2.4), Z=nt.math('MULTIPLY', sp.outputs[2], .35)).outputs[0]
    nz = nt.n('TexNoise', Vector=v, Scale=3.2, Detail=6., Roughness=.6).outputs[0]; bl = nt.n('TexNoise', Vector=o, Scale=2.1, Detail=5.).outputs[0]; c = nt.ramp(nz, [(.34, lin('#3f1a07')), (.52, lin('#7a3d14')), (.66, lin('#b97a3c'))]); c = nt.mix(nt.n('MapRange', Value=bl, From__Min=.52, From__Max=.66).outputs[0], c, lin('#c99a5e')); base = nt.n('MapRange', Value=sp.outputs[2], From__Min=.10, From__Max=.24, To__Min=.75, To__Max=0.).outputs[0]
    c = nt.mix(base, c, lin('#d0a873')); nt.link(c, b.inputs['Base Color']); bp = nt.n('Bump', Height=nz, Strength=.35, Distance=.05); nt.link(bp.outputs[0], b.inputs['Normal']); return m
def mats():
    M = {}; M['mousse'] = sss(mat('mousse', '#f0dfbe', rough=.52, spec=.35, bump=[7., .10]), .6, (1., .72, .42), .22); M['sponge'] = sponge_mat(); M['jelly'] = caramel_mat('jelly', '#7a3206', w=.35); M['glaze'] = caramel_mat()
    m = mat('crunch', '#7a4316', rough=.46, coat=.35, coat_rough=.2, spec=.5); nt = NT(m.node_tree); c = nt.n('Attribute', _attribute_name='tone').outputs['Fac']; nt.link(nt.ramp(c, [(0, lin('#4a220a')), (.5, lin('#9a5c22')), (1, lin('#d29a4e'))]), bsdf(m).inputs['Base Color']); M['crunch'] = m
    M['gold'] = gold('leaf', rough=.24); M['nut'] = nut_mat(); return M

def crunch(M):
    """Broken thin wafers and nuts pressed into a disc: thousands of small bent flakes."""
    h = LAY[0][1]; n = 5200; g = np.random.default_rng(5); th = g.random(n) * TAU; side = g.random(n) < .55; r = np.where(side, R - .06 - .10 * g.random(n), R * np.sqrt(g.random(n))); z = np.where(side, h * g.random(n), np.where(g.random(n) < .5, h - .03, .03)); c = np.stack([r * np.cos(th), r * np.sin(th), z], 1)
    nr = np.where(side[:, None], np.stack([np.cos(th), np.sin(th), 0 * th], 1), np.stack([0 * th, 0 * th, np.sign(z - h / 2)], 1)); nr = nr + g.normal(0, .55, (n, 3)); nr /= np.linalg.norm(nr, axis=1)[:, None]; a = np.cross(nr, g.normal(size=(n, 3))); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(nr, a); K = 7; sz = .045 * (4.2 ** g.random(n)); vs, fs, tone = [], [], []
    for i in range(n):
        q = len(vs) * 0 + i * (2 * K); an = np.sort(g.random(K)) * TAU; rr = sz[i] * (.6 + .5 * g.random(K)); p = c[i] + (np.cos(an) * rr)[:, None] * a[i] * 1.3 + (np.sin(an) * rr)[:, None] * b[i] + (np.cos(an * 1. + g.random() * 6) * rr * .3)[:, None] * nr[i]; t_ = .018 + .03 * g.random(); vs += [p + nr[i] * t_, p - nr[i] * t_]; fs += [tuple(range(q, q + K)), tuple(range(q + 2 * K - 1, q + K - 1, -1))] + [(q + k, q + K + k, q + K + (k + 1) % K, q + (k + 1) % K) for k in range(K)]; tone += [g.beta(2, 2.2)] * (2 * K)
    me = D.meshes.new('flakes'); me.from_pydata(np.concatenate(vs).tolist(), [], fs); at = me.attributes.new('tone', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.array(tone, np.float32)); f = add('flakes', me, [M['crunch']])
    o = disc('crunchd', R - .12, h - .06, .06, [M['crunch']], lambda V: crumb(V, 3, .09), nth=500, ds=.05); at = o.data.attributes.new('tone', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.full(len(o.data.vertices), .22, np.float32)); o.location.z = .03; return [f, o]

# ── the pour ───────────────────────────────────────────────────────────────────
E = .34; FL = [(a, .17 + .15 * rng.random(), .55 + 1.95 * rng.random() ** 1.3) for a in np.sort((np.arange(21) + rng.uniform(-.34, .34, 21)) / 21 * TAU)]      # where, half width, how far it hangs
class Glaze:
    """Caramel over the top: a front that runs outwards, breaks into drips at the edge, each with a heavy round end."""
    def __init__(s, M):
        s.nth, s.S = 1080, []; s.P, s.n, s.th = shell(R + .0, LAY[-1][1], E, s.nth, .022); P = s.P; k = int(np.argmax((P[:, 1] <= E * .0 + 1e-6) & (P[:, 0] > R * .5))) if (P[:, 1] <= 1e-6).any() else len(P); top = P[:k]; low = np.stack([np.full(130, R), np.linspace(.0, -3.0, 131)[1:]], 1); e = int(np.argmax(P[:, 0] >= R - 1e-6)); s.P = np.concatenate([P[:e + 1], np.stack([np.full(190, R), np.linspace(P[e, 1], -3.0, 191)[1:]], 1)]); s.n = np.concatenate([s.n[:e + 1], np.tile([[1., 0.]], (190, 1))]); s.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]); s.edge = R - E + E * math.pi / 2
        s.o = grid_mesh('glaze', place_grid(s.P, s.n, s.th, np.zeros((len(s.P), s.nth))), [M['glaze']]); s.lob = (fbm(np.cos(s.th) * 1.2 + 4, np.sin(s.th) * 1.2, 3, 7) - .5) * 2; s.ds = float(np.median(np.diff(s.s))); s.fin = np.zeros(s.nth)
        for a, w, ln in FL:      # a drip: straight sides, a round end
            q = np.abs((s.th - a + math.pi) % TAU - math.pi) * R / w; s.fin = np.maximum(s.fin, np.where(q < 1, np.maximum(ln - w * (1 - np.sqrt(np.clip(1 - q * q, 0, 1))), 0), 0)); q2 = np.clip((q - 1) / 1.1, 0, 1); s.fin = np.maximum(s.fin, .30 * (1 - q2) ** 2 * (q >= 1) * min(1, ln))
    def set(s, p, t=0., pour=0.):
        """p: how far it has run (0 nothing, 1 the drips hang); pour: the stream is landing (0–1)."""
        run = min(p / .55, 1.); over = clamp((p - .42) / .58); web = run * (s.edge - .18) * (1 + .30 * s.lob * (1 - run)) + .34 * smooth(over * 2); f = web + out3(over) * s.fin; m = s.s[:, None] < f[None]; pad = 40; g = np.concatenate([m[:, -pad:], m, m[:, :pad]], 1); d = gaussian_filter(distance_transform_edt(g, sampling=(s.ds, TAU * R / s.nth)), 1.1)[:, pad:-pad]
        k = np.clip(d / .27, 0, 1); side = np.clip((s.s - s.edge) / .4, 0, 1)[:, None]; u = f[None] - s.s[:, None]; h = .175 * np.sqrt(1 - (1 - k) ** 2) + .075 * side * np.exp(-((u - .27) / .20) ** 2) * k; h += pour * (.34 * np.exp(-(s.s / .55) ** 2) + .035 * np.cos(8 * s.s - 16 * t) * np.exp(-s.s / 1.1))[:, None] * k; th = s.th; h += .010 * (fbm(s.s[:, None] * .9 + np.cos(th) * 2, np.sin(th) * 2 + 0 * s.s[:, None], 2, 5) - .5) * k
        see = d > .012; V = place_grid(s.P, s.n, s.th, np.where(see, h - .02, -.03)); see = see | np.roll(see, 1, 0) | np.roll(see, 1, 1) | np.roll(see, -1, 1); fill_grid(s.o.data, V, see)

def stream(M, z0, z1, t=0.):
    z = np.linspace(z1, z0, 160); u = (z - z0) / (z1 - z0); r = .27 + .16 * u ** 1.6 + .30 * np.exp(-(z - z0) / .16) + .012 * np.sin(z * 5 + 20 * t); th = np.linspace(0, TAU, 64, endpoint=False); x = .05 * np.sin(z * .9 + 3 * t) * (1 - np.exp(-(z - z0))); V = np.stack([r[:, None] * np.cos(th) + x[:, None], r[:, None] * np.sin(th) * .94, np.broadcast_to(z[:, None], (160, 64))], -1); return grid_mesh('stream', V, [M['glaze']])

def nuts(M, parent):
    u = np.linspace(0, 1, 60); prof = [(.62 * math.sin(math.pi * k) ** .62 * (1 - .22 * k), 1.22 * k) for k in u]
    for i, (x, y, tilt, turn, s) in enumerate([(-.62, -.55, 24, 40, 1.), (.66, -.42, -28, 200, .94), (.02, .52, 10, 110, 1.05)]): o = lathe(f'nut{i}', prof, M['nut'], 72, (0, 0, 0), parent); o.location = (x, y, .06); o.rotation_euler = (rad(tilt * .8), rad(tilt), rad(turn)); o.scale = (s,) * 3
    g = np.random.default_rng(8)      # gold leaf: a few crumpled scraps
    for i, (x, y, z, w) in enumerate([(-.18, -.98, .30, .34), (1.18, -.60, .24, .22), (-1.25, .1, .2, .2), (.2, -.2, 1.16, .24)]):
        a = np.linspace(-1, 1, 14); X, Y = np.meshgrid(a, a); Zr = (fbm(X * 2.2 + 7 * i, Y * 2.2, 4, i) - .5) * 1.1; me = D.meshes.new('leaf'); me.from_pydata([(p, q, r_) for p, q, r_ in zip((X * w * (1 + .3 * Y)).ravel(), (Y * w * .7).ravel(), (Zr * w).ravel())], [], [(k, k + 1, k + 15, k + 14) for k in range(182) if k % 14 != 13]); o = add('leaf', me, [M['gold']], parent); o.location = (x, y, z + .05); o.rotation_euler = (rad(g.uniform(20, 70)), rad(g.uniform(-30, 30)), rad(g.uniform(0, 360)))

# ── the scene ──────────────────────────────────────────────────────────────────
def gaps(x):
    """Where each layer stands when the cake is opened by x (0 closed, 1 open)."""
    return [Z0[i] + x * [0, 1.15, 2.30, 3.35, 4.45, 6.45][i] for i in range(6)]
SHOT = arg('--shot', 'whole'); PP = float(arg('--p', dict(pour=.80, open=1., whole=1.)[SHOT])); XX = float(arg('--x', dict(pour=0., open=1., whole=0.)[SHOT]))
def cake(M, xx, pp, pour=0., t=.4, nut=True, top=None):
    """The whole cake under one empty (top): six layers, the caramel, the nuts."""
    lay = [crunch(M)]; sp = lambda seed: (lambda V: pores(V, 26000, .012, .070, .8, seed) + crumb(V, seed, .055)); mo = lambda seed: (lambda V: crumb(V, seed, .022) + pores(V, 700, .012, .035, .7, seed))
    lay.append([disc('sp1', R - .03, .92, .10, [M['sponge']], sp(2), 1300, .022, seed=2)]); lay.append([disc('mo1', R - .02, .55, .12, [M['mousse']], mo(4), 900, .03, seed=3)]); lay.append([disc('car', R - .06, .34, .16, [M['jelly']], lambda V: crumb(V, 6, .035), 700, .03, .06, seed=4)])
    lay.append([disc('sp2', R - .03, .92, .10, [M['sponge']], sp(9), 1300, .022, seed=5)]); G = Glaze(M); G.set(pp, t, pour); lay.append([disc('mo2', R - .02, LAY[-1][1], .32, [M['mousse']], mo(8), 900, .03, .0, seed=6), G.o]); tp = empty('tp', (0, 0, LAY[-1][1] + .12)); lay[-1].append(tp); top = top or empty('cake'); E_ = []
    for i, (z, os_) in enumerate(zip(gaps(xx), lay)):
        q = empty(f'L{i}', (0, 0, z), top); q.rotation_euler = (rad([0, 2.2, -1.6, 2.6, -2.0, 1.2][i] * xx), rad([0, -1.5, 2.0, -1.2, 1.8, -1.0][i] * xx), rad(i * 37)); E_.append(q)
        for o in os_: o.parent = q
    if nut: nuts(M, tp)
    return top, G, E_, tp
def build():
    bpy.context.scene.world = None; M = mats(); cake(M, XX, PP, 1. if SHOT == 'pour' else 0., nut=SHOT != 'pour')
    if SHOT == 'pour': stream(M, TOP + .24, TOP + 9., .4)
    if XX > 0: crumbs(M)
    f = add('floor', D.meshes.new('floor'), []); f.data.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); f.is_shadow_catcher = True; light(); shot()
def crumbs(M):
    g = np.random.default_rng(3); vs, fs = [], []
    for i in range(150):
        lv = g.integers(1, 5); a = g.random() * TAU; r = R * (1.0 + .55 * g.random() ** 2); c = np.array([r * math.cos(a), r * math.sin(a), gaps(XX)[lv] - .5 + g.normal(0, .55)]); s = .02 * 4.5 ** g.random(); k = len(vs); p = g.normal(size=(8, 3)); p = p / np.linalg.norm(p, axis=1)[:, None] * s * (.7 + .5 * g.random((8, 1))); from scipy.spatial import ConvexHull; h = ConvexHull(p); vs += (p + c).tolist(); fs += [tuple(int(v) + k for v in t) for t in h.simplices]
    me = D.meshes.new('crumbs'); me.from_pydata(vs, [], fs); add('crumbs', me, [M['sponge']])
def light():
    world('#ffcf9e', .16); area('key', (-9, -10, 15), (7, 7), 5200, (0, 0, 3), '#fff0dc', glossy=False); area('rim', (10, 11, 9), (5, 12), 5200, (0, 0, 3), '#ffd9a8', glossy=False); area('fill', (12, -10, 5), (8, 8), 1700, (0, 0, 3), '#ffe2c8', glossy=False)
    panel('top', (-3, 6, 17), (9, 5), 6., (0, 0, 4), '#fff6ea', .6); panel('left', (-13, -5, 7), (2.2, 13), 7., (0, 0, 3), '#fff4e4', .6); panel('right', (13, 3, 8), (1.5, 13), 9., (0, 0, 3), '#ffe6c4', .5); flag('dark', (3, -16, 6), (9, 12), (0, 0, 3))
def shot():
    zc, hgt = (4.35, 12.9) if XX == 0 else (6.0, 15.0); d = 46.; el = rad(15 if XX == 0 else 11); ln = 36 / hgt * d; c = [[0, 0, -d * math.cos(el), zc + d * math.sin(el), 0, 0, zc, ln]]; camera(c, .1, fstop=.6, focus=[[0, 0, -R * .75, zc]], shutter=0)
if __name__ == '__main__': run(build, .1, samples=48, bounces=6)
