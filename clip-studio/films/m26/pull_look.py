"""A quick look at the pulled page over a plain laptop. .venv3d/bin/python pull_look.py --npz media/pull.npz --out DIR --list 0,10,… --width 300"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import lib; from lib import *; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
def build():
    z = np.load(arg('--npz')); V = z['v'] * (1 if 'n0' in z else 10); world('#8a8078', .5); slab_ = rbox('desk', (190, 120, 3), .2, 2, mat('d', '#5a4030', rough=.6), (0, 0, -1.6))
    r = laptop('lap', 32., HERE + '/' + arg('--page', '../m25/media/ui/pour.png'), metal='#4a4644'); D.objects['lap-lid'].rotation_euler = (rad(-104), 0, 0)
    me = D.meshes.new('cloth'); me.from_pydata(V[0].tolist(), [], z['f'].tolist()); uv = me.uv_layers.new(name='UVMap'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', z['uv'][li].ravel())
    m = D.materials.new('c'); m.use_nodes = True; nt = NT(m.node_tree); t = image(HERE + '/' + arg('--old', '../m25/media/pagef/s0001.jpg'), nt, nt.n('UVMap').outputs[0]); b = bsdf(m); nt.link(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5; o = add('cloth', me, [m]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    def step(s, *_): f = min(max(s.frame_current - 1, 0), len(V) - 1); me.vertices.foreach_set('co', V[f].ravel()); me.update()
    bpy.app.handlers.frame_change_pre.append(step); area('key', (-40, -40, 70), (30, 30), 90000, (0, 0, 5), '#ffffff'); camera([[0, 6, -46, 34, 1, 4, 6, 34.]], 3., shutter=0)
if __name__ == '__main__': run(build, 2., samples=12, bounces=3)
