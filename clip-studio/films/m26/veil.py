"""The silk stole in the shop's page: gathered and held at its right end, streaming to the left in the air, with a gust each time a colour is pressed.
.venv3d/bin/python veil.py OUT.npz [N along] [FROM] [TO] (seconds of the clip) → v (one shape for each 1/30 s, points, 3), f, uv"""
import bpy, sys, os, math, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from film_t import T
out = sys.argv[1]; NX = int(sys.argv[2]) if len(sys.argv) > 2 else 190; a = float(sys.argv[3]) if len(sys.argv) > 3 else T['pull'] - .1; b = float(sys.argv[4]) if len(sys.argv) > 4 else T['E'] + .1; PRE = 110
LX, LY = 8.2, 3.1; NY = round(NX * LY / LX); n = NX * NY
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 60; S.gravity = (0, 0, -3.2); fr = lambda t: PRE + (t - a) * 60 + 1; END = int(fr(b))
u, v = np.meshgrid(np.linspace(0, 1, NX), np.linspace(0, 1, NY)); u, v = u.ravel(), v.ravel(); R = 3.9      # u: from the held end (0) to the free one; v: across
flat = np.stack([R - u * LX, 0 * u, (v - .5) * LY], -1); g = .42 + .58 * np.clip(u / .35, 0, 1) ** .8; P = np.stack([R - u * LX * .96, (.34 * np.sin(v * 31) * (1 - np.clip(u / .5, 0, 1)) + .30 * np.sin(u * 9 + v * 2)), (v - .5) * LY * g + .5 * (1 - u)], -1)
i = np.arange(n).reshape(NY, NX); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('veil'); me.from_pydata(flat.tolist(), [], F.tolist()); o = bpy.data.objects.new('veil', me); S.collection.objects.link(o)
vg = o.vertex_groups.new(name='pin'); vg.add([int(k) for k in np.where(u == 0)[0]], 1., 'REPLACE'); o.shape_key_add(name='b'); k = o.shape_key_add(name='hang'); k.data.foreach_set('co', P.astype(np.float32).ravel()); k.value = 1.
k2 = o.shape_key_add(name='sway'); q = flat.copy(); q[:, 2] += 1.1; q[:, 0] += .25; q[:, 1] += .5 * np.sin(v * 5); k2.data.foreach_set('co', q.astype(np.float32).ravel())
for f in range(1, END + 30, 10): k2.value = .5 + .42 * math.sin(f / 60 * 2.3) + .14 * math.sin(f / 60 * 5.3 + 1); k2.keyframe_insert('value', frame=f)
c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 5; s.mass = .035; s.tension_stiffness = s.compression_stiffness = 12; s.shear_stiffness = 2.5; s.bending_stiffness = .12; s.bending_damping = .2; s.tension_damping = s.compression_damping = 2; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1; s.air_damping = 1.; s.rest_shape_key = o.data.shape_keys.key_blocks['b']; q = c.collision_settings; q.use_self_collision = '--self' in sys.argv; q.self_distance_min = .012; q.collision_quality = 2; q.use_collision = False; c.point_cache.frame_start = 1; c.point_cache.frame_end = END + 5
def field(kind, loc, rot, st, **kw): bpy.ops.object.effector_add(type=kind, location=loc, rotation=rot); e = bpy.context.object; e.field.strength = st; [setattr(e.field, x, y) for x, y in kw.items()]; return e
base = 30; w = field('WIND', (6, -1, -.6), (0, math.radians(-83), math.radians(6)), base, flow=.35, noise=3.0, seed=4); field('TURBULENCE', (0, 0, 0), (0, 0, 0), 22, size=1.8, flow=.25, seed=9); field('TURBULENCE', (3, 0, 0), (0, 0, 0), 9, size=.6, flow=.1, seed=2)
for t, x in [(a - 2, base), (a, base)] + [p for c_ in ('c1', 'c2', 'c3') for p in ((T[c_] - .06, base), (T[c_] + .10, base * 2.4), (T[c_] + .42, base * .75), (T[c_] + .75, base))] + [(b, base * .9)]: w.field.strength = x; w.field.keyframe_insert('strength', frame=max(1, fr(t)))
K = [int(round(fr(a + j / 30))) for j in range(int((b - a) * 30) + 1)]; V = np.empty((len(K), n, 3), np.float32); t0 = time.time(); j = 0
for f in range(1, END + 1):
    S.frame_set(f)
    while j < len(K) and K[j] == f: e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); x = np.empty(n * 3, np.float32); e.vertices.foreach_get('co', x); V[j] = x.reshape(-1, 3); j += 1
np.savez_compressed(out, v=V[:j], f=F, uv=np.stack([1 - u, v], -1).astype(np.float32), a=a); print('shapes', j, 'steps', END, 'seconds', round(time.time() - t0, 1), V[:j].reshape(-1, 3).min(0), V[:j].reshape(-1, 3).max(0))
