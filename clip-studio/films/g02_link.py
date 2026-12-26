"""B «كل هذا… برابط واحد»: a phone buzzes on the wet stones of an evening plaza, stands up, unfolds and unfolds until it is a shop; the shutter rolls up on a warm boutique; we walk in, and on the counter lies the same phone: the clip begins again. Metres."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from real import *
DUR = 12.2; PW, PH_ = .0775, .16; W, H = PW * 48, PH_ * 24; Y0 = 5.4; ART = os.path.join(HERE, 'art/shop'); T_IN = 7.10                  # the shop's place; when we walk in
N = round(DUR * FPS) + 2; T = np.arange(N) / FPS
TAU = T
STEPS = [('w', 2), ('h', 2), ('w', 2), ('h', 2), ('w', 2), ('h', 2), ('w', 2), ('h', 3), ('w', 3)]; T0 = [1.22, 1.52, 1.80, 2.04, 2.25, 2.44, 2.61, 2.76, 2.92]; T_END = 3.10


def tk(keys, blur=0): 
    """A track on the scene's own clock."""
    a = track(keys, 12, blur); return np.stack([np.interp(TAU, np.arange(len(a)) / FPS, a[:, i]) for i in range(a.shape[1])], 1)
class on(tuple):
    """(from, until, poses): shown only between two moments of the scene's clock. Hidden, never moved away, so the blur stays true."""
    def __new__(c, a, b, m): return tuple.__new__(c, (a, b, m))
_bake_mats = bake_mats
def bake_mats(o, m):
    if not isinstance(m, on): return _bake_mats(o, m)
    a, b, m = m; _bake_mats(o, m); hid = np.where((TAU >= a) & (TAU < b), 0, 1)
    for q in [o, *o.children_recursive]:
        if q.type != 'EMPTY': bake(q, 'hide_render', hid)


def wetground(hdri, h=1.62, k=1.0, R=11.0):
    """The plaza's own paving, laid flat from the photograph: it takes shadows and the shop's light, and it is wet."""
    m = D.materials.new('ground'); m.use_nodes = True; nt = NT(m.node_tree); I = bsdf(m).inputs; g = nt.n('NewGeometry').outputs['Position']; v = nt.n('VectorMath', _operation='SUBTRACT'); nt.link(g, v.inputs[0]); v.inputs[1].default_value = (0, 0, h); mp = nt.n('Mapping', Vector=nt.n('VectorMath', _operation='NORMALIZE').outputs[0], Rotation=(0, 0, rad(TURN))); nt.link(v.outputs[0], mp.inputs[0].links[0].from_node.inputs[0]); et = nt.n('TexEnvironment', _image=D.images.load(os.path.join(PH, hdri), check_existing=True)); nt.link(mp.outputs[0], et.inputs[0])
    s = nt.n('VectorMath', _operation='SCALE'); nt.link(nt.n('HueSaturation', Color=et.outputs[0], Saturation=.45).outputs[0], s.inputs[0]); s.inputs['Scale'].default_value = k; lum = nt.n('RGBToBW', Color=et.outputs[0]).outputs[0]; pv = 'precast_stone_paving'; tv = nt.n('Mapping', Vector=g, Rotation=(0, 0, rad(-7)), Scale=(1 / 2.9,) * 3).outputs[0]; near = nt.n('MapRange', Value=nt.n('VectorMath', _operation='DISTANCE').outputs['Value'], From__Min=3.2, From__Max=6.5, To__Min=1.0, To__Max=0.0, _interpolation_type='SMOOTHSTEP'); dn = near.inputs['Value'].links[0].from_node; nt.link(g, dn.inputs[0]); dn.inputs[1].default_value = (0, Y0 - 1.2, 0); near = near.outputs[0]
    st = nt.n('HueSaturation', Color=nt.n('Gamma', Color=phmap(nt, pv, tv, 'diffuse', 'sRGB', False), Gamma=1.5).outputs[0], Saturation=.55, Value=.72).outputs[0]; mx = nt.nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.link(near, mx.inputs[0]); nt.link(s.outputs[0], mx.inputs[6]); nt.link(st, mx.inputs[7]); nt.link(mx.outputs[2], I['Base Color']); disp = phmap(nt, pv, tv, 'displacement', 'Non-Color', False)
    p1 = nt.n('TexNoise', Vector=g, Scale=.55, Detail=5.0, Distortion=.4).outputs[0]; pud = nt.n('MapRange', Value=p1, From__Min=.50, From__Max=.64, To__Min=.40, To__Max=.035, _interpolation_type='SMOOTHSTEP').outputs[0]; nt.link(pud, I['Roughness']); I['Specular IOR Level'].default_value = .75; nt.link(nt.n('Bump', Height=nt.math('ADD', nt.math('MULTIPLY', disp, near), nt.math('MULTIPLY', nt.math('MULTIPLY', lum, nt.math('SUBTRACT', 1.0, near)), 3.0)), Strength=nt.math('ADD', nt.math('MULTIPLY', pud, 2.2), .02), Distance=.006).outputs[0], I['Normal'])
    sp = nt.n('SeparateXYZ', Vector=g); r = nt.math('SQRT', nt.math('ADD', nt.math('MULTIPLY', sp.outputs[0], sp.outputs[0]), nt.math('MULTIPLY', sp.outputs[1], sp.outputs[1]))); I_a = nt.n('MapRange', Value=r, From__Min=R * .72, From__Max=R, To__Min=1.0, To__Max=0.0, _interpolation_type='SMOOTHSTEP').outputs[0]; nt.link(I_a, I['Alpha']); a = np.linspace(0, 2 * math.pi, 97)[:-1]; me = D.meshes.new('ground'); me.from_pydata([(R * math.cos(q), R * math.sin(q), 0) for q in a], [], [tuple(range(96))]); return add('ground', me, [m])
TURN = 240


def build():
    if '--place' in sys.argv: place('evening_museum_courtyard_8k.hdr', 1.0, TURN); wetground('evening_museum_courtyard_8k.hdr', k=.55); rbox('t', (W, 1.8, H), .02, 2, mat('t', '#888888'), (0, Y0 + .9, H / 2)); camera([[0, 0, -2.6, 1.6, 0, Y0, 2.1, 24], [DUR, 0, -2.6, 1.6, 0, Y0, 2.1, 24]], DUR); return
    rng = np.random.default_rng(5); place('evening_museum_courtyard_8k.hdr', .40, TURN, gamma=1.5, sat=.80); wetground('evening_museum_courtyard_8k.hdr', k=.66)
    ti = mat('ti', '#6d6259', rough=.28, metal=1.0, grain=[40, .05]); dark = mat('dark', '#0d0a0a', rough=.35, coat=.5)
    # ── the phone: buzzes, then stands up ──
    ph = phone('ph', PH_, os.path.join(ART, 'msg.png'), None, 2.2, frame='#a1927f', back='#241a17'); buzz = np.where(((TAU > .10) & (TAU < .38)) | ((TAU > .50) & (TAU < .80)), 1, 0); lie = tk([[0, 1], [.98, 1], [1.17, 0, 'back']])[:, 0]; hop = tk([[0, 0], [.96, 0], [1.08, .10, 'out'], [1.18, 0, 'in']])[:, 0]; yaw = tk([[0, 9], [.10, 9], [.38, 5], [.50, 5], [.80, 1.5], [1.15, 0]])[:, 0]; ms = []
    for f in range(N): b = buzz[f]; ms.append(Matrix.Translation((.0004 * b * math.sin(T[f] * 560), Y0 - .002 * b * math.sin(T[f] * 470), hop[f] + .006 * lie[f])) @ Euler((0, 0, rad(yaw[f] + .5 * b * math.sin(T[f] * 610)))).to_matrix().to_4x4() @ Euler((rad(-90 * lie[f]), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation((0, 0, PH_ / 2 * (1 - 0 * lie[f]))) @ Matrix.Translation((0, 0, 0)))
    wat = mat('water', '#ffffff', rough=0, trans=1.0, ior=1.33); dr = np.random.default_rng(3); V, F_ = [], []; bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12); b0 = bpy.context.object; bv = np.array([v.co for v in b0.data.vertices]); bf = [tuple(p.vertices) for p in b0.data.polygons]; D.objects.remove(b0)
    def drops(parent, name, n=150):
        V, F_ = [], []; pts = []
        while len(pts) < n:
            r = .0004 + .0019 * dr.random() ** 3.2; p = (dr.uniform(-.034, .034), dr.uniform(-.075, .075))
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) > (r + q[2]) * 1.15 for q in pts): pts.append((*p, r))
        for x_, z_, r in pts: k = len(V) * len(bv); a_ = dr.uniform(.85, 1.18); V.append(np.stack([bv[:, 0] * r * a_ + x_, np.minimum(bv[:, 2] * r * -.55, 0) - PH_ * .0262, bv[:, 1] * r / a_ + z_], 1)); F_ += [tuple(i + k for i in f) for f in bf]
        me = D.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], F_); o = add(name, me, [wat], parent); me.shade_smooth(); return o
    drops(ph, 'drops'); bake_mats(ph, on(-1, T0[0], ms))
    # ── it unfolds: every step a copy of itself swings out on a hinge ──
    def face(name, img, w, h, u0, v0, u1, v1, d, front=True):
        """A thin plate with a lit page on its front and the phone's metal back, centred on its own origin."""
        o = rbox(name, (w, d, h), min(.004, d * .3), 2, ti); q = D.meshes.new(name + 's'); e = min(.0035, w * .03); q.from_pydata([(-w / 2 + e, -d / 2 - .0006, -h / 2 + e), (w / 2 - e, -d / 2 - .0006, -h / 2 + e), (w / 2 - e, -d / 2 - .0006, h / 2 - e), (-w / 2 + e, -d / 2 - .0006, h / 2 - e)], [], [(0, 1, 2, 3)]); uv = q.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [u0, v0, u1, v0, u1, v1, u0, v1]); add(name + 's', q, [img], o); return o
    IM = {}; 
    def page(asp): n = 'tall' if asp < .7 else 'wide'; IM.setdefault(n, screen_mat(n, os.path.join(ART, n + '.png'), 1.9, rough=.16)); return IM[n]
    w, h, x = PW, PH_, 0.0; end = T0[1:] + [T_END]
    for i, (ax, k) in enumerate(STEPS):
        W2, H2 = (w * k, h) if ax == 'w' else (w, h * k); im = page(W2 / H2); d = .009 + .0035 * i; a, b = T0[i], end[i]; fl = tk([[0, 0], [a, 0], [a + (b - a) * .86, 1, 'io'], [b, 1]])[:, 0]
        if ax == 'w':
            nf = 2 if k == 3 else 1; u = 1 / k; j0 = 1 if k == 3 else 0; cx = -(W2 - w) / 2 * (0 if k == 3 else 1); st = face(f's{i}', im, w, h, j0 * u, 0, (j0 + 1) * u, 1, d); sh = lambda q: cx * q; bake_mats(st, on(a, b, [Matrix.Translation((sh(fl[f]), Y0, h / 2)) for f in range(N)]))
            for s in ((1, -1) if k == 3 else (1,)):
                jj = (2 if s > 0 else 0) if k == 3 else 1; fp = face(f'f{i}{s}', im, w, h, jj * u, 0, (jj + 1) * u, 1, d); bake_mats(fp, on(a, b, [Matrix.Translation((sh(fl[f]) + s * w / 2, Y0 - d / 2, h / 2)) @ Euler((0, 0, rad(-s * 179 * (1 - fl[f])))).to_matrix().to_4x4() @ Matrix.Translation((s * w / 2, d / 2, 0)) for f in range(N)]))
        else:
            u = 1 / k; st = face(f's{i}', im, w, h, 0, 0, 1, u, d); bake_mats(st, on(a, b, [Matrix.Translation((0, Y0, h / 2)) for f in range(N)])); par = None
            for j in range(1, k):
                fp = face(f'f{i}{j}', im, w, h, 0, j * u, 1, (j + 1) * u, d); g = np.clip(fl * (k - 1) - (j - 1), 0, 1) if k > 2 else fl; g0 = np.clip(fl * (k - 1), 0, 1) if k > 2 else fl; ms = []
                for f in range(N):
                    if j == 1: M_ = Matrix.Translation((0, Y0 - d / 2, h)) @ Euler((rad(179 * (1 - g[f])), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation((0, d / 2, h / 2))
                    else: M1 = Matrix.Translation((0, Y0 - d / 2, h)) @ Euler((rad(179 * (1 - g0[f])), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation((0, d / 2, h / 2)); M_ = M1 @ Matrix.Translation((0, -d / 2 - .002 * (1 - g[f]), h / 2)) @ Euler((rad(179 * (1 - g[f])), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation((0, d / 2, h / 2))
                    ms.append(M_)
                bake_mats(fp, on(a, b, ms))
        w, h = W2, H2
    # ── the last page is a shutter: it rolls up into the case over the shop ──
    CASE = 3.02; CX, CY, CZ = -.93, Y0 + 1.20, 1.09; m = screen_mat('shut', os.path.join(ART, 'wide.png'), 1.9, rough=.2); nt = NT(m.node_tree); up = tk([[0, 0], [3.62, 0], [3.78, .10, 'in'], [4.36, 1.02, 'io']])[:, 0] * H; z = nt.n('SeparateXYZ', Vector=nt.n('NewGeometry').outputs['Position']).outputs[2]; v = nt.n('Value'); bake_sock(m, v.outputs[0], np.where(TAU > 3.62, CASE + .02, 99)); nt.link(nt.math('LESS_THAN', z, v.outputs[0]), bsdf(m).inputs['Alpha']); wv = nt.n('TexWave', Vector=nt.n('TexCoord').outputs['Object'], Scale=3.2, _bands_direction='Z', _wave_profile='SIN').outputs[0]; bp = nt.n('Bump', Height=wv, Distance=.03); bake_sock(m, bp.inputs['Strength'], tk([[0, 0], [3.3, 0], [3.5, .9]])[:, 0]); nt.link(bp.outputs[0], bsdf(m).inputs['Normal'])
    q = D.meshes.new('shut'); q.from_pydata([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, 0, H), (-W / 2, 0, H)], [], [(0, 1, 2, 3)]); uv = q.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); sh = add('shut', q, [m]); bake_mats(sh, on(T_END, 4.4, [Matrix.Translation((0, Y0 - .045, up[f])) for f in range(N)])); bar = rbox('bar', (W - .02, .05, .07), .012, 2, ti); bake_mats(bar, on(T_END, 4.4, [Matrix.Translation((0, Y0 - .045, up[f] + .035)) for f in range(N)]))
    # ── the shop behind it ──
    S_ = empty('S'); wal = surf('walnut', 'smoked_walnut_veneer', .55, '#d9b48e', 1.0, .8, .5, .004, coat=.25, turn=(0, 90, 0)); clay = surf('clay', 'clay_plaster', .6, '#f6efe4', .8, 1, .6, .006, sat=.45); ter = surf('ter', 'terrazzo_tiles', .8, '#f4f0ea', 1.1, .5, .2, .002, sat=.35); br = gold('br', .22); green = mat('green', '#16241d', rough=.42, coat=.3)
    P = lambda n, s, loc, mt, r=.012: rbox(n, s, r, 2, mt, loc, S_); DP = 2.1; y = lambda d: Y0 + d
    P('floor', (W, DP + .25, .10), (0, y(DP / 2 - .05), .05), ter); P('step', (W + .3, .34, .06), (0, y(-.16), .03), ter); P('backw', (W, .1, H - .3), (0, y(DP), H / 2 - .1), clay); P('ceil', (W, DP, .1), (0, y(DP / 2 + .03), CASE + .12), mat('ceil', '#2a1d15', rough=.7)); P('head', (W, .30, H - CASE), (0, y(.12), CASE + (H - CASE) / 2), green); P('roof', (W + .16, .44, .07), (0, y(.06), H + .02), br, .01); P('lip', (W + .04, .36, .035), (0, y(.09), CASE), br, .006)
    for s in (-1, 1):
        P('pil', (.26, .34, CASE), (s * (W / 2 - .13), y(.14), CASE / 2), wal); P('side', (.08, DP, H - .3), (s * (W / 2 - .04), y(DP / 2), H / 2 - .15), clay); P('kick', (.29, .37, .16), (s * (W / 2 - .13), y(.14), .16), br, .006)
        for i in range(5): cyl('flute', .013, CASE - .5, br if i == 2 else wal, (s * (W / 2 - .13) + (i - 2) * .046, y(-.03), CASE / 2 + .05), seg_=16, parent=S_)
    # window on the right, open door on the left
    gl = mat('glass', '#ffffff', rough=.0, trans=1.0, ior=1.02, spec=.6); P('sill', (1.95, .26, .62), (W / 2 - .26 - .975, y(.14), .41), wal); P('sillt', (1.95, .32, .03), (W / 2 - .26 - .975, y(.13), .735), br, .005)
    for x_ in (W / 2 - .28, W / 2 - .26 - 1.95): P('mul', (.045, .06, CASE - .75), (x_, y(.12), .75 + (CASE - .75) / 2), br, .006)
    P('mulh', (1.95, .05, .035), (W / 2 - .26 - .975, y(.12), 2.42), br, .006); P('dorh', (1.24, .05, .035), (-W / 2 + .26 + .62, y(.12), 2.42), br, .006)
    # shelves with goods
    cer = mat('cer', '#efe3d1', rough=.55, bump=[30, .15]); dkc = mat('dkc', '#3a221a', rough=.35, coat=.4); amb = mat('amb', '#c9761f', rough=.02, trans=.9, ior=1.45, coat=1); goods = [('ceramic_vase_01', .30, None), ('brass_vase_03', .32, None), ('ceramic_vase_02', .26, None), ('jug_01', .24, cer), ('brass_vase_01', .26, None), ('ceramic_vase_03', .30, None), ('brass_pot_01', .2, None), ('lambis_shell', .16, None)]
    def bottle(x_, y_, z_, s=1.0, mt=amb): rbox('bot', (.11 * s, .055 * s, .13 * s), .014 * s, 3, mt, (x_, y_, z_ + .065 * s), S_); cyl('cap', .024 * s, .05 * s, br, (x_, y_, z_ + .158 * s), seg_=32, bevel=.004, parent=S_)
    for j, z_ in enumerate((.86, 1.36, 1.86, 2.36)):
        P('shelf', (W - .5, .30, .035), (0, y(DP - .22), z_), wal); lm = area(f'sl{j}', (0, y(DP - .36), z_ - .03), (W - .7, .03), 1, (0, y(DP - .2), z_ - .4), '#ffe9cf', glossy=False); lm['pw'] = 9.0
        for i in range(7):
            x_ = -1.45 + i * .48 + rng.uniform(-.04, .04)
            if (i + j) % 2: g_ = goods[(i * 3 + j) % 8]; scan(g_[0], g_[1], g_[2], (x_, y(DP - .24), z_ + .018), rng.uniform(0, 360), S_)
            else: [bottle(x_ + e * .13 - .06, y(DP - .24), z_ + .018, rng.uniform(.85, 1.15), amb if (i + j) % 4 else dkc) for e in range(2)]
    # the window's own show: a big bottle on a stone, small ones round it
    wx = W / 2 - 1.24; cyl('ped', .27, .30, surf('trav', 'beige_wall_001', .8, '#f2e2ca', 1, 1, .5, .004), (wx, y(.36), .90), seg_=96, bevel=.01, parent=S_); bottle(wx, y(.36), 1.05, 3.4); bottle(wx - .55, y(.34), .75, 1.5, dkc); bottle(wx + .55, y(.34), .75, 1.6); scan('ceramic_vase_02', .34, None, (wx + .74, y(.45), .75), 0, S_); scan('brass_vase_03', .4, None, (wx - .78, y(.45), .75), 0, S_)
    ph2 = phone('ph2', PH_, os.path.join(ART, 'open.png'), None, 2.2, frame='#a1927f', back='#241a17'); b2 = np.where((T > 9.50) & (T < 9.80) | (T > 9.92) & (T < 10.22), 1, 0); ms = [Matrix.Translation((CX + .0004 * b2[f] * math.sin(T[f] * 560), CY, CZ + .006)) @ Euler((0, 0, rad(7 - 3.5 * np.cumsum(b2)[f] / b2.sum() + .5 * b2[f] * math.sin(T[f] * 610)))).to_matrix().to_4x4() @ Euler((rad(-90), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation((0, 0, PH_ / 2)) for f in range(N)]; bake_mats(ph2, on(T_END, 99, ms))
    P('count', (1.0, .5, .95), (-.95, y(1.35), .575), wal); P('countt', (1.08, .56, .04), (-.95, y(1.35), 1.07), ter); scan('potted_plant_04', .42, None, (-1.28, y(1.45), 1.09), 30, S_); scan('pachira_aquatica_01', 1.7, None, (1.42, y(1.35), .10), 0, S_)
    for x_ in (-.95, wx): scan('hanging_industrial_lamp', .62, None, (x_, y(.85), 2.42), 0, S_); lm = area('pl', (x_, y(.85), 2.42), (.22, .22), 1, (x_, y(.85), 0), '#ffe6c6', 'DISK'); lm['pw'] = 34.0
    lm = area('ceil', (0, y(.95), CASE), (3.0, 1.4), 1, (0, y(.9), 0), '#ffeedb', glossy=False); lm['pw'] = 60.0; lm = area('win', (wx, y(.02), CASE - .1), (1.7, .06), 1, (wx, y(.5), 1.0), '#fff0de', glossy=False); lm['pw'] = 26.0
    lm = area('spill', (0, y(-.25), CASE - .05), (3.0, .2), 1, (0, y(-1.6), 0), '#ffdcb6', glossy=False); lm['pw'] = 30.0; bake_mats(S_, on(T_END, 99, [Matrix.Identity(4)] * N))
    # the sign: letters rise out of the case, then light
    lit = mat('lit', '#fff3df', rough=.4, emit='#ffdca8', emit_power=0); fk = lambda a: tk([[0, 0], [a, 0], [a + .03, 1], [a + .07, .1], [a + .15, .1], [a + .18, 1], [a + .22, .45], [a + .30, 1]])[:, 0]; bake_sock(lit, bsdf(lit).inputs['Emission Strength'], fk(4.95) * 7.0); sg, ls = word('sg', 'متجرك', .62, .07, .006, [lit, br], 800); zc = CASE + (H - CASE) / 2
    bpy.context.view_layer.update(); bb = [o.matrix_world @ Vector(c) for o in ls for c in o.bound_box]; zz = [v.z for v in bb]; k_ = .56 / (max(zz) - min(zz)); sg.scale = (k_,) * 3; zm = (min(zz) + max(zz)) / 2 * k_; sg.parent = S_; pop = tk([[0, 0], [4.42, 0], [4.66, 1, 'back']])[:, 0]; bake_mats(sg, [Matrix.Translation((0, y(-.02 - .10 * pop[f] + .12 * (1 - pop[f])), zc - zm)) @ Matrix.Scale(k_, 4) for f in range(N)]); [bake(o, 'hide_render', np.where(TAU > 4.42, 0, 1)) for o in ls]
    for a, o in enumerate(o for o in list(D.objects) if o.type == 'LIGHT' and o.get('pw')): bake(o.data, 'energy', np.maximum(1e-4, fk(4.30 + .07 * (a % 5)) * o['pw']))
    sl = area('signl', (0, y(-.75), zc + .1), (2.4, .1), 1, (0, y(0), zc), '#ffd9a4', glossy=False); bake(sl.data, 'energy', np.maximum(1e-4, fk(4.95) * 16))
    # the awning shoots out; plants, table and chairs slide out from the sides
    cl = surf('canv', 'rough_linen', 1.2, '#fff6ea', 1.0, 1, .4, .003, sat=0); aw = tk([[0, 0], [4.50, 0], [4.86, 1, 'back']])[:, 0]; seg = 24; xs = np.linspace(-W / 2 - .06, W / 2 + .06, seg * 4 + 1); me = D.meshes.new('awn'); prof = [(0, 0), (-.33, -.10), (-.66, -.22), (-1.0, -.36), (-1.005, -.52)]; vs = [(x_, p[0], p[1] - (.05 * abs(math.sin((x_ / (W + .12) + .5) * math.pi * 12)) if i == 4 else 0) * -1 - .0) for i, p in enumerate(prof) for x_ in xs]; n_ = len(xs); me.from_pydata(vs, [], [(i * n_ + j, i * n_ + j + 1, (i + 1) * n_ + j + 1, (i + 1) * n_ + j) for i in range(4) for j in range(n_ - 1)]); stripe = surf('canv2', 'rough_linen', 1.2, '#2c4234', 1.0, 1, .4, .003, sat=0); A = add('awn', me, [stripe, cl], S_); me.polygons.foreach_set('material_index', [1 if i == 3 else 0 for i in range(4) for j in range(n_ - 1)]); so = A.modifiers.new('t', 'SOLIDIFY'); so.thickness = .012
    bake_mats(A, [Matrix.Translation((0, y(-.04), CASE - .02)) @ Matrix.Diagonal((1, max(.01, aw[f] * .95), max(.01, .25 + .75 * aw[f]), 1)) for f in range(N)]); bake(A, 'hide_render', np.where(TAU > 4.5, 0, 1))
    def slide(o, a, frm, to, turn=0): q = tk([[0, 0], [a, 0], [a + .34, 1, 'back']])[:, 0]; bake_mats(o, [Matrix.Translation(Vector(frm).lerp(Vector(to), q[f])) @ Euler((0, 0, rad(turn + 60 * (1 - q[f])))).to_matrix().to_4x4() @ Matrix.Scale(max(.02, min(1, q[f] * 1.6)), 4) for f in range(N)]); [bake(k, 'hide_render', np.where(TAU > a, 0, 1)) for k in o.children_recursive if k.type != 'EMPTY']
    e1 = empty('e1'); scan('planter_box_01', .42, None, (0, 0, 0), 90, e1); scan('potted_plant_02', .85, None, (0, 0, .28), 0, e1); slide(e1, 4.98, (-W / 2 + .3, Y0 + .3, 0), (-W / 2 + .12, Y0 - .55, 0)); e2 = empty('e2'); scan('potted_plant_01', 1.35, None, (0, 0, 0), 40, e2); slide(e2, 5.12, (W / 2 - .3, Y0 + .3, 0), (W / 2 - .02, Y0 - .5, 0)); e3 = empty('e3'); scan('outdoor_table_chair_set_01', None, None, (0, 0, 0), 0, e3, width=1.7); slide(e3, 5.28, (.9, Y0 + .5, 0), (1.42, Y0 - 1.05, 0), 20)
    # ── light: the page lights the stones; the camera: a person with a phone ──
    lamp = area('lamp', (-1.5, Y0 + 2.4, 1.9), (.35, .35), 34, (0, Y0, 0), '#ffb56b', 'DISK'); bake(lamp.data, 'energy', np.maximum(1e-4, 34 * tk([[0, 1], [2.3, 1], [2.9, 0]])[:, 0]))      # a street lamp behind: a warm rim on the phone and on the wet stone
    pg = area('pg', (0, Y0 - .1, .5), (1, 1), 1, (0, Y0 - 3, 0), '#ffc890', glossy=False); sz = tk([[0, .05], [1.2, .08], [3.1, 1.0]])[:, 0]; bake(pg.data, 'energy', np.maximum(1e-5, np.where((TAU > 1.1) & (TAU < 3.95), 26 * sz ** 2, 1e-5)))
    first = [.035, Y0 - .12, .235, .002, Y0 + .082, .008, 34]; keys = [[0, *first], [.95, .02, Y0 - .14, .22, .002, Y0 + .075, .02, 34, 'io'], [1.35, .05, Y0 - .52, .25, 0, Y0, .10, 34, 'in'], [1.85, .09, Y0 - .88, .42, 0, Y0, .175, 31, 'lin'], [2.25, .12, Y0 - 1.42, .66, 0, Y0, .33, 28, 'lin'], [2.65, .13, Y0 - 2.7, 1.05, 0, Y0, .70, 26, 'lin'], [2.95, .10, Y0 - 4.7, 1.45, 0, Y0, 1.55, 24.5, 'lin'], [3.3, .05, Y0 - 5.8, 1.62, 0, Y0, 1.95, 24, 'out'], [4.4, -.12, Y0 - 6.1, 1.64, 0, Y0, 1.98, 24, 'io'], [5.7, -.30, Y0 - 5.7, 1.64, 0, Y0, 1.98, 24, 'io'], [T_IN, -.50, Y0 - 4.6, 1.63, -.15, Y0 + .3, 1.86, 24, 'io'], [8.20, -.86, Y0 - .9, 1.62, -.70, Y0 + 2.2, 1.56, 24, 'io'], [8.90, -.80, CY - .62, 1.62, CX + .02, CY + .25, 1.12, 26, 'io'], [9.60, CX + .035, CY - .125, CZ + .24, CX + .002, CY + .080, CZ + .008, 34, 'io'], [DUR, CX + .035, CY - .12, CZ + .235, CX + .002, CY + .082, CZ + .008, 34, 'io']]
    walk = [[t_, .10] for t_ in np.arange(T_IN - .35, 8.75, .47)]
    hand(keys, DUR, .09, sway=0, tilt=.16, jolt=[[1.0, .8], [1.20, .5]] + [[a, .35] for a in end[:-1]] + [[3.10, 1.5], [4.36, .5], [5.5, .2]] + walk, fstop=[[0, 9], [1.0, 9], [1.5, 3.2], [2.6, 8], [8.15, 8], [8.95, 4], [9.65, 9], [DUR, 9]], focus=[[0, 0, Y0 + .05, 0], [1.2, 0, Y0, .08], [3, 0, Y0, 1.5], [T_IN, 0, Y0, 1.5], [8.05, CX, CY + .8, 1.3], [8.75, CX, CY + .05, CZ], [DUR, CX, CY + .05, CZ]], shutter=float(os.environ.get('SHUT', 1.0)))


if __name__ == '__main__': run(build, DUR, samples=8, look='AgX', contrast='Medium High Contrast', exposure=.55, bounces=4, noise=.04)
