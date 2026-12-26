"""Is the hero of a film inside the picture? Prints where an object stands in the frame (0–1 from the left, 0–1 from the top), every `step` frames.
.venv3d/bin/python films/track.py f03 ball [step]"""
import glob, importlib.util, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
fid, name = sys.argv[1], sys.argv[2]; step = int(sys.argv[3]) if len(sys.argv) > 3 else 12
sp = importlib.util.spec_from_file_location('film', glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), fid + '_*.py'))[0]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1080, 1920, lib.FPS; m.build(); o = bpy.data.objects[name]; row = []
for f in range(0, round(m.DUR * lib.FPS), step):
    sc.frame_set(f); p = w2c(sc, sc.camera, o.matrix_world.translation); row.append(f"{f}:{p.x:.2f},{1 - p.y:.2f}{'' if .04 < p.x < .96 and .04 < p.y < .96 else ' OUT'}")
print('TRACK ' + ' · '.join(row))
