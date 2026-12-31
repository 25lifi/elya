"""The silk shawl as the page shows it: transparent pictures, a colour that runs over the cloth with each press, a woven surface for the close shot.
.venv3d/bin/python silk.py --veil media/veil.npz --out media/silkf --alpha --width 1440 --height 900 --samples 14 --frames 182,790,2"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import lib; from lib import *; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import bpy, numpy as np; from film_t import T
arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d; TOT = 14.
COLOURS = ['#c98a4b', '#0f6b52', '#7d1230', '#1d3f8f']      # honey, emerald, burgundy, night blue
def silk_mat(name='silk', weave=0.):
    """Two-sided silk: soft light through it, a long highlight across the weave. Returns (material, [colour a, colour b, front])."""
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); p = bsdf(m); uv = nt.n('UVMap').outputs[0]; sx = nt.n('SeparateXYZ', Vector=uv)
    A, B = nt.nt.nodes.new('ShaderNodeRGB'), nt.nt.nodes.new('ShaderNodeRGB'); fr = nt.nt.nodes.new('ShaderNodeValue'); fr.outputs[0].default_value = -1.
    ns = nt.n('TexNoise', Vector=uv, Scale=3.2, Detail=3.); d = nt.math('ADD', nt.math('MULTIPLY_ADD', sx.outputs[0], .86, nt.math('MULTIPLY', sx.outputs[1], .22)), nt.math('MULTIPLY', ns.outputs[0], .30)); k = nt.n('MapRange', Value=nt.math('SUBTRACT', fr.outputs[0], d)); k.interpolation_type = 'SMOOTHSTEP'; k.inputs[1].default_value = -.05; k.inputs[2].default_value = .05
    x = nt.nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; nt.link(k.outputs[0], x.inputs[0]); nt.link(A.outputs[0], x.inputs[6]); nt.link(B.outputs[0], x.inputs[7]); col = x.outputs[2]
    # a hem and a thin printed line near it
    e = nt.math('MINIMUM', nt.math('MINIMUM', sx.outputs[0], nt.math('SUBTRACT', 1., sx.outputs[0])), nt.math('MINIMUM', sx.outputs[1], nt.math('SUBTRACT', 1., sx.outputs[1]))); ln = nt.math('MULTIPLY', nt.math('GREATER_THAN', e, .045), nt.math('LESS_THAN', e, .053)); hem = nt.math('LESS_THAN', e, .010)
    y = nt.nt.nodes.new('ShaderNodeMix'); y.data_type = 'RGBA'; nt.link(nt.math('MULTIPLY', nt.math('ADD', ln, nt.math('MULTIPLY', hem, .35)), .75), y.inputs[0]); nt.link(col, y.inputs[6]); y.inputs[7].default_value = lin('#f3dcae'); c = y.outputs[2]
    nt.link(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .44; p.inputs['Anisotropic'].default_value = .65; p.inputs['Specular IOR Level'].default_value = .5; p.inputs['Sheen Weight'].default_value = .6; p.inputs['Sheen Roughness'].default_value = .35; nt.link(c, p.inputs['Sheen Tint'])
    tg = nt.nt.nodes.new('ShaderNodeTangent'); tg.direction_type = 'UV_MAP'; nt.link(tg.outputs[0], p.inputs['Tangent'])
    if weave:
        w1 = nt.math('SINE', nt.math('MULTIPLY', sx.outputs[0], weave * 6.2832)); w2 = nt.math('SINE', nt.math('MULTIPLY', sx.outputs[1], weave * 6.2832)); tw = nt.math('SINE', nt.math('MULTIPLY', nt.math('ADD', sx.outputs[0], sx.outputs[1]), weave * 1.5708)); h = nt.math('MULTIPLY_ADD', nt.math('ABSOLUTE', nt.math('MULTIPLY', w1, w2)), .7, nt.math('MULTIPLY', tw, .3)); bp = nt.n('Bump', Height=h, Strength=.28, Distance=.004); nt.link(bp.outputs[0], p.inputs['Normal'])
    out = [n for n in nt.nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; tr = nt.n('BsdfTranslucent'); nt.link(c, tr.inputs[0]); mx = nt.n('MixShader', Fac=.24); nt.link(p.outputs[0], mx.inputs[1]); nt.link(tr.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], out.inputs[0]); return m, A, B, fr
def look(t):
    """Which two colours, and how far the new one has come."""
    P = [T['c1'], T['c2'], T['c3']]; i = sum(t >= c for c in P)
    if i == 0: return COLOURS[0], COLOURS[0], -1.
    u = (t - P[i - 1] - .04) / .55; return COLOURS[i - 1], COLOURS[i], -.15 + 1.6 * clamp(u) ** 1.15
def waves(V, UV, a):
    """The simulated cloth, its small creases ironed out, with long folds travelling to the free end."""
    nx = int(np.argmax(np.diff(UV[:, 1]) > 1e-6)) + 1; ny = len(UV) // nx; G = V.reshape(len(V), ny, nx, 3).copy()
    for _ in range(14): H = G.copy(); H[:, 1:-1] = .5 * G[:, 1:-1] + .25 * (G[:, 2:] + G[:, :-2]); K = H.copy(); K[:, :, 1:-1] = .5 * H[:, :, 1:-1] + .25 * (H[:, :, 2:] + H[:, :, :-2]); G = K
    G[1:-1] = .5 * G[1:-1] + .25 * (G[2:] + G[:-2]); u = (1 - UV[:, 0]).reshape(ny, nx)[None]; v = UV[:, 1].reshape(ny, nx)[None]; t = (a + np.arange(len(V)) / 30.)[:, None, None]; k = np.clip(u / .30, 0, 1) ** 1.2; s = np.sin; tau = 2 * math.pi
    G[..., 1] += k * (.34 * s(tau * (1.55 * u - .95 * t) + 1.3 * v) + .20 * s(tau * (2.9 * u - 1.45 * t) - 2.4 * v + 1.) + .085 * s(tau * (5.6 * u - 2.1 * t) + 3.1 * v + 2.)); ph = v * 21 + 2.6 * s(u * 3.1 - 1.7 * t) + 1.5 * s(u * 6.4 - 2.6 * t + v * 2.); rid = 1 - 2 * np.abs(s(ph * .5)) ** .8; am = .17 * (1 - .50 * np.clip(u, 0, 1)) * (.75 + .25 * s(u * 5 - t * 1.3 + v * 3)); G[..., 1] += am * rid + .045 * np.exp(-u * 2) * s(v * 60 + 2 * s(u * 9))      # long pleats that start in the hand and wander along the cloth
    G[..., 2] += k * (.20 * s(tau * (1.05 * u - .8 * t) + .5) + .07 * s(tau * (2.6 * u - 1.45 * t))); return G.reshape(V.shape).astype(np.float32)
def scene():
    Z = np.load(arg('--veil', HERE + '/media/veil.npz')); V, F, UV, a = Z['v'], Z['f'], Z['uv'], float(Z['a']); V = waves(V, UV, a); me = D.meshes.new('veil'); me.from_pydata(V[0].tolist(), [], F.tolist()); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', UV[F.ravel()].ravel()); near = '--near' in sys.argv; m, A, B, fr = silk_mat(weave=260. if near else 0.); o = add('veil', me, [m]); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2
    def pose(t):
        x = (t - a) * 30; i = int(np.clip(math.floor(x), 0, len(V) - 1)); j = min(i + 1, len(V) - 1); w = float(np.clip(x - i, 0, 1)); me.vertices.foreach_set('co', (V[i] * (1 - w) + V[j] * w).ravel()); me.update(); p, q, k = look(t); A.outputs[0].default_value = lin(p); B.outputs[0].default_value = lin(q); fr.outputs[0].default_value = k
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(lambda sc, dg=None: pose((sc.frame_current - 1) / FPS)); pose(0)
    bpy.context.scene.world = None; world('#efe6da', .10); area('key', (-4.5, -2.6, 6.2), (7, 1.0), 900, (0, 0, -.2), '#fff1dc'); area('rim', (5.5, 2.6, 3.4), (1.6, 6), 900, (0, 0, 0), '#ffe4c2'); area('fill', (4, -8, -1), (6, 6), 60, (0, 0, 0), '#ffffff'); area('back', (-2, 5, -1), (5, 5), 420, (0, 0, 0), '#fff0da')
    d = 14.; H = 5.15; k = [0, 1.2, -d, 1.6, .05, 0, -.35, 36 / (H * 1.6) * d]
    camera([k, [TOT, *k[1:]]], TOT, blur=.1, shutter=0)
if __name__ == '__main__': run(scene, TOT, samples=14, bounces=4)
