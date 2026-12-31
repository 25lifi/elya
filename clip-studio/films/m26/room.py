"""m26 room: a laptop and a phone on a dark walnut desk at night; the old page is a cloth on the glass, the new page gives the room its colour. Centimetres, z up, held by hand.
.venv3d/bin/python room.py --cut A|B|C|D|E --out DIR --width 1080 --frames a,b,2 --prev --pre FAST"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import lib; from lib import *; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import real; real.PH = '/home/user/clip-studio/films/ph'; from real import surf, scan, hand
import bpy, json, numpy as np, stole
from film_t import T
HERE = os.path.dirname(os.path.abspath(__file__)); UI = HERE + '/media/ui/'; arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
W = 32.; OPEN = 104.; CUT = arg('--cut', 'A'); F = 1152; ts = np.arange(F) / 60; END = T['end']
def desk(): m = surf('desk', 'smoked_walnut_veneer', scale=1 / 60., tint='#a08d86', gamma=1.05, rough_mul=.8, bump=.5, dist=.05, coat=.3, coat_rough=.2); rbox('desk', (190, 84, 3.2), .25, 4, m, (0, 14, -1.6))
def lap():
    r = laptop('lap', W, UI + 'old.png', metal='#45434a'); H, T_ = r['h'], r['t']; D.objects['lap-lid'].rotation_euler = (rad(-OPEN), 0, 0); r.rotation_euler = (0, 0, rad(7))
    m = D.materials.new('legend'); m.use_nodes = True; nt = NT(m.node_tree); nt.nt.nodes.clear(); t = image(UI + 'keys.png', nt, nt.n('UVMap').outputs[0], cs='Non-Color'); em = nt.n('Emission', Color=lin('#f1ecff'), Strength=.5); tr = nt.n('BsdfTransparent'); mx = nt.n('MixShader', Fac=t.outputs[0]); nt.link(tr.outputs[0], mx.inputs[1]); nt.link(em.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], nt.n('OutputMaterial').inputs[0])
    w, h = W * .87, H * .47; me = D.meshes.new('legend'); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); o = add('legend', me, [m], r); uv_plane(o, w, h); o.location = (0, H * .17, T_ * 1.18); o.visible_shadow = False
    q = [n for m in D.materials if m.use_nodes and m.node_tree for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.filepath.endswith('old.png')][0]; src = HERE + '/media/pagef/'; fs = sorted(f for f in os.listdir(src) if f.endswith('.jpg')); im = D.images.load(src + fs[0]); im.source = 'SEQUENCE'; q.image = im; n0 = int(fs[0][1:5]); u = q.image_user; u.frame_start = n0; u.frame_offset = n0 - 1; u.frame_duration = F - n0; u.use_auto_refresh = True; return r
def mesh(name, P, faces, uv, mats, parent=None, attrs=()):
    me = D.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.ravel().astype(np.int32)); me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', np.arange(0, faces.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(faces), bool)); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv[faces.ravel()].astype(np.float32).ravel())
    for a in attrs: me.attributes.new(a, 'FLOAT', 'POINT')
    me.update(); me.validate(); return add(name, me, mats, parent)
def veil(r):
    """The old page, a thin cloth lit from behind while it is on the glass."""
    z = np.load(HERE + '/media/pull.npz'); V, G, n0 = z['v'], z['g'], int(z['n0']); m = D.materials.new('veil'); m.use_nodes = True; nt = NT(m.node_tree); b = bsdf(m); t = image(UI + 'old.png', nt, nt.n('UVMap').outputs[0]); at = nt.n('Attribute'); at.attribute_name = 'glow'; nt.link(t.outputs[0], b.inputs['Base Color']); nt.link(t.outputs[0], b.inputs['Emission Color']); pw = nt.n('Math'); pw.operation = 'MULTIPLY'; pw.inputs[1].default_value = .80; nt.link(at.outputs['Fac'], pw.inputs[0]); nt.link(pw.outputs[0], b.inputs['Emission Strength']); b.inputs['Roughness'].default_value = .62; b.inputs['Sheen Weight'].default_value = .3; b.inputs['Transmission Weight'].default_value = .0
    o = mesh('veil', V[0], z['f'], z['uv'], [m], r, ['glow']); me = o.data
    def step(s, *_): f = s.frame_current - 1 - n0; k = min(max(f, 0), len(V) - 1); o.hide_render = f >= len(V) - 1; me.vertices.foreach_set('co', V[k].ravel()); me.attributes['glow'].data.foreach_set('value', G[k].astype(np.float32).ravel()); me.update()
    bpy.app.handlers.frame_change_pre.append(step); step(bpy.context.scene)
def mth(nt, op, *v):
    n = nt.n('Math'); n.operation = op
    for i, x in enumerate(v):
        if hasattr(x, 'is_linked'): nt.link(x, n.inputs[i])
        else: n.inputs[i].default_value = float(x)
    return n.outputs[0]
def silk(kind, parent=None):
    m = D.materials.new('silk'); m.use_nodes = True; nt = NT(m.node_tree); b = bsdf(m); uv = nt.n('UVMap'); sp = nt.n('SeparateXYZ'); nt.link(uv.outputs[0], sp.inputs[0]); M_ = lambda *k: mth(nt, *k)
    e = M_('SUBTRACT', .5, M_('ABSOLUTE', M_('SUBTRACT', sp.outputs[0], .5))); line = M_('MULTIPLY', M_('GREATER_THAN', e, .032), M_('LESS_THAN', e, .046)); mx = nt.n('Mix'); mx.data_type = 'RGBA'; nt.link(line, mx.inputs[0]); mx.inputs[6].default_value = lin('#1d3a86'); mx.inputs[7].default_value = lin('#e9cf98'); col = mx.outputs[2]; nt.link(col, b.inputs['Base Color']); nt.link(col, b.inputs['Sheen Tint'])
    b.inputs['Roughness'].default_value = .36; b.inputs['Metallic'].default_value = .34; b.inputs['Sheen Weight'].default_value = .45; b.inputs['Sheen Roughness'].default_value = .35; b.inputs['Anisotropic'].default_value = .6; tg = nt.n('Tangent'); tg.direction_type = 'UV_MAP'; tg.uv_map = 'UVMap'; nt.link(tg.outputs[0], b.inputs['Tangent'])
    x, y = sp.outputs[0], sp.outputs[1]; tw = M_('SINE', M_('ADD', M_('MULTIPLY', x, 16. * 6.28 * 14), M_('MULTIPLY', y, 104. * 6.28 * 14))); wf = M_('SINE', M_('MULTIPLY', y, 104. * 6.28 * 30)); h = M_('MULTIPLY_ADD', wf, .35, tw); bp = nt.n('Bump', Strength=.28, Distance=.006); nt.link(h, bp.inputs['Height'])
    mp = nt.n('Mapping'); mp.inputs['Scale'].default_value = (16., 104. * .30, 1); nt.link(uv.outputs[0], mp.inputs[0]); n1 = nt.n('TexNoise', Scale=.55, Detail=5., Roughness=.55, Distortion=1.1); nt.link(mp.outputs[0], n1.inputs['Vector']); b2 = nt.n('Bump', Strength=.26, Distance=.30); nt.link(n1.outputs[0], b2.inputs['Height']); nt.link(bp.outputs[0], b2.inputs['Normal']); nt.link(b2.outputs[0], b.inputs['Normal'])      # small creases, longer than they are wide      # the weave: 14 fine ribs a centimetre
    way = stole.SIDE if kind == 'side' else stole.OUT; P, on = stole.out_of(T['C'] + .5, way); v, u = np.meshgrid(np.linspace(0, 1, stole.NV), np.linspace(0, 1, stole.NU)); o = mesh('silk', P.reshape(-1, 3), stole.faces(), np.stack([v.ravel(), u.ravel()], -1), [m], parent); me = o.data
    def step(s, *_): me.vertices.foreach_set('co', stole.out_of((s.frame_current - 1) / 60, way)[0].astype(np.float32).ravel()); me.update()
    bpy.app.handlers.frame_change_pre.append(step); step(bpy.context.scene)
PX, PY, PR = -7.4, -25.0, -13
def tel():
    """The owner's phone: three questions one after another at the start, one order at the end; it buzzes on the wood each time."""
    ev = [(0, 'ph0', .55), (T['m1'], 'ph1', 1.1), (T['m2'], 'ph2', 1.1), (T['m3'], 'ph3', 1.1)] if CUT == 'A' else [(T['ring'], 'ph9', 1.15)]; hits = [e[0] for e in ev if e[0] > 0]; z = .62; bz = sum(np.where((ts > h) & (ts < h + (.34 if CUT == 'A' else .8)), 1., 0.) for h in hits); w = np.sin(ts * 2 * math.pi * 21) * bz
    M_ = [Matrix.LocRotScale(Vector((PX + .035 * w[f], PY + .02 * w[f], z)), Euler((rad(-90), 0, rad(PR + .45 * w[f]))).to_quaternion(), None) for f in range(F)]
    for i, (t0, n, pw) in enumerate(ev):
        t1 = ev[i + 1][0] if i + 1 < len(ev) else 99
        if i == 0: p = phone('ph', 15.2, UI + n + '.png', power=1., frame='#5a5866'); bake_mats(p, M_); s0 = D.objects['ph-screen']; sc = s0
        else: sc = s0.copy(); sc.data = s0.data.copy(); bpy.context.collection.objects.link(sc); sc.data.materials.clear(); sc.data.materials.append(screen_mat(n, UI + n + '.png', 1., page=[p['k'], [0.] * 2])); sc.location.z += .004 * i
        e = np.clip((ts - t0) / .10, 0, 1) if t0 > 0 else np.ones(F); on = np.where(ts >= t0, 1., 0.); m = sc.data.materials[0]; bake(m.node_tree, bsdf(m).inputs['Emission Strength'].path_from_id('default_value'), (pw * (.45 + .55 * e) * on)[:, None])
        if i: bake(sc, 'hide_render', np.where((ts >= t0) & (ts < t1 + .02), 0., 1.)[:, None])
    g = area('phl', (PX, PY, 3.2), (6, 13), 1, (PX, PY, 20), '#dcd6ff', glossy=False, spread=170); lv = sum(np.clip((ts - h) / .1, 0, 1) for h in hits) / len(hits); bake(g.data, 'energy', ((900 if CUT == 'A' else 0) + 4600 * lv)[:, None])
def back_():
    m = mat('wall', '#2a2433', rough=.9, spec=.2, bump=[.5, .4]); add('wall', D.meshes.new('wall'), [m]).data.from_pydata([(-260, 150, -60), (260, 150, -60), (260, 150, 200), (-260, 150, 200)], [], [(0, 1, 2, 3)]); g = np.random.default_rng(11)      # the town's lights far behind, out of focus
    for i in range(30): x, z, s = g.uniform(-62, 62), 30 + g.uniform(-14, 40), g.uniform(.5, 1.25); e = mat(f'b{i}', '#000000', emit=['#ffb867', '#c9b6ff', '#ffdcae', '#ff9a6a'][i % 4], emit_power=float(g.uniform(4, 13))); bpy.ops.mesh.primitive_uv_sphere_add(radius=s, location=(x, 135, z), segments=20, ring_count=10); bpy.context.object.data.materials.append(e)
    scan('brass_vase_01', height=30, loc=(27, 62, 0), rot=30); scan('potted_plant_04', height=40, loc=(-34, 82, -3), rot=80); area('bulbl', (52, 96, 45), (8, 8), 60000, (40, 100, 0), '#ffb878', glossy=False)
def light():
    area('lamp', (-62, 40, 58), (16, 16), 90000, (-4, 0, 0), '#ffc291', glossy=True); area('wallw', (-30, 128, 70), (50, 6), 42000, (-20, 150, 20), '#8f7bff', glossy=False); area('soft', (-34, -52, 44), (34, 22), 12000 if CUT in 'AE' else 8000, (2, -14, 2), '#e8dcff', glossy=CUT == 'E')
    if CUT in 'CE':      # two narrow lamps for the silk alone: they draw the shine along its folds and never show in the laptop's glass
        c = D.collections.new('silk-only'); c.objects.link(D.objects['silk'])
        for n, loc, sz, pw, col in (('strip', (24, -16, 34), (4, 40), 26000, '#fff3e2'), ('strip2', (-26, 6, 30), (3, 34), 15000, '#eef1ff')): o = area(n, loc, sz, pw, (2, -14, 2), col); o.light_linking.receiver_collection = c
def screen_light():
    """What the page gives to the room, in its own colour and strength at every moment (media/ui/mean.json, made by means.py)."""
    M = np.array(json.load(open(UI + 'mean.json'))); n = len(M); l = D.objects['lap-lid']; o = area('page', (0, 0, 0), (W * .9, W * .56), 1000, (0, 0, 1), '#ffffff', glossy=False, spread=150); o.parent = l; o.location = (0, -W * .33, -.35); o.rotation_euler = (0, 0, 0); e = M.max(1); at = np.minimum(np.arange(F) // 2, n - 1); bake(o.data, 'color', (M / np.maximum(e[:, None], 1e-4))[at]); bake(o.data, 'energy', e[at] * float(arg('--glow', 22000)))
def build():
    bpy.context.scene.world = None; world('#171426', .05); desk(); r = lap(); back_(); silk({'C': 'out', 'E': 'side'}[CUT], r) if CUT in 'CE' else 0; light(); screen_light(); foc = [[0, 0, 13.5, 10.]]; roll = [[0, -1.5]]; f = .06; jolt = []; sway, tilt = .11, .24
    if CUT == 'A':
        veil(r); tel(); K = [[0, -10.6, -48.6, 22.5, -7.0, -23.2, 1.9, 63.], [T['m3'] + .25, -9.6, -49.4, 21.8, -6.6, -22.6, 2.2, 59.], [T['pull'] - .15, -5.6, -52., 21.4, -1.6, -6., 7.6, 35.5], [T['pull'] + .5, -4.9, -51., 21.6, -1.2, -4., 7.6, 35.5], [T['gone'] + .2, -3.4, -46., 22., -.6, 6., 8.6, 36.], [T['B'] + .1, -1.6, -40., 21.6, 0., 10., 9.0, 38.5]]
        foc = [[0, PX, PY + 1, .8], [T['m3'] + .35, PX, PY + 1, .8], [T['pull'] - .35, 0, 12.5, 9.]]; f = .10; roll = [[0, 2.2], [T['m3'], 1.4], [T['pull'], -1.6], [T['B'], -2.]]; jolt = [[T['m1'], .12], [T['m2'], .12], [T['m3'], .12], [T['pull'] + .28, .42]]
    if CUT == 'B': K = [[T['B'] - .1, 8.2, -26.4, 22.4, 3.1, 12.2, 9.0, 40.], [T['c2'], 5.6, -25.2, 21.2, 2.8, 12.2, 9.0, 40.5], [T['C'] + .1, .4, -25.2, 20.6, 1.5, 12.2, 9.4, 40.]]; roll = [[T['B'], -2.8], [T['C'], .8]]; jolt = [[T[c], .14] for c in ('c1', 'c2', 'c3')]; sway, tilt = .08, .2
    if CUT == 'C': K = [[T['C'] - .1, -12.5, -28.5, 14.2, .4, 5.5, 9.0, 30.5], [T['C'] + 1.3, -9.4, -28.2, 14.0, .8, 1.5, 7.6, 31.5], [T['D'] + .1, -6.4, -25.6, 11.6, 1.2, -3.0, 5.2, 35.]]; foc = [[T['C'], 0, 9.5, 7.6], [T['C'] + .5, .5, 6., 5.6], [T['C'] + 1.5, .9, -7.8, 2.6], [T['D'], 1.0, -10.6, 2.0]]; f = .085; roll = [[T['C'], 2.2], [T['D'], 3.4]]; jolt = [[T['C'] + .12, .3]]
    if CUT == 'D': K = [[T['D'] - .1, -6.4, -21.4, 17.8, -2.6, 12.0, 8.9, 40.], [T['press'] - .3, -4.2, -19.4, 16.6, -2.2, 11.9, 8.6, 40.], [T['E'] + .1, -3.8, -18.6, 16.1, -2.1, 11.9, 8.4, 40.]]; foc = [[0, -.8, 11.9, 8.]]; roll = [[T['D'], 1.8], [T['E'], .6]]; jolt = [[T['press'], .2]]; sway, tilt = .08, .2
    if CUT == 'E':
        tel(); K = [[T['E'] - .1, -9.2, -50.6, 21., -6.9, -23.0, 1.5, 64.], [T['ring'] + 1.1, -8.6, -49.6, 20.6, -6.5, -22.6, 1.7, 61.], [T['logo'] + .4, -4.6, -54., 19.5, -.6, -9., 8.5, 35.2], [END, -2.4, -53.2, 18.6, -.3, -9., 8.6, 35.8]]; foc = [[T['E'], PX, PY - .6, .8], [T['ring'] + 1.1, PX, PY - .6, .8], [T['logo'], 4., -19., 1.6]]; f = .10; roll = [[T['E'], 2.], [T['logo'], -1.5], [END, -2.]]; jolt = [[T['ring'], .16]]
    hand(K, END, blur=.14, sway=sway, tilt=tilt, jolt=jolt, fstop=f, focus=foc, shutter=.5, roll=roll, seed=ord(CUT))
if __name__ == '__main__': run(build, END, samples=48, bounces=4)
