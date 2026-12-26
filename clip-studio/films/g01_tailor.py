"""A «تفصيل»: a needle breaks through a coat button; thread by thread a website is tailored on dark wool; the button is pressed and the page comes alive. 1 unit = 1 cm."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from real import *
DUR = 10.9; BX, BY = 0.0, -9.6; T_P = 6.2                       # the button (زر), the press
HOLE = .46; ZB = .30                                            # holes' distance, height of the button's top


def yarn_mat(name, a, b, c, d):
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); I = bsdf(m).inputs; at = nt.n('Attribute', _attribute_name='tint', _attribute_type='GEOMETRY').outputs['Fac']; w = nt.math('GREATER_THAN', at, 1.5); f = nt.math('FRACT', at)
    nz = nt.n('TexNoise', Vector=nt.n('TexCoord').outputs['Object'], Scale=.22, Detail=3.0).outputs[0]; k = nt.math('ADD', nt.math('MULTIPLY', f, .7), nt.math('MULTIPLY', nz, .3)); nt.link(nt.mix(w, nt.mix(k, lin(a), lin(b)), nt.mix(k, lin(c), lin(d))), I['Base Color']); I['Roughness'].default_value = .82; I['Specular IOR Level'].default_value = .25; I['Sheen Weight'].default_value = .55; I['Sheen Roughness'].default_value = .4; I['Sheen Tint'].default_value = lin('#cdb9d8'); return m


def silk(name, path, w, h, col, front):
    """Satin, cream first; when the wave passes the picture is printed in it."""
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); I = bsdf(m).inputs; uv = nt.n('UVMap').outputs[0]; g = nt.n('NewGeometry').outputs['Position']; t = image(path, nt, uv, 'EXTEND'); sp = nt.n('SeparateXYZ', Vector=g); dx, dy = nt.math('SUBTRACT', sp.outputs[0], BX), nt.math('SUBTRACT', sp.outputs[1], BY); r = nt.math('SQRT', nt.math('ADD', nt.math('MULTIPLY', dx, dx), nt.math('MULTIPLY', dy, dy))); v = nt.n('Value'); bake_sock(m, v.outputs[0], front)
    k = nt.n('MapRange', Value=nt.math('SUBTRACT', v.outputs[0], r), From__Min=0.0, From__Max=2.4, _interpolation_type='SMOOTHSTEP').outputs[0]; c = nt.mix(k, lin(col), t.outputs['Color']); nt.link(c, I['Base Color']); I['Roughness'].default_value = .27; I['Sheen Weight'].default_value = .35; I['Anisotropic'].default_value = .6; I['Specular IOR Level'].default_value = .95; I['Specular Tint'].default_value = lin('#ffe2b4')
    nt.link(t.outputs['Color'], I['Emission Color']); nt.link(nt.math('MULTIPLY', k, .34), I['Emission Strength']); s = nt.n('Mapping', Vector=g, Scale=(1, 1, 1)).outputs[0]; wv = nt.n('TexWave', Vector=s, Scale=9.0, Distortion=.6, _bands_direction='DIAGONAL').outputs[0]; fd = nt.n('TexNoise', Vector=nt.n('Mapping', Vector=g, Rotation=(0, 0, rad(-24)), Scale=(.055, .15, .2)).outputs[0], Scale=1.0, Detail=1.2, Roughness=.35, Distortion=.9).outputs[0]; nt.link(nt.n('Bump', Height=wv, Strength=.10, Distance=.02, Normal=nt.n('Bump', Height=fd, Strength=.0 if name == 'label' else nt.math('SUBTRACT', .75, nt.math('MULTIPLY', k, .5)), Distance=2.6).outputs[0]).outputs[0], I['Normal']); m.cycles.emission_sampling = 'NONE'; return m


def pillow(name, w, h, r, m, at, z0=.10, puff=.46, seed=0, wr=1.0):
    """A piece of satin sewn down at its edge: full in the middle, small pulls between the stitches."""
    from shapely.geometry import Polygon; from shapely import contains_xy; from scipy.spatial import Delaunay
    pg = Polygon(rrect(w, h, r, 10)); E = np.array(pg.exterior.segmentize(.22).coords)[:-1]; gx, gy = np.meshgrid(np.arange(-w / 2, w / 2, .22), np.arange(-h / 2, h / 2, .22)); I_ = np.c_[gx.ravel(), gy.ravel()]; I_ = I_[contains_xy(pg.buffer(-.12), I_[:, 0], I_[:, 1])]; P = np.concatenate([E, I_]); tri = Delaunay(P).simplices; q = P[tri].mean(1); tri = tri[contains_xy(pg, q[:, 0], q[:, 1])]
    ed = np.minimum(w / 2 - np.abs(P[:, 0]), h / 2 - np.abs(P[:, 1])); s = np.where(w / 2 - np.abs(P[:, 0]) < h / 2 - np.abs(P[:, 1]), P[:, 1], P[:, 0]); z = z0 + puff * (1 - np.exp(-ed / .55)) + .05 * np.sin(s * 2 * math.pi / .88) * np.exp(-ed / .7) + wr * (.44 * (fbm(P[:, 0] / 8.5 + P[:, 1] / 9 + seed * 9, P[:, 1] / 3.4 - P[:, 0] / 9, 2, 7) - .4) + .15 * (fbm(P[:, 0] / 2.6 + seed * 9, P[:, 1] / 1.2, 2, 17) - .5)) * (1 - np.exp(-ed / 1.2)); z = np.maximum(z, .13); z[:len(E)] = .02
    d1, d2 = P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]; cr = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; tri[cr < 0] = tri[cr < 0][:, ::-1]; me = D.meshes.new(name); me.from_pydata(np.c_[P + np.array(at), z].tolist(), [], tri.tolist()); uv = me.uv_layers.new(name='UVMap'); li = tri.ravel(); iw, ih = D.images.load(m['pic'], check_existing=True).size; ar = (iw / ih) / (w / h); su, sv = (1 / ar, 1) if ar > 1 else (1, ar); U = np.c_[(P[li, 0] / w) * su + .5, (P[li, 1] / h) * sv + m['vy']]; uv.data.foreach_set('uv', U.ravel()); return add(name, me, [m], smooth_=True)


def build():
    N = round(DUR * FPS) + 2; t = np.arange(N) / FPS; rng = np.random.default_rng(3); full = '--thin' not in sys.argv
    wool = yarn_mat('wool', '#1b1026', '#2a1a38', '#0c0712', '#170e20'); gold_ = mat('goldthread', '#d9a24e', rough=.34, metal=.72, sheen=.2); gold2 = mat('goldthread2', '#e6b765', rough=.30, metal=.72); cream = mat('creamthread', '#eadfcb', rough=.5, sheen=.3)
    P, C, T_ = woven(-20, 20, -52, 44); cloth = threads('wool', P, C, .046, wool, tint=T_); under = rbox('under', (60, 90, .1), 0, 1, mat('under', '#07040a', rough=1), (0, 0, -1.4)); laid = [cloth]
    # the wool's own fuzz, near the button where the lens is close
    nf = 26000; a = rng.uniform(0, 6.28, nf); r = 1.75 + 10 * np.sqrt(rng.random(nf)); u = np.linspace(0, 1, 5)[None]; ln = rng.lognormal(-1.75, .5, nf)[:, None]; b = rng.uniform(0, 6.28, nf)[:, None]; cu = rng.uniform(-3, 3, nf)[:, None]; an = b + cu * u; X = BX + (r * np.cos(a))[:, None] + ln * u * np.cos(an); Y = BY + (r * np.sin(a))[:, None] + ln * u * np.sin(an); Z = .04 + ln * rng.uniform(.1, .75, nf)[:, None] * np.sin(u * math.pi * .8)
    fz = threads('fuzz', np.stack([X, Y, Z], -1).reshape(-1, 3), np.full(nf, 5), .0032, mat('fuzz', '#3a2948', rough=.7, sheen=.4)); laid.append(fz)
    # ── the page: satin pieces, their edges, embroidery ──
    frontk = np.clip(t - T_P - .04, 0, None) * 30.0
    def sk(n, f, vy, col='#d8c3a4'): m = silk(n, os.path.join(HERE, 'art/silk', f), 1, 1, col, frontk); m['pic'] = os.path.join(HERE, 'art/silk', f); m['vy'] = vy; return m
    panels = [('hero', 22.6, 14.2, .9, (0, .6), 'hero.png', .42), ('c1', 10.8, 9.6, .8, (-5.9, -18.2), 'gold.png', .40), ('c2', 10.8, 9.6, .8, (5.9, -18.2), 'neck.png', .40)]
    for i, (n, w, h, rr_, at, f, vy) in enumerate(panels): o = pillow(n, w, h, rr_, sk(n, f, vy, ('#c3a27a', '#b08d66', '#b08d66')[i]), at, seed=i); laid.append(o); tl = (2.55, 2.86, 3.06)[i]; q = track([[0, 0, 1], [tl - .42, 0, 1], [tl, 1, 1, 'in'], [tl + .1, 1, 1]], DUR, 0)[:, 0]; cx, cy = at; sx = (1, -1, 1)[i]; bake_mats(o, [Matrix.Translation((cx, cy + 5 * (1 - q[f]), 26 * (1 - q[f]))) @ Euler((rad(-46 * (1 - q[f])), rad(sx * 28 * (1 - q[f])), rad(sx * 16 * (1 - q[f])))).to_matrix().to_4x4() @ Matrix.Translation((-cx, -cy, 0)) if t[f] > tl - .42 else Matrix.Translation((0, 0, -80)) for f in range(N)])
    # tailor's chalk: the plan of the page, dust caught on the yarns
    def chalk(segs, T0, sp=46.0, seed=5):
        rc = np.random.default_rng(seed); P_, t_ = [], []; at_t = T0
        for (xa, ya, xb, yb) in segs:
            L = math.hypot(xb - xa, yb - ya); n_ = int(L * 95); u_ = np.sort(rc.random(n_)); w_ = rc.normal(0, .045, n_) + .05 * np.sin(u_ * L * .7); nx_, ny_ = -(yb - ya) / L, (xb - xa) / L; keep = rc.random(n_) < .55 + .45 * np.sin(u_ * L * 6.0 + xa) ** 2; c_ = np.c_[xa + (xb - xa) * u_ + nx_ * w_, ya + (yb - ya) * u_ + ny_ * w_, .062 + rc.uniform(-.02, .03, n_)][keep]; P_.append(c_); t_.append(at_t + u_[keep] * L / sp); at_t += L / sp * .55
        c_ = np.concatenate(P_); d_ = rc.normal(0, .022, c_.shape) * [1, 1, .2]; o = threads('chalk', np.stack([c_ - d_, c_ + d_], 1).reshape(-1, 3), np.full(len(c_), 2), .013, mat('chalk', '#e9e4dc', rough=1), t0=np.concatenate(t_), c0=c_); laid.append(o)
    box_ = lambda cx, cy, w, h, o=1.1: [(cx - w / 2 - o, cy + h / 2, cx + w / 2 + o, cy + h / 2), (cx + w / 2, cy + h / 2 + o, cx + w / 2, cy - h / 2 - o), (cx + w / 2 + o, cy - h / 2, cx - w / 2 - o, cy - h / 2), (cx - w / 2, cy - h / 2 - o, cx - w / 2, cy + h / 2 + o)]
    chalk(box_(0, .6, 23.0, 14.6) + [(-11.3, 7.7, 11.3, -6.5), (-11.3, -6.5, 11.3, 7.7)], 1.72, 62); chalk(box_(-5.9, -18.2, 11.2, 10) + box_(5.9, -18.2, 11.2, 10), 1.80, 62, 6); chalk([(-13.2, 9.2, 13.2, 9.2), (-13.2, 15.1, 13.2, 15.1), (-13.2, 19.9, 13.2, 19.9)], 2.2, 60, 7)
    ST = lambda pts, at, T0, dur, rev=False, mt=gold_, closed=True, **k: (lambda q: laid.append(threads('run', q[0], q[1], .052, mt, t0=T0 + dur * ((q[3].max() - q[3]) if rev else q[3]) / max(q[3].max(), 1e-6), c0=q[2])))(running([(x + at[0], y + at[1]) for x, y in pts], closed=closed, **k))
    edge = lambda w, h, r: np.roll(np.array(rrect(w, h, r, 8)), 1, axis=0)
    (_, w, h, r_, at, _, _), p1, p2 = panels[0], panels[1], panels[2]
    q = running(edge(w - .7, h - .7, r_) + np.array(at), z=.22); Lh = q[3].max() + .9; run_t = lambda d_: np.interp(d_, [0, 5, 21.3, 44, Lh], [2.70, 3.02, 3.52, 3.90, 4.20]); laid.append(threads('run', q[0], q[1], .052, gold_, t0=run_t(q[3]), c0=q[2])); ST(edge(p1[1] - .7, p1[2] - .7, .7), p1[4], 3.35, .8, z=.20); ST(edge(p2[1] - .7, p2[2] - .7, .7), p2[4], 3.5, .8, z=.20)
    ST([(-13.2, 19.9), (13.2, 19.9)], (0, 0), 3.95, .6, rev=True, mt=cream, closed=False)
    def EM(polys, T0, dur, mt, **k): q = satin(polys, **k); x = q[3][:, 0]; laid.append(threads('emb', q[0], q[1], k.get('gap', .045) * .62, mt, t0=T0 + dur * (x.max() - x) / max(np.ptp(x), 1e-6) + rng.uniform(0, .05, len(x)), c0=q[2]))
    EM(polys_of('موقعك', h=2.7, wght=600, at=(7.6, 17.3)), 4.0, .5, cream, gap=.05, lmax=.9, height=.10); EM(polys_of('تفصيل', w=20.5, wght=800, at=(0, 12.2)), 4.25, 1.2, gold2, gap=.055, height=.17)
    EM(polys_of(logo_=True, h=1.75, at=(0, 22.6)), 4.95, .5, cream, gap=.036, lmax=.7, height=.08, angle=70)
    for i in range(3): ST([(10.6, 23.2 - .62 * i), (13.0, 23.2 - .62 * i)], (0, 0), 5.0 + .08 * i, .15, mt=cream, closed=False, st=2.2, gap=.2)
    ST([(-11.9 + .62 * math.cos(q), 22.8 + .62 * math.sin(q)) for q in np.linspace(0, 6.283, 30)[:-1]], (0, 0), 5.0, .25, mt=cream, st=.34, gap=.05); ST([(-11.45, 22.35), (-10.95, 21.85)], (0, 0), 5.25, .1, mt=cream, closed=False, st=.6, gap=.05)
    # the woven label further down the page
    lb = silk('label', os.path.join(HERE, 'art/silk/neck.png'), 1, 1, '#e9dcc4', frontk * 0 - 9); lb['pic'] = os.path.join(HERE, 'art/silk/neck.png'); lb['vy'] = .5; laid.append(pillow('label', 17.5, 9.2, .25, lb, (0, -35.2), puff=.12, seed=5, wr=.08)); ink = mat('inkthread', '#2a1236', rough=.42, sheen=.3)
    EM(polys_of(logo_=True, h=3.2, at=(0, -33.9)), -5, .1, ink, gap=.042, lmax=.8, height=.10, angle=70, z=.26); EM(polys_of('نفصّل مواقع', h=2.1, wght=600, at=(0, -37.4)), 7.95, .85, mat('goldthread3', '#b9812f', rough=.32, metal=.6), gap=.042, lmax=.8, height=.09, z=.26)
    for sx in (-1, 1): ST([(sx * 8.3, -31.1), (sx * 8.3, -39.3)], (0, 0), -5, .1, closed=False, z=.16, st=.5, gap=.22)
    # ── the button: mother of pearl, four holes ──
    pearl = D.materials.new('pearl'); pearl.use_nodes = True; nt = NT(pearl.node_tree); I = bsdf(pearl).inputs; tc = nt.n('TexCoord').outputs['Object']; nz = nt.n('TexNoise', Vector=nt.n('Mapping', Vector=tc, Scale=(.5, 1.6, 1)).outputs[0], Scale=1.6, Detail=4.0, Distortion=1.2).outputs[0]; nt.link(nt.ramp(nz, [(.30, lin('#cfc2b4')), (.45, lin('#f0e4d6')), (.55, lin('#d9d2dc')), (.66, lin('#f3e6d2')), (.8, lin('#c8d0cc'))]), I['Base Color']); I['Roughness'].default_value = .22; I['Coat Weight'].default_value = 1; I['Coat Roughness'].default_value = .03; I['Subsurface Weight'].default_value = 0; I['Thin Film Thickness'].default_value = 420; I['Specular IOR Level'].default_value = .7
    B = empty('B'); circ = lambda r, n=72, c=(0, 0): [(c[0] + r * math.cos(q), c[1] + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; hs = [(HOLE * sx, HOLE * sy) for sx, sy in ((-1, 1), (1, -1), (1, 1), (-1, -1))]
    pl = add('plate', curve_mesh('plate', [circ(1.36)] + [circ(.19, 28, c) for c in hs], .17, .035, 3), [pearl], B); shade(pl, 35); pl.location = (0, 0, .165)
    lathe('rim', [(1.22, .12), (1.28, .245), (1.40, .345), (1.56, .385), (1.72, .345), (1.80, .24), (1.78, .13), (1.62, .06), (1.2, .05)], pearl, 128, parent=B); lathe('back', [(1.3, .08), (0, .075)], mat('hole', '#120b08', rough=.8), 48, parent=B); lathe('ring', [(1.16, .247), (1.19, .262), (1.22, .247)], gold('gr', .16), 96, parent=B)
    # its thread: four strokes make a cross; every loop stands high behind the needle and is then pulled flat
    LOOP = [(hs[0], hs[1], .42, .98), (hs[2], hs[3], 1.18, 1.62)]; TH = mat('sew', '#dba650', rough=.32, metal=.7)
    def strand(name, pts, parent=None, r=.058):
        A_ = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A_, axis=0), axis=1))]; n = max(8, int(d[-1] / .05)); s = np.linspace(0, d[-1], n); Q = np.stack([np.interp(s, d, A_[:, i]) for i in range(3)], 1); T__ = np.gradient(Q, axis=0); T__ /= np.linalg.norm(T__, axis=1)[:, None]; U = np.cross(T__, [.3, .2, 1]); U /= np.maximum(np.linalg.norm(U, axis=1), 1e-6)[:, None]; V = np.cross(T__, U); ls = [Q + r * .5 * (np.cos(s / .1 + k * 2.094)[:, None] * U + np.sin(s / .1 + k * 2.094)[:, None] * V) for k in range(3)]; o = threads(name, np.concatenate(ls), [n] * 3, r * .56, TH); o.parent = parent; return o
    # ── the needle: its way through the holes, then away along the cloth ──
    LN = 4.6; prof = [(0, 0), (.012, .05), (.035, .35), (.062, 1.0), (.075, 2.4), (.08, 3.8), (.075, 4.4), (.04, 4.57), (0, 4.6)]; nd = lathe('needle', [(r, -z) for r, z in prof][::-1], mat('steel', '#e9e4de', rough=.13, metal=1.0), 40); nd.scale = (1, 1, 1); eye = rbox('eye', (.2, .042, .5), .012, 2, mat('eye', '#0b0908', rough=.6), (0, 0, -4.12), nd)
    def arc(a, b, H, n=60): q = np.linspace(0, math.pi, n); return [(BX + a[0] + (b[0] - a[0]) * (1 - math.cos(w)) / 2, BY + a[1] + (b[1] - a[1]) * (1 - math.cos(w)) / 2, ZB + H * math.sin(w)) for w in q]
    A0 = arc(hs[0], hs[1], 5.6); A1 = arc(hs[2], hs[3], 5.2); ext = np.array(edge(w - .7, h - .7, r_)) + np.array(at); go_ = [(BX + 2.6, BY + .6, -1.6), (BX + 2.7, BY + 1.0, .6)]
    way = [(BX + hs[0][0], BY + hs[0][1], -5.5)] + A0 + [(BX + hs[1][0], BY + hs[1][1], -5.2), (BX + hs[2][0], BY + hs[2][1], -5.2)] + A1 + [(BX + hs[3][0], BY + hs[3][1], -5.0)]
    W_, ends = path_of([way], .05, .10); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W_, axis=0), axis=1))]; at_ = lambda p: d[np.argmin(np.linalg.norm(W_ - np.array(p), axis=1))]
    s1, s2 = at_(A0[0]), at_(A0[-1]); s3, s4 = at_(A1[0]), at_(A1[-1]); S_ = track([[0, s1 + .75], [.06, s1 + 1.3, 'lin'], [.40, s1 + 5.0, 'out'], [.62, s1 + 5.9, 'io'], [.98, s2 + 5.0, 'in'], [1.0, s3 - .4, 'lin'], [1.24, s3 + 4.8, 'out'], [1.38, s3 + 5.8, 'io'], [1.62, s4 + 5.0, 'in'], [1.7, s4 + 5.2]], DUR, .02)[:, 0]
    pt = lambda s: np.array([np.interp(s, d, W_[:, i]) for i in range(3)]); ms = []
    loops = []
    # the loops follow the eye of the needle, then are pulled flat into a cross
    def ply(Q, r, tw): T__ = np.gradient(Q, axis=0); T__ /= np.linalg.norm(T__, axis=1)[:, None]; U = np.cross(T__, [.3, .2, 1]); U /= np.maximum(np.linalg.norm(U, axis=1), 1e-6)[:, None]; V = np.cross(T__, U); return np.concatenate([Q + r * .5 * (np.cos(tw + q * 2.094)[:, None] * U + np.sin(tw + q * 2.094)[:, None] * V) for q in range(3)])
    for k, (a, b, H_, sa, sb, t2) in enumerate(((hs[0], hs[1], 5.6, s1, s2, 1.02), (hs[2], hs[3], 5.2, s3, s4, 1.66))):
        q = np.linspace(0, math.pi, 260); dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); arcp = lambda h, e, pw=1.0: np.stack([BX + a[0] + dx * (1 - np.cos(q)) / 2 - e * dy / L, BY + a[1] + dy * (1 - np.cos(q)) / 2 + e * dx / L, (ZB if h > 1 else ZB - .16) + h * np.sin(q) ** pw], 1); cen = arcp(H_, 0); sc = np.interp(np.arange(260), np.linspace(0, 259, 60), [at_(p) for p in arcp(H_, 0)[np.linspace(0, 259, 60).astype(int)]]); sc = np.maximum.accumulate(sc); tt = np.interp(sc + 4.12, np.maximum.accumulate(S_) + np.arange(N) * 1e-6, t); tt[sc + 4.12 > S_[int(1.0 * FPS) if k == 0 else int(1.7 * FPS)]] = t2 - .06
        for j in range(2):
            e = .055 * (2 * j - 1); tw = np.linspace(0, 52, 260); tight = ply(arcp(.30 + .11 * k, e, .5), .058, tw); tall = ply(arcp(H_ * (1 if j else .97), e * .6), .058, tw); o = threads(f'loop{k}{j}', tight, [260] * 3, .0325, TH); A_ = o.data.attributes.new('tall', 'FLOAT_VECTOR', 'POINT'); A_.data.foreach_set('vector', tall.astype(np.float32).ravel()); B_ = o.data.attributes.new('t0', 'FLOAT', 'POINT'); B_.data.foreach_set('value', np.tile(tt, 3).astype(np.float32)); loops.append(o); morph_gn(o, track([[0, 1], [t2, 1], [t2 + .20, 0, 'in']], DUR, 0)[:, 0])
    # afterwards it runs the edge of the satin like a machine
    R_ = np.concatenate([[(BX + 2.2, BY + 1.0)], ext, ext[:1]]); dr = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R_, axis=0), axis=1))]
    for f in range(N):
        if t[f] < 1.75: p = pt(S_[f]); q = pt(S_[f] - .8); v = Vector(p - q)
        else:
            s = dr[1] + float(np.interp(t[f], [2.70, 3.02, 3.52, 3.90, 4.20], [0, 5, 21.3, 44, Lh])) + .5; p2 = np.array([np.interp(s, dr, R_[:, i]) for i in (0, 1)]); b2 = np.array([np.interp(max(0, s - 1.6), dr, R_[:, i]) for i in (0, 1)]); ph = (s - dr[1]) / .88; zz = .16 + .34 * math.sin(2 * math.pi * ph); p = np.array([*p2, zz]); v = Vector((*(p2 - b2), -.42 + .22 * math.cos(2 * math.pi * ph)))
            if t[f] < 2.68 or t[f] > 4.22: p = np.array([0, 0, -30.0])
        ms.append(Matrix.LocRotScale(Vector(p), v.normalized().to_track_quat('Z', 'X'), None))
    bake_mats(nd, ms)
    # ── the press ──
    prs = track([[0, 0], [.06, 0], [.12, .10, 'out'], [.30, 0, 'io'], [.96, 0], [1.02, .08, 'out'], [1.2, 0, 'io'], [1.66, 0], [1.80, -.13, 'io'], [2.2, -.06, 'back'], [T_P - .16, -.06], [T_P, -.62, 'in'], [T_P + .10, -.60], [T_P + .42, -.02, 'back'], [T_P + .8, -.06, 'io']], DUR, 0)[:, 0]; zb_ = np.where(prs < 0, prs * .55, prs) + .05; bake(B, 'location', zb_, 2); [bake(o, 'location', zb_ - .05, 2) for o in loops]; B.location = (BX, BY, 0); cloth_gn(laid, None, [(BX, BY, 2.5, prs)], (BX, BY, T_P + .02, 30.0, 1.9, .62, 26.0))
    # ── light: one soft window from the back left, a violet breath from the right ──
    world('#0a0610', .25); area('key', (-24, 20, 26), (16, 12), 21000, (0, -4, 0), '#ffdcb0', glossy=True); area('rim', (20, 26, 9), (18, 5), 8000, (0, -6, 0), '#b28cff', glossy=True); area('front', (6, -34, 30), (20, 10), 3200, (0, -4, 0), '#ffe6cc'); panel('strip', (-6.5, BY - 7, 5), (2.2, 10), 5.0, (BX, BY, 3), '#fff0dc'); panel('strip2', (7.5, BY + 3, 6), (1.6, 10), 4.0, (BX, BY, 3), '#cbb0ff'); panel('sp', (-9, 8, 13), (9, 5), 5.0, (BX, BY, 0), '#fff1dc')
    top_ = area('top', (0, -8, 60), (30, 70), 1.0, (0, 0, 0), '#ffe9d2'); bake(top_.data, 'energy', track([[0, 0], [3.0, 0], [5.2, 9000, 'io'], [T_P, 9000], [T_P + .5, 15000, 'out']], DUR, .1)[:, 0])
    for i in range(44): em = mat(f'bk{i}', '#000000', emit=('#ffb469', '#ffcf97', '#ff9d5c', '#c79bff')[i % 4], emit_power=rng.uniform(1.5, 9)); lp_ = cyl(f'bk{i}', rng.uniform(.35, .95), .1, em, (rng.uniform(-21, 21), rng.uniform(55, 80), rng.uniform(1, 27)), (90, 0, 0), 24); lp_.visible_diffuse = lp_.visible_shadow = False; em.cycles.emission_sampling = 'NONE'
    # ── the camera ──
    keys = [[0, 2.5, BY - 5.4, 3.0, -.15, BY + .2, 1.0, 46], [.42, 2.3, BY - 6.9, 3.7, -.1, BY + .2, 2.3, 44, 'out'], [1.10, .5, BY - 7.3, 3.9, 0, BY + .1, 1.7, 44, 'io'], [1.72, -1.2, BY - 6.4, 4.1, 0, BY, .5, 46, 'io'], [2.75, -4.4, BY - 6.6, 9.0, -1.2, BY + 2.4, 0, 42, 'io'], [3.4, 1.0, BY - 8.6, 13.5, 1.6, BY + 3.2, 0, 42, 'io'], [4.0, 3.5, BY - 8, 29, .5, .2, 0, 41, 'io'], [5.25, 1.5, -33, 47, 0, 1.2, 0, 38, 'io'], [T_P - .2, .3, -30, 48, 0, 1.0, 0, 38, 'io'], [T_P + .12, .2, -30, 47, 0, .9, 0, 38, 'in'], [7.2, -1.2, -28, 47.5, 0, .8, 0, 38, 'io'], [7.95, -1.0, -56, 29, 0, -34.9, 0, 38, 'io'], [DUR, 2.2, -53.5, 22.5, .35, -35.2, 0, 40, 'io']]
    hand(keys, DUR, .10, sway=.035, tilt=.10, jolt=[[.02, .5], [1.70, .35], [T_P + .01, .28]], fstop=[[0, .085], [2.0, .085], [3.8, .16], [5.25, .3], [7.3, .3], [8.1, .2], [DUR, .16]], focus=[[0, BX, BY - .35, .3], [.42, BX - .3, BY + .3, 1.2, 'out'], [1.2, BX, BY - .2, .3], [2.75, BX, BY + .8, .1], [3.45, 1.5, BY + 3, .1], [4.1, 0, 0, 0], [7.2, 0, 0, 0], [7.95, 0, -35.0, .2], [DUR, 0, -35.6, .2]], shutter=float(os.environ.get('SHUT', 1.0)))


if __name__ == '__main__': run(build, DUR, samples=8, look='AgX', contrast='Medium High Contrast', exposure=.2, bounces=3, noise=.04)
