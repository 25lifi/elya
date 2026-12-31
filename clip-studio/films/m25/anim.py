"""m25: the pictures that live inside the page, moving. --pass cake: the pour, the nuts, the opening. --pass curtain: caramel that runs down over the old menu and off the new page.
.venv3d/bin/python anim.py --pass cake --out media/cakef --alpha --width 1400 --height 875 --samples 14 --frames 141,456,2"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cake import *; import cake as C; from film_t import T
PASS = arg('--pass', 'cake'); S = {}
def on(f): bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(lambda sc, dg=None: f((sc.frame_current - 1) / FPS))

# ── the cake ───────────────────────────────────────────────────────────────────
def run_of(t): u = clamp((t - T['land']) / (T['run'] - T['land'])); return .05 + .95 * (1 - (1 - u) ** 1.7)
def open_of(t):
    u = clamp((t - T['open']) / (T['opened'] - T['open'])); x = 0. if u <= 0 else 1 + math.exp(-5.2 * u) * (-math.cos(5.6 * u)) * (1 - u ** 3); v = clamp((t - T['shut']) / .55); return x * (1 - v * v * (3 - 2 * v)) if v < 1 else .035 * math.exp(-9 * (t - T['shut'] - .55)) * abs(math.sin(15 * (t - T['shut'] - .55)))
def cake_pose(t):
    x = open_of(t); S['G'].set(run_of(t), t, smooth((t - T['land']) / .15) * (1 - smooth((t - T['stop'] - .12) / .25)))
    for i, (q, z) in enumerate(zip(S['L'], gaps(x))):
        late = open_of(t - .035 * (5 - i)); z = Z0[i] + (gaps(1.)[i] - Z0[i]) * late; q.location.z = z + .05 * x * math.sin(2.1 * t + i * 1.3); k = x; q.rotation_euler = (rad([0, 2.2, -1.6, 2.6, -2.0, 1.2][i] * k), rad([0, -1.5, 2.0, -1.2, 1.8, -1.0][i] * k), rad(i * 37 + (18 - 7 * i) * smoother((t - T['open']) / 1.3)))
    S['top'].rotation_euler = (0, 0, rad(-16 + 7. * t + 26 * smoother((t - T['open'] + .1) / 1.2)))
    a, b = TOP + 9.5 - 34 * max(0, t - T['land'] + .28), TOP + 9.5 - 26 * max(0, t - T['stop']) - 30 * max(0, t - T['stop']) ** 2; lo, hi = max(a, TOP + .20), b; s = S['st']; s.hide_render = bool(hi - lo < .06 or t < T["land"] - .3)
    if not s.hide_render:
        z = np.linspace(hi, lo, 160); u = (z - lo) / 9.; land = lo <= TOP + .21; th = np.linspace(0, TAU, 64, endpoint=False); r = .25 + .15 * u ** 1.6 + (.30 * np.exp(-(z - lo) / .16) if land else 0) + .012 * np.sin(z * 5 + 24 * t); thin = smooth((t - T['stop'] + .25) / .4); r = r * (1 - .62 * thin); e = np.minimum(np.arange(160), np.where(land, 99, 159 - np.arange(160))) / 14.; r = r * np.sqrt(1 - (1 - np.clip(e, 0, 1)) ** 2 + 1e-4); xx = .05 * np.sin(z * .9 + 3 * t) * (1 - np.exp(-(z - lo)))
        fill_grid(s.data, np.stack([r[:, None] * np.cos(th) + xx[:, None], r[:, None] * np.sin(th) * .94, np.broadcast_to(z[:, None], (160, 64))], -1))
    for i, (o, l, e) in enumerate(S['nuts']):      # they fall in, one after another, and settle
        u = t - T['nuts'] - .10 * i; h = 0. if u > .30 else (9 * (1 - max(0, u) / .30) ** 1 if u > 0 else 40); h = 60 * (.30 - u) ** 2 * .9 + 4 * (.30 - u) if 0 < u < .30 else (0 if u >= .30 else 40); b = .10 * math.exp(-9 * (u - .30)) * abs(math.sin(16 * (u - .30))) if u > .30 else 0; o.location = (l[0], l[1], l[2] + h + b); o.rotation_euler = (e[0] + .8 * max(0, .30 - u) * 6, e[1], e[2]); o.hide_render = bool(u <= 0)
    for o in S['leaf']: o.hide_render = bool(t < T["nuts"] + .45)
    c = S.get('cr')
    if c: c.hide_render = bool(x < .02); c.scale = (.80 + .20 * x + .015 * (t - T['open']),) * 2 + (1.,); c.location.z = -.10 * max(0, t - T['opened']) + (x - 1) * 1.2
def cake_scene():
    bpy.context.scene.world = None; M = mats(); C.XX = 1.; top, G, L, tp = cake(M, 0., .1); S.update(top=top, G=G, L=L); S['st'] = stream(M, TOP + .24, TOP + 9.); S['nuts'] = [(o, tuple(o.location), tuple(o.rotation_euler)) for o in tp.children if o.name.startswith('nut')]; S['leaf'] = [o for o in tp.children if o.name.startswith('leaf')]; crumbs(M); S['cr'] = D.objects['crumbs']
    f = add('floor', D.meshes.new('floor'), []); f.data.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); f.is_shadow_catcher = True; light()
    d = 46.; k = lambda t, zc, hgt, el: [t, 0, -d * math.cos(rad(el)), zc + d * math.sin(rad(el)), 0, 0, zc, 36 / hgt * d]; camera([k(0, 4.35, 12.9, 15), k(T['open'] - .1, 4.35, 12.9, 15), k(T['opened'], 6.0, 15., 11), k(T['shut'] - .05, 6.0, 15., 11), k(T['shut'] + .6, 4.35, 12.9, 15), k(14., 4.35, 12.9, 15)], 14., blur=.1, fstop=.6, focus=[[0, 0, -3, 4.]], shutter=0); on(cake_pose)

# ── the curtain ────────────────────────────────────────────────────────────────
CW, CH, NX, NY = 17.6, 11.6, 700, 460; X = np.linspace(-CW / 2, CW / 2, NX); Y = np.linspace(CH / 2, -CH / 2, NY)
def fingers(seed, n, lo, hi): g = np.random.default_rng(seed); x0 = (np.arange(n) + g.uniform(-.3, .3, n) + .5) / n * CW - CW / 2; w = g.uniform(.22, .52, n); a = g.uniform(lo, hi, n); q = np.abs(X[None] - x0[:, None]) / w[:, None]; return np.max(np.where(q < 1, a[:, None] - w[:, None] * (1 - np.sqrt(np.clip(1 - q * q, 0, 1))), .35 * np.clip(1 - (q - 1) / 1.2, 0, 1) ** 2), 0)
F1, F2, WAV = fingers(3, 15, .5, 3.2), fingers(8, 11, .3, 1.7), (fbm(X * .22 + 5, X * 0 + 2, 3, 4) - .5) * 1.7
def folds(t, d):
    """Thick caramel sliding down a glass: long folds along the fall, slow heavy waves across it."""
    x = X[None] + .5 * np.sin(d * .32 - 1.3 * t) + .22 * np.sin(d * .9 - 3.1 * t + 2); long_ = .34 * (fbm(x * .55 + 3, d * .055 - .5 * t, 3, 6) - .5) + .10 * (fbm(x * 1.5 + 9, d * .12 - 1.1 * t, 2, 7) - .5); w = d * 1.05 - 8.5 * t + 2.6 * fbm(X[None] * .30 + 7, d * 0 + .6 * t, 2, 8)
    return long_ * 1.5 + .20 * np.sin(w) + .035 * np.sin(2 * w + .8)
def curtain_pose(t):
    u = clamp((t - T['curt']) / (T['cover'] - T['curt'])); v = clamp((t - T['cover'] + .10) / (T['clear'] - T['cover'] + .10)); low = -.6 + (CH + 1.2) * (u ** 1.35) + (F1 + WAV) * min(1, u * 2.2); up_ = -2.6 + (CH + 3.4) * (v ** 1.7) + (F2 - WAV) * min(1., v * 2.5)      # both edges, from the top of the page down
    d = CH / 2 - Y[:, None]; m = (d < low[None]) & (d > up_[None]); g = np.pad(m, ((60, 60), (0, 0)), mode='edge'); e = gaussian_filter(distance_transform_edt(g, sampling=(CH / NY, CW / NX)), 1.2)[60:-60]; k = np.clip(e / .42, 0, 1); h = .30 * np.sqrt(1 - (1 - k) ** 2) + .16 * np.exp(-((low[None] - d - .45) / .36) ** 2) * k + folds(t, d) * np.clip(e / .9, 0, 1)
    V = np.stack([np.broadcast_to(X, h.shape), h, np.broadcast_to(Y[:, None], h.shape)], -1); V[..., 1] *= -1; see = e > .02; me = S['cu'].data; mt = me.materials[0]; me.clear_geometry(); i = np.arange(NX * NY).reshape(NY, NX); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); q = q[see.reshape(-1)[q].all(1)]; S['cu'].hide_render = not len(q)
    if len(q): me.vertices.add(NX * NY); me.vertices.foreach_set('co', V.reshape(-1).astype(np.float32)); me.loops.add(len(q) * 4); me.loops.foreach_set('vertex_index', q.reshape(-1).astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, len(q) * 4, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(q), 4, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.update(calc_edges=True)
def curtain_scene():
    bpy.context.scene.world = None; S['cu'] = add('cu', D.meshes.new('cu'), [caramel_mat(col='#7c3404')]); world('#ffcf9e', .20); area('key', (-12, -16, 14), (9, 9), 9000, (0, 0, 0), '#fff0dc', glossy=False); area('low', (10, -14, -8), (8, 8), 2600, (0, 0, 0), '#ffd0a0', glossy=False)
    panel('p1', (-7, -13, 9), (2.4, 9), 7., (0, 0, 1), '#fff4e4', .6); panel('p2', (9, -14, 5), (1.4, 12), 8., (0, 0, 0), '#ffe6c4', .6); panel('p3', (0, -12, 15), (16, 2.2), 6., (0, 0, 2), '#fff6ea', .6); panel('p4', (0, -14, -11), (18, 1.4), 4., (0, 0, -2), '#ffd9ac', .6); panel('p5', (-13, -9, -2), (1.6, 10), 5., (0, 0, 0), '#ffe2bd', .6); camera([[0, 0, -60, 0, 0, 0, 0, 36 / 10. * 60]], .1, shutter=0); on(curtain_pose)
if __name__ == '__main__': run(dict(cake=cake_scene, curtain=curtain_scene)[PASS], 14., samples=14, bounces=6)
