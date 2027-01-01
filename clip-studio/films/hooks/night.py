"""The dark room with the laptop, shared by the three openings. Centimetres, z up, the front of the laptop looks towards -y."""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import lib; from lib import *; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import real; real.PH = '/home/user/clip-studio/films/ph'; from real import surf, scan, hand
import bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); UI = HERE + '/media/ui/'; arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
W = 32.; OPEN = 104.
def desk(tint='#a08d86', front=-28.): m = surf('desk', 'smoked_walnut_veneer', scale=1 / 60., tint=tint, gamma=1.05, rough_mul=.8, bump=.5, dist=.05, coat=.3, coat_rough=.2); return rbox('desk', (190, 56 - front, 3.2), .25, 4, m, (0, (56 + front) / 2, -1.6))
def lap(seq=None, still=None, angle=None, turn=7, metal='#45434a', F=400):
    """seq: a folder of sNNNN.jpg (two numbers a picture), or one still page; angle: the lid's opening for every frame."""
    first = still or os.path.join(seq, sorted(f for f in os.listdir(seq) if f.endswith('.jpg'))[0]); r = laptop('lap', W, first, metal=metal); H, T_ = r['h'], r['t']; lid = D.objects['lap-lid']; r.rotation_euler = (0, 0, rad(turn)); lid.rotation_euler = (rad(-OPEN), 0, 0)
    if angle is not None: bake(lid, 'rotation_euler', -np.radians(np.asarray(angle, float)), 0)
    m = D.materials.new('legend'); m.use_nodes = True; nt = NT(m.node_tree); nt.nt.nodes.clear(); t = image('/home/user/elya/clip-studio/films/m26/media/ui/keys.png', nt, nt.n('UVMap').outputs[0], cs='Non-Color'); em = nt.n('Emission', Color=lin('#f1ecff'), Strength=.4); tr = nt.n('BsdfTransparent'); mx = nt.n('MixShader', Fac=t.outputs[0]); nt.link(tr.outputs[0], mx.inputs[1]); nt.link(em.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], nt.n('OutputMaterial').inputs[0])
    w, h = W * .87, H * .47; me = D.meshes.new('legend'); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); o = add('legend', me, [m], r); uv_plane(o, w, h); o.location = (0, H * .17, T_ * 1.18); o.visible_shadow = False
    if seq: q = screen_node(first); im = q.image; im.source = 'SEQUENCE'; u = q.image_user; u.frame_start = 1; u.frame_offset = 0; u.frame_duration = F; u.use_auto_refresh = True
    return r
def screen_node(path): b = os.path.basename(path); return [n for m in D.materials if m.use_nodes and m.node_tree for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.filepath.endswith(b)][0]
def bokeh(n=30, cols=('#ffb867', '#c9b6ff', '#ffdcae', '#ff9a6a'), wall='#2a2433', seed=11, power=(4, 13)):
    m = mat('wall', wall, rough=.9, spec=.2, bump=[.5, .4]); add('wall', D.meshes.new('wall'), [m]).data.from_pydata([(-260, 150, -60), (260, 150, -60), (260, 150, 200), (-260, 150, 200)], [], [(0, 1, 2, 3)]); g = np.random.default_rng(seed)
    for i in range(n): x, z, s = g.uniform(-62, 62), 30 + g.uniform(-14, 40), g.uniform(.5, 1.25); e = mat(f'b{i}', '#000000', emit=cols[i % len(cols)], emit_power=float(g.uniform(*power))); bpy.ops.mesh.primitive_uv_sphere_add(radius=s, location=(x, 135, z), segments=20, ring_count=10); bpy.context.object.data.materials.append(e)
def page_light(col, power):
    """What the page gives to the room: colour (k, 3) or one hex, power for every frame."""
    l = D.objects['lap-lid']; o = area('page', (0, 0, 0), (W * .9, W * .56), 1000, (0, 0, 1), '#ffffff', glossy=False, spread=150); o.parent = l; o.location = (0, -W * .33, -.35); o.rotation_euler = (0, 0, 0)
    if isinstance(col, str): o.data.color = lin(col)[:3]
    else: bake(o.data, 'color', np.asarray(col))
    bake(o.data, 'energy', np.asarray(power, float)); return o
def card(name, pic, w, h, rough=.45, parent=None, bend=None, emit=0.):
    """A printed sheet (front picture on its UV), standing on its lower edge."""
    me = D.meshes.new(name); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); t = image(pic, nt, nt.n('UVMap').outputs[0], ext='REPEAT'); b = bsdf(m); nt.link(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    return add(name, me, [m], parent)
