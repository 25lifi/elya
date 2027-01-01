"""The three openings (720 × 1280, 30 a second): .venv3d/bin/python open3.py --film fog|case|slam --cut 1|2|3 --out DIR --width 720 --samples 10 --frames a,b,2 --prev --pre FAST      (--film cut: the fruit alone for the page)"""
from night import *
FILM, CUT = arg('--film', 'fog'), arg('--cut', '1'); END = {'fog': 6.4, 'case': 6.4, 'slam': 6.4, 'cut': .1}[FILM]; F = round(END * 60) + 4; ts = np.arange(F) / 60; U_ = lambda a, b, e='io': np.array([seg(t, a, b, e) for t in ts])
def fruit(d=9.6, loc=(0, 0, 0), rot=0, parent=None): r = scan('food_pomegranate_01', width=d, loc=loc, rot=rot, parent=parent); return r
def build_cut():
    world('#ffffff', .25); r = fruit(9.6, (0, 0, -3.9), 20); area('k', (-14, -16, 18), (10, 10), 9000, (0, 0, 0), '#fff1e2'); area('r', (16, 10, 12), (5, 16), 9000, (0, 0, 0), '#ffd9d0'); area('b', (0, -14, -16), (16, 8), 1600, (0, 0, 0), '#ff6a70'); camera([[0, 0, -120, 2, 0, 0, 0, 1]], .1); cd = bpy.context.scene.camera.data; cd.type = 'ORTHO'; cd.ortho_scale = 30.56; cd.sensor_fit = 'HORIZONTAL'

def table_light(key='#ffc291', k=60000, wall='#8f7bff', wk=42000, soft='#e8dcff', sk=8000):
    area('lamp', (-62, 40, 58), (16, 16), k, (-4, 0, 0), key, glossy=True); area('wallw', (-30, 128, 70), (50, 6), wk, (-20, 150, 20), wall, glossy=False); area('soft', (-34, -52, 44), (34, 22), sk, (2, -14, 2), soft, glossy=False)

# ── 1 · the glass is fogged from the inside, and someone writes on it ──────────
def build_fog():
    T = json.load(open(HERE + '/media/t-fog.json')); bpy.context.scene.world = None; world('#101826', .05); desk('#8f8a90'); r = lap(seq=HERE + '/media/fogseq/', F=F); bokeh(26, ('#9fc4ff', '#dfe9ff', '#ffdcae', '#b9a6ff'), '#1b2130'); table_light('#a9c6ff', 36000, '#5b7dff', 34000, '#cfdcff', 5000)
    L = np.array(json.load(open(UI + 'fog.json'))); L = np.vstack([L, L[-1:].repeat(40, 0)]); at = np.minimum(np.arange(F) // 2, len(L) - 1); e = L.max(1); page_light((L / e[:, None])[at], e[at] * 17000)
    # the fruit leaves the page, falls on the keys and rolls to the edge of the desk
    lid = D.objects['lap-lid']; H, sh = r['h'], r['sh']; bpy.context.view_layer.update(); ML = lid.matrix_world.copy(); N = (ML.to_3x3() @ Vector((0, 0, -1))).normalized(); c = ML @ Vector((0, -H / 2, 0)); f = fruit(9.6); hold = empty('hold'); f.parent = hold; f.location = (0, 0, -3.9); t0 = T['out']; R_ = 4.4; top = .62 + R_ + .35; M = []; roll_ = 0.; prev = None
    for t in ts:
        u = t - t0; a = .50; out = seg(u, 0, a, 'io'); p = c + N * (-5.2 + 12.5 * out)
        if u > a - .05: v = u - a + .05; q = c + N * (7.3 + 15. * v); z = c.z - .5 * 900 * v * v; land = math.sqrt(2 * (c.z - top) / 900); z = top + (0 if v > land + .20 else max(0., 5.2 * math.sin(math.pi * clamp((v - land) / .20)) * .28)) if v > land else z; q.z = z; q.y = q.y - 2. * max(0., v - land); p = q if u > a else p.lerp(q, (u - a + .05) / .05)
        if prev is not None and u > a: roll_ += math.degrees((Vector((p.x, p.y, 0)) - Vector((prev.x, prev.y, 0))).length / R_)
        prev = p.copy(); M.append(Matrix.LocRotScale(p, Euler((rad(roll_ * .9), 0, rad(20 + 7))).to_quaternion(), None))
    bake_mats(hold, M)
    for o in D.objects:
        if o.parent == f: bake(o, 'hide_render', np.where(ts < t0 - .004, 1., 0.)[:, None])
    drops(c, N, t0); fl = area('fill', (-30, -46, 40), (22, 22), 1, (0, -2, 6), '#ffe4d2', glossy=True); bake(fl.data, 'energy', 60000 * np.clip((ts - T['wipe']) / .6, 0, 1)); rm = area('rim', (34, 26, 22), (8, 18), 1, (0, -2, 6), '#ff9a86', glossy=True); bake(rm.data, 'energy', 34000 * np.clip((ts - T['wipe']) / .6, 0, 1))
    K = [[0, -4.6, -30., 16.6, 1.6, 12.6, 13.2, 37.5], [1.1, -4.0, -33., 16.4, -.2, 12.6, 11.8, 37.], [2.7, -3.2, -36., 16.2, -1.5, 12.6, 10.6, 36.5], [T['wiped'] + .1, -3.2, -37., 16.6, -1.0, 12.0, 10.4, 36.5], [T['out'] + .55, -5.5, -46., 20., .4, 3., 8.0, 37.], [END, -7.5, -49., 20.5, .2, -1., 6.4, 37.]]
    hand(K, END, blur=.16, sway=.12, tilt=.3, jolt=[[T['wipe'] + .05, .25], [T['out'] + .76, .5]], fstop=.11, focus=[[0, 0, 12.5, 10.], [T['out'] + .2, 0, 12.5, 10.], [T['out'] + .9, -1., -4., 5.]], shutter=.5, roll=[[0, 2.5], [3.2, -1.], [END, -2.2]], seed=3)
def drops(c, N, t0):
    """Drops of water that fly off the glass with it."""
    g = np.random.default_rng(6); n = 260; w = mat('water', '#ffffff', rough=.02, trans=1., ior=1.33); X = (Vector((1, 0, 0)) - N * N.x).normalized(); Y = N.cross(X); P, V, t_, r_ = [], [], [], []
    for i in range(n): a = g.uniform(0, 6.28); q = 4.8 * g.uniform(.75, 1.15); P.append(c + X * q * math.cos(a) + Y * q * math.sin(a) + N * .1); V.append(N * g.uniform(14, 62) + (X * math.cos(a) + Y * math.sin(a)) * g.uniform(4, 34) + Vector((0, 0, g.uniform(0, 26)))); t_.append(t0 + .05 + g.uniform(0, .22)); r_.append(.05 + .22 * g.random() ** 3)
    grains('dropl', P, V, t_, w, r_, g=340., life=1.4, floor=.05)

# ── 2 · a customer was here ───────────────────────────────────────────────────
CASE = dict(on=.10, pop1=1.42, c2=2.40, pop2=2.52, c3=4.20, pop3=4.32, end=6.4)
def tent(n, loc, rot, s=1.):
    """A folded yellow marker with its number."""
    r = empty(f'tent{n}', loc); r.rotation_euler = (0, 0, rad(rot)); w, h = 6. * s, 7.6 * s; a = card(f'ta{n}', UI + f'mark{n}.png', w, h, rough=.38, parent=r); a.rotation_euler = (rad(-17), 0, 0); a.location = (0, -2.25 * s, 0); b = card(f'tb{n}', UI + f'mark{n}.png', w, h, rough=.38, parent=r); b.rotation_euler = (rad(-17), 0, rad(180)); b.location = (0, 2.25 * s, 0); return r
def build_case():
    bpy.context.scene.world = None; world('#0b1220', .035); desk('#8b8a94', -75.); cut = int(CUT); r = lap(seq=UI + 'spin/', F=380) if cut < 3 else lap(still=UI + 'tiny.png'); bokeh(0, wall='#1a2132')
    page_light('#eef2ff', np.full(F, 5200. if cut < 3 else 7600.)); m_ = next(x for x in D.materials if x.name == 'lap-page'); bsdf(m_).inputs['Emission Strength'].default_value = .72; area('moon', (-70, 30, 52), (4, 4), 90000, (20, 150, 24), '#5f7fd0', glossy=False, spread=120); area('moond', (-60, 34, 50), (9, 9), 30000, (0, 0, 2), '#7c97e0', glossy=True)
    # a turning blue and red light outside, through the slats of a blind
    for k, col in ((0, '#2b5bff'), (math.pi, '#ff2a2a')): o = area(f'beacon{k:.0f}', (-70, 40, 46), (3, 3), 1, (30, 150, 26), col, glossy=False, spread=120); bake(o.data, 'energy', 260000 * np.clip(np.cos(ts * 2 * math.pi * .85 + k + .4), 0, 1) ** 5); q = area(f'beacond{k:.0f}', (-64, 30, 40), (4, 4), 1, (0, 0, 0), col, glossy=True, spread=120); bake(q.data, 'energy', 52000 * np.clip(np.cos(ts * 2 * math.pi * .85 + k + .4), 0, 1) ** 5)
    sl = mat('slat', '#000000', rough=1); [rbox(f'slat{i}', (150, .2, 2.3), 0, 1, sl, (-10, 118, 2 + 5.2 * i)) for i in range(20)]
    for o in D.objects:
        if o.name.startswith('slat'): o.visible_camera = False; o.visible_glossy = False
    # the torch: a wide soft ring and a hot middle, held next to the camera
    def torch(path, power, size=17., blend=.55):
        a = track(path, END, .07)[:F]; p = a[:, :3]; q = a[:, 3:6]; Ms = [Matrix.LocRotScale(Vector(p[i]), (Vector(q[i]) - Vector(p[i])).to_track_quat('-Z', 'Y'), None) for i in range(len(p))]
        for n, s, k, bl in (('hot', size * .45, .62, .8), ('wide', size, .38, blend)): l = D.lights.new(n, 'SPOT'); l.color = lin('#fff4e0')[:3]; l.spot_size = rad(s); l.spot_blend = bl; l.shadow_soft_size = .8; o = D.objects.new(n, l); bpy.context.collection.objects.link(o); o.visible_glossy = False; bake_mats(o, Ms); bake(l, 'energy', np.asarray(power) * k)
    on = np.where(ts > CASE['on'], 1., 0.) * (1 - .8 * np.where((ts > CASE['on'] + .06) & (ts < CASE['on'] + .11), 1, 0))
    def pop(t0, loc, look, k=1.): o = area(f'pop{t0}', loc, (7, 5), 1, look, '#eef4ff', glossy=False); bake(o.data, 'energy', 420000 * k * np.where((ts >= t0) & (ts < t0 + .30), np.exp(-np.clip(ts - t0, 0, None) * 17), 0.))
    if cut == 1:
        tent(1, (-11.2, -17.5, .05), 12); tent(2, (9.6, -19.2, .05), -10); tent(3, (20.5, -5, .05), -24); cup(); o = area('tapel', (-6, -66, 20), (30, 4), 5200, (0, -41, 6), '#dfe8ff', glossy=False); tape([(-34, -36, 9.5), (-10, -39.5, 5.2), (10, -42., 6.0), (34, -44, 12)], 4.0)
        torch([[0, 16, -62, 30, -26, -14, 0], [.25, 16, -62, 30, -24, -14, 0], [.95, 16, -62, 30, -9, -14, 2.5], [1.5, 15, -62, 30, 1, 2, 7], [2.4, 14, -62, 30, 3, 8, 9]], 1500000 * on); pop(CASE['pop1'], (-14, -70, 40), (0, 0, 4))
        hand([[0, 5., -76, 31., -1.5, -8., 5.8, 41.], [2.45, 1., -69, 28., -.4, -6., 6.4, 42.5]], END, blur=.1, sway=.3, tilt=.55, jolt=[[CASE['pop1'], .3]], fstop=.10, focus=[[0, -6, -12, 2], [1.0, -6, -12, 2], [1.5, 0, 8, 8]], shutter=.5, roll=[[0, -2.5], [2.4, 1.5]], seed=8)
    if cut == 2:
        tent(1, (-5.6, -7.2, .72), 10, .86); torch([[2.3, -16, -52, 26, 4, 8, 9], [2.9, -16, -52, 26, -5.6, -7.5, 4], [3.5, -16, -52, 26, -4.6, -6, 5], [4.3, -14, -52, 26, 0, 6, 8]], 620000 * on); pop(CASE['pop2'], (12, -48, 34), (-4, 4, 4), .55)
        hand([[2.3, -7.5, -44, 15.5, -1.6, 4, 7.6, 41.], [4.3, -5.0, -40, 14.2, -1.2, 5, 7.9, 42.5]], END, blur=.1, sway=.22, tilt=.5, jolt=[[CASE['pop2'], .35]], fstop=.13, focus=[[0, -8, -7, 4], [3.0, -8, -7, 4], [3.4, 0, 11, 9]], shutter=.5, roll=[[2.4, 3.], [4.2, .5]], seed=12)
    if cut == 3:
        tent(2, (-2.2, -4.6, .72), 9, .66); lens([[4.1, 9., -4.6, 5.6], [4.9, 3.4, -9.2, 4.8], [6.4, -3.6, -11.2, 4.6]]); torch([[4.1, 22, -46, 32, 6, 10, 10], [5.0, 20, -46, 32, 1, 12, 11], [6.4, 20, -46, 32, -2, 12, 10]], 420000 * on); o = area('mk', (-16, -26, 16), (5, 5), 2500, (-2.2, -4.6, 3.5), '#fff2dc', glossy=False, spread=40); pop(CASE['pop3'], (-12, -46, 34), (2, 6, 6), .5)
        hand([[4.1, 5.2, -33, 17.2, 1.8, 8, 9.6, 43.], [6.4, 2.4, -29, 15.6, .2, 9, 10., 45.]], END, blur=.1, sway=.2, tilt=.45, jolt=[[CASE['pop3'], .3]], fstop=.14, focus=[[0, 1, 11, 11], [END, 1, 11, 11]], shutter=.5, roll=[[4.2, -2.5], [6.4, 1.]], seed=15)
def cup():
    scan('tea_set_01', width=40, loc=(-31, 2, .05), rot=25)
def tape(P, w):
    """A strip of warning tape hanging across the front, out of focus."""
    p, _ = path_of([P], .5, 3.); n = len(p); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; tw = .25 * np.sin(L / 11.); up = np.stack([0 * tw, np.sin(tw), np.cos(tw)], 1) * w / 2; v = np.concatenate([p - up, p + up]); fs = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; me = D.meshes.new('tape'); me.from_pydata(v.tolist(), [], fs); uv = me.uv_layers.new(name='UVMap'); u = L / (w * 10); li = [x for f in fs for x in f]; uv.data.foreach_set('uv', [c for i in li for c in (u[i % n], i // n)])
    m = D.materials.new('tape'); m.use_nodes = True; nt = NT(m.node_tree); t = image(UI + 'tape.png', nt, nt.n('UVMap').outputs[0], ext='REPEAT'); b = bsdf(m); nt.link(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .28; b.inputs['Transmission Weight'].default_value = .0; add('tape', me, [m], smooth_=True)
def lens(path):
    """A reading glass: a true biconvex lens in a steel ring with a dark handle, moved over the words."""
    R, r = 9.5, 4.3; s = R - math.sqrt(R * R - r * r); pr = [(r * k / 24, -(math.sqrt(R * R - (r * k / 24) ** 2) - (R - s))) for k in range(25)]; prof = [(max(x, 1e-4), z - .12) for x, z in pr] + [(x if x > 1e-4 else 1e-4, -z + .12) for x, z in pr[::-1]]; root = empty('reading'); lathe('lens', prof, mat('lensg', '#ffffff', rough=0., trans=1., ior=1.52), 128, parent=root)
    st = mat('steel', '#c9ccd2', rough=.2, metal=1.); lathe('ring', [(r - .02 + .36 * math.cos(a) * .6 + .2, .55 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 33)], st, 128, parent=root); dr = Vector((.62, -.78, 0)); hd = tube('handle', [tuple(dr * (r + .3)), tuple(dr * (r + 1.6))], .28, st, parent=root); tube('grip', [tuple(dr * (r + 1.5)), tuple(dr * (r + 9.5))], .62, mat('grip', '#15110f', rough=.35, coat=.6), parent=root)
    for o in D.objects:
        if o.type == 'LIGHT': o.visible_transmission = False
    bpy.context.view_layer.update(); ML = D.objects['lap-lid'].matrix_world; q = (ML.to_3x3() @ Vector((0, 0, -1))).to_track_quat('Z', 'Y'); a = track(path, END, .15)[:F]; bake_mats(root, [Matrix.LocRotScale(ML @ Vector((p[0], p[1], -p[2])), q @ Euler((rad(4 * math.sin(i / 50)), rad(3 * math.cos(i / 41)), 0)).to_quaternion(), None) for i, p in enumerate(a)])

# ── 3 · the customer shut the lid; then something inside wants out ─────────────
SLAM = dict(go=.16, shut=.44, k1=2.05, k2=2.55, k3=3.0, k4=3.35, burst=3.75, end=6.4)
def lid_angle():
    S = SLAM; a = np.full(F, OPEN); u = np.clip((ts - S['go']) / (S['shut'] - S['go']), 0, 1); a = OPEN * (1 - u ** 2.1)
    for t0, h in ((S['shut'], 2.6), (S['shut'] + .12, .7)): v = np.clip((ts - t0) / .12, 0, 1); a = a + h * np.sin(np.pi * v) * (v < 1) * (v > 0)
    for t0, h, d in ((S['k1'], 1.5, .10), (S['k1'] + .13, .8, .09), (S['k2'], 2.4, .11), (S['k2'] + .14, 1.4, .10), (S['k3'], 3.6, .13), (S['k3'] + .15, 2.4, .12), (S['k4'], 5.2, .14), (S['k4'] + .15, 4.2, .13)): v = np.clip((ts - t0) / d, 0, 1); a = a + h * np.sin(np.pi * v) * (v < 1)
    hum = np.clip((ts - S['k2']) / 1.2, 0, 1) * (ts < S['burst']); a = a + hum * (1.0 + .5 * np.sin(ts * 2 * np.pi * 23)); v = np.clip(ts - S['burst'], 0, None); return a + np.where(v > 0, 107 * (1 - np.exp(-v * 11) * np.cos(v * 13)), 0)
def petals(c, N, n=520):
    g = np.random.default_rng(21); cols = ['#e58a98', '#d9536b', '#c22a47', '#eda3a8', '#a81636']; ms = []
    for i, c_ in enumerate(cols): m = mat(f'petal{i}', c_, rough=.5, sheen=.12, spec=.35); I = bsdf(m).inputs; I['Subsurface Weight'].default_value = .4; I['Subsurface Radius'].default_value = (1, .4, .3); I['Subsurface Scale'].default_value = .25; ms.append(m)
    shapes = []
    for k in range(10):
        s = 9; V, Q = [], []; cu, tw, wd = g.uniform(.25, .75), g.uniform(-.3, .3), g.uniform(.75, 1.05)
        for a in range(s):
            for b in range(s): y = a / (s - 1); x = (b / (s - 1) - .5) * 2; ww = wd * math.sin(math.pi * (.12 + .80 * y) ** .8) ** .7; X = x * ww; V.append((X, y * 2 - 1, cu * (X * X * .9 + (y - .4) ** 2 * 1.3) + tw * X * y + .05 * math.sin(5 * x + 7 * y)))
        for a in range(s - 1):
            for b in range(s - 1): i = a * s + b; Q.append((i, i + 1, i + s + 1, i + s))
        for m in ms[k % 5:k % 5 + 1]: me = D.meshes.new(f'pet{k}'); me.from_pydata(V, [], Q); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(Q)); shapes.append(me)
    X = (Vector((1, 0, 0)) - N * N.x).normalized(); t0 = SLAM['burst']; dt = 1 / 60; f0 = int(t0 * 60)
    for i in range(n):
        o = D.objects.new(f'p{i}', shapes[i % 10]); bpy.context.collection.objects.link(o); s = g.uniform(.55, 1.15); b = t0 + .02 + (g.random() ** 1.6) * 1.9; p = np.array([g.uniform(-13, 13), g.uniform(-3, 9), g.uniform(1.0, 4.)]); d = np.array([p[0] / 13 * .55 + g.normal(0, .22), -1. + g.normal(0, .18), .62 + g.normal(0, .25)]); sp = g.uniform(70, 190) * (1 if b < t0 + .6 else .55); v = d * sp; q = Quaternion(Vector(g.normal(size=3)).normalized(), g.uniform(0, 6.28)); ax = Vector(g.normal(size=3)).normalized(); w = g.uniform(4, 13); ph = g.uniform(0, 6.28); M = []
        for f in range(F):
            t = f / 60
            if t > b: v = v * (1 - 2.3 * dt); v[2] -= 62 * dt; v += np.array([math.sin(t * 5 + ph), math.cos(t * 4 + 2 * ph) * .6, .9 * math.sin(t * 6.3 + ph)]) * 42 * dt; p = p + v * dt; (p.__setitem__(2, max(p[2], .12))); q = (Quaternion(ax, w * dt * min(1, np.linalg.norm(v) / 30)) @ q)
            M.append(Matrix.LocRotScale(Vector(p), q, Vector((s,) * 3)))
        bake_mats(o, M); bake(o, 'hide_render', np.where(ts < b, 1., 0.)[:, None])
def build_slam():
    S = SLAM; bpy.context.scene.world = None; world('#0e0b16', .035); desk('#8f7d78'); A = lid_angle(); r = lap(still=UI + 'dull.png', angle=A); bokeh(24, ('#ffb867', '#ffc9a8', '#ffdcae', '#c9a6ff'), '#1d1622', power=(3, 9)); table_light('#ffb98a', 30000, '#7a5bd0', 26000, '#d8ccff', 5200); scan('brass_vase_01', height=26, loc=(27, 44, 0), rot=30)
    q = screen_node(UI + 'dull.png'); m = next(x for x in D.materials if x.node_tree and any(n is not None and n == q for n in x.node_tree.nodes)); swap_mat(m, UI + 'rose.png', np.where(ts > S['shut'], 1., 0.))
    inside = np.zeros(F)
    for t0, k in ((S['k1'], .35), (S['k2'], .6), (S['k3'], .85), (S['k4'], 1.1)): inside += k * np.exp(-np.clip(ts - t0, 0, None) * 2.6) * (ts >= t0) * np.clip((ts - t0) / .04, 0, 1)
    inside = np.clip(inside + .5 * np.clip((ts - S['k2']) / 1.1, 0, 1), 0, 1.3); b = ts > S['burst']; I = bsdf(m).inputs['Emission Strength']; bake(m.node_tree, I.path_from_id('default_value'), np.where(ts < S['shut'], .9, np.where(b, 1. + 2.2 * np.exp(-np.clip(ts - S['burst'], 0, None) * 5), 34 * inside))[:, None])
    page_light('#ffb0a0', np.where(ts < S['shut'], 6500., np.where(b, 24000 + 60000 * np.exp(-np.clip(ts - S['burst'], 0, None) * 4.5), 260000 * inside)))
    # light that leaves through the gap: three thin lamps along the front and the sides of the shut lid
    for n, loc, look, sz in (('gapf', (1.3, -10.9, .9), (1.3, -30, -2), (30, .25)), ('gapl', (-16.6, -1.5, .9), (-36, -4, -2), (20, .25)), ('gapr', (17.2, 1.6, .9), (36, 4, -2), (20, .25))): o = area(n, loc, sz, 1, look, '#ffb59c', glossy=False, spread=130); bake(o.data, 'energy', 60000 * inside * (~b) * (ts > S['shut']))
    panel('sheen', (-6, 76, 25), (86, 34), 2.0, (0, 0, 2), '#ffc79a', fall=.95); area('edge', (-34, 34, 20), (6, 34), 26000, (0, -4, 1), '#ffb27a', glossy=True); fl = area('fill', (-16, -66, 34), (30, 20), 1, (0, -8, 8), '#ffe2d6', glossy=False); bake(fl.data, 'energy', 20000 * np.clip((ts - S['burst']) / .12, 0, 1)); panel('sheen2', (-46, 10, 26), (5, 50), 1.6, (0, 0, 2), '#9a86ff', fall=.9); petals(Vector((0, 0, 2)), Vector((0, -1, .6)))
    g = np.random.default_rng(3); n = 500; dm = mat('dust', '#cbb9a8', rough=.9); th = g.uniform(math.pi, 2 * math.pi, n); P = np.stack([g.uniform(-16, 16, n), np.full(n, -10.8), g.uniform(.2, .8, n)], 1); V = np.stack([g.normal(0, 14, n), -np.abs(g.normal(26, 18, n)), np.abs(g.normal(7, 6, n))], 1); grains('dust', P, V, np.full(n, S['shut']) + g.uniform(0, .05, n), dm, .012 + .03 * g.random(n) ** 3, g=18., life=1.5, drag=3.2, floor=.02)
    K = [[0, -4.5, -50., 21., -1.4, 2., 7.5, 32.], [S['shut'], -4.6, -48., 20., -1.2, 0., 5.6, 32.], [S['k1'], -7.0, -36., 9.6, -.8, -4., 1.6, 40.], [S['k4'], -6.0, -31., 8.0, -.4, -4., 1.6, 41.], [S['burst'] + .03, -6.0, -31.5, 8.2, -.4, -4., 1.8, 41.], [S['burst'] + .75, -4.6, -52., 17., -.8, 2., 8.6, 32.], [END, -2.8, -55., 18.5, -.4, 2., 9.2, 32.]]
    hand(K, END, blur=.12, sway=.12, tilt=.3, jolt=[[S['shut'], 1.0], [S['k1'], .2], [S['k2'], .3], [S['k3'], .42], [S['k4'], .55], [S['burst'] + .02, 1.3]], fstop=.11, focus=[[0, 0, 8, 8], [S['shut'], 0, 0, 2], [S['k1'], 0, -11, .8], [S['burst'], 0, -11, .8], [S['burst'] + .5, 0, 9, 8]], shutter=.5, roll=[[0, -1.5], [S['k1'], 3.], [S['burst'], 1.], [END, -2.]], seed=6)
if __name__ == '__main__': run(globals()['build_' + FILM], END, samples=48, bounces=5 if FILM == 'case' and CUT == '3' else 4)
