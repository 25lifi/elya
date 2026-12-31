"""The old page is a sheet of cloth on the laptop's screen: a pull at its lower edge, and it slides off the glass, over the keys and out towards us. Real folds (cloth, 60 steps a second).
Units: 10 cm; the screen's middle foot is at the origin of the lid. .venv3d/bin/python pull.py OUT.npz [NX] [FRAMES]   → v (frames, points, 3) in the laptop's own space (root, cm/10), f, uv"""
import bpy, sys, math, time, numpy as np
from mathutils import Matrix, Vector
out = sys.argv[1]; NX = int(sys.argv[2]) if len(sys.argv) > 2 else 112; FR = int(sys.argv[3]) if len(sys.argv) > 3 else 84; NY = round(NX / 1.6)
W = 3.2; H = W * .66; TH = W * .022; OPEN = 104.; sw = W * .955; sh = sw / 1.6
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 60; S.gravity = (0, 0, -34.)
# the lid's space: hinge at (0, H/2, T); the screen lies from the hinge up, facing −y when open
lid = Matrix.Translation((0, H / 2, TH * 1.12)) @ Matrix.Rotation(math.radians(-OPEN), 4, 'X'); X, Y = np.meshgrid(np.linspace(-sw / 2, sw / 2, NX), np.linspace(0, 1, NY))
P = np.array([lid @ Vector((x, -H / 2 - sh / 2 + sh * y - 0, -.035)) for x, y in zip(X.ravel(), Y.ravel())])       # y=0 is the end far from the hinge: the top of the picture
i = np.arange(NX * NY).reshape(NY, NX); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('page'); me.from_pydata(P.tolist(), [], F.tolist()); o = bpy.data.objects.new('page', me); S.collection.objects.link(o)
top = P[:, 2].max(); low = P[:, 2] < P[:, 2].min() + .10; grab = low & (np.abs(X.ravel() - .25) < .42); vg = o.vertex_groups.new(name='pin'); vg.add([int(k) for k in np.where(grab)[0]], 1., 'REPLACE'); print('held points', int(grab.sum()))
# the hand's path: out from the glass, over the keys, up a little, then away past the camera
o.shape_key_add(name='b'); ks = [(1, 0), (7, 1), (16, 2), (26, 3), (38, 4), (52, 5)]; way = [None, (0, -.16, .10, .9), (.10, -1.1, .42, .55), (.30, -2.7, .55, .34), (.65, -5.2, .35, .30), (1.1, -8.6, -.6, .30)]; c0 = P[grab].mean(0)
for n, (dx, dy, dz, sq) in enumerate([w for w in way if w], 1):
    k = o.shape_key_add(name=f'k{n}'); q = P.copy(); g = P[grab] - c0; q[grab] = c0 + np.array([dx, dy, dz]) + g * np.array([sq, 1, 1]) + np.stack([0 * g[:, 0], .06 * (1 - sq) * np.sin(g[:, 0] * 26), .10 * (1 - sq) * np.cos(g[:, 0] * 22)], -1); k.data.foreach_set('co', q.astype(np.float32).ravel())
for f, n in ks:
    for m in range(1, 6): kb = o.data.shape_keys.key_blocks[f'k{m}']; kb.value = 1. if m == n else 0.; kb.keyframe_insert('value', frame=f)
c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 7; s.mass = .10; s.tension_stiffness = s.compression_stiffness = 26; s.shear_stiffness = 9; s.bending_stiffness = .25; s.tension_damping = s.compression_damping = 4; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1; s.air_damping = 1.4; k = c.collision_settings; k.distance_min = .012; k.collision_quality = 3; k.use_self_collision = True; k.self_distance_min = .012; k.self_friction = 2; c.point_cache.frame_start = 1; c.point_cache.frame_end = FR
def wall(name, m, w, h, t, fr):
    b = bpy.data.meshes.new(name); b.from_pydata([(x, y, z) for z in (0, t) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); q = bpy.data.objects.new(name, b); S.collection.objects.link(q); q.matrix_world = m; q.modifiers.new('c', 'COLLISION'); q.collision.cloth_friction = fr; q.collision.thickness_outer = .012; q.collision.damping = .4
wall('lid', lid @ Matrix.Translation((0, -H / 2, 0)), W, H, .05, 3); wall('base', Matrix.Translation((0, 0, 0)), W, H, TH * 1.18, 6); wall('desk', Matrix.Translation((0, 0, -.3)), 24, 24, .3, 6)
V = np.empty((FR, len(P), 3), np.float32); t0 = time.time()
for f in range(1, FR + 1):
    S.frame_set(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.empty(len(P) * 3, np.float32); e.vertices.foreach_get('co', a); V[f - 1] = a.reshape(-1, 3)
uv = np.stack([(X.ravel() / sw + .5), 1 - Y.ravel()], -1).astype(np.float32); np.savez_compressed(out, v=V, f=F, uv=uv, nx=NX, ny=NY); print('frames', FR, 'seconds', round(time.time() - t0, 1), 'lowest', V[..., 2].min(), 'nearest', V[-1, :, 1].min(), V[-1, :, 1].max())
