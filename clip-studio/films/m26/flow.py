"""The shop's silk: a long stole that flows across the page. Drawn by hand: a wide sheet along a slow curve, deep folds that run with it and roll over like water (Gerstner waves), a seam and a gold line at the edge.
A new colour starts at the pressed end and runs along the cloth. .venv3d/bin/python flow.py --out media/silkf --alpha --width 1600 --height 1000 --samples 16 --list …|--frames a,b,2 [--near 1]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import lib; from lib import *; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import bpy, numpy as np
from film_t import T
HERE = os.path.dirname(os.path.abspath(__file__)); arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
NEAR = '--near' in sys.argv; NU, NV = (560, 350) if not NEAR else (1100, 800)
COL = dict(honey='#d58a2c', emerald='#0f7d5a', wine='#981637', night='#1d3a86'); SEQ = ['honey', 'emerald', 'wine', 'night']; HIT = [T['c1'], T['c2'], T['c3']]
u, v = np.meshgrid(np.linspace(0, 1, NU), np.linspace(0, 1, NV)); s = np.sin
#           amplitude, folds across, drift along, speed, phase, how much it leans with u
WAVES = [(.74, 1.9, 3.1, .85, .3), (.46, 3.3, 5.3, 1.25, 1.9), (.225, 6.4, 7.6, 1.7, 4.1), (.085, 12.3, 12.5, 2.3, 2.2)]
def cloth(t):
    """The sheet at a moment: x along the page, y up, z to us."""
    U = u; L = 27.; cx = 13.5 - L * U; cy = 2.1 * s(5.0 * U - .75 - .22 * t) + 2.3 * (.5 - U) + .22 * s(9.6 * U - .8 * t); w = 6.0 + 1.0 * s(5.1 * U + 1.1 + .3 * t)
    dcx = -L; dcy = 2.1 * 4.3 * np.cos(5.0 * U - .75 - .22 * t) - 2.3 + .22 * 9.6 * np.cos(9.6 * U - .8 * t); l = np.hypot(dcx, dcy); nx, ny = dcy / l, -dcx / l
    q = v + .055 * s(U * 5.3 - .55 * t + 1.) + .03 * s(U * 11.7 + v * 4 - .9 * t); lat = (v - .5) * w; z = .55 * s(2.1 * U + .4 - .35 * t) + .25 * s(v * 2.4 + U * 3 - .4 * t)
    for a, n, d, sp, p in WAVES:
        k = 2 * math.pi * n; ph = k * q + d * 2.2 * U + 1.3 * s(U * 3.3 * d / 2.3 - sp * .8 * t + p) - sp * t * .9 + p; am = a * (.62 + .38 * s(U * 4.1 * (n / 3) - t * .5 + p * 2 + v * 2)); z = z + am * s(ph); lat = lat + .74 * am * np.cos(ph)
    edge = np.minimum(v, 1 - v); fl = np.exp(-edge * 14); z = z + .10 * fl * s(U * 31 - 2.2 * t + v * 3); lat = lat + .045 * fl * s(U * 23 - 1.6 * t)
    return np.stack([cx + nx * lat, z * -1., cy + ny * lat], -1)
def silk_mat():
    m = D.materials.new('silk'); m.use_nodes = True; nt = NT(m.node_tree); b = bsdf(m); at = nt.n('Attribute'); at.attribute_name = 'col'; at.attribute_type = 'GEOMETRY'; nt.link(at.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .36; b.inputs['Metallic'].default_value = .34; b.inputs['Sheen Weight'].default_value = .45; b.inputs['Sheen Roughness'].default_value = .35; nt.link(at.outputs['Color'], b.inputs['Sheen Tint']); b.inputs['Anisotropic'].default_value = .62; tg = nt.n('Tangent'); tg.direction_type = 'UV_MAP'; tg.uv_map = 'UVMap'; nt.link(tg.outputs[0], b.inputs['Tangent'])
    if NEAR:      # the weave: fine diagonal ribs, thread by thread
        uv = nt.n('UVMap'); mp = nt.n('Mapping'); mp.inputs['Scale'].default_value = (1480., 390., 1); mp.inputs['Rotation'].default_value = (0, 0, .0); nt.link(uv.outputs[0], mp.inputs[0]); sp = nt.n('SeparateXYZ'); nt.link(mp.outputs[0], sp.inputs[0])
        ad = nt.n('Math', operation='ADD'); nt.link(sp.outputs[0], ad.inputs[0]); nt.link(sp.outputs[1], ad.inputs[1]); s1 = nt.n('Math', operation='SINE'); nt.link(ad.outputs[0], s1.inputs[0]); mu = nt.n('Math', operation='MULTIPLY'); mu.inputs[1].default_value = 3.; nt.link(sp.outputs[1], mu.inputs[0]); s2 = nt.n('Math', operation='SINE'); nt.link(mu.outputs[0], s2.inputs[0]); m3 = nt.n('Math', operation='MULTIPLY_ADD'); m3.inputs[1].default_value = .35; nt.link(s2.outputs[0], m3.inputs[0]); nt.link(s1.outputs[0], m3.inputs[2])
        bp = nt.n('Bump', Strength=.30, Distance=.012); nt.link(m3.outputs[0], bp.inputs['Height']); nt.link(bp.outputs[0], b.inputs['Normal'])
    return m
C = {k: np.array(lin(c)[:3]) for k, c in COL.items()}
def colour(t):
    """Which colour each point has now: the new one runs in from the left end, its front wavy like dye in water."""
    c = np.broadcast_to(C[SEQ[0]], (NV, NU, 3)).copy(); gold = (np.minimum(v, 1 - v) > .030) & (np.minimum(v, 1 - v) < .043)
    for k, h in enumerate(HIT):
        x = (t - h - .06) / .62; x = min(max(x, 0), 1); x = 1 - (1 - x) ** 2; f = 1 - u + .07 * s(v * 9 + k * 2) + .035 * s(v * 23 + u * 14 + k); a = np.clip((x * 1.28 - .14 - f) / .05 + .5, 0, 1)[..., None]; a = a * a * (3 - 2 * a); c = c * (1 - a) + C[SEQ[k + 1]] * a
    c[gold] = C['honey'] * .25 + np.array(lin('#f0d9a6')[:3]) * .75; return c
def build():
    world('#cfc8d8', .035); P = cloth(0.); i = np.arange(NU * NV).reshape(NV, NU); F_ = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = D.meshes.new('silk'); me.vertices.add(NU * NV); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(F_.size); me.loops.foreach_set('vertex_index', F_.ravel().astype(np.int32)); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start', np.arange(0, F_.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.stack([u.ravel()[F_.ravel()], v.ravel()[F_.ravel()]], -1).astype(np.float32).ravel()); ca = me.attributes.new('col', 'FLOAT_COLOR', 'POINT'); me.update(); me.validate(); add('silk', me, [silk_mat()])
    def step(sc, *_):
        t = (sc.frame_current - 1) / 60; me.vertices.foreach_set('co', cloth(t).astype(np.float32).ravel()); c = colour(t); ca.data.foreach_set('color', np.concatenate([c, np.ones((NV, NU, 1))], -1).astype(np.float32).ravel()); me.update()
    bpy.app.handlers.frame_change_pre.append(step); step(bpy.context.scene)
    area('key', (-6., -6., 10.), (18, 1.3), 5200, (0, 0, 0), '#fff4e4'); area('rim', (7, 3.5, 6.5), (12, 1.6), 2600, (0, 0, .5), '#ffe9cf'); area('low', (3., -8., -8.), (14, 1.4), 1500, (0, 0, 0), '#e8dcff'); area('front', (-2, -14, 2), (9, 9), 900, (0, 0, 0), '#fff8ee', glossy=False)
    lens = 50. if not NEAR else 135.; camera([[0, 0, -19.5, .2, 0, 0, 0., lens]] if not NEAR else [[0, -2.2, -18., 1.2, -1.6, 0, .1, lens], [T['C'], -2.2, -18., 1.2, -1.6, 0, .1, lens], [T['D'], .6, -17., .6, .4, 0, -.2, lens * 1.12]], 14., shutter=.5)
if __name__ == '__main__': run(build, 14., samples=24, bounces=4)
