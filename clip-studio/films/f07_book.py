"""Film 7 «الكتاب»: a cloth-bound book, «قصتك» in gold foil. It opens and a paper shop pops up, its window is the site; a leaf turns and a phone rises among paper
flowers; another leaf, and the elyaweb logo stands up out of the fold. Everything is cut paper with a white core. 14.4 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
DUR = 14.4; ART = os.path.join(HERE, 'art'); PWD, PD, BT = 2.75, 3.9, .21; Z = .05 + BT      # a page's width and depth, half the block's thickness, the height of the open page
T_LAND, T_OPEN, T_SHOP, T_W, T_L1, T_PH, T_W2, T_L2, T_LOGO, T_NAME = .22, 1.25, 1.75, 2.75, 5.15, 5.75, 6.85, 10.35, 11.0, 12.1
arc = lambda cx, cz, r, a0, a1, n=14: [(cx + r * math.cos(rad(lerp(a0, a1, i / n))), cz + r * math.sin(rad(lerp(a0, a1, i / n)))) for i in range(n + 1)]
rect = lambda x0, x1, z0, z1, r=.04: [(x + (x0 + x1) / 2, y + (z0 + z1) / 2) for x, y in rrect(x1 - x0, z1 - z0, r, 8)]


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]; fl = lambda f: np.array([f(t) for t in T]); rng = np.random.default_rng(7)
    world('#f7f6ff', .62)
    def paper(n, c, **k):
        m = mat('p-' + n, c, rough=.82, spec=.25, sheen=.18, **k); nt = NT(m.node_tree); o = nt.n('TexCoord').outputs['Object']; a = nt.n('TexNoise', Vector=o, Scale=38.0, Detail=4.0).outputs[0]; b = nt.n('TexNoise', Vector=o, Scale=5.0, Detail=2.0).outputs[0]; nt.link(nt.n('Bump', Height=nt.math('ADD', a, nt.math('MULTIPLY', b, .7)), Strength=.22, Distance=.012).outputs[0], bsdf(m).inputs['Normal']); return m
    M = {n: paper(n, c) for n, c in dict(cream='#fff4e4', peach='#ffc9ab', pink='#f59bb0', blush='#fbd3d6', mint='#a9dcc3', green='#5fae8a', deep='#2f7d62', sky='#b5d6f2', lilac='#cdb9ee', butter='#ffd873', coral='#ff8368', core='#fffdf8').items()}
    br = gold('foil', .22); tb = mat('table', '#b9dcec', rough=.55, spec=.35, grain=[1.4, .05]); cove(tb, front=-40, back_=11, r=7)
    area('key', (-6.5, -5, 9), (2.2, 2.2), 1050, (0, 0, .8), '#fff0dc'); area('fill', (7, -8, 6), (6, 6), 260, (0, 0, 1.2), '#ffe3e8'); area('back', (3, 7, 8), (5, 2), 330, (0, 0, 1), '#ffeccd'); window((10, -9, 12), (-.5, 4, 2.6), size=(4.2, 6), panes=(2, 3), bar=.26, power=6500, dist=9.5, r=.2, turn=-8, color='#ffe2b8')

    def cut(name, loops, m, th=.035, parent=None, loc=(0, 0, 0), edge='core'):
        """A shape cut from card, drawn in x and z, standing on its own foot, its cut edges white."""
        o = add(name, curve_mesh(name, loops, th, .004, 1), [m, M[edge]], parent); o.rotation_euler = (rad(90), 0, 0); o.location = loc
        for p in o.data.polygons: p.material_index = 0 if abs(p.normal.z) > .6 else 1
        return shade(o, 30)
    def pop(name, x, y, t1, t2, hold=.62, amp=1.0, grow=False):
        """A hinge on the page: whatever hangs on it jumps up at t1 (or grows out of the page) and folds away at t2."""
        e = empty(name); ms = []
        for t in T:
            u = spring((t - t1) / hold, 1.7, 5.2) if t > t1 else 0; d = smooth((t - t2) / .26) if t > t2 else 0; s = max(1e-3, (u if grow else min(1, (t - t1) / .10 if t > t1 else 0)) * (1 - d)); a = 0 if grow else -86 * (1 - u) * amp
            ms.append(Matrix.LocRotScale(Vector((x, y, Z + .012)), Quaternion((1, 0, 0), rad(a - 80 * d * (not grow))), Vector((s,) * 3 if grow else ((1, 1, 1 - .9 * d) if t > t1 and d < 1 else (1e-3,) * 3))))
        bake_mats(e, ms); return e

    # ── the book: two halves of the block with their covers, a spine, and two leaves that turn
    root = empty('book'); drop = [(.95 * (1 - (t / T_LAND) ** 2) if t < T_LAND else .10 * max(0, math.sin(min(1, (t - T_LAND) / .20) * math.pi))) for t in T]; bake_mats(root, [Matrix.LocRotScale(Vector((0, 0, drop[f])), Euler((0, rad(1.6) * drop[f], rad(-5) * (1 - smooth(t / .5)))), None) for f, t in enumerate(T)])
    cl = mat('cloth', '#e98aa2', rough=.75, sheen=.5, spec=.2); nt = NT(cl.node_tree); o_ = nt.n('TexCoord').outputs['Object']; wv = [nt.n('TexWave', Vector=o_, Scale=26.0, Distortion=.6) for _ in (0, 1)]; wv[1].bands_direction = 'Y'; nt.link(nt.n('Bump', Height=nt.math('MULTIPLY', wv[0].outputs[1], wv[1].outputs[1]), Strength=.5, Distance=.012).outputs[0], bsdf(cl).inputs['Normal'])
    blk = mat('block', '#fff6e8', rough=.8); nt = NT(blk.node_tree); zz = nt.n('SeparateXYZ', Vector=nt.n('TexCoord').outputs['Object']).outputs[2]; nt.link(nt.mix(nt.math('MULTIPLY', nt.math('FRACT', nt.math('MULTIPLY', zz, 70.0)), .35), lin('#fff6e8'), lin('#cdb79c')), bsdf(blk).inputs['Base Color'])
    def half(e, sx, up, page):
        rbox(e.name + '-cov', (PWD + .12, PD + .20, .05), .018, 3, cl, (sx * (PWD + .12) / 2, 0, up * (BT + .025)), e); rbox(e.name + '-blk', (PWD, PD, BT), .012, 2, blk, (sx * PWD / 2, 0, up * BT / 2), e); rbox(e.name + '-pg', (PWD, PD, .006), .002, 1, page, (sx * PWD / 2, 0, -up * .003), e)
    L_ = empty('left', (0, 0, Z), root); half(L_, -1, -1, M['blush']); R_ = empty('right', (0, 0, Z), root); half(R_, -1, 1, M['peach']); op = lambda t: smoother((t - T_OPEN) / .85); bake_mats(R_, [Matrix.LocRotScale(Vector((0, 0, Z)), Quaternion((0, 1, 0), rad(180 * op(t))), None) for t in T])
    sp = rbox('spine', (.05, PD + .20, 2 * BT + .10), .02, 3, cl, (0, 0, 0), root); bake_mats(sp, [Matrix.LocRotScale(Vector((.055 * math.cos(p), 0, Z - (Z - .025) * math.sin(p))), Quaternion((0, 1, 0), p), None) for t in T for p in [rad(90) * op(t)]])
    r1, w1 = word('w1', 'قصتك', 1.5, .035, .006, [br], 800, fit=2.05, parent=R_); r1.rotation_euler = (rad(-90), 0, 0); r1.location = (-(PWD + .12) / 2, -.55, BT + .062); fr = add('foil-frame', curve_mesh('foil-frame', [rrect(2.35, 3.4, .14), rrect(2.29, 3.34, .11)], .02, .004, 1), [br], R_); fr.location = (-(PWD + .12) / 2, 0, BT + .053)
    st = json.load(open(os.path.join(ART, 'logo.json')))['shapes'][-1]['pts']; sx_, sy_ = [p[0] for p in st], [p[1] for p in st]; k_ = .34 / (max(sx_) - min(sx_)); so = add('foil-star', curve_mesh('foil-star', [[((x - (max(sx_) + min(sx_)) / 2) * k_, -(y - (max(sy_) + min(sy_)) / 2) * k_) for x, y in st]], .02, .003, 1), [br], R_); so.location = (-(PWD + .12) / 2, 1.05, BT + .055)

    def leaf(name, front, back_, t0, dur, lift):
        """A sheet that turns: it bends as it is pulled over, as real paper does (its poses are shape keys)."""
        nx, ny, K = 28, 6, 18; e = empty(name, (0, 0, Z + lift), root); th = .010; poses = []
        for k in range(K + 1):
            u = k / K; a = math.pi * (1 - u); bend = 1.25 * math.sin(math.pi * u) ** .9; x = z = 0.0; row = [(0, 0)]
            for i in range(nx): s = (i + .5) / nx; q = a + bend * (1 - s) ** 1.0 * 0 - bend * (s - .35) * (1 if u < .75 else (1 - u) / .25); x += math.cos(q) * PWD / nx; z += math.sin(q) * PWD / nx; row.append((x, max(z, .0)))
            poses.append(row)
        ys = np.linspace(-PD / 2, PD / 2, ny + 1); mesh = lambda row, off: [(x, y, z + off) for y in ys for x, z in row]; vs = mesh(poses[0], th / 2) + mesh(poses[0], -th / 2); n1 = (nx + 1) * (ny + 1); idx = lambda i, j, s: s * n1 + j * (nx + 1) + i
        fs = [(idx(i, j, 0), idx(i + 1, j, 0), idx(i + 1, j + 1, 0), idx(i, j + 1, 0)) for j in range(ny) for i in range(nx)] + [(idx(i, j, 1), idx(i, j + 1, 1), idx(i + 1, j + 1, 1), idx(i + 1, j, 1)) for j in range(ny) for i in range(nx)]
        me = D.meshes.new(name); me.from_pydata(vs, [], fs); o = add(name + '-m', me, [front, back_], e, True); o.shape_key_add(name='base')
        for p in me.polygons: p.material_index = 0 if p.index < nx * ny else 1
        def full(row):
            P = np.array(row); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; N_ = np.stack([-d[:, 1], d[:, 0]], 1) * -1; out = []
            for s in (1, -1):
                for y in ys: out += [(P[i, 0] + s * N_[i, 0] * th / 2, y, P[i, 1] + s * N_[i, 1] * th / 2) for i in range(nx + 1)]
            return np.array(out, np.float32)
        me.shape_keys.key_blocks['base'].data.foreach_set('co', full(poses[0]).ravel()); me.vertices.foreach_set('co', full(poses[0]).ravel()); pr = lambda t: smoother((t - t0) / dur) * K
        for k in range(1, K + 1): kb = o.shape_key_add(name=f'k{k}'); kb.data.foreach_set('co', full(poses[k]).ravel()); bake(me.shape_keys, f'key_blocks["k{k}"].value', fl(lambda t: max(0, 1 - abs(pr(t) - k))))
        vis = fl(lambda t: 0 if t > T_OPEN - .02 else 1); bake(o, 'hide_render', vis); return o
    leaf('leaf2', M['mint'], M['blush'], T_L2, .80, .004); leaf('leaf1', M['peach'], M['mint'], T_L1, .80, .009)

    # ── the first spread: a shop, its window is the site
    tA = T_L1 - .22; cloud = lambda w, h: [(-w / 2, 0)] + [p for c, r in ((-.32, .55), (-.05, .95), (.27, .66)) for p in [(c * w + q[0], q[1]) for q in arc(0, h * .10, h * r * .62, 175, 5, 12)]] + [(w / 2, 0)]
    e = pop('p-sun', .95, 1.55, T_SHOP + .20, tA); cut('sun', [arc(0, 3.35, .62, 0, 354, 60)], M['butter'], parent=e); cut('sun-leg', [rect(-.02, .02, 0, 2.8, .005)], M['cream'], .02, e, (0, .03, 0))
    for n, (x, y, z, w, h, c) in enumerate(((-1.45, 1.35, 3.25, 1.5, .75, 'cream'), (1.7, 1.2, 2.75, 1.2, .6, 'cream'), (-.2, 1.7, 3.95, 1.1, .55, 'cream'))): e = pop(f'p-cl{n}', x, y, T_SHOP + .26 + .07 * n, tA); cut(f'cl{n}', [[(a, b + z) for a, b in cloud(w, h)]], M[c], parent=e); cut(f'cl-leg{n}', [rect(-.015, .015, 0, z + .1, .004)], M['core'], .015, e, (0, .03, 0))
    for n, (x, y, c, r) in enumerate(((-2.05, 1.0, 'mint', .62), (2.1, .95, 'green', .55), (2.45, .55, 'mint', .40), (-2.45, .4, 'green', .38))):
        e = pop(f'p-tr{n}', x, y, T_SHOP + .30 + .05 * n, tA); cut(f'tr{n}', [rect(-.05, .05, 0, r * 2.4, .01)], M['peach'], .05, e); [cut(f'tr{n}{k}', [arc(dx * r, r * (2.1 + dz), r * q, 0, 354, 48)], M[c if k != 1 else ('deep' if c == 'green' else 'green')], parent=e, loc=(0, -.05 * k - .04, 0)) for k, (dx, dz, q) in enumerate(((0, .55, .92), (-.45, .1, .62), (.42, .0, .66)))]
    e = pop('p-shop', 0, .62, T_SHOP, tA, .75); body = [(-1.62, 0), (-1.62, 2.62)] + arc(0, 2.62, .5, 180, 0, 20) + [(1.62, 2.62), (1.62, 0)]; body = [(-1.62, 0), (-1.62, 2.62), (-.75, 2.62)] + [(-.75 + 1.5 * u, 2.62 + .55 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 20)[1:-1]] + [(.75, 2.62), (1.62, 2.62), (1.62, 0)]
    cut('front', [body, rect(-1.36, .36, .34, 2.06, .05), rect(.66, 1.34, .02, 1.72, .05)], M['cream'], .06, e); cut('plinth', [rect(-1.68, .60, 0, .26, .02)], M['coral'], .10, e, (0, -.03, 0)); cut('wframe', [rect(-1.44, .44, .26, 2.14, .07), rect(-1.33, .33, .37, 2.03, .04)], M['coral'], .05, e, (0, -.05, 0)); cut('dframe', [rect(.58, 1.42, 0, 1.80, .06), rect(.68, 1.32, -.02, 1.70, .04)], M['green'], .05, e, (0, -.05, 0))
    s_ = slab('site', 1.74, 1.74, .004, .05, 0, None, e, (-.5, .02, 1.2)); s_.rotation_euler = (rad(90), 0, 0); uv_plane(s_, 1.74, 1.74); s_.data.materials.append(screen_mat('site', os.path.join(ART, 'sq', 'flowers.png'), 1.05, coat=.3)); wm = mat('warm', '#ffcf8f', emit='#ffbd6b', emit_power=1.3); cut('inside', [rect(.62, 1.38, 0, 1.76, .02)], wm, .01, e, (0, .12, 0)); cut('door', [rect(0, .62, 0, 1.66, .03), rect(.10, .52, .62, 1.52, .04)], M['mint'], .04, e, (.70, -.04, .02)).rotation_euler = Euler((rad(90), 0, rad(-58))); cut('back-w', [[(x * .97, z * .98) for x, z in body]], M['peach'], .05, e, (0, .55, 0)); [cut(f'side{s}', [rect(0, .60, 0, 2.60, .01)], M['peach'], .04, e, (s * 1.60, 0, 0)).__setattr__('rotation_euler', (rad(90), 0, rad(90))) for s in (-1, 1)]
    aw = empty('awn', (0, -.04, 2.52), e); bake(aw, 'rotation_euler', fl(lambda t: rad(-4 - 50 * (spring((t - T_SHOP - .32) / .7, 1.6, 4.6) if t > T_SHOP + .32 else 0))), index=0)
    for i in range(9): w = 3.44 / 9; x0 = -1.72 + i * w; cut(f'aw{i}', [[(x0, 0)] + [(x0, -.72)] + arc(x0 + w / 2, -.72, w / 2, 180, 360, 12) + [(x0 + w, -.72), (x0 + w, 0)]], M['pink' if i % 2 == 0 else 'cream'], .03, aw)
    sg = pop('p-sign', 0, .50, T_SHOP + .40, tA); cut('sign', [rect(-.92, .92, 2.72, 3.36, .14)], M['green'], .06, sg); r_, w_ = word('sg', 'محلك', .62, .07, .006, [M['cream']], 800, fit=1.15, parent=sg); r_.location = (0, -.08, 2.90)
    for n, (x, y, c, h) in enumerate(((-1.95, -.15, 'pink', .55), (-1.62, -.42, 'butter', .42), (1.78, -.10, 'coral', .60), (1.45, -.42, 'lilac', .44))):
        e = pop(f'p-pot{n}', x, y, T_SHOP + .55 + .06 * n, tA, grow=True); cut(f'pot{n}', [[(-.16, .30), (.16, .30), (.12, 0), (-.12, 0)]], M['coral' if n % 2 else 'cream'], .10, e); [cut(f'pl{n}{k}', [[(d * .55 * h + .10 * h * math.cos(a) * 1.7, .30 + h * (.55 + .35 * (k == 1)) + .10 * h * math.sin(a) * 1.7) for a in np.linspace(0, 2 * math.pi, 26)[:-1]]], M[c], .03, e, (0, -.02 * k, 0)) for k, d in enumerate((-.45, 0, .45))]; [cut(f'ps{n}{k}', [[(-.012, .28), (.012, .28), (d * .55 * h + .012, .30 + h * .6), (d * .55 * h - .012, .30 + h * .6)]], M['green'], .02, e, (0, .02, 0)) for k, d in enumerate((-.45, 0, .45))]
    def stand_word(name, text, size, fit, y, t1, t2, m, dp=.12, z=None, x=0):
        r, w = word(name, text, size, dp, .008, [m, M['core']], 800, fit=fit); r.location = (x, y, Z + .012 if z is None else z); base = min(o.location.z - max(abs(v.co.y) for v in o.data.vertices) for o in w)
        for n_, o in enumerate(sorted(w, key=lambda o: -o.location.x)):
            c = o.location - Vector((0, 0, base)); ms = []; a0 = t1 + .05 * n_
            for t in T: u = spring((t - a0) / .65, 1.6, 5) if t > a0 else 0; d = smooth((t - t2) / .24); q = Quaternion((1, 0, 0), rad(-88 * (1 - u) - 86 * d)); s = 1e-3 if t < a0 or d >= 1 else 1; ms.append(Matrix.LocRotScale(q @ c, q @ Quaternion((1, 0, 0), rad(90)), Vector((s,) * 3)))
            bake_mats(o, ms)
    stand_word('w2', 'تستاهل تنفتح', 1.2, 2.24, -3.25, T_W, tA, M['deep'], .14, .012, .19)      # on the table in front of the book, where nothing stands behind it

    # ── the second spread: a phone among paper flowers
    tB = T_L2 - .22; off = track([[0, 0], [7.1, 0], [8.0, .17, 'io'], [8.8, .17], [9.7, .36, 'io'], [DUR, .36]], DUR, .03)[:, 0]; ph = phone('ph', 3.75, os.path.join(ART, 'ph', 'flowers.png'), off, frame='#f3e3cf', back='#f7b9c4'); H2 = 3.75 / 2
    bake_mats(ph, [Matrix.LocRotScale(Vector((0, .35, Z + .10)) + q @ Vector((0, 0, H2)) - Vector((0, 0, 5 * d)), q, Vector((s,) * 3)) for t in T for u in [spring((t - T_PH) / .85, 1.45, 4.8) if t > T_PH else 0] for d in [0 if t < tB + .25 else 1] for s in [1e-3 if t < T_PH else max(1e-3, 1 - smooth((t - tB) / .25))] for q in [Quaternion((0, 0, 1), rad(9 * math.sin((t - T_PH) * .8))) @ Quaternion((1, 0, 0), rad(-88 * (1 - u) - 4 + 0 * d))]])
    bl = lambda n, r, a=.56: [(r * (a + (1 - a) * abs(math.cos(n * q / 2)) ** .75) * math.cos(q), r * (a + (1 - a) * abs(math.cos(n * q / 2)) ** .75) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 24 * n // 2 * 2, endpoint=False)]; lf = lambda L, w: [(L * u, w * math.sin(math.pi * u ** .8)) for u in np.linspace(0, 1, 14)] + [(L * u, -w * math.sin(math.pi * u ** .8)) for u in np.linspace(1, 0, 14)[1:-1]]
    FLW = [(-1.38, .55, 2.75, .62, 'pink', 6), (1.42, .60, 2.35, .66, 'coral', 5), (-1.75, .1, 1.70, .52, 'butter', 8), (1.85, .15, 1.45, .50, 'lilac', 6), (-1.10, -.45, .95, .42, 'coral', 5), (1.12, -.50, .85, .40, 'pink', 8), (-2.20, .75, 2.35, .46, 'lilac', 5), (2.30, .85, 2.75, .44, 'butter', 6), (-.62, .95, 3.95, .44, 'butter', 8), (.80, 1.0, 4.15, .40, 'pink', 5)]
    for n, (x, y, h, r, c, k) in enumerate(FLW):
        t1 = T_PH + .22 + .07 * n; e = pop(f'p-f{n}', x, y, t1, tB + .02 * (n % 4), .9, grow=True); lean = .10 * h * (1 if x > 0 else -1); cut(f'fs{n}', [[(lean * u * u - .025, h * u) for u in np.linspace(0, 1, 12)] + [(lean * u * u + .025, h * u) for u in np.linspace(1, 0, 12)]], M['green'], .03, e, (0, .03, 0))
        hd = empty(f'fh{n}', (lean, -.01, h), e); bake(hd, 'rotation_euler', fl(lambda t: rad(-150 * (1 - out5((t - t1) / 1.3)) + 5 * math.sin(t * 1.7 + n)) if t > t1 else 0), index=1)
        for j, (q, cc) in enumerate(((1, c), (.70, 'cream' if n % 2 else c), (.42, c))): o = cut(f'fp{n}{j}', [[(a * r * q, b * r * q) for a, b in bl(k, 1)]], M[cc], .025, hd, (0, -.055 * j, 0)); o.rotation_euler = Euler((rad(90), 0, 0)); o.matrix_basis = Matrix.Translation((0, -.055 * j, 0)) @ Matrix.Rotation(rad(180 / k * j), 4, 'Y') @ Matrix.Rotation(rad(90), 4, 'X')
        cut(f'fc{n}', [arc(0, 0, r * .17, 0, 350, 26)], M['butter' if c != 'butter' else 'coral'], .04, hd, (0, -.15, 0))
        for j, (z_, s2) in enumerate(((.35, 1), (.52, -1))): o = cut(f'fl{n}{j}', [lf(.34 + .10 * h, .09 + .02 * h)], M['mint' if (n + j) % 2 else 'deep'], .02, e, (lean * z_ ** 2, .01, h * z_)); o.matrix_basis = Matrix.Translation((lean * z_ ** 2, .0, h * z_)) @ Matrix.Rotation(rad(-35 if s2 > 0 else -145), 4, 'Y') @ Matrix.Rotation(rad(90), 4, 'X')
    stand_word('w3', 'موقعك.', 1.0, 2.35, -1.28, T_W2, tB, M['coral'])

    # ── the last spread: the logo stands up out of the fold, paper confetti
    r4, w4 = logo('logo', .82, .13, .010, [br]); lw = r4['w']; k_ = 3.35 / lw
    for n_, o in enumerate(w4):
        c = Vector((o.location.x * k_, 0, o.location.z * k_)); a0 = T_LOGO + .055 * n_; star = n_ == len(w4) - 1; a0 += .35 * star; ms = []
        for t in T: u = spring((t - a0) / .75, 1.5, 4.8) if t > a0 else 0; q = Quaternion((1, 0, 0), rad(-88 * (1 - u) * (not star))); ms.append(Matrix.LocRotScale(Vector((0, -.15, Z + .30)) + q @ c, (q @ Quaternion((0, 1, 0), rad(270 * (1 - u) * star))) @ Quaternion((1, 0, 0), rad(90)), Vector((max(1e-3, (k_ * (1.45 * u if star else 1)) if t > a0 else 1e-3),) * 3)))
        bake_mats(o, ms)
    stand_word('w5', '@elyaweb', .6, 2.0, -1.25, T_NAME, 99, M['deep'], .09)
    for n, (x, y, h, r, c, k) in enumerate(((-2.0, .75, 1.9, .5, 'coral', 6), (2.05, .8, 2.3, .52, 'butter', 5), (-1.1, 1.1, 2.75, .44, 'lilac', 8), (1.15, 1.15, 3.05, .42, 'pink', 6), (.05, 1.3, 3.5, .5, 'coral', 5))):
        t1 = T_LOGO + .30 + .07 * n; e = pop(f'q-f{n}', x, y, t1, 99, .9, grow=True); cut(f'qs{n}', [rect(-.025, .025, 0, h, .005)], M['green'], .03, e, (0, .03, 0)); hd = empty(f'qh{n}', (0, -.01, h), e); bake(hd, 'rotation_euler', fl(lambda t: rad(-150 * (1 - out5((t - t1) / 1.3))) if t > t1 else 0), index=1)
        for j, (q, cc) in enumerate(((1, c), (.70, 'cream'), (.42, c))): o = cut(f'qp{n}{j}', [[(a * r * q, b * r * q) for a, b in bl(k, 1)]], M[cc], .025, hd); o.matrix_basis = Matrix.Translation((0, -.055 * j, 0)) @ Matrix.Rotation(rad(180 / k * j), 4, 'Y') @ Matrix.Rotation(rad(90), 4, 'X')
    cols = ['pink', 'butter', 'mint', 'lilac', 'coral', 'sky', 'cream']
    for i in range(110):
        t0 = T_LOGO + .10 + float(rng.uniform(0, .25)); p = Vector((float(rng.uniform(-1.4, 1.4)), float(rng.uniform(-.4, .5)), Z + .1)); v = Vector((float(rng.normal(0, 1.9)), float(rng.normal(-.8, 1.2)), float(rng.uniform(4.2, 8.2)))); ax = Vector(rng.normal(size=3)).normalized(); w = float(rng.uniform(3, 9)); ph_ = float(rng.uniform(0, 6)); s = float(rng.uniform(.05, .10)); o = rbox(f'cf{i}', (s, s * .62, .006), .001, 1, M[cols[i % 7]]); ms = []
        for t in T: u = max(0, t - t0); d = (1 - math.exp(-1.7 * u)) / 1.7; z = p.z + (v.z + 1.35) * d - 1.35 * u; zf = Z + .03 if abs(p.x + v.x * d) < PWD else .02; land = z < zf; ms.append(Matrix.LocRotScale(Vector((p.x + v.x * d + .10 * math.sin(3 * u + ph_), p.y + v.y * d, max(z, zf))), Quaternion(ax, w * min(u, 9)) if not land else Quaternion((0, 0, 1), ph_), Vector((1e-3 if t < t0 else 1,) * 3)))
        bake_mats(o, ms)

    # ── the camera: over the foil, down to the paper as it opens, up with the shop, through the turning leaves
    camera(rise=[[0, 0], [2.1, 0], [3.0, .10], [4.8, .10], [5.6, 0], [15, 0]], keys=[[0, -2.2, -4.1, 4.5, -1.43, -.16, .45, 45], [.95, -1.0, -3.7, 4.5, -1.40, -.10, .5, 45, 'lin'], [1.55, -.5, -6.6, 3.4, -.5, .1, .75, 44, 'io'], [2.15, .7, -6.6, 1.0, 0, .3, 1.40, 42, 'io'], [3.2, .85, -9.0, 2.0, 0, 0, 1.45, 45, 'out'], [5.0, .15, -8.5, 2.45, 0, 0, 1.50, 45, 'lin'], [5.62, -1.3, -6.6, 1.5, 0, .1, 1.35, 44, 'io'], [6.7, 1.3, -8.9, 2.1, 0, 0, 1.65, 45, 'io'],
            [10.2, -1.2, -8.3, 2.3, 0, 0, 1.68, 45, 'lin'], [10.85, -1.1, -6.4, 1.35, 0, 0, 1.2, 44, 'io'], [12.1, .9, -9.4, 2.3, 0, 0, 1.25, 45, 'io'], [DUR, 0, -8.7, 2.5, 0, 0, 1.28, 45, 'out']], dur=DUR, blur=.11,
           fstop=[[0, .9], [1.4, 1.0], [2.4, 1.2], [3.2, 1.6], [DUR, 1.6]], focus=[[0, -1.4, -.4, .5], [1.2, -1.4, -.3, .5], [2.2, 0, .4, 1.2], [3.2, 0, .3, 1.3], [5.0, 0, .3, 1.3], [6.7, 0, .2, 1.8], [10.2, 0, .2, 1.8], [11.2, 0, -.2, .8], [DUR, 0, -.2, .8]], shake=[[T_LAND, .010], [T_OPEN + .84, .003], [T_L1 + .78, .002], [T_L2 + .78, .002]])


if __name__ == '__main__': run(build, DUR)
