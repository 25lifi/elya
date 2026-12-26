"""Film 10 «المعرض»: a gilded picture on an ultramarine wall; the camera flies into it, and the picture is a museum in white marble and sun. One shot, no cut: «موقعك» rises out of
the floor, past the framed sites, through the arch, round a browser window cut out of marble, «قطعة فنية.», and the last frame receives the elyaweb logo in gold relief. 14.6 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
DUR = 14.6; ART = os.path.join(HERE, 'art'); X, END, ZW, ARCH = 4.5, 37.0, 5.6, 15.5; T_W1, T_W2, T_LOGO, T_NAME = 1.15, 6.65, 11.15, 12.15; BLUE = '#1230c4'
LEFT, RIGHT, FACE = (rad(90), 0, rad(90)), (rad(90), 0, rad(-90)), (rad(90), 0, 0)


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]; fl = lambda f: np.array([f(t) for t in T]); rng = np.random.default_rng(10); world('#eef4ff', .85, cam='#b9d6f3')
    su = D.lights.new('sun', 'SUN'); su.energy = 5.2; su.angle = rad(1.1); su.color = lin('#ffe2b4')[:3]; so = D.objects.new('sun', su); bpy.context.collection.objects.link(so); so.rotation_euler = Vector((-.62, .40, -.86)).to_track_quat('-Z', 'Y').to_euler()
    br = gold('gold', .2); wm = marble('white', '#f7f4ef', '#a8a29c', .5, .10); gm = marble('grey', '#cfcac4', '#8e8882', .6, .09); wall = mat('wall', '#f4ede3', rough=.75, grain=[3, .03]); trim = mat('trim', '#fffaf2', rough=.45); blue = mat('blue', BLUE, rough=.34, coat=.5, coat_rough=.12, spec=.5); navy = mat('navy', '#0c1a66', rough=.6, sheen=.4, grain=[6, .05]); vel = mat('rope', '#1a37d0', rough=.7, sheen=1.0)

    # ── the building: a tiled floor with brass lines, walls with raised panels, ribs of a glass roof, an arch between the halls
    TL = 1.5
    for name, m, par in (('tA', wm, 0), ('tB', gm, 1)):
        q = [(i, j) for i in range(-3, 3) for j in range(0, int(END / TL) + 1) if (i + j) % 2 == par]; vs = [(i * TL + a, j * TL + b, 0) for i, j in q for a, b in ((0, 0), (TL, 0), (TL, TL), (0, TL))]; me = D.meshes.new(name); me.from_pydata(vs, [], [tuple(range(4 * k, 4 * k + 4)) for k in range(len(q))]); add(name, me, [m])
    for i in range(-3, 4): rbox(f'lx{i}', (.022, END, .004), 0, 1, br, (i * TL, END / 2, .001))
    for j in range(int(END / TL) + 1): rbox(f'ly{j}', (2 * X, .022, .004), 0, 1, br, (0, j * TL, .001))
    up = lambda o, loc, rot=FACE: (setattr(o, 'rotation_euler', rot), setattr(o, 'location', loc), shade(o, 30))[2]
    for s, rot in ((-1, LEFT), (1, RIGHT)):
        rbox(f'wall{s}', (.3, END, ZW), 0, 1, wall, (s * (X + .15), END / 2, ZW / 2)); rbox(f'skirt{s}', (.10, END, .42), .02, 3, wm, (s * (X - .05), END / 2, .21)); rbox(f'corn1{s}', (.34, END, .16), .05, 4, trim, (s * (X - .12), END / 2, ZW - .08)); rbox(f'corn2{s}', (.18, END, .14), .04, 4, trim, (s * (X - .08), END / 2, ZW - .26)); rbox(f'corng{s}', (.20, END, .025), .01, 2, br, (s * (X - .09), END / 2, ZW - .18))
        for k in range(9): y = 2.0 + k * 4.0; up(add(f'pan{s}{k}', curve_mesh(f'pan{s}{k}', [rrect(3.5, 4.2, .02, 2), rrect(3.36, 4.06, .02, 2)], .05, .018, 3), [trim]), (s * (X - .02), y, 2.85), rot)
    arc = lambda r, z, a0=0, a1=180, n=40: [(r * math.cos(rad(lerp(a0, a1, i / n))), z + r * math.sin(rad(lerp(a0, a1, i / n)))) for i in range(n + 1)]
    rib = curve_mesh('rib', [arc(X + .36, ZW) + arc(X - .10, ZW, 180, 0)], .30, .03, 2)
    for k in range(int(END / 2.4) + 1): o = D.objects.new(f'rib{k}', rib); bpy.context.collection.objects.link(o); o.data.materials.append(trim) if not o.data.materials else None; up(o, (0, .5 + k * 2.4, 0))
    for a in (24, 57, 90, 123, 156): c, s = math.cos(rad(a)) * (X + .12), math.sin(rad(a)) * (X + .12); rbox(f'pur{a}', (.10, END, .10), .02, 2, trim, (c, END / 2, ZW + s))
    H_, W_ = 4.5, 2.05; hole = [(W_, 0), (W_, H_ - 0)] + arc(W_, H_ - 0, 0, 180, 40)[1:-1] + [(-W_, H_), (-W_, 0)]; up(add('archw', curve_mesh('archw', [[(X, .001), (X, ZW)] + arc(X + .3, ZW, 0, 180) + [(-X, ZW), (-X, .001)] + hole[::-1]], .7, 0), [wall]), (0, ARCH, 0))
    for d, m, w in ((.40, trim, .26), (.45, br, .05)): g_ = .02 if w > .1 else .035; inner = [(W_ - g_, 0), (W_ - g_, H_)] + arc(W_ - g_, H_, 0, 180, 40)[1:-1] + [(-W_ + g_, H_), (-W_ + g_, 0)]; outer = [(W_ + w, 0), (W_ + w, H_)] + arc(W_ + w, H_, 0, 180, 40)[1:-1] + [(-W_ - w, H_), (-W_ - w, 0)]; up(add(f'archt{w}', curve_mesh(f'archt{w}', [outer + inner[::-1]], 2 * d, .02, 2), [m]), (0, ARCH, 0))
    fl_ = lambda r, n=20: [(r * (1 - .075 * abs(math.sin(n * q / 2)) ** .7) * math.cos(q), r * (1 - .075 * abs(math.sin(n * q / 2)) ** .7) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 240, endpoint=False)]; cm = curve_mesh('col', [fl_(.33)], 4.3, 0); cb = lathe('cb', [(0, 0), (.52, 0), (.52, .16), (.47, .18), (.49, .27), (.42, .34), (.36, .40), (.34, .46), (0, .46)], wm, 64); ct = lathe('ct', [(0, 0), (.33, 0), (.36, .05), (.34, .10), (.46, .24), (.52, .27), (.52, .40), (0, .40)], wm, 64); cb.hide_render = ct.hide_render = True
    for k, y in enumerate((18.2, 23.2, 28.2, 33.2)):
        for s in (-1, 1):
            for me, z in ((cm, .44 + 2.15), (cb.data, 0), (ct.data, 4.72)): o = D.objects.new('c', me); bpy.context.collection.objects.link(o); o.location = (s * 3.72, y, z); me.materials.append(wm) if not me.materials else None; shade(o, 40)
            rbox(f'ent{k}{s}', (1.1, 1.1, .5), .03, 2, trim, (s * 3.9, y, 5.36))
    rbox('endw', (2 * X + 1, .3, 12), 0, 1, navy, (0, END + .15, 6)); up(add('endt', curve_mesh('endt', [rrect(7.0, 5.0, .02, 2), rrect(6.86, 4.86, .02, 2)], .05, .018, 3), [br]), (0, END - .01, 3.0))

    # ── gilded frames
    me_b = D.meshes.new('bead'); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=12, v_segments=8, radius=.026); b.to_mesh(me_b); b.free(); me_b.materials.append(br); me_b.polygons.foreach_set('use_smooth', [True] * len(me_b.polygons))
    petal = lambda r, n: [(r * (.62 + .38 * abs(math.cos(n * q / 2)) ** .8) * math.cos(q), r * (.62 + .38 * abs(math.cos(n * q / 2)) ** .8) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 120, endpoint=False)]
    PRO = [(0, -.02), (0, .075), (.025, .095), (.05, .08), (.085, .055), (.12, .055), (.18, .085), (.24, .15), (.275, .215), (.31, .235), (.345, .215), (.36, .165), (.385, .15), (.40, .13), (.40, -.02)]
    def gilt(name, w, h, loc, rot, k=1.0):
        e = empty(name, loc); e.rotation_euler = rot; vs = [(sx * (w / 2 + o * k), sy * (h / 2 + o * k), z * k) for o, z in PRO for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fs = [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(len(PRO) - 1) for j in range(4)]
        me = D.meshes.new(name); me.from_pydata(vs, [], [f[::-1] for f in fs]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); shade(add(name + '-f', me, [br], e), 48); a, c = w / 2 + .068 * k, h / 2 + .068 * k
        for p0, p1 in (((-a, -c), (a, -c)), ((a, -c), (a, c)), ((a, c), (-a, c)), ((-a, c), (-a, -c))):
            n = round(math.dist(p0, p1) / (.058 * k)); 
            for i in range(n): o = D.objects.new('bd', me_b); bpy.context.collection.objects.link(o); o.parent = e; o.location = (lerp(p0[0], p1[0], i / n), lerp(p0[1], p1[1], i / n), .078 * k); o.scale = (k,) * 3
        a, c = w / 2 + .27 * k, h / 2 + .27 * k
        for x, y, r in [(sx * a, sy * c, .26) for sx in (-1, 1) for sy in (-1, 1)] + [(0, c, .22), (0, -c, .22), (a, 0, .22), (-a, 0, .22)]:
            for j, (q, z, n) in enumerate(((1, .20, 8), (.68, .25, 6), (.30, .30, 24))): o = add(name + '-r', curve_mesh(name + '-r', [petal(r * q * k, n)], .10 * k, .035 * k, 4), [br], e); o.location = (x, y, z * k); o.rotation_euler = (0, 0, rad(22 * j)); shade(o, 50)
        return e
    def picture(name, w, h, loc, rot, img, o0, o1, t0, t1, k=1.0, lamp=True):
        e = gilt(name, w, h, loc, rot, k); iw, ih = D.images.load(img, check_existing=True).size; vis = h / w * iw; s = uv_plane(add(name + '-s', slab_me(w, h), [], e), w, h); s.location = (0, 0, .01); s.data.materials.append(screen_mat(name + '-m', img, 1.0, .25, page=[ih / vis, fl(lambda t: lerp(o0, o1, smoother((t - t0) / (t1 - t0))))], rough=.35))
        if lamp: y = h / 2 + .62; tube(name + '-l1', [(0, h / 2 + .30, .05), (0, y, .10), (0, y + .06, .34), (0, y, .50)], .014, br, parent=e); cyl(name + '-l2', .045, w * .45, br, (0, y - .02, .52), (0, 90, 0), bevel=.01, parent=e)
        return e
    def slab_me(w, h): me = D.meshes.new('pic'); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); return me
    P_, D_ = (lambda n: os.path.join(ART, 'ph', n + '.png')), (lambda n: os.path.join(ART, 'dt', n + '.png')); G = X - .02
    picture('p1', 2.0, 3.1, (-G, 6.0, 2.85), LEFT, P_('perfume'), 0, .16, 2.2, 4.0); picture('p2', 2.0, 3.1, (G, 6.0, 2.85), RIGHT, P_('flowers'), 0, .10, 1.6, 3.4); picture('p3', 2.0, 3.1, (-G, 10.0, 2.85), LEFT, P_('jewelry'), 0, .16, 2.8, 4.4); picture('p4', 2.0, 3.1, (G, 10.0, 2.85), RIGHT, P_('sweets'), 0, .16, 3.0, 5.0)
    picture('p5', 2.0, 3.1, (G, 14.0, 2.85), RIGHT, P_('cafe'), 0, .14, 3.4, 5.4); picture('p6', 2.0, 3.1, (-G, 14.0, 2.85), LEFT, P_('travel'), 0, .14, 3.2, 5.0); picture('p7', 2.7, 2.1, (-G, 20.7, 2.85), LEFT, D_('jewelry'), 0, .12, 6.0, 8.5); picture('p8', 2.7, 2.1, (G, 20.7, 2.85), RIGHT, D_('travel'), 0, .12, 6.0, 8.5); picture('p9', 2.7, 2.1, (-G, 25.7, 2.85), LEFT, D_('flowers'), 0, .12, 8.0, 10.5); picture('p10', 2.7, 2.1, (G, 25.7, 2.85), RIGHT, D_('perfume'), 0, .12, 8.0, 10.5)

    # ── the first wall, and the picture one can fly into
    w0, h0 = 2.36, 4.2; zc = 2.75; o = up(add('front', curve_mesh('front', [[(-16, -1), (16, -1), (16, 14), (-16, 14)], [(-w0 / 2, zc - h0 / 2), (w0 / 2, zc - h0 / 2), (w0 / 2, zc + h0 / 2), (-w0 / 2, zc + h0 / 2)]], .24, 0), [navy]), (0, -.14, 0)); gilt('g0', w0, h0, (0, -.26, zc), FACE); rbox('ffl', (32, 16, .1), 0, 1, mat('ffloor', '#0a1550', rough=.12, coat=1.0), (0, -8.02, -.05)); area('front-l', (-3.2, -6.5, 7), (2, 2), 520, (0, 0, 2.8), '#ffe7c4'); area('front-r', (4, -5, 1.6), (.6, 4), 160, (0, 0, 2.6), '#c9d6ff')

    # ── the words rise out of the marble
    edge = mat('blue-edge', '#0a1a74', rough=.6)      # satin sides: gold ones got lost in the marble
    def rise(name, text, size, fit, y, t1, m, dp):
        r, w = word(name, text, size, dp, .02, [m, edge], 800, fit=fit); r.location = (0, y, 0); lo = min(o.location.z - max(abs(v.co.y) for v in o.data.vertices) for o in w); hi = max(o.location.z + max(abs(v.co.y) for v in o.data.vertices) for o in w); H = hi - lo + .1; mid = [o.location.copy() - Vector((0, 0, lo - .015)) for o in w]; od = sorted(range(len(w)), key=lambda i: -mid[i].x)
        for n_, i in enumerate(od): a0 = t1 + .07 * n_; q = w[i].rotation_euler.to_quaternion() if w[i].rotation_euler.x else Euler((rad(90), 0, 0)).to_quaternion(); bake_mats(w[i], [Matrix.LocRotScale(mid[i] + Vector((0, 0, -H * (1 - (spring((t - a0) / 1.0, 1.1, 5.4) if t > a0 else 0)))), q, None) for t in T])
    rise('w1', 'موقعك', 2.0, 3.35, 12.4, T_W1, blue, .5); rise('w2', 'قطعة فنية.', 1.4, 2.12, 22.2, T_W2, blue, .36)

    # ── the plinth, behind a rope
    PY = 24.4; rbox('pl1', (1.5, 1.5, .16), .03, 4, gm, (0, PY, .08)); rbox('pl2', (1.06, 1.06, 1.02), .02, 3, wm, (0, PY, .66)); rbox('pl3', (1.26, 1.26, .12), .035, 5, wm, (0, PY, 1.21)); rbox('pl4', (1.30, 1.30, .022), .008, 2, br, (0, PY, 1.14)); off = track([[0, 0], [7.3, 0], [8.4, .15, 'io'], [DUR, .15]], DUR, .03)[:, 0]
    # the sculpture: a browser window cut out of white marble, a gold star on its back
    bw = empty('bw'); bx = empty('bx', (0, 0, 0), bw); bx.rotation_euler = (rad(90), 0, 0); BWD, BHT = 2.75, 2.35; vm = marble('statue', '#fbf9f5', '#9d968f', .9, .16, .6, .35); slab('b-body', BWD, BHT, .26, .17, .035, vm, bx); shade(add('b-lip', curve_mesh('b-lip', [rrect(BWD - .10, BHT - .52, .10), rrect(BWD - .20, BHT - .62, .06)], .06, .016, 4), [vm], bx), 40).location = (0, -.19, .14)
    sc = uv_plane(slab('b-scr', BWD - .20, BHT - .62, .004, .06, 0, None, bx, (0, -.19, .134)), BWD - .20, BHT - .62); pg = os.path.join(ART, 'dt', 'perfume.png'); iw, ih = D.images.load(pg, check_existing=True).size; vis = (BHT - .62) / (BWD - .20) * iw; sc.data.materials.append(screen_mat('b-page', pg, 1.0, .6, page=[ih / vis, off * 1.35]))
    dme = D.meshes.new('dot'); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=20, radius=.062); b.to_mesh(dme); b.free(); dme.materials.append(br); dme.polygons.foreach_set('use_smooth', [True] * len(dme.polygons))
    for i in range(3): o = D.objects.new('dot', dme); bpy.context.collection.objects.link(o); o.parent = bx; o.location = (-BWD / 2 + .24 + .19 * i, BHT / 2 - .225, .135)
    slab('b-url', 1.25, .19, .05, .09, .02, gm, bx, (.18, BHT / 2 - .225, .135)); slab('b-pin', .30, .10, .05, .045, .015, br, bx, (BWD / 2 - .32, BHT / 2 - .225, .135)); cyl('b-stem', .035, .5, br, (0, 0, -BHT / 2 - .10), parent=bw)
    st = json.load(open(os.path.join(ART, 'logo.json')))['shapes'][-1]['pts']; sx_, sy_ = [p[0] for p in st], [p[1] for p in st]; ks = 1.25 / (max(sx_) - min(sx_)); so_ = add('b-star', curve_mesh('b-star', [[((x - (max(sx_) + min(sx_)) / 2) * ks, -(y - (max(sy_) + min(sy_)) / 2) * ks) for x, y in st]], .07, .02, 4), [br], bx); so_.location = (0, 0, -.14); shade(so_, 40)
    yaw = track([[0, -172], [5.8, -138], [7.6, 5, 'out'], [9.0, 12, 'io'], [11, 60, 'io'], [DUR, 80]], DUR, .08)[:, 0]; bake_mats(bw, [Matrix.LocRotScale(Vector((0, PY, 1.27 + .20 + BHT / 2 + .03 * math.sin(t * 2.1))), Euler((0, 0, rad(yaw[f]))), None) for f, t in enumerate(T)])
    post = [(-1.75, PY - 1.7), (1.75, PY - 1.7), (1.75, PY + 1.7), (-1.75, PY + 1.7)]
    for i, (x, y) in enumerate(post):
        lathe(f'post{i}', [(0, 0), (.17, 0), (.17, .02), (.05, .05), (.022, .08), (.022, .86), (.045, .88), (.045, .92), (.03, .94), (.045, .985), (.03, 1.02), (0, 1.03)], br, 40, (x, y, 0)); x2, y2 = post[(i + 1) % 4]
        if i: tube(f'rope{i}', [(lerp(x, x2, u), lerp(y, y2, u), .90 - .34 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 30)], .032, vel)
    for s in (-1, 1): rbox(f'vb{s}', (.8, .8, .9), .02, 3, gm, (s * 2.35, 31.4, .45)); lathe(f'vase{s}', [(0, 0), (.20, 0), (.22, .04), (.12, .12), (.16, .22), (.34, .52), (.38, .74), (.30, .96), (.17, 1.10), (.15, 1.20), (.24, 1.30), (.22, 1.31), (.13, 1.2), (0, 1.1)], blue, 80, (s * 2.35, 31.4, .9))

    # ── the last frame: the logo pushes out of the canvas in gold
    FZ = 3.25; fw, fh = 2.75, 2.9; gilt('gl', fw, fh, (0, END - .03, FZ), FACE); cv = up(add('canvas', slab_me(fw, fh), [mat('canvas', BLUE, rough=.55, grain=[26, .08])]), (0, END - .045, FZ)); r4, w4 = logo('logo', .6, .12, .012, [br]); k_ = 2.35 / r4['w']
    for n_, o in enumerate(w4):
        c = Vector((o.location.x * k_, 0, o.location.z * k_)); star = n_ == len(w4) - 1; a0 = T_LOGO + .07 * n_ + .25 * star; ms = []
        for t in T: u = spring((t - a0) / .9, 1.2, 5.2) if t > a0 else 0; ms.append(Matrix.LocRotScale(Vector((0, END - .045 + .16 - .22 * u, FZ - .10)) + c, Quaternion((0, 1, 0), rad(200 * (1 - u) * star)) @ Quaternion((1, 0, 0), rad(90)), Vector((k_ * (1.35 if star else 1),) * 2 + (1.0,)) if t > a0 else Vector((1e-3,) * 3)))
        bake_mats(o, ms)
    pt = rbox('plate', (1.75, .05, .42), .02, 4, br, (0, END - .06, .86)); r5, w5 = word('nm', '@elyaweb', .3, .03, .003, [mat('ink', '#0a1550', rough=.3)], 700, fit=1.35); lo = min(o.location.z - max(abs(v.co.y) for v in o.data.vertices) for o in w5); hi = max(o.location.z + max(abs(v.co.y) for v in o.data.vertices) for o in w5); r5.location = (0, END - .10, .86 - (lo + hi) / 2); area('spot', (0, 31.5, 7.2), (1.2, 1.2), 420, (0, END, 2.9), '#ffe3b6', glossy=False); panel('g3', (0, 26.4, 4.0), (7, 3.4), 3.2, (0, END, 3.2), '#ffe9c6', fall=.9); panel('g1', (-3.4, 31, 4.6), (1.2, 6), 7, (0, END, 3), '#fff2da', fall=.6); panel('g2', (3.4, 30, 3.0), (1.0, 6), 5, (0, END, 3), '#dfe7ff', fall=.6)
    dm = mat('dust', '#fff2d6', emit='#ffe2ae', emit_power=1.1); dm.cycles.emission_sampling = 'NONE'; k = 420; grains('dust', np.stack([rng.uniform(-3.8, 3.8, k), rng.uniform(1, 34, k), rng.uniform(.3, 6, k)], 1), np.stack([rng.normal(-.05, .10, k), rng.normal(0, .10, k), rng.normal(.02, .06, k)], 1), rng.uniform(-8, 4, k), dm, rng.uniform(.004, .010, k), 0.0, 30.0)

    # ── one shot
    camera(rise=[[0, 0], [6.2, 0], [7.2, .06], [8.9, .06], [9.8, 0], [15, 0]], keys=[[0, .55, -7.9, 2.35, 0, 0, 2.72, 45], [.55, .25, -5.8, 2.5, 0, 1, 2.7, 45, 'lin'], [1.35, 0, .7, 2.55, 0, 10, 1.9, 45, 'io'], [2.3, .35, 2.8, 2.2, 0, 12.4, 1.55, 45, 'out'], [3.15, 1.9, 4.7, 2.4, -4.5, 9.8, 2.75, 45, 'io'], [3.55, 1.8, 5.4, 2.5, -4.5, 10.1, 2.75, 45, 'lin'], [4.85, -1.7, 8.6, 3.0, 4.5, 13.7, 2.8, 45, 'io'], [5.2, -1.5, 9.5, 3.05, 4.5, 14.1, 2.75, 45, 'lin'], [6.2, 0, 13.8, 2.6, 0, 23.5, 1.9, 45, 'io'],
            [7.05, -.6, 15.9, 1.8, 0, 23.5, 1.62, 45, 'out'], [8.7, .8, 16.2, 1.8, 0, 23.5, 1.62, 45, 'lin'], [9.95, 2.65, 21.6, 2.6, .5, 28.0, 2.5, 45, 'io'], [11.2, 1.0, 26.6, 2.6, 0, END, 2.75, 45, 'lin'], [12.3, .25, 27.7, 2.5, 0, END, 2.62, 45, 'out'], [DUR, -.25, 28.0, 2.5, 0, END, 2.62, 45, 'lin']], dur=DUR, blur=.14,
           fstop=[[0, 1.6], [2, 2.0], [DUR, 2.2]], focus=[[0, 0, 0, 2.7], [.7, 0, .5, 2.7], [1.5, 0, 10, 2], [2.4, 0, 12.2, 1.6], [3.15, -4.4, 9.8, 2.8], [3.6, -4.4, 10, 2.8], [4.75, 4.4, 13.8, 2.8], [5.2, 4.4, 14, 2.8], [6.2, 0, 23, 2], [8.7, 0, 23, 2], [9.95, 0, 27, 2.5], [11.2, 0, END, 3], [DUR, 0, END, 3]], roll=[[0, 0], [2.6, 0], [3.3, 1.6], [4.8, -1.6], [6.1, 0], [9.2, 0], [9.95, -2.5], [11.2, 0], [DUR, 0]])


if __name__ == '__main__': run(build, DUR)
