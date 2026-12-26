"""Does anything in a film sink into the floor? Lists every object that crosses the floor's level while the camera sees it.
.venv3d/bin/python films/sink.py f02 [step=12] [floor=0.0]"""
import glob, importlib.util, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
o_ = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fid = sys.argv[1]; step = int(o_.get('step', 12)); lv = float(o_.get('floor', 0)); sys.argv = sys.argv[:1]
sp = importlib.util.spec_from_file_location('film', glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), fid + '_*.py'))[0]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1080, 1920, lib.FPS; m.build(); hit = {}; box = {}
for o in bpy.data.objects:
    if o.type in ('MESH', 'CURVE', 'FONT'): box[o.name] = np.array([list(c) + [1] for c in o.bound_box])
for f in range(0, round(m.DUR * lib.FPS), step):
    sc.frame_set(f)
    for n, b in box.items():
        o = bpy.data.objects[n]
        if o.hide_render: continue
        w = b @ np.array(o.matrix_world).T; lo, hi = w[:, 2].min(), w[:, 2].max()
        if lo < lv - .04 and hi > lv + .04 and np.ptp(w[:, 0]) < 9:
            c = w2c(sc, sc.camera, Vector(w[:, :3].mean(0)))
            if c.z > 0 and -.05 < c.x < 1.05 and -.05 < c.y < 1.05: h = hit.setdefault(n, [f, f, 0, 0]); h[1] = f; h[2] += 1; h[3] = max(h[3], round(float(min((lv - lo) / (hi - lo), 1)), 2))
print('SINK', fid, 'none' if not hit else ''); [print(f'  {n}: frames {h[0]}–{h[1]} ({h[2]} looks), at most {h[3]:.0%} under') for n, h in sorted(hit.items(), key=lambda k: -k[1][3])[:14]]; print(f'  {len(hit)} objects')
