"""n00 sea: a chalet's booking page is open on a laptop in a dark office; its sea comes out over the keyboard and runs across the desk. Centimetres; the desk is z = 0.
Two passes from one camera: --world (the sea and its sky, no room), then the room, whose screen shows the first picture as if it were a hole in the wall.
.venv3d/bin/python sea.py --world --out media/sw --width 540 --list 0 --noblur ; .venv3d/bin/python sea.py --water media/w0.62.npz --plate media/sw/f00000.png --out media/sr --width 540 --list 0 --noblur"""
import os, sys, math, random
import lib_path
from lib_path import *
arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
W, H, T = 34., 22.44, .80; LEVEL = 2.05; WORLD = '--world' in sys.argv
CAM = [[0, -5.5, -68, 27.5, .2, -9.5, 3.6, 38]]; WCAM = [[0, 0, -45, 12.6, 0, 10, 12.6, 58.8]]

def cam(): return camera(WCAM if WORLD else CAM, 1, fstop=None if WORLD else .11, focus=[[0, 0, -6, 4]], shutter=0)

def world_():
    w = place('ivy_beach_sunrise_4k.hdr', float(arg('--sky', .34)), turn=float(arg('--turn', 212)), sat=1.35); bpy.context.scene.render.film_transparent = False
    me = D.meshes.new('ocean'); o = add('ocean', me, []); md = o.modifiers.new('o', 'OCEAN'); md.geometry_mode = 'GENERATE'; md.resolution = 14; md.spatial_size = 70; md.size = 1.; md.repeat_x = 7; md.repeat_y = 9; md.wave_scale = 1.1; md.choppiness = 1.15; md.wind_velocity = 5.5; md.wave_scale_min = .01; md.wave_alignment = .55; md.wave_direction = rad(250); md.random_seed = 3; md.time = float(arg('--time', 2.4)); md.use_normals = True; md.use_foam = True; md.foam_layer_name = 'foam'; md.foam_coverage = .12
    o.location = (-245, 11, LEVEL - .35); shade(o, 180)
    far = add('far', mesh_('far', [(-9000, 600, 0), (9000, 600, 0), (9000, 9000, 0), (-9000, 9000, 0)], [(0, 1, 2, 3)]), []); far.location.z = LEVEL - .5
    m = mat('water', '#04242c', rough=.05, spec=.5, ior=1.33); nt = NT(m.node_tree); b = bsdf(m); P = nt.n('NewGeometry').outputs['Position']; n1 = nt.n('TexNoise', Vector=P, Scale=.9, Detail=5., Roughness=.6); bp = nt.n('Bump', Height=n1.outputs[0], Strength=.35, Distance=.25); nt.link(bp.outputs[0], b.inputs['Normal'])
    z = nt.n('SeparateXYZ', Vector=P).outputs[2]; crest = nt.n('MapRange', Value=z, From__Min=LEVEL + .2, From__Max=LEVEL + 2.2).outputs[0]; nt.link(nt.mix(crest, lin('#03202a'), lin('#1f7d7a')), b.inputs['Base Color'])
    fo = nt.n('Attribute', _attribute_name='foam').outputs['Fac']; v = nt.n('TexNoise', Vector=P, Scale=2.2, Detail=6., Roughness=.7).outputs[0]; k = nt.n('MapRange', Value=nt.math('MULTIPLY', fo, v), From__Min=.16, From__Max=.42).outputs[0]; wh = mat('foam', '#f4f2ee', rough=.7).node_tree
    d = nt.n('BsdfDiffuse', Color=lin('#f6f1ea')); mx = nt.n('MixShader', Fac=k); nt.link(b.outputs[0], mx.inputs[1]); nt.link(d.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface']); o.data.materials.append(m); far.data.materials.append(m)
    cam(); D.cameras['cam'].clip_end = 20000

def mesh_(name, v, f): me = D.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); return me

def flood():
    d = np.load(arg('--water')); h, f, b, x, y, u, v = [d[k] for k in ('h', 'f', 'b', 'x', 'y', 'u', 'v')]; from scipy.ndimage import gaussian_filter, zoom
    br = fbm(np.meshgrid(x, y)[0] * .22, np.meshgrid(x, y)[1] * .22, 4, 11) - .5; rim = np.exp(-((h - .03) / .025) ** 2) * (h > .004) * np.clip(np.hypot(u, v) / 30, 0, 1); f = np.maximum(np.clip(f, 0, 1.12) * np.clip(.80 + 1.1 * br, .15, 1.05), gaussian_filter(rim, .7) * (.95 + 1.8 * br))      # the running edge pushes a line of foam
    K = 3; h, f, b, u, v = [zoom(gaussian_filter(a, 1.1) if a is not b else a, K, order=1) for a in (h, f, b, u, v)]; x, y = zoom(x, K, order=1), zoom(y, K, order=1); X, Y = np.meshgrid(x, y); h = gaussian_filter(h, 1.6); sp = np.hypot(u, v)
    lace = fbm(X * .9, Y * .9, 5, 3) - .5; rip = fbm(X * 1.1 + 3, Y * .55, 4, 8) - .5; wet = sstep(.02, .30, h); z = b + h + wet * (.17 * rip * np.clip(sp / 40, .3, 1.6) + .07 * np.clip(f, 0, 1.2) * (1 + lace)); z = np.where(h > .012, z + .04, b - .08)
    ny, nx = X.shape; ok = h > .012; I = np.arange(ny * nx).reshape(ny, nx); q = ok[:-1, :-1] | ok[1:, :-1] | ok[:-1, 1:] | ok[1:, 1:]; F = np.stack([I[:-1, :-1][q], I[:-1, 1:][q], I[1:, 1:][q], I[1:, :-1][q]], 1)
    me = D.meshes.new('flood'); me.vertices.add(ny * nx); me.vertices.foreach_set('co', np.stack([X, Y, z], -1).astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype('i4')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * len(F))
    for n, a in (('foam', f), ('deep', h)): at = me.attributes.new(n, 'FLOAT', 'POINT'); at.data.foreach_set('value', a.astype('f4').ravel())
    m = D.materials.new('sea'); m.use_nodes = True; nt = NT(m.node_tree); w = bsdf(m); w.inputs['Transmission Weight'].default_value = 1; w.inputs['Roughness'].default_value = 0.; w.inputs['IOR'].default_value = 1.33; g = lambda n: nt.n('Attribute', _attribute_name=n).outputs['Fac']; P = nt.n('NewGeometry').outputs['Position']
    nt.link(nt.mix(nt.n('MapRange', Value=g('deep'), From__Max=3.).outputs[0], lin('#f2ffff'), lin('#8fded8')), w.inputs['Base Color']); n1 = nt.n('TexNoise', Vector=P, Scale=1.3, Detail=5., Roughness=.62, Distortion=.6); bp = nt.n('Bump', Height=n1.outputs[0], Strength=.30, Distance=.10); nt.link(bp.outputs[0], w.inputs['Normal'])
    # foam: a lace of bubbles; the denser it is, the smaller the holes
    wob = nt.n('VectorMath', _operation='ADD'); nt.link(P, wob.inputs[0]); nn = nt.n('TexNoise', Vector=P, Scale=.34, Detail=1., Roughness=.4); sc = nt.n('VectorMath', _operation='SCALE', Scale=3.4); nt.link(nn.outputs[1], sc.inputs[0]); nt.link(sc.outputs[0], wob.inputs[1])
    e1 = nt.n('TexVoronoi', _feature='DISTANCE_TO_EDGE', Vector=wob.outputs[0], Scale=.62).outputs['Distance']; e2 = nt.n('TexVoronoi', _feature='DISTANCE_TO_EDGE', Vector=wob.outputs[0], Scale=1.9).outputs['Distance']; e3 = nt.n('TexNoise', Vector=P, Scale=9., Detail=5., Roughness=.65).outputs[0]
    hole = nt.math('ADD', nt.math('MULTIPLY', e1, 1.05), nt.math('ADD', nt.math('MULTIPLY', e2, .85), nt.math('MULTIPLY', e3, .42))); k = nt.n('MapRange', Value=nt.math('SUBTRACT', nt.math('MULTIPLY', g('foam'), .78), hole), From__Min=-.10, From__Max=.34).outputs[0]
    fo = nt.n('BsdfDiffuse', Color=lin('#fbf6ef')); tl = nt.n('BsdfTranslucent', Color=lin('#ffe9d8')); fm = nt.n('MixShader', Fac=.3); nt.link(fo.outputs[0], fm.inputs[1]); nt.link(tl.outputs[0], fm.inputs[2]); fb = nt.n('Bump', Height=nt.math('ADD', nt.math('MULTIPLY', e3, .35), k), Strength=.45, Distance=.10); nt.link(fb.outputs[0], fo.inputs['Normal'])
    tb = nt.n('BsdfDiffuse', Color=lin('#5fb9b6')); w2 = nt.n('MixShader', Fac=nt.n('MapRange', Value=g('deep'), From__Min=.5, From__Max=3.6, To__Max=.15).outputs[0]); nt.link(w.outputs[0], w2.inputs[1]); nt.link(tb.outputs[0], w2.inputs[2]); mx = nt.n('MixShader', Fac=k); lp = nt.n('LightPath'); tr = nt.n('BsdfTransparent', Color=lin('#cfeeee')); sh = nt.n('MixShader', Fac=nt.math('MULTIPLY', lp.outputs['Is Shadow Ray'], nt.math('SUBTRACT', 1., k))); nt.link(w2.outputs[0], mx.inputs[1]); nt.link(fm.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], sh.inputs[1]); nt.link(tr.outputs[0], sh.inputs[2]); nt.link(sh.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
    add('flood', me, [m])
    # drops thrown up at the sill, at the front of the base and at the running edge
    rnd = np.random.default_rng(6); wd = mat('drop', '#ffffff', rough=0., trans=1., ior=1.33); ico = D.meshes.new('ico'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.); bm.to_mesh(ico); bm.free(); ico.polygons.foreach_set('use_smooth', [True] * len(ico.polygons)); ico.materials.append(wd)
    for i in range(230):
        s = i % 3; px_ = rnd.uniform(-16, 16); py = (rnd.normal(9.6, 1.2), rnd.normal(-12.2, 1.3), rnd.normal(-15, 5))[s]; hz = (rnd.exponential(2.6) + 2.6, rnd.exponential(1.7) + 1.2, rnd.exponential(1.4) + .8)[s]; r = min(.30, .045 + rnd.exponential(.055)); o = add(f'd{i}', ico); o.location = (px_ * 1.05, py - .8 * hz * (s == 0), hz); o.scale = (r, r, r * rnd.uniform(1, 1.7)); o.rotation_euler = (rnd.uniform(-.8, .8), rnd.uniform(-.5, .5), 0)

def room():
    m = surf('desk', 'american_walnut_veneer', .02, tint='#d9b48c', gamma=1.15, rough_mul=.7, bump=.4, dist=.03, coat=.2, coat_rough=.2); add('desk', mesh_('desk', [(-120, -90, 0), (120, -90, 0), (120, 52, 0), (-120, 52, 0)], [(0, 1, 2, 3)]), [m])
    w = surf('wall', 'beige_wall_001', .006, tint='#4f4a68', gamma=1.5, bump=.5, dist=.3); add('wall', mesh_('wall', [(-300, 96, -80), (300, 96, -80), (300, 96, 220), (-300, 96, 220)], [(0, 1, 2, 3)]), [w])
    L = laptop('lap', W, metal='#8a8078'); bsdf(D.materials['lap-key']).inputs['Base Color'].default_value = lin('#75727c'); L.location = (0, 0, 0); lid = D.objects['lap-lid']; lid.rotation_euler = (rad(-107), 0, 0); s = D.objects['lap-scr']; s.data.materials.clear()
    m = D.materials.new('hole'); m.use_nodes = True; nt = NT(m.node_tree); nt.nt.nodes.remove(bsdf(m)); im = D.images.load(os.path.abspath(arg('--plate'))); a = nt.n('TexImage', _image=im, _extension='EXTEND', _interpolation='Cubic'); ui = nt.n('TexImage', _image=D.images.load(ART + 'sea.png'), _extension='EXTEND', _interpolation='Cubic'); ui.image.alpha_mode = 'CHANNEL_PACKED'
    c = nt.mix(ui.outputs[1], a.outputs[0], ui.outputs[0]); e = nt.n('Emission', Color=c, Strength=1.0); gl = nt.n('BsdfGlossy', Color=(1, 1, 1, 1), Roughness=.04); fr = nt.n('Fresnel', IOR=1.25); mx = nt.n('MixShader', Fac=fr.outputs[0]); nt.link(e.outputs[0], mx.inputs[1]); nt.link(gl.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface']); s.data.materials.append(m)
    scan('round_spectacles', width=13., loc=(14.5, -27, .1), rot=24); scan('potted_plant_04', height=30., loc=(-33, 27, 0), rot=30); scan('lambis_shell', width=6.2, loc=(-10.5, -33, .05), rot=130); scan('binder_notebook', width=30, loc=(30, 16, .0), rot=-62) if os.path.isdir(real.PH + '/binder_notebook') else None
    # light: the sun goes down outside the room's window as well; the page adds its own glow
    sun((-.86, -.20, .36), 15., '#ffbf85', size=1.6); area('sky', (-95, -20, 85), (90, 90), 150000, look=(0, 0, 0), color='#c9d6ff', glossy=False); area('page', (0, 9.4, 12.), (31, 17), 900, look=(0, -20, 5), color='#ffc09a', glossy=False)
    panel('west', (10, 94, 58), (110, 60), 26, look=(0, -20, 40), color='#ffb98e', fall=.9); panel('soft', (-90, 30, 60), (70, 60), 1.6, look=(0, -20, 0), color='#dfe6ff', fall=.6); wd = D.worlds.new('w'); bpy.context.scene.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = lin('#c4b7c9'); wd.node_tree.nodes['Background'].inputs[1].default_value = .5
    if arg('--crop'): r = bpy.context.scene.render; r.use_border = True; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = [float(v) for v in arg('--crop').split(',')]      # only one part again
    flood(); cam()

if __name__ == '__main__': run(world_ if WORLD else room, 1, samples=24, bounces=6, exposure=0.)
