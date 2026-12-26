"""Film 6 «الساعة»: inside a mechanical watch: dark steel, rubies, gold wheels that really turn. «كل تفصيلة» lands letter by letter on the ticks. Then the dial flies in
from behind the camera, everything snaps together, and the watch's face is a website, scrolled by its own crown. «تفرق.» 14.2 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
DUR = 14.2; ART = os.path.join(HERE, 'art'); TICK = .2
T_WORD, T_ASM, T_DIAL, T_BEZEL, T_CROWN, T_STRAP, T_ON, T_W2, T_OFF, T_LOGO = 1.4, 4.05, 4.95, 5.20, 5.45, 5.60, 6.00, 8.05, 10.75, 11.55
DW, DH = 3.5, 4.4; FL = -4.05      # the dial, and the floor it stands on


def gear(name, teeth, r, thick, m, tooth=.075, hub=.16, spokes=5, rim=.12, point=False, parent=None):
    """A real wheel: teeth, a rim, spokes and a hub, cut from one plate, with fine bevels. Its axis is y (it faces −y)."""
    out = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth; p = 2 * math.pi / teeth
        for da, rr in (((0, r - tooth), (.34, r - tooth * .9), (.46, r + .012), (.52, r)) if point else ((0, r - tooth), (.22, r - tooth), (.34, r - .012), (.44, r), (.56, r), (.66, r - .012), (.78, r - tooth))): out.append((rr * math.cos(a + da * p), rr * math.sin(a + da * p)))
    loops = [out]; r0, r1 = hub, r - tooth - rim
    if r1 > r0 + .08:
        w = .030 + .02 * r
        for i in range(spokes):
            a0, a1 = 2 * math.pi * i / spokes, 2 * math.pi * (i + 1) / spokes; g = lambda q: math.asin(min(.9, w / q)); n = 14; loops.append([(r1 * math.cos(lerp(a0 + g(r1), a1 - g(r1), u / n)), r1 * math.sin(lerp(a0 + g(r1), a1 - g(r1), u / n))) for u in range(n + 1)] + [(r0 * math.cos(lerp(a1 - g(r0), a0 + g(r0), u / 6)), r0 * math.sin(lerp(a1 - g(r0), a0 + g(r0), u / 6))) for u in range(7)])
    e = empty(name, parent=parent); o = add(name + '-g', curve_mesh(name, loops, thick, .008, 2), [m], e); o.rotation_euler = (rad(90), 0, 0); shade(o, 30); return e


def arm(name, pts, w, thick, y, m, parent=None):
    """A bridge: a smooth plate that runs through these pivots, round at each."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = math.dist(a, b); o = slab(f'{name}{i}', L + w, w, thick, w * .499, .014, m, parent, sup=2.0); o.rotation_euler = Euler((rad(90), 0, 0)).to_matrix().to_euler(); o.matrix_basis = Matrix.LocRotScale(Vector(((a[0] + b[0]) / 2, y + i * .0015, (a[1] + b[1]) / 2)), (Matrix.Rotation(-math.atan2(b[1] - a[1], b[0] - a[0]), 3, 'Y') @ Matrix.Rotation(rad(90), 3, 'X')).to_quaternion(), None)


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]; fl = lambda f: np.array([f(t) for t in T]); snap = lambda t, a, d=.34: 1 - out5((t - a + d) / d) if t < a else -.035 * math.exp(-(t - a) * 16) * math.sin((t - a) * 60)      # 1 far → 0 in place, with a tiny knock
    world('#1a2030', .32); fm = mat('floor', '#07080c', rough=.10, spec=.6, coat=.6, coat_rough=.03, grain=[1.4, .05]); rbox('floor', (80, 80, .2), 0, 1, fm, (0, 0, FL - .1)); wl = mat('wall', '#1a2030', rough=.75); rbox('wall', (80, .2, 50), 0, 1, wl, (0, 16, 15))
    steel = mat('steel', '#a9afbb', rough=.24, metal=1.0, grain=[46, .05]); dsteel = mat('dsteel', '#4b5160', rough=.28, metal=1.0, grain=[24, .06]); g1 = gold('gold', .17, grain=[60, .03]); g2 = gold('gold-soft', .27); blue = mat('blued', '#1d3f9e', rough=.16, metal=1.0); ruby = mat('ruby', '#c0062e', rough=.04, coat=1.0, emit='#ff0a3c', emit_power=.35, spec=.8)
    # Geneva stripes on the bridges: long shallow waves that catch the light one after the other
    gen = mat('geneva', '#8d94a3', rough=.22, metal=1.0); nt = NT(gen.node_tree); w = nt.n('TexWave', Vector=nt.n('TexCoord').outputs['Object'], Scale=2.6, Distortion=0.0); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.wave_profile = 'SAW'; nt.link(nt.n('Bump', Height=w.outputs[1], Strength=.5, Distance=.03).outputs[0], bsdf(gen).inputs['Normal'])
    # pearling on the main plate: rows of small polished circles
    pl = mat('pearl', '#3a4150', rough=.26, metal=1.0); nt = NT(pl.node_tree); o_ = nt.n('SeparateXYZ', Vector=nt.n('TexCoord').outputs['Object']); q = .21; cell = lambda v: nt.math('SUBTRACT', nt.math('FRACT', nt.math('DIVIDE', v, q)), .5); d = nt.math('SQRT', nt.math('ADD', nt.math('POWER', cell(o_.outputs[0]), 2.0), nt.math('POWER', cell(o_.outputs[1]), 2.0))); nt.link(nt.n('Bump', Height=nt.math('ADD', nt.math('MULTIPLY', d, .7), nt.math('MULTIPLY', nt.math('SINE', nt.math('MULTIPLY', d, 90.0)), .06)), Strength=.45, Distance=.05).outputs[0], bsdf(pl).inputs['Normal'])
    area('key', (-6, -9, 8), (3, 5), 900, (0, 0, 0), '#fff1de'); area('rim', (7, 3.5, 5), (1.5, 8), 900, (0, 0, 0), '#8fb0ff'); area('rim2', (-7, 4, 3), (1.2, 7), 500, (0, 0, 0), '#ffb27a'); area('top', (0, -1.5, 9), (6, 3), 420, (0, 0, 0), '#e6ecff')
    area('halo', (0, 9, 1.5), (2.5, 2.5), 3600, (0, 16, 2.6), '#5f78b8', glossy=False); area('halo2', (0, 10, -3), (12, 1), 900, (0, 16, -2), '#b0325a', glossy=False); area('strapl', (-3.5, -2, 8.5), (3, 2), 520, (0, 2.5, 3), '#ffe0d0')
    panel('p1', (-7, -9, 3), (1.6, 14), 8, (0, 0, 0), '#fff3e2'); panel('p2', (7.5, -7, 2), (.9, 14), 7, (0, 0, 0), '#cfdcff'); panel('p3', (0, -8, 11), (10, 2), 5, (0, 0, 0)); panel('p4', (-1.5, -16, 1), (.5, 9), 3, (0, 0, 0)); flag('n1', (3, -12, 0), (3, 14), (0, 0, 0))

    # ── the movement
    W = empty('watch'); slab_y = lambda n, w, h, d, r, m, y, bev=.02, par=None: setattr(slab(n, w, h, d, r, bev, m, par or W, (0, y, 0)), 'rotation_euler', (rad(90), 0, 0)); slab_y('plate', 3.66, 4.56, .16, .5, pl, .62)
    B, Cc, Th, Fo, Es, Ba = (-.68, 1.22), (.25, .86), (.95, .36), (.62, -.30), (.80, -.935), (-.60, -1.02)
    spin = lambda e, f: bake_mats(e, [Matrix.LocRotScale(e.location, Quaternion((0, 1, 0), rad(f(t))), None) for t in T]); at = lambda e, c, y: (setattr(e, 'location', (c[0], y, c[1])), e)[1]; step = lambda t: math.floor(t / TICK) + smooth((t / TICK - math.floor(t / TICK)) / .22)
    e = at(gear('barrel', 64, .84, .16, g2, .07, .30, 0, parent=W), B, .34); spin(e, lambda t: 14 * t); lathe('drum', [(0, 0), (.62, 0), (.64, .02), (.64, .05), (.60, .07), (.14, .07), (.12, .11), (0, .11)], steel, loc=(0, -.08, 0), parent=e).rotation_euler = (rad(90), 0, 0)
    e = at(gear('centre', 72, .74, .07, g1, .055, .15, 5, parent=W), Cc, .16); spin(e, lambda t: -26 * t); e = at(gear('third', 60, .62, .06, g1, .05, .13, 5, parent=W), Th, .03); spin(e, lambda t: 55 * t); e = at(gear('fourth', 54, .57, .06, g1, .05, .12, 4, parent=W), Fo, -.10); spin(e, lambda t: -95 * t)
    e = at(gear('escape', 15, .36, .05, steel, .12, .09, 4, .035, True, W), Es, -.02); spin(e, lambda t: 24 * step(t))
    # the balance: a gold rim with small screws, its hairspring breathing, swinging five times a second
    ba = at(empty('balance', parent=W), Ba, -.30); swing = lambda t: 135 * math.sin(math.pi * t / TICK); spin(ba, swing); o = add('bal-rim', curve_mesh('bal-rim', [[(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 120, endpoint=False)] for r in (.76, .66)], .12, .014, 3), [g1], ba); o.rotation_euler = (rad(90), 0, 0); shade(o, 30)
    for k in range(3): o = rbox(f'bal-s{k}', (.70, .06, .07), .015, 3, g1, (0, 0, 0), ba); a = 2 * math.pi * k / 3; o.matrix_basis = Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((.34, 0, 0))
    for k in range(12): a = 2 * math.pi * (k + .5) / 12; o = cyl(f'bal-w{k}', .035, .085, g2, seg_=20, bevel=.008, parent=ba); o.matrix_basis = Matrix.Rotation(-a, 4, 'Y') @ Matrix.Translation((.80, 0, 0)) @ Matrix.Rotation(rad(90), 4, 'Y')
    hs = tube('hair', [((.07 + .036 * a / (2 * math.pi)) * math.cos(a), 0, (.07 + .036 * a / (2 * math.pi)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi * 12, 620)], .0055, blue, parent=at(empty('hair-h', parent=W), Ba, -.43), res=2); bake_mats(hs, [Matrix.LocRotScale(None, Quaternion((0, 1, 0), rad(swing(t) * .30)), Vector((1 + .06 * math.sin(math.pi * t / TICK),) * 3)) for t in T])
    lv = at(empty('lever', parent=W), (.24, -.985), -.16); rbox('lever-b', (.74, .05, .07), .02, 3, steel, (-.05, 0, 0), lv); rbox('lever-a', (.07, .05, .40), .02, 3, steel, (.26, 0, 0), lv); [rbox(f'lever-r{s}', (.11, .06, .05), .008, 2, ruby, (.32, 0, s * .17), lv) for s in (-1, 1)]; bake_mats(lv, [Matrix.LocRotScale(lv.location, Quaternion((0, 1, 0), rad(5.5 * max(-1, min(1, 6 * math.sin(math.pi * t / TICK + .4))))), None) for t in T])
    # bridges, jewels in gold rings, blued screws
    arm('br1', [(-1.52, .42), Cc, Th, (1.50, .95)], .36, .10, -.24, gen, W); arm('br2', [Th, Fo, Es, (1.45, -1.55)], .32, .10, -.26, gen, W); arm('br3', [(-1.45, -1.90), Ba], .34, .10, -.52, gen, W); arm('br4', [(-1.50, 1.95), B, (.35, 1.95)], .38, .10, -.02, gen, W)
    def jewel(c, y, r):
        for n, prof, m in (('ch', [(r * .66, 0), (r, 0), (r, .035), (r * .9, .05), (r * .72, .05), (r * .66, .035)], g1), ('rb', [(0, .02), (r * .10, .02), (r * .13, .045), (r * .5, .055), (r * .66, .03), (r * .68, 0)], ruby)): o = lathe(f'j-{n}{c[0]:.2f}', prof, m, 64, (c[0], y, c[1]), W); o.rotation_euler = (rad(90), 0, 0)
    for c, y, r in ((Cc, -.292, .145), (Th, -.292, .125), (Fo, -.312, .12), (Es, -.312, .105), (Ba, -.572, .13), (B, -.072, .15)): jewel(c, y, r)
    for k, (x, z, y) in enumerate(((-1.52, .42, -.30), (1.50, .95, -.30), (1.45, -1.55, -.32), (-1.45, -1.90, -.58), (-1.50, 1.95, -.08), (.35, 1.95, -.08), (1.45, 1.75, .5), (-1.5, -.35, .5), (.25, -1.95, .5))): lathe(f'scr{k}', [(0, .05), (.075, .05), (.09, .038), (.09, 0)], blue, 40, (x, y, z), W).rotation_euler = (rad(90), 0, 0); rbox(f'slot{k}', (.16, .012, .018), 0, 1, mat('slot', '#05070c', rough=.6) if k == 0 else D.materials['slot'], (x, y - .0495, z), W).rotation_euler = (0, rad(37 * k), 0)

    # ── the case, and the parts that arrive
    rl = lambda w, h, r: rrect(w, h, r, 16)
    def ring(name, o_, i_, depth, y, m, bev, parent=W): o = add(name, curve_mesh(name, [rl(*o_), rl(*i_)], depth, bev, 5), [m], parent); o.rotation_euler = (rad(90), 0, 0); o.location = (0, y, 0); return shade(o, 30)
    ring('case', (4.42, 5.32, .92), (3.72, 4.62, .56), 1.28, .08, dsteel, .09); slab_y('back', 4.2, 5.1, .1, .85, dsteel, .74)
    for sx in (-1, 1):
        for sz in (-1, 1): o = rbox(f'lug{sx}{sz}', (.36, .62, .70), .12, 5, dsteel, (sx * 1.58, .34, sz * 2.86), W); o.rotation_euler = (rad(sz * 16), 0, 0)
    dial = empty('dial', parent=W); off = track([[0, 0], [6.75, 0], [7.55, .072, 'io'], [8.70, .072], [9.55, .150, 'io'], [DUR, .150]], DUR, .03)[:, 0]
    slab('dial-b', DW + .16, DH + .16, .06, .50, .015, mat('ink', '#030305', rough=.2, coat=1.0), dial, (0, .035, 0)).rotation_euler = (rad(90), 0, 0); scr = slab('dial-s', DW, DH, .006, .44, 0, None, dial, (0, -.002, 0), n=16); scr.rotation_euler = (rad(90), 0, 0); uv_plane(scr, DW, DH); pth = os.path.join(ART, 'ph', 'jewelry.png'); iw, ih = D.images.load(pth, check_existing=True).size; pg = screen_mat('page', pth, 1.0, page=[(ih / iw) / (DH / DW), off]); scr.data.materials.append(pg)
    swap_mat(pg, os.path.join(ART, 'end-watch.png'), fl(lambda t: smooth((t - T_LOGO) / .25))); bake_sock(pg, bsdf(pg).inputs['Emission Strength'], fl(lambda t: 1.0 * smooth((t - T_ON) / .22) * (1 - .75 * math.exp(-max(0, t - T_LOGO) * 9) * (t >= T_LOGO))))
    bake_mats(dial, [Matrix.LocRotScale(Vector((0, -.66, 0)) + Vector((-.9 * u ** 1.2, -13.5 * u, 6.4 * u ** 1.5 + 2.2 * math.sin(math.pi * u))), Euler((rad(-58 * u), 0, rad(46 * u))), None) if (u := snap(t, T_DIAL, .92)) > 0 else Matrix.Translation((0, -.66 - u, 0)) for t in T])
    bz = empty('bezel-h', parent=W); ring('bezel', (4.30, 5.20, .88), (3.58, 4.48, .48), .16, 0, g1, .05, bz); bake(bz, 'location', fl(lambda t: -.60 - 12 * snap(t, T_BEZEL, .5)), index=1); bake(bz, 'rotation_euler', fl(lambda t: rad(150 * max(0, snap(t, T_BEZEL, .5)))), index=1)
    idx = [rbox(f'ix{k}', (.035, .03, .13 if k % 3 else .2), .008, 2, ivory_ if (ivory_ := D.materials.get('ivory') or mat('ivory', '#fff1da', rough=.3, coat=.6, emit='#fff1da', emit_power=.4)) else None, (0, 0, 0), bz) for k in range(12)]
    for k, o in enumerate(idx): a = 2 * math.pi * k / 12; x, z = math.sin(a), math.cos(a); s_ = min(1.97 / max(1e-6, abs(x)), 2.42 / max(1e-6, abs(z))); o.matrix_basis = Matrix.Translation((x * s_, -.088, z * s_)) @ Matrix.Rotation(a if abs(z * s_) > 2.4 or abs(x * s_) > 1.96 else a, 4, 'Y')
    turn = lambda t: 1.0 * (off[min(nf - 1, round(t * FPS))]) * 9000      # the crown's angle follows the page
    cr = empty('crown', parent=W); g = gear('crown-g', 34, .34, .30, g1, .035, .05, 0, parent=cr); g.rotation_euler = (0, 0, rad(90)); cyl('crown-n', .16, .3, g1, (-.2, 0, 0), (0, rad(90), 0), parent=cr); o = lathe('crown-r', [(0, .10), (.08, .09), (.15, .05), (.17, 0)], ruby, 48, (.15, 0, 0), cr); o.rotation_euler = (0, rad(90), 0)
    bake_mats(cr, [Matrix.LocRotScale(Vector((2.42 + 7 * snap(t, T_CROWN, .4), .16, 0)), Quaternion((1, 0, 0), rad(turn(t) + 500 * max(0, snap(t, T_CROWN, .4)))), None) for t in T])
    # the strap: burgundy leather on a loop, stitched in gold, closing like two hands
    lea = mat('leather', '#7a1730', rough=.42, spec=.5, coat=.12, coat_rough=.3, bump=None); nt = NT(lea.node_tree); vo = nt.n('TexVoronoi', Vector=nt.n('TexCoord').outputs['Object'], Scale=17.0); nt.link(nt.n('Bump', Height=vo.outputs['Distance'], Strength=.35, Distance=.02).outputs[0], bsdf(lea).inputs['Normal'])
    for s_ in (-1, 1):
        h = empty(f'strap{s_}', (0, .36, s_ * 2.70), W); n = 46; vs, fs, st = [], [], [[], []]; prof = [(-1, .0), (-.985, .62), (-.93, .92), (-.80, 1), (.80, 1), (.93, .92), (.985, .62), (1, 0), (.985, -.62), (.93, -.92), (.80, -1), (-.80, -1), (-.93, -.92), (-.985, -.62)]; np_ = len(prof)
        for i in range(n + 1):
            u = i / n; a = rad(58 + 122 * u); c = Vector((0, 3.05 - 3.55 * math.cos(a) - .36, 3.72 * math.sin(a) - 2.95 + .0)); c.z = 3.72 * math.sin(a) - 3.72 * math.sin(rad(58)) + .05; c.y = 3.55 * (math.cos(rad(58)) - math.cos(a)); ta = Vector((0, 3.55 * math.sin(a), 3.72 * math.cos(a))).normalized(); no = Vector((0, -ta.z, ta.y)); hw = lerp(1.36, 1.10, smooth(u * 1.6)); th = lerp(.23, .11, u) * (1 - .15 * (i == 0))
            for px, pz in prof: v = c + Vector((px * hw, 0, 0)) + no * pz * th; vs.append((v.x, v.y, v.z * s_))
            for k_, sx in ((0, -1), (1, 1)): v = c + Vector((sx * (hw - .15), 0, 0)) + no * (th + .004); st[k_].append((v.x, v.y, v.z * s_))
        for i in range(n): fs += [(i * np_ + k_, i * np_ + (k_ + 1) % np_, (i + 1) * np_ + (k_ + 1) % np_, (i + 1) * np_ + k_) for k_ in range(np_)]
        fs += [tuple(range(np_)), tuple(range(n * np_, (n + 1) * np_))]; me = D.meshes.new('strap'); me.from_pydata(vs, [], fs); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); add('strap-m', me, [lea], h, True); shade(D.objects['strap-m'] if s_ < 0 else h.children[0], 40)
        ln = [];
        for L in st:
            P = [Vector(L[0])]; [P.extend([Vector(a).lerp(Vector(b), j / 6) for j in range(1, 7)]) for a, b in zip(L, L[1:])]; ln += [P[j:j + 4] for j in range(3, len(P) - 4, 6)]
        tubes('stitch', ln, .014, g2, h, 2); bake_mats(h, [Matrix.LocRotScale(Vector((0, .36 + 2.0 * max(0, k_), s_ * (2.70 + 9 * k_))), Quaternion((1, 0, 0), rad(-s_ * 70 * max(0, k_))), None) for t in T for k_ in [snap(t, T_STRAP + (.0 if s_ > 0 else .12), .42)]])
    # the finished watch turns a little, all of it
    bake_mats(W, [Matrix.LocRotScale(Vector((0, 0, 0)), Euler((0, 0, rad(track_[f]))), None) for track_ in [track([[0, 0], [T_ASM, 0], [6.3, -16, 'io'], [8.2, 13, 'io'], [10.6, -9, 'io'], [T_LOGO + .1, 0, 'io'], [DUR, 5, 'out']], DUR, .15)[:, 0]] for f in range(nf)])

    # ── the words
    r1, w1 = word('w1', 'كل تفصيلة', .92, .20, .012, [ivory_, g1], 800, fit=2.3); r1.location = (0, -1.25, -.30); L1 = sorted(w1, key=lambda o: -o.location.x)
    for n_, o in enumerate(L1):
        c = o.location.copy(); t1 = T_WORD + n_ * TICK / 2; t2 = 3.72 + .03 * n_; ms = []
        for t in T: v = max(0, t - t2); a = clamp((t - t1) / .16); ms.append(Matrix.LocRotScale(c + Vector((c.x * 3.2 * v, -7 * v * v - (0 if t > t1 else 60) - 3.4 * (1 - a) ** 2, 2.2 * v - 11 * v * v)), Euler((rad(90 - 30 * (1 - a)), 0, 0)).to_quaternion() @ Quaternion((0, 0, 1), rad((((n_ * 37) % 9) - 4) * 60 * v)), None))
        bake_mats(o, ms)
    r2, w2 = word('w2', 'تفرق.', 1.7, .42, .024, [ivory_, g1], 800, fit=3.4); r2.location = (0, -4.6, FL + .02)
    for n_, o in enumerate(sorted(w2, key=lambda o: -o.location.x)):
        c = o.location.copy(); t1 = T_W2 + n_ * .07; t2 = T_OFF + n_ * .03; bake_mats(o, [Matrix.LocRotScale(c + Vector((0, -14 * max(0, t - t2) ** 2, (50 if t < t1 else 3.4 * max(0, 1 - ((t - t1) / .2) ** 2) if t < t1 + .2 else .10 * max(0, math.sin(min(1, (t - t1 - .2) / .17) * math.pi))) + 2.0 * max(0, t - t2) - 16 * max(0, t - t2) ** 2)), Euler((rad(90 + 200 * max(0, t - t2) ** 2), 0, 0)).to_quaternion(), None) for t in T])

    # ── the camera: at the balance, along the wheels, back for the word, out of the dial's way, round the watch
    camera(rise=[[0, 0], [7.4, 0], [8.5, .10], [11, .10], [12, .03], [15, .03]], keys=[[0, -.10, -2.75, -1.32, -.52, -.3, -1.02, 58], [.85, .75, -2.55, -.85, .28, -.2, -.72, 58, 'lin'], [1.40, 1.0, -3.9, .30, .22, -.2, -.05, 54, 'io'], [2.1, .55, -8.2, .55, 0, -.6, .05, 50, 'out'], [3.75, -.65, -7.7, .30, 0, -.6, .05, 50, 'lin'], [4.45, -1.5, -9.8, -1.0, 0, 0, .15, 46, 'io'], [5.05, -1.9, -11.2, -1.5, 0, 0, .0, 46, 'lin'], [6.0, -1.4, -12.4, -.9, 0, 0, -.10, 46, 'lin'],
            [7.3, .9, -11.0, .6, 0, 0, -.25, 46, 'io'], [8.0, 1.5, -13.6, .3, 0, 0, -1.10, 46, 'io'], [10.5, -1.2, -14.8, -.1, 0, 0, -1.30, 46, 'lin'], [11.6, -.8, -14.0, .2, 0, 0, -.35, 46, 'io'], [DUR, 0, -11.6, .5, 0, 0, -.12, 46, 'out']], dur=DUR, blur=.11,
           fstop=[[0, .55], [1.0, .6], [2.0, .9], [3.8, .9], [4.8, 1.4], [DUR, 1.5]], focus=[[0, -.58, -.55, -1.02], [.8, .55, -.25, -.6], [1.4, .4, -.3, 0], [2.0, 0, -1.3, 0], [3.7, 0, -1.3, 0], [4.4, 0, -.3, 0], [5, 0, -.5, 0], [7.9, 0, -.68, 0], [8.4, 0, -1.6, -1], [10.6, 0, -1.6, -1], [11.4, 0, -.68, 0], [DUR, 0, -.68, 0]], shake=[[T_DIAL, .010], [T_BEZEL, .004], [T_CROWN, .002], [T_STRAP, .003], [T_W2 + .2, .004], [T_LOGO, .003]])


if __name__ == '__main__': run(build, DUR)
