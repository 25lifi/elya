"""m25 room: a laptop on a walnut desk at night, open on the cake shop's page; the page is the brightest thing in the room. Centimetres, z up, the camera looks along +y, held by hand.
.venv3d/bin/python room.py --out media/room --width 1080 --list 0 --page pour|open --cam wide|near"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import lib; from lib import *; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import real; real.PH = '/home/user/clip-studio/films/ph'; from real import surf
import bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); UI = HERE + '/media/ui/'; arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
W = 32.; PAGE = arg('--page', 'pour'); CAM = arg('--cam', 'wide'); OPEN = 104.
def build():
    bpy.context.scene.world = None; world('#1b1420', .05); desk(); lap(); things(); back_()
    if CAM == 'real': real_cake()
    light(); shot()
def desk():
    m = surf('desk', 'american_walnut_veneer', scale=1 / 60., tint='#c4a48c', gamma=1.05, rough_mul=.8, bump=.5, dist=.05, coat=.25, coat_rough=.22); rbox('desk', (190, 84, 3.2), .25, 4, m, (0, 14, -1.6))
def lap():
    r = laptop('lap', W, UI + PAGE + '.png', metal='#4a4644'); H, T = r['h'], r['t']; D.objects['lap-lid'].rotation_euler = (rad(-OPEN), 0, 0); r.rotation_euler = (0, 0, rad(float(arg('--yaw', 9))))
    m = D.materials.new('legend'); m.use_nodes = True; nt = NT(m.node_tree); nt.nt.nodes.clear(); t = image(UI + 'keys.png', nt, nt.n('UVMap').outputs[0], cs='Non-Color'); em = nt.n('Emission', Color=lin('#ffe9d0'), Strength=.55); tr = nt.n('BsdfTransparent'); mx = nt.n('MixShader', Fac=t.outputs[0]); nt.link(tr.outputs[0], mx.inputs[1]); nt.link(em.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], nt.n('OutputMaterial').inputs[0]); m.cycles.emission_sampling = 'NONE'
    w, h = W * .87, H * .47; me = D.meshes.new('legend'); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); o = add('legend', me, [m], r); uv_plane(o, w, h); o.location = (0, H * .17, T * 1.18); o.visible_shadow = False
def things():
    cl = mat('cup', '#d9cdbd', rough=.32, coat=.4, coat_rough=.15, bump=[1.4, .25]); prof = [(0, .3), (2.2, .3), (2.5, 0), (2.9, .1), (3.6, 1.6), (4.0, 4.2), (4.1, 6.6), (4.02, 6.75), (3.9, 6.6), (3.8, 4.2), (3.3, 1.7), (0, .9)]; c = lathe('cup', prof, cl, 96, (-21.5, 13, 0)); cf = cyl('coffee', 3.82, .1, mat('coffee', '#2a1006', rough=.08, coat=1.), (-21.5, 13, 5.7)); tube('ear', [(-25.4, 13.2, 5.4), (-27.4, 13.6, 5.2), (-28., 13.7, 3.8), (-27., 13.5, 2.4), (-25.0, 13.1, 2.1)], .42, cl)
    from cake import nut_mat; nm = nut_mat(); u = np.linspace(0, 1, 50); pr = [(.62 * math.sin(math.pi * k) ** .62 * (1 - .22 * k), 1.22 * k) for k in u]
    for i, (x, y, a, b, t) in enumerate([(19.2, -5.5, 78, 20, 30), (20.9, -7.2, -82, 40, 150), (18.4, -9.4, 85, -30, 260), (-19.6, -8.6, 80, 10, 80)]): o = lathe(f'n{i}', pr, nm, 64, (x, y, .58)); o.rotation_euler = (rad(a), rad(b), rad(t)); o.scale = (1.15,) * 3
def real_cake():
    """The same cake, no longer in the page: on a plate in front of the laptop."""
    import cake as C; M = C.mats(); top, *_ = C.cake(M, 0., 1.); top.location = (1.6, -17.5, 1.15); top.rotation_euler = (0, 0, rad(20)); pl = mat('plate', '#e9dfd0', rough=.24, coat=.5, coat_rough=.12, bump=[1.1, .2]); lathe('plate', [(0, .55), (4.5, .55), (4.8, .60), (5.7, .95), (5.95, 1.08), (6.0, 1.0), (5.8, .8), (4.9, .3), (4.0, 0), (0, 0)], pl, 128, (1.6, -17.5, .0)); top.location.z = .56
    st = mat('steel', '#c9b8a4', rough=.18, metal=1.); f = slab('fork', 1.5, 3.2, .12, .3, .04, st, loc=(12.2, -13.5, .16)); f.rotation_euler = (0, 0, rad(-24)); h = slab('forkh', .55, 11., .16, .22, .05, st, loc=(9.35, -20., .16)); h.rotation_euler = (0, 0, rad(-24))
def back_():
    m = mat('wall', '#3a2620', rough=.9, spec=.2, bump=[.5, .4]); add('wall', D.meshes.new('wall'), [m]).data.from_pydata([(-260, 150, -60), (260, 150, -60), (260, 150, 200), (-260, 150, 200)], [], [(0, 1, 2, 3)])
    g = np.random.default_rng(4)      # small warm lamps far behind, out of focus
    for i in range(26): x, z, s = g.uniform(-60, 60), 34 + g.uniform(-16, 34), g.uniform(.5, 1.3); e = mat(f'b{i}', '#000000', emit=['#ffb35c', '#ff8a3c', '#ffd9a0'][i % 3], emit_power=float(g.uniform(5, 16))); bpy.ops.mesh.primitive_uv_sphere_add(radius=s, location=(x, 135, z), segments=20, ring_count=10); q = bpy.context.object; q.data.materials.append(e)
def light():
    area('lamp', (-62, 40, 58), (16, 16), 120000, (-4, 0, 0), '#ffb06a', glossy=True); area('wallw', (40, 128, 70), (50, 6), 60000, (30, 150, 20), '#ff9a52', glossy=False); area('soft', (-34, -52, 44), (34, 22), 30000 if CAM == 'real' else 9000, (2, -14, 2), '#ffd2a2', glossy=CAM == 'real')
    if CAM == 'real': area('edge', (30, -8, 26), (6, 14), 9000, (3, -17, 3), '#ffb066', glossy=True)
def shot():
    if '--play' in sys.argv: return play()
    k = dict(wide=[0, 13.5, -31., 29., .6, 10.2, 7.4, 36.], near=[0, 8., -29., 24.5, -.6, 12., 9.0, 36.5], real=[0, -3.5, -53., 18.5, 1.0, -8., 7.6, 39.5])[CAM]; camera([k], .1, fstop=float(arg('--f', .11 if CAM == 'real' else .06)), focus=[[0, 1.6, -20.5, 3.5]] if CAM == 'real' else [[0, 0, 13.5, 10.]], shutter=0, roll=[[0, float(arg('--roll', -2.5))]])
def play():
    from real import hand; from film_t import T
    for m in D.materials:
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and n.image.filepath.endswith(PAGE + '.png'): q = n
    im = D.images.load(HERE + '/media/pagef/s0002.jpg'); im.source = 'SEQUENCE'; q.image = im; u = q.image_user; u.frame_duration = 456; u.frame_start = 1; u.frame_offset = 0; u.use_auto_refresh = True
    K = [[0, -13., -39., 25., -.4, 9., 7.8, 34.], [T['curt'], -9., -37., 25.5, -.2, 9.6, 7.8, 34.5], [T['clear'] + .1, 12.5, -31., 28.5, .6, 10.2, 7.6, 36.], [T['open'] - .1, 11.0, -29.2, 27.6, .5, 10.4, 7.8, 36.5], [T['opened'], 6.5, -28.2, 24.2, -.4, 12., 9.0, 37.], [7.6, 4.0, -27.4, 23.4, -.4, 12., 9.1, 37.5]]
    hand(K, 7.6, blur=.14, sway=.10, tilt=.22, jolt=[[T['land'], .25], [T['opened'] - .35, .35]], fstop=.06, focus=[[0, 0, 13.5, 10.]], shutter=.5, roll=[[0, -1.5], [T['curt'], -1.8], [T['clear'] + .1, -2.5], [T['opened'], -1.6]])
if __name__ == '__main__': run(build, 7.6 if '--play' in sys.argv else .1, samples=48, bounces=4)
