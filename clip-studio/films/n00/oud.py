"""n00 oud: an incense shop is open on a tablet in a dark majlis at night. Two passes from one camera: --world (the burner that stands inside the page), then the room. Smoke is drawn over them by smoke.py.
Centimetres; the table is z = 0, the tablet's foot at y = 0."""
import sys
import lib_path
from lib_path import *
arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
WORLD = '--world' in sys.argv; TW, TH = 21., 28.; SC = TW / 834; LEAN = 12.
CAM = [[0, -5.5, -58, 21., .3, 0, 20.2, 37]]; WCAM = [[0, 0, -40, 17., 0, 0, 14.6, 41.]]
def cam(): return camera(WCAM if WORLD else CAM, 1, fstop=None if WORLD else .019, focus=[[0, 0, 2.6, 15]], shutter=0)

def burner(loc, s=1., name='mb'):
    """The incense burner of the region: a square foot, a waist, a cup that opens; dark wood dressed in brass, embers in the cup."""
    r = empty(name, loc); r.scale = (s,) * 3; r.rotation_euler[2] = rad(28); wd = surf(name + '-wood', 'smoked_walnut_veneer', .09, tint='#a5673c', gamma=1.1, bump=.5, dist=.03, coat=.4, coat_rough=.2); br = mat(name + '-brass', '#c8893a', rough=.26, metal=1.0)
    q = lambda nm, prof, m, seg=4: (lambda o: (setattr(o, 'rotation_euler', (0, 0, rad(45))), shade(o, 20), o)[2])(lathe(nm, prof, m, seg, parent=r))
    K = 2 ** .5
    q(name + '-foot', [(0, 0), (3.6 * K, 0), (3.6 * K, .8), (3.3 * K, 1.0), (2.9 * K, 4.6), (1.75 * K, 6.6), (1.75 * K, 7.4), (0, 7.4)], wd); q(name + '-cup', [(0, 7.3), (1.8 * K, 7.3), (2.1 * K, 8.2), (3.3 * K, 11.4), (3.45 * K, 11.6), (3.45 * K, 12.4), (3.1 * K, 12.4), (2.7 * K, 11.0), (0, 10.6)], wd)
    for z0, z1, w0, w1 in ((0., .55, 3.68, 3.68), (4.4, 4.9, 3.0, 2.86), (6.75, 7.3, 1.86, 1.86), (11.5, 12.5, 3.55, 3.55)): q(f'{name}-b{z0}', [(w0 * K - .2, z0), (w0 * K, z0), (w1 * K, z1), (w1 * K - .2, z1)], br)
    for i in range(4):
        a = rad(90 * i); c, s_ = math.cos(a), math.sin(a)
        o = lathe(f'{name}-sp{i}', [(0, 0), (.34, 0), (.42, .5), (.2, .9), (.34, 1.3), (.1, 2.0), (0, 2.3)], br, 24, parent=r); x, y = 3.25, 3.25; o.location = (x * c - y * s_, x * s_ + y * c, 12.4)
        for j in range(5):
            for k in range(3): u = (j - 2) * .95 * (1 - k * .08); z = 1.7 + k * .95; d = 3.42 - (z - 1.) * .11; n = add(f'{name}-n{i}{j}{k}', NAIL['me']); n.parent = r; n.location = (d * c - u * s_, d * s_ + u * c, z)
        for j in range(3): u = (j - 1) * 1.2; z = 10.; d = 2.88; n = add(f'{name}-m{i}{j}', NAIL['me']); n.parent = r; n.location = (d * c - u * s_, d * s_ + u * c, z)
    rnd = np.random.default_rng(5); em = D.materials.new(name + '-coal'); em.use_nodes = True; nt = NT(em.node_tree); b = bsdf(em); P = nt.n('TexCoord').outputs['Object']; n1 = nt.n('TexNoise', Vector=P, Scale=2.1, Detail=6., Roughness=.7).outputs[0]; k = nt.n('MapRange', Value=n1, From__Min=.44, From__Max=.60).outputs[0]
    b.inputs['Base Color'].default_value = lin('#2a2522'); b.inputs['Roughness'].default_value = .95; nt.link(nt.mix(k, lin('#ff2a06'), lin('#ffa63a')), b.inputs['Emission Color']); nt.link(nt.math('MULTIPLY', k, 26.), b.inputs['Emission Strength']); bp = nt.n('Bump', Height=n1, Strength=1., Distance=.3); nt.link(bp.outputs[0], b.inputs['Normal'])
    for i in range(11): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.85); [setattr(v, 'co', v.co * (1 + .28 * float(rnd.normal()) * .35)) for v in bm.verts]; me = D.meshes.new('coal'); bm.to_mesh(me); bm.free(); o = add(f'{name}-c{i}', me, [em]); o.parent = r; o.location = (rnd.uniform(-1.7, 1.7), rnd.uniform(-1.7, 1.7), 11.2 + .45 * (i > 6)); o.scale = (1, rnd.uniform(.7, 1), rnd.uniform(.55, .8)); o.rotation_euler = rnd.uniform(0, 3, 3)
    for i in range(3): bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=3, use_grid_fill=True); [setattr(v, 'co', v.co * (1 + .1 * float(rnd.normal()))) for v in bm.verts]; me = D.meshes.new('chip'); bm.to_mesh(me); bm.free(); o = add(f'{name}-w{i}', me, [mat('chip', '#2b160b', rough=.8)]); o.parent = r; o.location = (-.7 + i * .75, -.5 + .3 * i, 12.15); o.scale = (1.5, .55, .4); o.rotation_euler = (rnd.uniform(-.2, .2), rnd.uniform(-.3, .3), rnd.uniform(0, 3))
    return r
NAIL = {}
def nail(): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.26); me = D.meshes.new('nail'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat('nail', '#e0a24c', rough=.2, metal=1.0)); NAIL['me'] = me

def world_():
    nail(); wd = D.worlds.new('w'); bpy.context.scene.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = lin('#2a1420'); wd.node_tree.nodes['Background'].inputs[1].default_value = .25
    m = surf('fl', 'smoked_walnut_veneer', .03, tint='#8a4c2c', gamma=1.3, coat=.8, coat_rough=.08); add('fl', mesh_('fl', [(-90, -60, 0), (90, -60, 0), (90, 90, 0), (-90, 90, 0)], [(0, 1, 2, 3)]), [m]); w = mat('bk', '#2a0f12', rough=.9); add('bk', mesh_('bk', [(-160, 70, -20), (160, 70, -20), (160, 70, 140), (-160, 70, 140)], [(0, 1, 2, 3)]), [w])
    burner((0, 4, 3.2), 1.22); area('k', (-26, -16, 34), (12, 20), 11000, look=(0, 8, 7), color='#ffb478'); area('r', (30, 34, 30), (10, 26), 12000, look=(0, 8, 8), color='#ff8a4a'); area('bkl', (0, 40, 6), (40, 8), 16000, look=(0, 70, 26), color='#d2541f', glossy=False); panel('p1', (-22, -4, 14), (6, 30), 2.2, look=(0, 8, 8), color='#ffd8a8'); panel('p2', (22, -10, 14), (4, 30), 1.4, look=(0, 8, 8), color='#ffd8a8'); area('ember', (0, 8, 14.), (3, 3), 700, look=(0, 8, 0), color='#ff5a1c', glossy=False); cam()
def mesh_(name, v, f): me = D.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); return me

def lattice(name, W_, H_, cell, m, loc, depth=1.6):
    """A carved screen of eight-pointed stars."""
    loops = [[(-W_ / 2, -H_ / 2), (W_ / 2, -H_ / 2), (W_ / 2, H_ / 2), (-W_ / 2, H_ / 2)]]; R = cell * .47; r_ = R * .765
    for i in range(int(W_ / cell)):
        for j in range(int(H_ / cell)):
            cx, cy = -W_ / 2 + cell * (i + .5), -H_ / 2 + cell * (j + .5); loops.append([(cx + (R if k % 2 == 0 else r_) * math.cos(k * math.pi / 8), cy + (R if k % 2 == 0 else r_) * math.sin(k * math.pi / 8)) for k in range(16)])
    o = add(name, curve_mesh(name, loops, depth, .12), [m]); o.rotation_euler = (rad(90), 0, 0); o.location = loc; return shade(o, 30)

def room():
    nail(); wd = D.worlds.new('w'); bpy.context.scene.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = lin('#1a1830'); wd.node_tree.nodes['Background'].inputs[1].default_value = .30
    m = surf('tb', 'smoked_walnut_veneer', .024, tint='#9a6a4a', gamma=1.25, rough_mul=.6, bump=.4, dist=.03, coat=.6, coat_rough=.12); add('tb', mesh_('tb', [(-80, -70, 0), (80, -70, 0), (80, 34, 0), (-80, 34, 0)], [(0, 1, 2, 3)]), [m])
    lt = mat('lat', '#2c1a12', rough=.55); lattice('lat', 200, 130, 8.6, lt, (0, 62, 46)); w = mat('night', '#0c1230', rough=1., emit='#26305c', emit_power=.20); add('night', mesh_('night', [(-300, 170, -80), (300, 170, -80), (300, 170, 220), (-300, 170, 220)], [(0, 1, 2, 3)]), [w])
    # the tablet: a thin dark slab leaning on its stand; the page is a hole with the burner behind it
    T = empty('tab', (0, 0, .4)); T.rotation_euler = (rad(-LEAN), 0, 0); up = lambda o: (setattr(o, 'rotation_euler', (rad(90), 0, 0)), setattr(o, 'parent', T), o)[2]
    b = slab('t-b', TW + 1.7, TH + 1.7, .62, 1.6, .16, mat('t-al', '#4a3f3a', rough=.3, metal=1.0)); up(b).location = (0, .36, TH / 2 + .85); g = slab('t-g', TW + 1.4, TH + 1.4, .05, 1.45, .01, mat('t-gl', '#030203', rough=.05, coat=1.)); up(g).location = (0, .02, TH / 2 + .85)
    s = add('t-s', curve_mesh('t-s', [rrect(TW, TH, .8, 12)], .02, 0)); uv_plane(s, TW, TH); up(s).location = (0, -.03, TH / 2 + .85); m = D.materials.new('hole'); m.use_nodes = True; nt = NT(m.node_tree); nt.nt.nodes.remove(bsdf(m))
    a = nt.n('TexImage', _image=D.images.load(os.path.abspath(arg('--plate'))), _extension='EXTEND', _interpolation='Cubic'); ui = nt.n('TexImage', _image=D.images.load(ART + 'oud.png'), _extension='EXTEND', _interpolation='Cubic'); ui.image.alpha_mode = 'CHANNEL_PACKED'; c = nt.mix(ui.outputs[1], a.outputs[0], ui.outputs[0]); e = nt.n('Emission', Color=c, Strength=1.1); gl = nt.n('BsdfGlossy', Color=(1, 1, 1, 1), Roughness=.03); fr = nt.n('Fresnel', IOR=1.2); mx = nt.n('MixShader', Fac=fr.outputs[0]); nt.link(e.outputs[0], mx.inputs[1]); nt.link(gl.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface']); s.data.materials.append(m)
    # things of the majlis: brass, a lantern far behind
    scan('brass_vase_03', height=17., loc=(19.5, 13, 0), rot=20); scan('brass_pot_01', height=15., loc=(-20, 16, 0), rot=200); scan('brass_diya_lantern', height=9., loc=(14.5, -13, 0), rot=-30)
    area('page', (0, -1.2, 15.), (19, 26), 1500, look=(0, -30, 2), color='#ff9a52', glossy=False); area('moon', (-46, 44, 70), (26, 26), 120000, look=(0, 0, 0), color='#6f8cff', glossy=False); area('lamp', (44, 26, 52), (9, 9), 26000, look=(6, 4, 4), color='#ffa657'); area('face', (-34, -50, 44), (16, 22), 14000, look=(-10, 8, 6), color='#ffb87a')
    rnd = np.random.default_rng(8)      # lamps far behind: small and strong, the lens turns them into discs
    for i, (x, y, z, r_, k) in enumerate([(-25, 56, 55, .62, 70), (25, 57, 60, .75, 70), (33, 50, 44, .42, 60), (-33, 50, 38, .5, 50), (17, 57, 68, .3, 50), (-14, 57, 66, .34, 46), (38, 54, 66, .4, 50)]): o = add(f'lan{i}', (lambda me, bm: (bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r_), bm.to_mesh(me), bm.free(), me)[3])(D.meshes.new('l'), bmesh.new()), [mat(f'lan{i}', '#000000', rough=1., emit='#ff9440', emit_power=k)]); o.location = (x, y, z); o.visible_diffuse = False
    cam()

if __name__ == '__main__': run(world_ if WORLD else room, 1, samples=24, bounces=5, exposure=0.)
