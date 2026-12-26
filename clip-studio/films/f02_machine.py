"""Film 2 «آلة المواقع»: an emerald room, a brass and lacquer vending machine full of lit phones. A gold coin (your idea) goes in, the lights wake, a button is
pressed, the coil turns, the phone falls, comes out and flies to the camera. The sign on top turns to elyaweb. 14.6 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
DUR = 14.6; ART = os.path.join(HERE, 'art'); PH = lambda s: os.path.join(ART, 'ph', s + '.png')
T_COIN, T_ON, T_SIGN1, T_PRESS, T_COIL, T_DROP, T_TRAY, T_OUT, T_HERO, T_AWAY, T_SIGN2, T_NAME = 1.22, (1.52, 1.66, 1.80, 1.94), 2.50, (3.80, 4.22, 4.66), 5.30, 6.10, 6.52, 6.98, 7.90, 11.55, 12.42, 12.95
FY = -1.2; COLS = [-1.425, -.425, .575]; ROWS = [2.50, 4.02, 5.54]; HP = 1.28; SITES = [['salon', 'travel', 'tech'], ['flowers', 'perfume', 'jewelry'], ['sweets', 'cafe', 'abaya']]
BTN = [('كوفي', 5.32, 'cafe'), ('ورد', 4.86, 'flowers'), ('عطور', 4.40, 'perfume'), ('ألماس', 3.94, 'jewelry'), ('صالون', 3.48, 'salon'), ('عبايات', 3.02, 'abaya')]
sh = lambda pts, cx, cz: [(x + cx, y + cz) for x, y in pts]


def stand(name, loops, depth, y, m, bevel=.03, parent=None, bres=4):
    """Outlines drawn in x, z, as a solid of this depth centred on y."""
    o = add(name, curve_mesh(name, loops, depth, bevel, bres), [m], parent); o.rotation_euler = (rad(90), 0, 0); o.location = (0, y, 0); return shade(o, 30)
def ring(name, w, h, r, cx, cz, wide, y, m, depth=.08): return stand(name, [sh(rrect(w + 2 * wide, h + 2 * wide, r + wide, 14), cx, cz), sh(rrect(w, h, r, 14), cx, cz)], depth, y, m, .022)
def centre(root, outs, x, y, z):      # a word by its middle
    zs = [o.location.z + s * max(abs(v.co.y) for v in o.data.vertices) for o in outs for s in (-1, 1)]; root.location = (x, y, z - (min(zs) + max(zs)) / 2)


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]; fl = lambda f: np.array([f(t) for t in T])
    world('#1b6a55', .28); wall = mat('wall', '#0b5a46', rough=.34, spec=.4, coat=.25, coat_rough=.25, grain=[1.2, .06]); cove(wall, front=-40, back_=8, r=6); fm = mat('floor', '#06382c', rough=.16, spec=.6, coat=.6, coat_rough=.06, grain=[2.2, .05]); me = D.meshes.new('fl'); me.from_pydata([(-30, -40, .004), (30, -40, .004), (30, 2, .004), (-30, 2, .004)], [], [(0, 1, 2, 3)]); add('floor-plane', me, [fm]); area('halo', (0, 2.6, 5.2), (5, 6), 700, (0, 9, 5.4), '#d8ffe9', glossy=False)
    lac = mat('emerald', '#04352a', rough=.16, coat=1.0, coat_rough=.03); lac2 = mat('emerald-in', '#0a4a3a', rough=.55, sheen=.3); br = gold('brass', .2, grain=[30, .025]); br2 = gold('brass-fine', .13); dark = mat('dark', '#04100d', rough=.4)
    # the room's light: a big soft key from the left, long strips for the metal, a warm rim
    area('key', (-8, -10, 12), (5, 7), 1500, (0, 0, 4.5), '#fff0dc'); area('rim', (8, 3, 9), (2, 8), 900, (0, 0, 5), '#ffd9a0'); area('floor', (0, -7, 11), (8, 4), 420, (0, -3, 0), '#eafff6')
    panel('p1', (-9, -9, 6), (2.2, 15), 7, (0, 0, 4.5)); panel('p2', (8.5, -8, 6), (1.1, 15), 6, (0, 0, 4.5), '#ffe3bb'); panel('p3', (0, -8, 16), (12, 3), 4, (0, 0, 5)); panel('p4', (3, -18, 5), (.8, 10), 2.5, (0, 0, 4.5)); flag('n1', (-4, -14, 5), (4, 16), (0, 0, 4.5)); flag('n2', (6, -13, 5), (3, 16), (0, 0, 4.5))

    # ── the cabinet
    out = sh(rrect(4.7, 8.95, .62, 18), 0, 4.83); win = (3.15, 4.72, .16, -.425, 4.66); tray = (2.3, 1.0, .14, -.425, 1.42); sign = (4.0, 1.32, .16, 0, 8.18)
    stand('cab', [out] + [sh(rrect(w, h, r, 10), cx, cz) for w, h, r, cx, cz in (win, tray, sign)], 2.4, 0, lac, .07, bres=6)
    stand('cab-back', [sh(rrect(4.5, 8.75, .55, 12), 0, 4.83)], .1, 1.18, lac2, .01)
    for nme, (w, h, r, cx, cz) in (('win', win), ('tray', tray), ('sign', sign)): ring('ring-' + nme, w - .02, h - .02, r, cx, cz, .085, FY - .015, br2)
    stand('inlay', [sh(rrect(4.44, 8.69, .5, 18), 0, 4.83), sh(rrect(4.37, 8.62, .465, 18), 0, 4.83)], .03, FY, br, .008)
    stand('plinth', [sh(rrect(4.3, .4, .06, 6), 0, .2)], 2.0, 0, mat('plinth', '#020f0b', rough=.3), .03); stand('foot', [sh(rrect(4.32, .05, .02, 4), 0, .06)], 2.04, 0, br2, .01); stand('line', [sh(rrect(4.4, .035, .015, 4), 0, 7.36)], .05, FY, br, .01)
    for i in range(19): cyl(f'tuft{i}', .092, 4.8, lac2, (-1.98 + i * .173, 1.06, 4.66), seg_=20)
    for x in np.linspace(-2.02, 1.42, 24): cyl('flute', .034, .30, br, (x + .3 - .02, FY - .005, 2.12), seg_=16) if False else None
    # the glass front: only what a pane adds, its reflection
    g = D.materials.new('pane'); g.use_nodes = True; nt = NT(g.node_tree); nt.nt.nodes.clear(); fr = nt.n('Fresnel', IOR=1.35); mx = nt.n('MixShader', Fac=nt.math('MULTIPLY', fr.outputs[0], .8)); nt.link(nt.n('BsdfTransparent').outputs[0], mx.inputs[1]); nt.link(nt.n('BsdfGlossy', Roughness=.015).outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], nt.n('OutputMaterial').inputs[0])
    me = D.meshes.new('pane'); me.from_pydata([(-2, -1.08, 2.3), (1.15, -1.08, 2.3), (1.15, -1.08, 7.02), (-2, -1.08, 7.02)], [], [(0, 1, 2, 3)]); add('pane', me, [g])

    # ── shelves, warm strips that wake one after the other, coils
    on = [fl(lambda t, a=a: 0.0 if t < a else (1.25 if (t - a) % .08 < .035 else .3) if t < a + .16 else 1.0) for a in T_ON]
    for r, z in enumerate(ROWS):
        rbox(f'shelf{r}', (3.15, 1.35, .05), .015, 2, lac, (-.425, .15, z - .03)); rbox(f'lip{r}', (3.15, .05, .1), .02, 3, br2, (-.425, -.54, z - .02))
        sm = mat(f'strip{r}', '#ffffff', emit='#ffdca6', emit_power=1.0); sm.cycles.emission_sampling = 'NONE'; rbox(f'strip{r}', (3.0, .05, .04), .015, 2, sm, (-.425, -.62, z + 1.42)); bake_sock(sm, bsdf(sm).inputs['Emission Strength'], on[r] * 5)
        a = area(f'led{r}', (-.425, -.75, z + 1.40), (2.9, .12), 1, (-.425, .5, z + .3), '#ffd9a0', glossy=False); bake(a.data, 'energy', on[r] * 26)
    phones = {}; coil_pts = lambda y0, y1: [(.21 * math.cos(u), lerp(y0, y1, i / 110), .21 * math.sin(u)) for i, u in enumerate(np.linspace(math.pi / 2, math.pi / 2 + 2 * math.pi * 3.5, 111))]
    for r, z in enumerate(ROWS):
        for c, x in enumerate(COLS):
            s = SITES[r][c]; name = 'ph-' + s; off = None
            if s == 'perfume': off = track([[0, 0], [8.45, 0], [9.25, .165, 'expo'], [9.75, .165], [10.55, .36, 'expo'], [DUR, .36]], DUR, .03)[:, 0]
            p = phone(name, HP, PH(s), off, 1.0, frame='#b98f56' if s == 'perfume' else '#6d6a66', back='#0d1512'); phones[s] = p; k = [i for i, b in enumerate(BTN) if b[2] == s]; tp = T_PRESS[k[0]] if k and k[0] < 3 else 99
            bake_sock(D.materials[name + '-page'], bsdf(D.materials[name + '-page']).inputs['Emission Strength'], on[r] * fl(lambda t: (.72 if s != 'perfume' else lerp(.72, 1.0, smooth((t - T_PRESS[2]) / .2))) + .55 * math.exp(-max(0, t - tp) * 5) * (t >= tp)))
            if s != 'perfume': bake_mats(p, [Matrix.LocRotScale(Vector((x, -.12, z + HP / 2 + (.11 * math.sin(min(1, max(0, t - tp) / .30) * math.pi)))), Euler((rad(-2), 0, rad(-3 + 2 * c))).to_quaternion(), None) for t in T])
            co = tube(f'coil-{s}', coil_pts(-.52, .75), .017, br2); co.location = (x, 0, z + .24)
            if s == 'perfume': bake(co, 'rotation_euler', fl(lambda t: -2 * math.pi * 2 * smoother((t - T_COIL) / (T_DROP - T_COIL))), index=1)

    # ── the phone that is chosen: along the shelf, over the edge, down, out, up to the camera, away
    x0, z0 = COLS[1], ROWS[1] + HP / 2; ms = []; Zt = 1.50
    for t in T:
        s = 1.0; u = (t - T_COIL) / (T_DROP - T_COIL); y = lerp(-.12, -.70, smoother(u)); loc = Vector((x0, y, z0 + .11 * math.sin(min(1, max(0, t - T_PRESS[2]) / .30) * math.pi))); e = Vector((-2, 0, 0))
        if t > T_DROP - .06:
            v = t - (T_DROP - .06); g_ = 2 * (z0 - Zt) / (T_TRAY - T_DROP + .06) ** 2; e.x = -2 + 26 * smooth(v / .4); loc = Vector((x0, -.74, max(Zt, z0 - .5 * g_ * v * v)))
        if t > T_TRAY: v = t - T_TRAY; loc.z = Zt + .10 * abs(math.sin(v * 13)) * math.exp(-v * 9); e.x = 24 * math.exp(-v * 5) * math.cos(v * 16) - 2
        if t > T_OUT:
            v = (t - T_OUT) / (T_HERO - T_OUT); q = out3(v); loc = Vector((lerp(x0, 0, q), lerp(-.74, -4.7, q), lerp(Zt, 1.86, q) + .30 * math.sin(clamp(v) * math.pi) + .03 * math.sin((t - T_OUT) * 1.9))); s = lerp(1, 1.68, smooth(v)); e = Vector((-2 - 14 * math.sin(clamp(v) * math.pi), 0, lerp(0, 342, q) + lerp(0, 32, smooth((t - 8.2) / 3.4))))
        if t > T_AWAY - .1: v = in3((t - T_AWAY + .1) / .5); loc += Vector((-3.4, -6.5, 1.6)) * v; e += Vector((20, -30, -60)) * v
        ms.append(Matrix.LocRotScale(loc if t < T_AWAY + .5 else Vector((0, 0, -30)), Euler([rad(a) for a in e]).to_quaternion(), Vector((s,) * 3)))
    bake_mats(phones['perfume'], ms)
    hinge = empty('hinge', (-.425, FY + .05, 1.92)); f_ = stand('flap-rim', [sh(rrect(2.22, .92, .1, 10), 0, -.47), sh(rrect(2.10, .80, .06, 10), 0, -.47)], .05, 0, br, .015, hinge); me = D.meshes.new('flapg'); me.from_pydata([(-1.05, 0, -.87), (1.05, 0, -.87), (1.05, 0, -.07), (-1.05, 0, -.07)], [], [(0, 1, 2, 3)]); add('flapg', me, [g], hinge); h_ = rbox('grip', (.9, .06, .05), .02, 3, br2, (0, -.05, -.8), hinge)
    bake(hinge, 'rotation_euler', fl(lambda t: rad(-6 * math.exp(-max(0, t - T_TRAY) * 7) * math.cos((t - T_TRAY) * 30) * (t > T_TRAY) - 88 * out3((t - T_OUT + .1) / .22) * (1 - spring((t - T_OUT - .45) / 1.1, 2.4, 4.2) * (t > T_OUT + .45)))), index=0)
    tl = area('traylight', (-.425, -.9, 1.86), (2.0, .2), 1, (-.425, -.6, 1.0), '#ffcf8a', glossy=False); bake(tl.data, 'energy', fl(lambda t: 24 * smooth((t - T_DROP) / .3) + 2 * (t > T_ON[0])))

    # ── the slot, its name, the buttons
    bx = 1.71; stand('plate', [sh(rrect(.86, 1.30, .1, 10), bx, 6.42)], .07, FY - .02, br, .02); stand('slot-rim', [sh(rrect(.17, .60, .05, 8), bx, 6.20), sh(rrect(.075, .50, .03, 8), bx, 6.20)], .07, FY - .075, br2, .018); stand('slot', [sh(rrect(.08, .51, .03, 8), bx, 6.20)], .02, FY - .055, dark, .002)
    w, o = word('w-slot', 'أدخل فكرتك', .3, .04, .004, [mat('slot-ink', '#fff3dc', rough=.4, emit='#ffe2b4', emit_power=.75)], 800, fit=.72); centre(w, o, bx, FY - .065, 6.80)
    for i, (txt, z, s) in enumerate(BTN):
        root = empty(f'b{i}'); stand(f'b-rim{i}', [sh(rrect(.88, .385, .15, 10), bx, z), sh(rrect(.80, .305, .12, 10), bx, z)], .08, FY - .02, br2, .018); m = mat(f'key{i}', '#f3e6cc', rough=.25, coat=.6, emit='#ffd694', emit_power=.2); tp = T_PRESS[i] if i < 3 else 99; tn = T_PRESS[i + 1] if i < 2 else 99
        stand(f'key{i}', [sh(rrect(.785, .29, .115, 10), bx, z)], .14, FY - .05, m, .03, root); w, o = word(f'w-b{i}', txt, .27, .02, .003, [mat(f'ink{i}', '#04261d', rough=.3)], 700, fit=.62); centre(w, o, bx, FY - .125, z); w.parent = root
        bake(root, 'location', fl(lambda t: .075 * (smooth((t - tp) / .05) - (smooth((t - tn + .02) / .09) if i < 2 else 0))), index=1); bake_sock(m, bsdf(m).inputs['Emission Strength'], on[3] * .28 + fl(lambda t: 1.15 * (smooth((t - tp) / .05) - (smooth((t - tn) / .10) if i < 2 else smooth((t - 6.4) / .5) * .6))))

    # ── the sign on top: a three-sided bar that turns: «فكرتك وصلت» → «اختر نوع مشروعك» → the logo
    H3 = 1.16; ri = H3 / (2 * math.sqrt(3)); bar = empty('bar', (0, -.60, 8.18)); opal = mat('opal', '#fff3dc', rough=.35, coat=.4, emit='#ffe2b4', emit_power=.6); bake_sock(opal, bsdf(opal).inputs['Emission Strength'], .02 + .62 * on[3]); jet = mat('jet', '#010b08', rough=.42, spec=.25); ink = mat('ink', '#011d15', rough=.5, spec=.3); lit = gold('gold-lit', .16, emit='#e8a94f', emit_power=.35)
    for i in range(3):
        a = empty(f'side{i}', parent=bar); a.rotation_euler = (rad(120 * i), 0, 0); f_ = stand(f'face{i}', [sh(rrect(3.9, H3 - .03, .04, 5), 0, 0)], .06, -ri, opal if i < 2 else jet, .012, a)
        if i < 2: w, o = word(f'sign{i}', ('فكرتك وصلت', 'اختر نوع مشروعك')[i], .9, .09, .01, [ink], 800, fit=3.35)
        else: w, o = logo('sign2', .78, .1, .014, [lit])
        centre(w, o, 0, -ri - .05, 0); w.parent = a
    ang = fl(lambda t: -120 * back(seg(t, T_SIGN1, T_SIGN1 + .34, 'io'), 1.6) - 120 * back(seg(t, T_SIGN2, T_SIGN2 + .40, 'io'), 1.6)); bake(bar, 'rotation_euler', np.radians(ang), index=0)
    warm = [mat(f'bulb{k}', '#ffffff', emit='#ffcf86', emit_power=4) for k in range(3)]
    for k, m in enumerate(warm): m.cycles.emission_sampling = 'NONE'; bake_sock(m, bsdf(m).inputs['Emission Strength'], on[3] * fl(lambda t: .9 + 5.5 * max(0, math.cos((t * 2.2 - k / 3) * 2 * math.pi)) ** 3))
    pts = [(-2.02 + i * 4.04 / 15, 8.98) for i in range(16)] + [(2.02 - i * 4.04 / 15, 7.40 - .02) for i in range(16)]
    for i, (x, z) in enumerate(pts): cyl('cup', .062, .05, br2, (x, FY - .02, z), (90, 0, 0), 24, .01); b = add('bulb', D.meshes.new('bulb'), [warm[i % 3]]); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.043); bm.to_mesh(b.data); bm.free(); b.location = (x, FY - .055, z); shade(b, 180)
    sl = area('signlight', (0, -2.6, 9.6), (3.6, .3), 1, (0, -1, 8.1), '#ffdcae', glossy=False); bake(sl.data, 'energy', on[3] * 60)

    # ── the coin: your idea
    cg = gold('coin', .14, grain=[40, .05]); cf = mat('coin-field', '#a8752f', rough=.36, metal=1.0, bump=[160, .25]); coin = empty('coin'); n = 90; edge = [((.2 + (.0035 if i % 2 else 0)) * math.cos(2 * math.pi * i / (2 * n)), (.2 + (.0035 if i % 2 else 0)) * math.sin(2 * math.pi * i / (2 * n))) for i in range(2 * n)]; circ = lambda r, k=72: [(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k)) for i in range(k)]
    stand('c-body', [edge], .026, 0, cf, .003, coin); stand('c-rim', [circ(.194), circ(.172)], .036, 0, cg, .006, coin); G = json.load(open(os.path.join(ART, 'logo.json'))); st = G['shapes'][-1]['pts']; cx, cz = [(min(p[i] for p in st) + max(p[i] for p in st)) / 2 for i in (0, 1)]; k = .235 / (max(p[0] for p in st) - min(p[0] for p in st)); stand('c-star', [[((p[0] - cx) * k, -(p[1] - cz) * k) for p in st][::-1]], .046, 0, cg, .008, coin, 5)
    for i in range(40): a = 2 * math.pi * i / 40; c_ = cyl('bead', .0045, .036, cg, (.158 * math.cos(a), 0, .158 * math.sin(a)), (90, 0, 0), 10, .0015, coin)
    slot = Vector((bx, FY - .12, 6.20)); ms = []
    for t in T:
        u = clamp(t / T_COIN); p0 = Vector((bx - .62, -3.55, 6.34)); loc = p0.lerp(slot + Vector((0, -.2, 0)), .35 * u + .65 * u ** 2.6) + Vector((0, 0, .16 * math.sin(u * math.pi))); spin = lerp(-26, 90 + 360, smoother((u - .10) / .82)); tip = 16 * (1 - u)
        if t > T_COIN: loc = slot + Vector((0, -.2 + 1.0 * out3((t - T_COIN) / .16), 0)); spin = 90; tip = 0
        ms.append(Matrix.LocRotScale(loc if t < T_COIN + .3 else Vector((0, 0, -20)), Euler((rad(tip), rad(t * 60 * (1 - u)), rad(spin))).to_quaternion(), None))
    bake_mats(coin, ms); cl = area('coinlight', (bx - 2.6, -3.6, 7.6), (.5, 1.6), 1, (bx - .5, -3.0, 6.3), '#fff0d0'); bake(cl.data, 'energy', fl(lambda t: 9 * (1 - smooth((t - 1.4) / .5))))

    # ── the words on the floor
    gw = gold('gold-word', .16); ivory = mat('ivory', '#fff2dc', rough=.25, coat=.6, emit='#fff1d8', emit_power=.28)
    def drop(root, outs, ti, to, y):
        root.location = (0, y, .015)
        for n_, o in enumerate(sorted(outs, key=lambda o: -o.location.x)):
            c = o.location.copy(); t1 = ti + n_ * .05; ms = []
            for t in T:
                u = t - t1; l = c.copy(); e = Euler((rad(90), 0, 0))
                if u < 0 or t > to + .6: l = c + Vector((0, 0, 40))
                else:
                    l.z += 3.4 * max(0, 1 - (u / .22) ** 2) if u < .22 else .15 * max(0, math.sin(min(1, (u - .22) / .18) * math.pi))
                    if t > to: v = t - to; l += Vector((c.x * 1.6 * v, -6 * v, 7 * v - 13 * v * v)); e = Euler((rad(90 + 300 * v), rad(200 * v * (1 if n_ % 2 else -1)), 0))
                ms.append(Matrix.LocRotScale(l, e.to_quaternion(), None))
            bake_mats(o, ms)
    r1, w1 = word('w1', 'طلع موقعك!', .62, .2, .006, [ivory, br], 800, fit=1.36); drop(r1, w1, 8.05, T_AWAY, -5.5)
    r2, w2 = word('w2', '@elyaweb', .9, .22, .016, [ivory, br], 700, fit=3.1); drop(r2, w2, T_NAME, 99, -3.0)

    # ── the camera
    camera(rise=[[0, 0], [7.8, 0], [8.8, .08], [11.6, .08], [12.3, .035], [15, .035]], keys=[[0, .62, -4.72, 6.18, 1.12, -3.5, 6.35, 50], [T_COIN - .1, .55, -3.45, 6.62, 1.62, -1.5, 6.32, 50, 'lin'], [T_COIN + .16, .62, -3.30, 6.60, 1.66, -1.3, 6.32, 50, 'out'], [2.32, 1.7, -15.4, 3.3, 0, -.6, 4.62, 50, 'expo'], [3.28, .9, -14.4, 3.6, 0, -.6, 4.70, 50, 'lin'],
            [3.74, .20, -5.9, 5.05, 1.30, -1.2, 4.86, 50, 'expo'], [4.72, .35, -5.5, 4.60, 1.26, -1.2, 4.62, 50, 'lin'], [5.28, -1.15, -4.3, 4.95, -.42, -.4, 4.52, 50, 'io'], [6.04, -.98, -3.9, 4.80, -.42, -.5, 4.50, 50, 'lin'], [6.56, -.75, -5.0, 2.1, -.42, -.9, 1.50, 50, 'expo'], [6.95, -.6, -5.5, 1.9, -.40, -1.1, 1.46, 50, 'lin'],
            [7.95, .45, -10.5, 1.60, 0, -4.7, 1.28, 50, 'io'], [11.45, -.65, -10.0, 1.80, 0, -4.7, 1.28, 50, 'lin'], [12.32, -1.5, -19.2, 2.9, 0, -.6, 3.75, 50, 'expo'], [DUR, 0, -18.1, 3.4, 0, -.6, 3.78, 50, 'out']], dur=DUR, blur=.085,
           fstop=[[0, .7], [1.4, .8], [2.2, 1.2], [3.3, 1.2], [3.8, .8], [6.9, .8], [7.9, 1.1], [11.5, 1.1], [12.3, 1.2], [DUR, 1.2]],
           focus=[[t_, *(Vector((bx - .62, -3.55, 6.34)).lerp(Vector((bx, FY - .32, 6.2)), .35 * u_ + .65 * u_ ** 2.6)), 'lin'] for u_ in (0, .2, .4, .6, .75, .9) for t_ in (u_ * T_COIN,)] + [[T_COIN - .02, 1.70, -1.4, 6.25], [T_COIN + .2, 1.71, -1.25, 6.3], [2.3, 0, -1.2, 4.7], [3.3, 0, -1.2, 4.7], [3.75, 1.71, -1.3, 4.86], [4.75, 1.71, -1.3, 4.5], [5.28, -.42, -.3, 4.5], [6.05, -.42, -.7, 4.5], [6.55, -.42, -.8, 1.5], [7.0, -.42, -.9, 1.5], [7.9, 0, -4.85, 1.5], [11.5, 0, -4.85, 1.5], [12.3, 0, -1.2, 5], [DUR, 0, -1.2, 5]],
           shake=[[T_COIN + .02, .004], [T_PRESS[0], .002], [T_PRESS[1], .002], [T_PRESS[2], .003], [T_TRAY, .010], [T_SIGN2 + .3, .004]])


if __name__ == '__main__': run(build, DUR)
