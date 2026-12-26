"""C «واجهة ما تنّسى»: a desert cliff cracks along a perfectly straight line, its skin falls away, and a whole web page stands carved in the rock; the camera scrolls down it, then the sun goes and its niches light up."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from real import *
DUR = 13.8; W, H = 24.0, 74.0; X0, X1, Z1 = -W / 2, W / 2, H; FRONT = 2.2
T_BTN = 9.15


def nat(x, z):
    """How far the natural rock stands out towards us."""
    x, z = np.asarray(x, float), np.asarray(z, float); wx = x + 3 * (fbm(x / 9, z / 9, 3, 41) - .5); wz = z + 4 * (fbm(x / 14, z / 12, 3, 42) - .5)
    big = 9 * (fbm(wx / 24, wz / 60, 3, 1) - .5); fl = 2.6 * (ridge(wx / 7.5, wz / 45, 3, 2) - .25); s = wz / 5.4 + .7 * fbm(x / 18, z / 30, 2, 3); fr = s - np.floor(s); st = 1.25 * (sstep(0, .26, fr) * (1 - fr) - .35); s2 = wz / 1.5; f2 = s2 - np.floor(s2); st2 = .28 * (sstep(0, .3, f2) * (1 - f2))
    hol = -1.9 * sstep(.60, .74, fbm(wx / 4.2, wz / 2.6, 3, 5)); d = .95 * (fbm(x / 1.7, z / 1.1, 4, 6) - .5) + .30 * (fbm(x / .5, z / .36, 3, 7) - .5)
    v = 1.6 + big * .55 + fl + st + st2 + hol + d; k = sstep(4.5, -.5, np.abs(x) - W / 2) * sstep(4.5, -.5, z - H); lo = -.1; base = 1.9 + big * .55 + fl * .55; v = base + (v - base) * (1 - .50 * k); return np.where(v < lo, lo + (v - lo) * (1 - .62 * k), v)      # over the page the hollows are shallower: the rock never dips behind the carving


def top(x): return 86 + 9 * (fbm(np.asarray(x, float) / 30, 0 * np.asarray(x, float), 3, 11) - .5) * 2 + 3.5 * (fbm(np.asarray(x, float) / 7, 0 * np.asarray(x, float) + 3, 3, 12) - .5) - .012 * np.clip(np.abs(x) - 28, 0, None) ** 2


T_REV = [[0, .98], [10, 1.42], [24, 2.2], [46, 3.95], [62, 5.55], [74, 6.6]]      # metres from the top → the moment it falls
def t_fall(z): d = H - np.asarray(z, float); return np.interp(d, [a[0] for a in T_REV], [a[1] for a in T_REV])


def rock(name, fresh=False, own=False):
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); I = bsdf(m).inputs; g = nt.n('Attribute', _attribute_name='orig').outputs['Vector'] if own else nt.n('NewGeometry').outputs['Position']; sp = nt.n('SeparateXYZ', Vector=g)
    n1 = nt.n('TexNoise', Vector=g, Scale=.05, Detail=4.0).outputs[0]; n2 = nt.n('TexNoise', Vector=nt.n('Mapping', Vector=g, Scale=(.12, .12, 1.1)).outputs[0], Scale=.55, Detail=6.0).outputs[0]
    h = nt.math('ADD', nt.math('MULTIPLY', n2, .75), nt.math('MULTIPLY', n1, .35)); c = nt.ramp(h, [(.30, lin('#7a4e38')), (.42, lin('#ab7553')), (.52, lin('#c6936c')), (.60, lin('#b5805c')), (.72, lin('#dbb48c'))])
    v = nt.n('Mapping', Vector=g, Scale=(.085,) * 3).outputs[0]; v2 = nt.n('Mapping', Vector=g, Scale=(.33,) * 3).outputs[0]; ph = nt.n('RGBToBW', Color=phmap(nt, 'rock_face_03', v, 'diffuse', 'sRGB')).outputs[0]; ph2 = nt.n('RGBToBW', Color=phmap(nt, 'sandstone_cracks', v2, 'diffuse', 'sRGB')).outputs[0]
    if fresh: c = nt.mix(.66, c, lin('#dcb48c')); k = nt.math('ADD', .80, nt.math('MULTIPLY', ph2, .45))
    else: k = nt.math('ADD', .34, nt.math('ADD', nt.math('MULTIPLY', ph, 1.5), nt.math('MULTIPLY', ph2, .5)))
    s = nt.n('VectorMath', _operation='SCALE'); nt.link(c, s.inputs[0]); nt.link(k, s.inputs['Scale']); nt.link(s.outputs[0], I['Base Color']); I['Roughness'].default_value = .92; I['Specular IOR Level'].default_value = .18
    hh = nt.math('ADD', nt.math('MULTIPLY', phmap(nt, 'rock_face_03', v, 'displacement', 'Non-Color'), .25 if fresh else 1.0), nt.math('MULTIPLY', phmap(nt, 'sandstone_cracks', v2, 'displacement', 'Non-Color'), .3))
    if fresh: ch = nt.n('TexNoise', Vector=nt.n('Mapping', Vector=g, Rotation=(0, rad(24), 0), Scale=(.7, .7, 7.0)).outputs[0], Scale=1.2, Detail=4.0).outputs[0]; hh = nt.math('ADD', hh, nt.math('MULTIPLY', ch, .22))      # chisel marks
    if not fresh:
        x, z = sp.outputs[0], sp.outputs[2]; jit = nt.math('MULTIPLY', nt.math('SUBTRACT', nt.n('TexNoise', Vector=g, Scale=1.6, Detail=6.0).outputs[0], .5), .22); T = lambda keys: (lambda v: (bake_sock(m, v.outputs[0], track(keys, DUR, 0)[:, 0]), v.outputs[0])[1])(nt.n('Value')); wd = nt.math('MULTIPLY', T([[0, .10], [.10, .13], [.6, .15], [.74, .17], [.8, .26]]), nt.n('MapRange', Value=nt.n('TexNoise', Vector=g, Scale=.8, Detail=5.0).outputs[0], From__Min=.32, From__Max=.68, To__Min=.12, To__Max=1.25).outputs[0]); zf = T([[0, H + 5]] + [[a + .1, H - d + .5, 'lin'] for d, a in T_REV] + [[7.7, -5]]); M, A, L_, G = (lambda *a: nt.math('MULTIPLY', *a)), (lambda *a: nt.math('ABSOLUTE', *a)), (lambda *a: nt.math('LESS_THAN', *a)), (lambda *a: nt.math('GREATER_THAN', *a))
        ON = L_(H - .6, zf); dz = A(nt.math('ADD', nt.math('SUBTRACT', z, H), jit)); ch = M(M(L_(dz, wd), ON), M(G(x, X0 - .1), L_(x, T([[0, X0 + 2], [.06, X0 + 4, 'lin'], [.34, X1 + .1, 'in']]))))
        side = lambda X, a, b: M(L_(A(nt.math('ADD', nt.math('SUBTRACT', x, X), jit)), wd), M(L_(z, nt.math('MINIMUM', zf, H)), G(z, T([[a, H], [b, 36, 'in'], [b + .4, -2, 'lin']])))); ck = nt.math('MAXIMUM', ch, nt.math('MAXIMUM', side(X0, .08, .62), side(X1, .32, .72)))
        old = I['Base Color'].links[0].from_socket; nt.link(nt.mix(ck, old, lin('#120a06')), I['Base Color'])
    if fresh and own: g3 = nt.n('Mapping', Vector=g, Rotation=(rad(31), rad(17), rad(9)), Scale=(1.0, .8, 1.5)).outputs[0]; vb = nt.n('TexVoronoi', Vector=g3, Scale=1.15, Randomness=1.0, _distance='CHEBYCHEV').outputs['Distance']; n4 = nt.n('TexNoise', Vector=g3, Scale=2.2, Detail=8.0, Roughness=.62).outputs[0]; hh = nt.math('ADD', nt.math('MULTIPLY', vb, .75), nt.math('MULTIPLY', n4, 1.1))      # broken rock: facets and grit
    nt.link(nt.n('Bump', Height=hh, Strength=.85 if fresh else 1.0, Distance=(.55 if own else .16) if fresh else .55).outputs[0], I['Normal']); return m


def grid(xs, zs, fn, mask=None, hole=None):
    """A sheet y = -fn(x, z) as arrays (vertices, faces)."""
    nx, nz = len(xs), len(zs); X, Z = np.meshgrid(xs, zs); V = np.stack([X, -fn(X, Z), Z], -1).reshape(-1, 3); i = np.arange(nx * nz).reshape(nz, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    if mask is not None: cx = (xs[:-1] + xs[1:]) / 2; cz = (zs[:-1] + zs[1:]) / 2; CX, CZ = np.meshgrid(cx, cz); F = F[mask(CX, CZ).ravel()]
    return V, F
def mesh(name, V, F, mats, smooth_=True):
    me = D.meshes.new(name); u, inv = np.unique(F, return_inverse=True); me.from_pydata(V[u].tolist(), [], inv.reshape(F.shape).tolist()); return add(name, me, mats, smooth_=smooth_)


def build():
    raw, new, rawp, newp = rock('raw'), rock('new', True), rock('rawp', False, True), rock('newp', True, True); newp0 = mat('peb', '#c39a76', rough=.95)
    # the cliff round the page, and its cut edges
    side = lambda a, b, n, p: a + (b - a) * np.linspace(0, 1, n) ** p
    xs = np.unique(np.round(np.concatenate([X0 - np.cumsum(np.linspace(.21, 1.5, 78))[::-1], np.linspace(X0, X1, 114), X1 + np.cumsum(np.linspace(.21, 1.5, 78))]), 5)); zs = np.unique(np.round(np.concatenate([np.linspace(0, H, 340), H + np.cumsum(np.linspace(.21, .5, 80))]), 5))
    def far(x, z): r = np.clip(np.abs(x) - 26, 0, None); t = top(x); over = np.clip(z - (t - 9), 0, None); return nat(x, z) - .010 * r ** 2 - .16 * over ** 2
    V, F = grid(xs, zs, far, lambda x, z: ~((x > X0) & (x < X1) & (z < H)) & (z < top(x) + 6)); mesh('cliff', V, F, [raw])
    def strip(pts, name):
        P = np.array(pts); n = len(P); Q = P.copy(); Q[:, 1] = FRONT + 3.6; Vv = np.concatenate([P, Q]); Ff = np.stack([np.arange(n - 1), np.arange(1, n), np.arange(1, n) + n, np.arange(n - 1) + n], -1); mesh(name, Vv, Ff, [new], False)
    zz = zs[zs <= H + 1e-6]; xx = xs[(xs >= X0 - 1e-6) & (xs <= X1 + 1e-6)]
    for x in (X0, X1): strip([(x, -float(far(np.array(x), np.array(z))), z) for z in zz], 'edge')
    strip([(x, -float(far(np.array(x), np.array(H))), H) for x in xx], 'edge')
    # the page: one thick slab with its openings, things standing out of it
    rr = lambda cx, cz, w, h, r, s=2.0: [(cx + a, cz + b) for a, b in rrect(w, h, r, 10, s)]
    def arch(cx, z0, w, h, n=28): r = w / 2; return [(cx - r, z0), (cx + r, z0)] + [(cx + r * math.cos(a), z0 + h - r + r * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    rect = [(X0, 0), (X1, 0), (X1, H), (X0, H)]; hero = arch(0, 40.5, 13.6, 17.4); cells = [(-5.6, 25.4), (5.6, 25.4), (-5.6, 9.4), (5.6, 9.4)]; niches = [rr(x, z, 9.7, 9.6, 1.0) for x, z in cells]
    o = add('page', curve_mesh('page', [rect, hero, *niches], 3.2, .06, 2), [new]); o.rotation_euler = (rad(90), 0, 0); o.location = (0, FRONT + 1.6, 0); shade(o, 30)
    back_ = rbox('back', (W + 2, .4, H + 1), 0, 1, new, (0, FRONT + 3.4, H / 2))
    def ring(loop, grow, d, y, nme):      # a moulding round an opening
        from shapely.geometry import Polygon
        P = Polygon(loop); lo = [list(P.buffer(grow, quad_segs=16).exterior.coords)[:-1], list(P.buffer(.04, quad_segs=16).exterior.coords)[:-1]]; q = add(nme, curve_mesh(nme, lo, d, .05, 2), [new]); q.rotation_euler = (rad(90), 0, 0); q.location = (0, y, 0); shade(q, 30)
    ring(hero, 1.15, .5, FRONT - .2, 'm1'); ring(hero, .55, .5, FRONT - .45, 'm2')
    for i, n in enumerate(niches): ring(n, .34, .4, FRONT - .15, f'n{i}')
    def raised(loops, d, y, nme): q = add(nme, curve_mesh(nme, loops, d, .07, 2), [new]); q.rotation_euler = (rad(90), 0, 0); q.location = (0, y, 0); shade(q, 30); return q
    raised([rr(0, 71.6, W - 1.2, 3.2, .7)], .45, FRONT - .2, 'bar')
    for i in range(3): raised([rr(9.9, 72.35 - i * .75, 1.7, .26, .12)], .3, FRONT - .55, 'menu')
    raised([[(-10.0 + .62 * math.cos(a), 71.8 + .62 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]], [(-10.0 + .40 * math.cos(a), 71.8 + .40 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]]], .3, FRONT - .55, 'find'); hd = raised([rr(0, 0, .95, .24, .1)], .3, 0, 'handle'); hd.rotation_euler = (rad(90), rad(45), 0); hd.location = (-9.35, FRONT - .55, 71.1)
    lit = rock('lit', True); bsdf(lit).inputs['Emission Color'].default_value = lin('#ffdcae'); bake_sock(lit, bsdf(lit).inputs['Emission Strength'], track([[0, 0], [T_BTN + 1.0, 0], [T_BTN + 1.12, 2.4, 'out'], [T_BTN + 1.2, 1.0], [T_BTN + 1.4, 2.2]], DUR, 0)[:, 0]); lit2 = rock('lit2', True); bsdf(lit2).inputs['Emission Color'].default_value = lin('#ffdcae'); bake_sock(lit2, bsdf(lit2).inputs['Emission Strength'], track([[0, 0], [T_BTN + .06, 0], [T_BTN + .16, 3.2, 'out']], DUR, 0)[:, 0]); lg, _ = logo('lg', 1.75, .5, .05, [lit]); lg.location = (0, FRONT - .5, 70.75)
    w1, _ = word('h1', 'واجهة', 8.6, 1.0, .09, [lit], 800, fit=19.5); w1.location = (0, FRONT - .3, 0)
    w2, _ = word('h2', 'ما تنّسى', 6.6, 1.0, .09, [lit], 800, fit=16); w2.location = (0, FRONT - .3, 0); bpy.context.view_layer.update()
    for w, c, hh in ((w1, 67.15, 4.9), (w2, 62.15, 3.0)):
        bb = lambda: [o.matrix_world @ Vector(q) for o in w.children for q in o.bound_box]; z_ = [v.z for v in bb()]; k = min(hh / (max(z_) - min(z_)), 1.35); w.scale = (k, 1, k); bpy.context.view_layer.update(); z_ = [v.z for v in bb()]; w.location.z += c - (min(z_) + max(z_)) / 2
    btn = raised([rr(0, 36.0, 9.6, 3.3, 1.64)], 1.1, FRONT - .55, 'btn'); bw, _ = word('bw', 'ادخل', 2.5, .3, .04, [lit2], 700); bw.location = (0, FRONT - 1.2, 35.1); prs = track([[0, 0], [T_BTN, 0], [T_BTN + .10, .62, 'out'], [T_BTN + .45, .62], [T_BTN + .9, .25, 'io']], DUR, 0)[:, 0]; bake(btn, 'location', FRONT - .55 + prs, 1); bake(bw, 'location', FRONT - 1.2 + prs, 1)
    for x, z in cells:
        for w, dz, dx in ((6.4, -5.95, 1.4), (3.8, -6.7, 2.7)): raised([rr(x + dx, z + dz, w, .42, .2)], .3, FRONT - .12, 'line')
    for sx in (-1, 1):
        x = sx * (W / 2 - 2.05); lathe('col', [(1.02 - .10 * u + .05 * math.sin(math.pi * u), 41.9 + 14.2 * u) for u in np.linspace(0, 1, 14)], new, 64, (x, FRONT - .1, 0)); lathe('base', [(0, 40.4), (1.45, 40.4), (1.45, 40.9), (1.36, 41.0), (1.42, 41.25), (1.30, 41.5), (1.18, 41.55), (1.2, 41.75), (1.03, 41.95)], new, 64, (x, FRONT - .1, 0)); lathe('cap', [(.93, 56.0), (1.03, 56.12), (1.03, 56.3), (.95, 56.4), (1.0, 56.7), (1.2, 57.2), (1.5, 57.6)], new, 64, (x, FRONT - .1, 0)); rbox('abac', (3.3, 3.2, .5), .06, 2, new, (x, FRONT - .1, 57.85))
    for z, h, y, w in ((58.55, .9, .75, W - .5), (59.35, .28, 1.15, W - .2), (59.72, .42, 1.5, W + .1), (39.7, .5, .5, W - .3), (33.05, .5, .45, W - .3), (32.6, .3, .8, W - .1), (1.0, 2.0, .7, W)): rbox('corn', (w, y * 2, h), .05, 2, new, (0, FRONT, z))
    for x in np.arange(-W / 2 + .7, W / 2 - .3, .82): rbox('tooth', (.42, 1.9, .34), .03, 1, new, (x, FRONT, 59.02))
    # what is on show: goods as sculptures
    def show(n, h, x, z, a, r, ph=.7, only=None): cyl('pl', r, ph, new, (x, FRONT + 1.55, z + ph / 2), seg_=64, bevel=.08); q = scan(n, h, new, (x, FRONT + 1.55, z + ph), 0, only=only); e = q.children; q.rotation_euler = (0, 0, rad(a)); return q
    show('brass_vase_03', 13.2, 0, 40.5, 0, 3.2, 1.1)
    for (x, z), (n, h, a, k) in zip(cells, (('Lantern_01', 7.0, 20, None), ('Camera_01', 4.3, 205, ('-strap',)), ('brass_pot_01', 5.4, 20, None), ('jug_01', 6.6, -30, None))): show(n, h, x, z - 4.8, a, 2.0, .6, k)
    # the skin of rock over the page, in pieces
    from scipy.spatial import Voronoi, Delaunay; from shapely.geometry import Polygon, box as sbox; from shapely import contains_xy
    S = []; r2 = np.random.default_rng(4); page = sbox(X0, 0, X1, H)
    while len(S) < 210: p = (r2.uniform(X0 + .4, X1 - .4), r2.uniform(.4, H - .4)); S.append(p) if all(((p[0] - q[0]) / 1.25) ** 2 + (p[1] - q[1]) ** 2 > r2.uniform(1.0, 9.0) for q in S) or r2.random() < .004 else None
    S = np.array(S) / [1.25, 1]; X0s, X1s = X0 / 1.25, X1 / 1.25; far_ = np.concatenate([S, np.c_[2 * X0s - S[:, 0], S[:, 1]], np.c_[2 * X1s - S[:, 0], S[:, 1]], np.c_[S[:, 0], -S[:, 1]], np.c_[S[:, 0], 2 * H - S[:, 1]]]); vor = Voronoi(far_)
    def bend(P): x, z = P[:, 0], P[:, 1]; e = sstep(0, 1.6, np.minimum(np.minimum(x - X0, X1 - x), np.minimum(z, H - z))); return np.c_[x + e * (1.35 * (fbm(x / 1.5, z / 1.5, 3, 71, .55) - .5)), z + e * (1.35 * (fbm(x / 1.5, z / 1.5, 3, 72, .55) - .5))]
    N = round(DUR * FPS) + 2; t = np.arange(N) / FPS; drops = []; yf = lambda P: -far(P[:, 0], P[:, 1])
    for k in range(len(S)):
        pl_ = Polygon(vor.vertices[vor.regions[vor.point_region[k]]] * [1.25, 1]).intersection(page)
        if pl_.is_empty or pl_.area < .05: continue
        E = np.array(pl_.exterior.segmentize(.17).coords)[:-1]; E = bend(E); E[:, 0] = np.clip(E[:, 0], X0, X1); E[:, 1] = np.clip(E[:, 1], 0, H); pg = Polygon(E).buffer(0)
        if pg.geom_type != 'Polygon': pg = max(pg.geoms, key=lambda q: q.area)
        E = np.array(pg.exterior.coords)[:-1]; E = E[::-1] if pg.exterior.is_ccw is False else E; x0, z0, x1, z1 = pg.bounds; gx, gz = np.meshgrid(np.arange(x0, x1, .21), np.arange(z0, z1, .21)); I_ = np.c_[gx.ravel(), gz.ravel()]; I_ = I_[contains_xy(pg.buffer(-.09), I_[:, 0], I_[:, 1])]; P2 = np.concatenate([E, I_]); tri = Delaunay(P2).simplices; cc = P2[tri].mean(1); tri = tri[contains_xy(pg, cc[:, 0], cc[:, 1])]; d1, d2 = P2[tri[:, 1]] - P2[tri[:, 0]], P2[tri[:, 2]] - P2[tri[:, 0]]; cr = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; tri[cr < 0] = tri[cr < 0][:, ::-1]; tri = tri[np.abs(cr) > 1e-5]
        n = len(P2); m_ = len(E); y = yf(P2); ym = float(np.median(y)); tl = r2.uniform(-.28, .28, 2); u0 = P2 - P2.mean(0); fl_ = ym + 2.3 + .5 * r2.random() + u0 @ tl + .55 * (np.round(3 * fbm(P2[:, 0] / 1.1, P2[:, 1] / .8, 2, 73)) / 3 - .5) + .25 * (fbm(P2[:, 0] / .5, P2[:, 1] / .4, 3, 74) - .5); de = np.maximum(y + 1.0, np.minimum(fl_, FRONT - .45)); VF = np.c_[P2[:, 0], y, P2[:, 1]]; sh = .93 + .0 * de; cen = P2.mean(0); VB = np.c_[cen[0] + (P2[:, 0] - cen[0]) * .86, de, cen[1] + (P2[:, 1] - cen[1]) * .86]; VB[:, 1] = np.maximum(VB[:, 1], yf(VB[:, [0, 2]]) + .45)
        ring_ = np.arange(m_); nx = np.roll(ring_, -1); mids = []; mv = []; un = np.c_[E - cen, np.zeros(m_)]; un /= np.maximum(np.linalg.norm(un, axis=1), .3)[:, None]
        for q, u in enumerate((.28, .55, .8)): A_ = VF[:m_] * (1 - u) + VB[:m_] * u; a_ = np.arange(m_) * .17; nn = -.34 * u ** .5 * np.round(4 * fbm(a_ / .9 + 9 * k, 0 * a_ + u * 5.1, 2, 90)) / 4 - .16 * fbm(a_ / .3 + 5 * k, 0 * a_ + u * 9, 2, 92); A_[:, 0] += un[:, 0] * nn; A_[:, 2] += un[:, 1] * nn; A_[:, 1] += .22 * (fbm(a_ / .6 + 5 * k, 0 * a_ + u * 7, 2, 91) - .5); A_[:, 1] = np.maximum(A_[:, 1], yf(A_[:, [0, 2]]) + .30 * u + .08); mv.append(A_); mids.append(2 * n + q * m_ + ring_)
        P = np.concatenate([VF, VB, *mv]); c = P[:2 * n].mean(0); lv = [ring_, *mids, ring_ + n]; sd = np.concatenate([np.c_[p_, r_, np.roll(r_, -1), np.roll(p_, -1)] for p_, r_ in zip(lv, lv[1:])]); F = tri.tolist() + (tri[:, ::-1] + n).tolist() + sd.tolist(); me = D.meshes.new(f's{k}'); me.from_pydata((P - c).tolist(), [], F); me.materials.append(rawp); me.materials.append(newp); at = me.attributes.new('orig', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', P.ravel()); m_ = len(sd)
        nt_ = len(tri); me.polygons.foreach_set('material_index', [0] * nt_ + [1] * (nt_ + m_)); me.polygons.foreach_set('use_smooth', [True] * (2 * nt_ + m_)); me.set_sharp_from_angle(angle=rad(26)); o = add(f's{k}', me); size = math.sqrt(pg.area)
        t0 = float(t_fall(c[2])) - .10 + r2.uniform(-.16, .20) + (.16 if abs(c[0]) > 6 else 0); vy = -r2.uniform(1.6, 5.2); vx = r2.uniform(-1.4, 1.4) + .10 * c[0]; ax = Vector((r2.uniform(-1, .2), r2.uniform(-.4, .4), r2.uniform(-.4, .4))).normalized(); om = r2.uniform(.35, 1.5) / max(.6, size * .4); drops.append((t0, c, size))
        w_ = np.clip(t - t0, 0, None); fall = 4.9 * w_ ** 2; g0 = .6 * size; zc = c[2] - fall + .4 * w_; hit = np.where(zc < g0)[0]; w2 = w_.copy()
        if len(hit): w2 = np.minimum(w_, w_[hit[0]]); zc = np.maximum(zc, g0 - .35 * size)
        pre = .9 * sstep(.74, .80, t) + .10 * sstep(t0 - .35, t0, t); ms = [Matrix.Translation(Vector((c[0] + vx * w2[f], c[1] - pre[f] + vy * w2[f], zc[f]))) @ Matrix.Rotation(om * w2[f], 4, ax) for f in range(N)]; bake_mats(o, ms)
    # the desert floor
    gx2 = np.linspace(-150, 150, 180); gy2 = np.linspace(-150, 12, 130); GX, GY = np.meshgrid(gx2, gy2); GZ = 2.2 * (fbm(GX / 26, GY / 26, 4, 31) - .5) + .35 * (fbm(GX / 3, GY / 3, 3, 32) - .5) + 3.2 * np.exp(-((GY - 2) / 6.5) ** 2) * (.35 + fbm(GX / 6, GY / 6, 3, 33)); i = np.arange(GX.size).reshape(GX.shape); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    sand = surf('sand', 'sand_01', .22, '#e2ae7e', 1.0, 1.0, .6, .05, sat=.9); mesh('floor', np.stack([GX, GY, GZ], -1).reshape(-1, 3), F, [sand])
    b1 = scan('namaqualand_boulder_05', 3.0, raw, (-19, -9, 0), 40)
    for x, y, h, a in ((17, -7, 4.4, 160), (24, -16, 2.2, 80), (-27, -14, 5.0, 250), (-13.5, -13, 1.5, 10), (12.5, -12, 1.2, 300), (31, -8, 6.0, 20)): scan('namaqualand_boulder_02' if h > 3 else 'namaqualand_boulder_05', h, raw, (x, y, -.4), a)
    for x, y, h, a in ((-17.5, -22, 3.6, 0), (19.5, -26, 4.2, 120), (28, -34, 3.4, 60), (-31, -30, 4.0, 200)): scan('quiver_tree_01', h, None, (x, y, -.1), a)
    for x, y, h, a in ((-9, -26, 1.1, 0), (8.5, -21, .9, 60), (-22, -18, 1.2, 140), (15, -33, 1.3, 190), (-4.5, -30, .8, 250)): scan('shrub_02', h, None, (x, y, -.05), a)
    wh = mat('thobe', '#efe9df', rough=.8, sheen=.3); px, py = -5.5, -27.0; gz0 = float(np.interp(0, [0], [0])) + float(GZ[np.argmin(abs(gy2 - py)), np.argmin(abs(gx2 - px))]) - .02; body = lathe('body', [(0, .02), (.27, .02), (.255, .3), (.22, .8), (.205, 1.05), (.225, 1.3), (.21, 1.42), (.10, 1.49), (.06, 1.52)], wh, 64); v_ = body.data.vertices
    for q in v_: an = math.atan2(q.co.y, q.co.x); k = 1 + .07 * math.sin(an * 9 + q.co.z) * (1.2 - q.co.z); q.co.x *= k * 1.12; q.co.y *= k * .74
    body.location = (px, py, gz0); hd2 = lathe('ghutra', [(0, 1.80), (.07, 1.79), (.115, 1.73), (.125, 1.66), (.13, 1.58), (.19, 1.46), (.22, 1.36), (.20, 1.30), (.0, 1.34)], mat('gh', '#d9cfc4', rough=.85), 48); hd2.location = (px, py, gz0); hd2.scale = (1, .8, 1); eg = tube('egal', [(.118 * math.cos(a), .10 * math.sin(a), 1.72) for a in np.linspace(0, 6.28, 40)[:-1]], .012, mat('eg', '#0a0a0a', rough=.6), True); eg.location = (px, py, gz0)
    for sx in (-1, 1): ar = tube('arm', [(sx * .2, 0, 1.36), (sx * .29, .02, 1.1), (sx * .27, .06, .82)], .055, wh); ar.location = (px, py, gz0)
    # light: a low side sun; later it goes and the niches glow
    place('goegap_road_4k.hdr', .75, 118, sun_cap=6.0, power_track=track([[0, .75], [7.7, .75], [9.05, .34]], DUR, .15)[:, 0]); s = sun((-.62, -.66, .56), 5.4, '#ffe2bd', .5); bake(s.data, 'energy', track([[0, 5.4], [7.6, 5.4], [8.95, 0.0, 'io']], DUR, .15)[:, 0]); s.rotation_mode = 'QUATERNION'
    dirs = track([[0, -.62, -.66, .56], [7.4, -.62, -.66, .54], [9.05, -1.0, -.45, .07, 'in']], DUR, .1); bake(s, 'rotation_quaternion', np.array([(-Vector(d)).to_track_quat('-Z', 'Y') for d in dirs])); bake(s.data, 'color', track([[0, 1, .76, .51], [7.8, 1, .74, .48], [9.0, 1, .34, .10]], DUR, .1))
    on = lambda a: track([[0, 0], [a, 0], [a + .10, 1, 'out'], [a + .16, .55], [a + .30, 1]], DUR, .0)[:, 0]; warm = '#ffc890'
    def lamp(n, loc, size, p, look, a): l = area(n, loc, size, p, look, warm, glossy=False); bake(l.data, 'energy', on(a) * p); return l
    lamp('l0', (0, FRONT - 1.6, 41.6), (9, .4), 2000, (0, FRONT + 2.4, 54), T_BTN + .22); lamp('l0b', (0, FRONT - 1.2, 57.0), (6, .4), 900, (0, FRONT + 2.6, 47), T_BTN + .22)
    for i, (x, z) in enumerate(cells): lamp(f'c{i}', (x, FRONT - 1.3, z + 4.9), (7.0, .3), 900, (x, FRONT + 2.2, z - 3), T_BTN + .50 + .12 * i)
    lamp('lh', (0, FRONT - 2.1, 60.3), (20, .25), 330, (0, FRONT - .2, 67), T_BTN + 1.05); lamp('lb', (0, FRONT - 1.6, 33.6), (8, .2), 200, (0, FRONT, 36.6), T_BTN + .10); lamp('lt', (0, FRONT - 1.8, 69.7), (20, .2), 170, (0, FRONT, 72), T_BTN + 1.2)
    for sx in (-1, 1): lamp('lc', (sx * (W / 2 - 2.05), FRONT - 2.2, 40.6), (1.2, .4), 260, (sx * (W / 2 - 2.05), FRONT - .6, 52), T_BTN + .30)
    # the camera: a drone that follows the page down, then backs away to show it whole
    keys = [[0, -5.5, -47, 63, -2.5, 0, 67.5, 39], [.72, -4.6, -49, 63.5, -.6, 0, 66, 39, 'io'], [1.9, -3.6, -53, 62.5, .1, 0, 61.8, 38, 'io'], [4.1, 4.2, -50, 47, 0, 0, 44, 38, 'io'], [6.4, 5.5, -50, 17.5, 0, 0, 20, 38, 'io'], [7.1, 5.0, -52, 16.5, 0, 0, 21, 37, 'io'], [9.0, -3, -116, 25, 0, 0, 45.5, 37, 'io'], [13.8, -5, -106, 26, 0, 0, 45.8, 37, 'out']]
    cam, a = hand(keys, DUR, .22, sway=.12, tilt=.09, jolt=[[.05, .28], [.76, .8], [1.5, .3], [2.6, .22], [4.0, .2], [5.4, .22], [6.8, .3], [9.18, .06]], freq=.8, shutter=float(os.environ.get('SHUT', 1.0)), rise=[[0, 0], [7.4, 0], [9.0, .045]])
    # dust: out of the crack, behind every fall, and the cloud at the foot
    P = []; r3 = np.random.default_rng(8)
    for x in np.linspace(X0, X1, 40): P.append([.05 + (x - X0) / W * .28 + r3.uniform(0, .08), r3.uniform(1.1, 1.9), (x, -float(far(np.array(x), np.array(H - .2))) - .8, H + r3.uniform(-.6, .4)), (r3.uniform(-1.5, 1.5), -2.5, r3.uniform(-5, -1.5)), .9, r3.uniform(3.5, 7), r3.uniform(.22, .42)])
    for i in range(34): P.append([.75 + r3.uniform(0, .5), r3.uniform(1.6, 2.6), (r3.uniform(X0, X1), -2.2, H - r3.uniform(0, 9)), (r3.uniform(-2, 2), -5, r3.uniform(-8, 1)), 1.5, r3.uniform(6, 10), r3.uniform(.25, .5)])
    for t0, c, sz in drops:
        for _ in range(2): P.append([t0 - .02, r3.uniform(1.8, 3.0), (c[0] + r3.uniform(-1, 1), c[1] - 1.2, c[2] - .5), (r3.uniform(-1.5, 1.5), -3.0, -9 - r3.uniform(0, 6)), 1.8 + .5 * sz, 6.5 + 1.4 * sz, r3.uniform(.30, .60)])
    for i in range(40): t0 = 2.7 + 4.6 * i / 40 + r3.uniform(-.2, .2); x = r3.uniform(-13, 13); P.append([t0, r3.uniform(2.4, 4.0), (x, -4 - r3.uniform(0, 5), 1.5), (x * .45, -5, r3.uniform(1.5, 5.5)), 4, r3.uniform(12, 20), r3.uniform(.35, .7)])
    ng = 5200; gx_ = r3.uniform(X0, X1, ng); gz_ = r3.uniform(2, H, ng); gt = np.interp(H - gz_, [a[0] for a in T_REV], [a[1] for a in T_REV]) + r3.uniform(-.25, .5, ng); e_ = 420; gx_[:e_] = r3.uniform(X0, X1, e_); gz_[:e_] = H; gt[:e_] = .05 + (gx_[:e_] - X0) / W * .28 + r3.uniform(0, .2, e_)
    grains('pebbles', np.c_[gx_, -far(gx_, gz_) - .3, gz_], np.c_[r3.normal(0, 1.6, ng), -r3.uniform(.8, 7.5, ng), r3.normal(-1, 2.0, ng)], gt, newp0, np.clip(r3.lognormal(-3.2, .55, ng), .015, .15), life=3.2, floor=.2)
    if '--nodust' not in sys.argv: puffs('dust', P, a, puff_art(6), '#f3bd92', .95, track([[0, 1.15], [7.7, 1.15], [8.95, .10]], DUR, .1)[:, 0])


import lib; lib.TRANSP = 48
if __name__ == '__main__': run(build, DUR, samples=8, look='AgX', contrast='Medium High Contrast', exposure=.25, bounces=3, noise=.04)
