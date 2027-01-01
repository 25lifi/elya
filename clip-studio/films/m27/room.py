"""m27: the laptop in the dark room. A stock greeting falls out of the page; the new first line is written; a real croissant comes out and it is morning (720 x 1280, 30 a second).
.venv3d/bin/python room.py --cut A|B|C|D --out DIR --width 720 --samples 12 --frames a,b,2 --prev --pre FAST      (--cut pic: the croissant alone for the page; --cut sim: how the letters fall → media/fall.npy)"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hooks'))
from night import *
HERE = os.path.dirname(os.path.abspath(__file__)); UI = HERE + '/media/ui/'; sys.path.insert(0, HERE); from film_t import T
CUT = arg('--cut', 'A'); END = .1 if CUT in ('pic', 'sim') else T['end']; F = round(T['end'] * 60) + 4; ts = np.arange(F) / 60; G_ = 430.
import json
def croissant(w=15.5, **k): return scan('croissant', width=w, **k)
def build_pic():
    world('#ffffff', .35); r = croissant(16., rot=float(arg('--rot', 0))); r.rotation_euler = (rad(float(arg('--tilt', 52))), rad(float(arg('--roll', -14))), rad(float(arg('--rot', 0)))); area('k', (-16, -18, 24), (10, 10), 11000, (0, 0, 3), '#fff0dc'); area('r', (18, 12, 14), (5, 16), 9000, (0, 0, 3), '#ffd9a8'); area('b', (4, -18, -14), (18, 8), 1500, (0, 0, 2), '#ffb872')
    camera([[0, 0, -120, 3.2, 0, 0, 3.2, 1]], .1); cd = bpy.context.scene.camera.data; cd.type = 'ORTHO'; cd.ortho_scale = 20; cd.sensor_fit = 'HORIZONTAL'
# ── the greeting's letters, standing exactly on their picture ─────────────────
def letters_():
    bx = json.load(open(UI + 'box.json')); sw = W * .955; k = sw / 1600; m = mat('ink', '#22304a', rough=.32, coat=.5, coat_rough=.15); m2 = mat('inks', '#3f6496', rough=.4); root, ls = word('hi', 'مرحبًا بكم في موقعنا', 138 * k, .62, .05, [m, m2], wght=700, fit=(bx[1] - bx[0]) * k); bpy.context.view_layer.update(); lid = D.objects['lap-lid']; ML = lid.matrix_world; H = W * .66; R3 = ML.to_3x3(); X, Up, N = [(R3 @ Vector(v)).normalized() for v in ((1, 0, 0), (0, -1, 0), (0, 0, -1))]; c = ML @ Vector((0, -H / 2, 0)); px = ((bx[0] + bx[1]) / 2 - 800) * k; zs = [v[2] for o in ls for v in [o.matrix_world @ Vector(b) for b in o.bound_box]]; mid = (min(zs) + max(zs)) / 2; base = (bx[2] + bx[3]) / 2; py = (500 - base) * k + float(arg('--dy', 0))
    B = Matrix((X, Up, N)).transposed(); out = []
    for o in ls: lx, lz = o.location.x, o.location.z; o.parent = None; o.rotation_mode = 'QUATERNION'; o.matrix_world = Matrix.LocRotScale(c + X * (px + lx) + Up * (py + lz - mid) + N * (.31 + .06), B.to_quaternion(), None); out.append(o)
    return out, N, X, Up
def build_sim():
    """Each letter lets go in turn, tips forward off the glass and tumbles on the keys."""
    ls, N, X, Up = letters_(); sc = bpy.context.scene; sc.render.fps = 60; sc.gravity = (0, 0, -G_); n = round((T['B'] + .1 - T['fall']) * 60) + 40; sc.frame_start, sc.frame_end = 1, n; bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 24; rw.solver_iterations = 40; rw.point_cache.frame_start, rw.point_cache.frame_end = 1, n
    def body(o, ty, shape, **k):
        bpy.context.view_layer.objects.active = o; [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True); bpy.ops.rigidbody.object_add(type=ty); b = o.rigid_body; b.collision_shape = shape; b.use_margin = True; b.collision_margin = .02
        for a, v in k.items(): setattr(b, a, v)
        return b
    lap_ = D.objects['lap']; lid = D.objects['lap-lid']; H, T_ = W * .66, W * .022
    for nm, sz, loc, par in (('c-base', (W, H, 2.), (0, 0, T_ * 1.17 - 1.), lap_), ('c-lid', (W, H, 2.), (0, -H / 2, 1. - .02), lid), ('c-desk', (190, 90, 4), (0, 10, -2.), None)):
        o = rbox(nm, sz, 0, 1, None, loc, par); bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; body(o, 'PASSIVE', 'BOX', friction=.55, restitution=.25)
    g = np.random.default_rng(4); xs = [o.matrix_world.translation.dot(X) for o in ls]; order = np.argsort(-np.array(xs)); rel = {int(i): 1 + round(60 * (.045 * k + g.uniform(0, .05))) for k, i in enumerate(order)}
    for i, o in enumerate(ls):
        b = body(o, 'ACTIVE', 'CONVEX_HULL', mass=.05, friction=.5, restitution=.32, linear_damping=.02, angular_damping=.08); r = rel[i]; p0, q0 = o.location.copy(), o.rotation_quaternion.copy(); b.kinematic = True; b.keyframe_insert('kinematic', frame=1); b.kinematic = True; b.keyframe_insert('kinematic', frame=r + 3); b.kinematic = False; b.keyframe_insert('kinematic', frame=r + 4); ax = (X + Up * g.uniform(-.25, .25) + N * g.uniform(-.3, .3)).normalized()
        for f, u in ((1, 0), (r, 0), (r + 4, 1)): o.location = p0 + N * (1.35 * u) + Up * (.35 * u); o.rotation_quaternion = Quaternion(ax, rad(g.uniform(9, 20)) * u) @ q0; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    out = np.zeros((n, len(ls), 7))
    for f in range(1, n + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for i, o in enumerate(ls): mw = o.evaluated_get(dg).matrix_world; l, q, _ = mw.decompose(); out[f - 1, i] = [*l, *q]
    np.save(HERE + '/media/fall.npy', out); z = out[-1, :, 2]; print('letters', len(ls), 'rest heights', np.round(z, 1), 'y', np.round(out[-1, :, 1], 1), flush=True)
def falling():
    ls, *_ = letters_(); P = np.load(HERE + '/media/fall.npy'); f0 = round(T['fall'] * 60)
    for i, o in enumerate(ls):
        at = np.clip(np.arange(F) - f0, 0, len(P) - 1); q = P[at, i]; o.rotation_mode = 'QUATERNION'; bake_mats(o, [Matrix.LocRotScale(Vector(r[:3]), Quaternion(r[3:]), None) for r in q]); bake(o, 'hide_render', np.where(ts < T['fall'] - .004, 1., 0.)[:, None])
# ── the room ──────────────────────────────────────────────────────────────────
def room():
    bpy.context.scene.world = None; world('#131a2a', .05); desk('#a8917f'); lap(seq=HERE + '/media/page/', F=F, turn=6, metal='#4a4644'); bokeh(26, ('#ffb867', '#ffdcae', '#ff9a6a', '#c9b6ff'), '#231f2b')
    L = np.array(json.load(open(UI + 'light.json'))); L = np.vstack([L, L[-1:].repeat(40, 0)]); at = np.minimum(np.arange(F) // 2, len(L) - 1); e = L.max(1); page_light((L / e[:, None])[at], e[at] * 11500); m_ = next(x for x in D.materials if x.name == 'lap-page'); bsdf(m_).inputs['Emission Strength'].default_value = .92
    warm = np.array([.5 * smooth((t - T['w1']) / 1.6) + .5 * smooth((t - T['w2']) / 1.6) for t in ts]); cool = area('cool', (-62, 40, 58), (16, 16), 1, (-4, 0, 0), '#9db8ff', glossy=True); bake(cool.data, 'energy', 36000 * (1 - .8 * warm)); lp = area('lamp', (58, 44, 54), (16, 16), 1, (4, 0, 0), '#ffb06a', glossy=True); bake(lp.data, 'energy', 26000 + 40000 * warm); area('wallw', (20, 128, 70), (50, 6), 42000, (10, 150, 20), '#ff9f5e', glossy=False); sf_ = area('soft', (-34, -52, 44), (34, 22), 1, (2, -14, 2), '#ffe2c4', glossy=False); bake(sf_.data, 'energy', 5000 + 7000 * warm)
def build_A():
    room(); falling(); hand([[0, -4.6, -38.5, 21.0, -.4, 11.0, 9.6, 28.2], [T['key'], -3.0, -37., 21.2, -.2, 10.7, 9.4, 28.6], [T['fall'] + .75, .4, -37.5, 23.4, .3, 7.8, 7.4, 28.8], [T['B'] + .1, 2.0, -34.5, 22.8, .3, 9.4, 9.0, 29.]], T['end'], blur=.14, sway=.12, tilt=.28, jolt=[[T['key'], .22], [T['fall'] + .24, .4]], fstop=.07, focus=[[0, 0, 12.5, 10.], [T['fall'] + .1, 0, 12., 9.], [T['fall'] + .5, 0, 6., 4.], [T['blank'] + .4, 0, 12.5, 10.]], shutter=.5, roll=[[0, -2.], [T['B'], 1.2]], seed=3)
def build_B():
    room(); falling(); hand([[T['B'] - .1, 9.5, -28., 13.6, 1.2, 11.6, 9.7, 28.2], [T['w2'], 5.5, -28., 13.8, .5, 11.6, 10.0, 28.4], [T['C'] + .1, 2.6, -28., 14.0, -.1, 11.6, 10.2, 28.4]], T['end'], blur=.14, sway=.10, tilt=.26, fstop=.09, focus=[[0, 2., 12.3, 12.]], shutter=.5, roll=[[T['B'], -2.6], [T['C'], -.8]], seed=8)
def build_C():
    room(); hand([[T['C'] - .1, -3.5, -27., 12.6, 3.4, 11.6, 10.6, 35.], [T['press'], 1.5, -24.5, 11.8, 4.4, 11.6, 10.4, 35.], [T['D'] + .1, 2.4, -24., 11.7, 4.5, 11.6, 10.4, 35.]], T['end'], blur=.12, sway=.09, tilt=.24, jolt=[[T['press'] + .05, .25]], fstop=.09, focus=[[0, 4., 11.6, 8.]], shutter=.5, roll=[[T['C'], 2.2], [T['D'], .6]], seed=12)
def build_D():
    room(); out_()
    hand([[T['D'] - .1, -7.5, -46., 20., -.6, 4., 8.6, 36.], [T['out'] + .2, -6.5, -48., 20., -.4, 1., 8.4, 36.], [T['land'] + .7, -5., -54., 19.5, -.6, -6., 10.4, 36.], [T['end'], -2.4, -56., 19., -.6, -6., 11.6, 36.]], T['end'], blur=.16, sway=.14, tilt=.28, jolt=[[T['land'], .5]], fstop=.09, focus=[[0, 0, 12.5, 10.], [T['out'] + .2, 0, 12., 9.], [T['land'] + .1, 0, -17., 3.]], shutter=.5, roll=[[T['D'], 1.5], [T['end'], -1.5]], seed=5)
KEY = float(os.environ.get('KEY', 18000))
def out_():
    """The croissant comes through the glass and lands on a plate in front; the sun reaches the desk."""
    px, py = -2.4, -19.; pl = mat('plate', '#8d8176', rough=.34, coat=.5, coat_rough=.12, bump=[1.1, .2]); lathe('plate', [(0, .55), (6.6, .55), (7.2, .62), (8.9, 1.15), (9.25, 1.3), (9.3, 1.22), (9.0, .95), (7.4, .32), (6.0, 0), (0, 0)], pl, 160, (px, py, 0)); bpy.context.view_layer.update(); lid = D.objects['lap-lid']; ML = lid.matrix_world.copy(); N = (ML.to_3x3() @ Vector((0, 0, -1))).normalized(); H = W * .66; k = W * .955 / 1600; c0 = ML @ Vector((-(800 - 420) * k, -H / 2 - (500 - 690) * k, 0)); r = croissant(15.5); h = r['h']; hold = empty('hold'); r.parent = hold; r.location = (0, 0, -h / 2); t0, tl = T['out'], T['land']; Q0 = Euler((rad(52), rad(-14), 0)).to_quaternion(); Q1 = Euler((rad(4), rad(-2), rad(-24))).to_quaternion(); rest = Vector((px, py, .55 + h / 2 - .25)); M = []
    for t in ts:
        a = seg(t, t0, t0 + .34, 'io'); p = c0 + N * (-h * .9 + (h * .9 + 7.) * a); q = Q0
        if t > t0 + .28: u = clamp((t - t0 - .28) / (tl - t0 - .28)); s = c0 + N * 7.; z = lerp(s.z, rest.z, u * u) + 2.2 * math.sin(math.pi * u); p2 = Vector((lerp(s.x, rest.x, u), lerp(s.y, rest.y, u), z)); p = p.lerp(p2, clamp((t - t0 - .28) / .08)); q = Q0.slerp(Q1, smooth(u))
        if t > tl: v = t - tl; b = .55 * math.exp(-9 * v) * abs(math.sin(16 * v)); p = rest + Vector((0, 0, b)); q = Euler((rad(4 + 5 * math.exp(-8 * v) * math.sin(22 * v)), rad(-2), rad(-24))).to_quaternion()
        M.append(Matrix.LocRotScale(p, q, None))
    bake_mats(hold, M)
    for o in D.objects:
        if o.parent == r: bake(o, 'hide_render', np.where(ts < t0 - .004, 1., 0.)[:, None])
    g = np.random.default_rng(6); fm = mat('flake', '#c9782c', rough=.5); P, V, t_, r_ = [], [], [], []
    for i in range(150): a = g.uniform(0, 6.28); land = i > 60; P.append(Vector((px + 5.5 * math.cos(a) * g.uniform(.4, 1), py + 3.2 * math.sin(a), 2.0)) if land else c0 + Vector((6 * math.cos(a), 0, 3 * math.sin(a))) + N * .2); V.append(Vector((math.cos(a) * g.uniform(4, 22), math.sin(a) * g.uniform(4, 18) - 3, g.uniform(8, 34))) if land else N * g.uniform(12, 40) + Vector((g.uniform(-14, 14), 0, g.uniform(-4, 16)))); t_.append((tl if land else t0 + .08) + g.uniform(0, .05)); r_.append(.04 + .12 * g.random() ** 2)
    grains('flakes', P, V, t_, fm, r_, g=G_ * .9, life=9., floor=.06)
    # morning: a low sun through a window's bars, across the desk
    s = np.array([smooth((t - T['land'] + .05) / 1.5) for t in ts]); l = D.lights.new('sun', 'SUN'); l.color = lin('#ffcf98')[:3]; l.angle = rad(.9); o = D.objects.new('sun', l); bpy.context.collection.objects.link(o); dr = Vector((.80, .30, -.42)).normalized(); o.rotation_euler = dr.to_track_quat('-Z', 'Y').to_euler(); bake(l, 'energy', 5.5 * s); lit = D.collections.new('lit'); [lit.objects.link(x) for x in D.objects if x.type == 'MESH' and not (x.name == 'wall' or (x.name[0] == 'b' and x.name[1:2].isdigit()) or x.name.startswith('Sphere'))]; o.light_linking.receiver_collection = lit; wall_ = mat('bar', '#000000', rough=1.); bs = []
    X_ = dr.cross(Vector((0, 0, 1))).normalized(); Y_ = X_.cross(dr).normalized(); q = Matrix((X_, Y_, -dr)).transposed().to_quaternion(); o0 = Vector((px, py + 6, 2)) - dr * 120
    for cx, cy, w, h_ in ((-62, 0, 90, 200), (62, 0, 90, 200), (0, 60, 60, 96), (0, -60, 60, 100), (0, 0, 2.2, 40), (0, 2, 40, 1.8)): b = rbox('bar', (w, h_, 1), 0, 1, wall_, o0 + X_ * cx + Y_ * cy); b.rotation_euler = q.to_euler(); b.visible_camera = b.visible_glossy = b.visible_diffuse = b.visible_transmission = False; bs.append(b)
    fl = area('fill', (-26, -58, 34), (20, 20), 1, (px, py, 3), '#ffe0bc', glossy=True); bake(fl.data, 'energy', 9000 + 9000 * s)
    # the same brightness as its picture on the page while it comes out: a soft light on the croissant alone, gone when it has landed
    bun = D.collections.new('bun'); [bun.objects.link(x) for x in D.objects if x.parent == r and x.type == 'MESH']; kl = area('bunlight', (-20, -46, 26), (18, 18), 1, tuple(c0), '#ffe2b8', glossy=False); kl.light_linking.receiver_collection = bun; bake(kl.data, 'energy', KEY * np.array([1. - smooth((t - tl + .30) / .75) for t in ts]))
def build_sim_(): room_(); build_sim()
def room_(): bpy.context.scene.world = None; world('#131a2a', .05); lap(still=UI + 'k0.png', turn=6)
if __name__ == '__main__':
    if CUT == 'sim': lib.run(build_sim_, .1, samples=1)
    else: run(dict(pic=build_pic, A=build_A, B=build_B, C=build_C, D=build_D)[CUT], END if CUT == 'pic' else T['end'], samples=12, bounces=4)
