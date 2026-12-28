"""Silk for the ring: a sheet is let fall while its edges are drawn in, so the folds are real ones. Writes cloth.npz (points, faces). .venv3d/bin/python cloth.py OUT.npz [N] [SEED]"""
import bpy, sys, math, numpy as np, time, random
out = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 120; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 3
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; L = 9.0; rnd = random.Random(seed)
me = bpy.data.meshes.new('silk'); xs = np.linspace(-L / 2, L / 2, N); X, Y = np.meshgrid(xs, xs); P = np.stack([X, Y, .55 + .10 * np.sin(X * 1.7 + .6 * Y + seed) + .08 * np.sin(Y * 2.3 - X * .9)], -1).reshape(-1, 3)
i = np.arange(N * N).reshape(N, N); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); me.from_pydata(P.tolist(), [], F.tolist()); o = bpy.data.objects.new('silk', me); S.collection.objects.link(o)
vg = o.vertex_groups.new(name='pin'); edge = [int(k) for k in np.concatenate([i[0], i[-1], i[:, 0], i[:, -1]])]; vg.add(edge, 1.0, 'REPLACE')
o.shape_key_add(name='b'); k = o.shape_key_add(name='in'); q = P.copy(); q[:, 0] *= .74; q[:, 1] = q[:, 1] * .80 + .25 * np.sin(P[:, 0] * 1.3); q[:, 0] += .35 * np.sin(P[:, 1] * .9 + 1); q[:, 2] = .06 + .05 * np.sin(P[:, 0] * 3 + P[:, 1] * 2.1)
k.data.foreach_set('co', q.astype(np.float32).ravel()); k.value = 0; k.keyframe_insert('value', frame=1); k.value = 1; k.keyframe_insert('value', frame=46)
c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 5; s.mass = .12; s.tension_stiffness = s.compression_stiffness = 22; s.shear_stiffness = 6; s.bending_stiffness = .9; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1; s.air_damping = 2.2; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .03; c.collision_settings.distance_min = .02; c.collision_settings.collision_quality = 2; c.point_cache.frame_end = 70
pl = bpy.data.meshes.new('floor'); pl.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); f = bpy.data.objects.new('floor', pl); S.collection.objects.link(f); f.modifiers.new('c', 'COLLISION'); f.collision.cloth_friction = 12
t = time.time()
for fr in range(1, 63):
    S.frame_set(fr)
    if time.time() - t > 500: break
e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', V); V = V.reshape(-1, 3); np.savez(out, v=V, f=F, n=N); print('frames', fr, 'time', round(time.time() - t, 1), 'z', V[:, 2].min(), V[:, 2].max())
