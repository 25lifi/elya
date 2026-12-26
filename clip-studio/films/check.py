"""How smooth is a film's camera?  .venv3d/bin/python films/check.py f07 …   Builds the scene, reads the camera of every frame: speed, turning, and jerks (a jerk = the change of speed jumps)."""
import sys, os, importlib.util, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); films = sys.argv[1:]; sys.argv = sys.argv[:1]
import bpy, numpy as np
for f in films:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sp = importlib.util.spec_from_file_location(f, glob.glob(f'/home/user/clip-studio/films/{f}_*.py')[0]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.build(); c = bpy.context.scene.camera; n = round(m.DUR * 60); P, V, L = [], [], []
    for i in range(n): bpy.context.scene.frame_set(i + 1); M = c.matrix_world; P.append(M.translation[:]); V.append((M.to_3x3() @ __import__('mathutils').Vector((0, 0, -1)))[:]); L.append(c.data.dof.focus_distance)
    P, V, L = map(np.array, (P, V, L)); sp_ = np.linalg.norm(np.diff(P, axis=0), axis=1) / np.maximum(L[1:], .3); an = np.degrees(np.arccos(np.clip((V[1:] * V[:-1]).sum(1), -1, 1))); d2 = np.degrees(np.linalg.norm(V[2:] - 2 * V[1:-1] + V[:-2], axis=1)); d3 = np.degrees(np.linalg.norm(np.diff(V, 3, axis=0), axis=1)); t = lambda a: ' '.join(f'{i / 60:.2f}s' for i in np.argsort(-a)[:1])
    print(f'{f}: turn max {an.max():.2f}°/frame at {t(an)} · turn acceleration max {d2.max():.3f}° at {t(d2)} · jerk max {d3.max():.3f}° at {t(d3)} (median {np.median(d3):.4f}) · travel max {sp_.max():.3f} of the focus distance per frame at {t(sp_)} · still frames {(np.maximum(an, 57 * sp_) < .002).sum()}', flush=True)
