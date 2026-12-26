"""Film 8 «الدومينو»: a lilac and pink floor. The word «خطوة» topples letter by letter on to the first phone; fifty phones go down in a winding line, each lighting up as it
falls, «تجيب الثانية»; the last one sets off a field of seventy-two, and from above their screens are one giant website. The camera glides low over it while the page
scrolls; a wave throws every phone into the air, it turns over and lands violet, and the elyaweb logo drops on to them in solid gold. 14.6 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
DUR = 14.6; ART = os.path.join(HERE, 'art'); H, Wd, Th = 2.0, .98, .13; GAP, STEP = .80, .095; T_PUSH, T_FIRST = .82, 1.48; T_FLIP, T_LG = 10.55, 11.42
NC, NR, CX, CZ = 9, 8, 1.035, 2.075; SITES = ['cafe', 'flowers', 'perfume', 'jewelry', 'salon', 'travel', 'abaya', 'tech', 'sweets']


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]; tt = np.array(T); fl = lambda f: np.array([f(t) for t in T]); world('#f3e6ff', .60)
    fm = mat('floor', '#d9c3f5', rough=.16, spec=.55, coat=.7, coat_rough=.05, grain=[.8, .04]); cove(fm, w=160, front=-50, back_=75, r=14, h=60)
    # ── the way they stand: along x, a bend, back, a bend, and into the field
    pth = [(0, 0)]; hd = 180.0; 
    def go(d, turn=0.0):
        nonlocal hd; n = max(1, round(d / .02))
        for _ in range(n): hd += turn / n; x, y = pth[-1]; pth.append((x + d / n * math.cos(rad(hd)), y + d / n * math.sin(rad(hd))))
    go(4.6); go(6.6, -115); go(3.0, 0); go(9.2, -130); go(3.0, 0); go(8.8, 155); go(2.2, 0); P = np.array(pth); hd_end = hd; L = len(P) * .02
    N = int(L / GAP); at = lambda s: P[min(len(P) - 1, int(s / .02))]; dr = lambda s: (lambda a, b: (b - a) / (np.linalg.norm(b - a) + 1e-9))(at(max(0, s - .06)), at(s + .06)); st = [i * GAP for i in range(N)]; T_F = T_FIRST + N * STEP; FX, FY = P[-1][0], P[-1][1] + 1.0

    # ── one phone, used by all: a pastel body, dark glass, and a screen that knows when it was hit
    clock = lambda nt: nt.n('Value'); tv = tt
    def scr_mat(name, path, crop, second=None):
        m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); I = bsdf(m).inputs; ck = nt.n('Value'); bake_sock(m, ck.outputs[0], tv); oa = lambda k: nt.n('Attribute', _attribute_type='OBJECT', _attribute_name=k).outputs['Fac']; uv = nt.n('SeparateXYZ', Vector=nt.n('UVMap').outputs[0])
        if crop: u = nt.math('DIVIDE', nt.math('ADD', uv.outputs[0], oa('cu')), float(NC)); v = nt.math('DIVIDE', nt.math('ADD', uv.outputs[1], oa('cv')), float(NR))
        else: iw, ih = D.images.load(path, check_existing=True).size; k = (ih / iw) / (H / Wd); u = uv.outputs[0]; v = nt.math('SUBTRACT', 1.0, nt.math('DIVIDE', nt.math('SUBTRACT', 1.0, uv.outputs[1]), k))
        if second:      # the big picture scrolls as one page
            im = D.images.load(path, check_existing=True); r = (im.size[1] / im.size[0]) / (3840 / 2160); of = nt.n('Value'); bake_sock(m, of.outputs[0], track([[0, 0], [T_F + 2.75, 0], [T_F + 4.35, .62, 'io'], [DUR, .62]], DUR, .04)[:, 0]); v1 = nt.math('SUBTRACT', nt.math('SUBTRACT', 1.0, nt.math('DIVIDE', nt.math('SUBTRACT', 1.0, v), r)), nt.math('MULTIPLY', of.outputs[0], 1 - 1 / r))
        else: v1 = v
        c = image(path, nt, nt.n('CombineXYZ', X=u, Y=v1).outputs[0], 'EXTEND').outputs['Color']
        if second: c2 = image(second, nt, nt.n('CombineXYZ', X=u, Y=v).outputs[0], 'EXTEND').outputs['Color']; c = nt.mix(nt.math('MULTIPLY', nt.math('SUBTRACT', ck.outputs[0], oa('t1')), 9.0, clamp=True), c, c2)
        on = nt.math('MULTIPLY', nt.math('SUBTRACT', ck.outputs[0], oa('t0')), 11.0, clamp=True); nt.link(c, I['Emission Color']); nt.link(nt.math('MULTIPLY', on, 1.0), I['Emission Strength']); I['Base Color'].default_value = lin('#08060c'); I['Roughness'].default_value = .08; I['Coat Weight'].default_value = .5; I['Coat Roughness'].default_value = .04; m.cycles.emission_sampling = 'NONE'; return m
    gl = mat('glass', '#0a0710', rough=.06, coat=1.0); bodies = [mat(f'body{i}', c, rough=.22, metal=.25, coat=.8, coat_rough=.05) for i, c in enumerate(('#ff9cc2', '#b795f2', '#fff4fb'))]
    b0 = [slab(f'b{i}', Wd, H, Th, .15, .028, m) for i, m in enumerate(bodies)]; g0 = slab('g', Wd - .05, H - .05, .012, .128, .003, gl); s0 = slab('s', Wd - .10, H - .10, .003, .105, 0); uv_plane(s0, Wd - .10, H - .10)
    sm = [scr_mat('s-' + n, os.path.join(ART, 'ph', n + '.png'), False) for n in SITES]; big = scr_mat('s-big', os.path.join(ART, 'mosaic-site.png'), True, os.path.join(ART, 'mosaic-end.png')); meshes = []
    for m in sm + [big]: me = s0.data.copy(); me.materials.clear(); me.materials.append(m); meshes.append(me)
    for o in b0 + [g0, s0]: o.hide_render = True      # the patterns themselves stay out of the picture
    def ph(name, body, page, props):
        e = empty(name)
        for me, z in ((b0[body].data, 0), (g0.data, Th / 2), (meshes[page], Th / 2 + .008)):
            o = D.objects.new(name + '-p', me); bpy.context.collection.objects.link(o); o.parent = e; o.location = (0, 0, z)
            for k, v in props.items(): o[k] = float(v)
        return e
    # it turns about its front foot; upright = the page looks back at the push, flat = the page looks at the sky
    def fall(u, rest, tau): return rest * (u / tau) ** 2.3 if u < tau else rest * (1 - .055 * math.exp(-(u - tau) * 13) * abs(math.sin((u - tau) * 26)))
    def topple(e, x, y, yaw, t0, rest, tau, flip=None, way=1):
        B = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation((Th / 2, 0, 0)); up = Matrix.Translation((-Th / 2, 0, H / 2 + .004)) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        def toss(t):      # up into the air, once round its long side, and down
            u = (t - flip) / .66; c = Vector((x, y + H / 2 + Th / 2, Th / 2))
            if u >= 1: return Matrix.Translation((0, 0, .07 * max(0, math.sin(min(1, (t - flip - .66) / .15) * math.pi))))
            return Matrix.Translation(c + Vector((0, 0, 1.55 * 4 * u * (1 - u)))) @ Matrix.Rotation(rad(360 * way * smooth(u)), 4, 'Y') @ Matrix.Translation(-c)
        bake_mats(e, [(toss(t) if flip and t > flip else Matrix()) @ B @ Matrix.Rotation(rad(fall(t - t0, rest, tau)) if t > t0 else 0, 4, 'Y') @ up for t in T])
    for i, s in enumerate(st): p = at(s); d = dr(s); topple(ph(f'c{i}', i % 3, (i * 4 + 1) % 9, dict(t0=T_FIRST + i * STEP - .01)), p[0], p[1], math.atan2(d[1], d[0]), T_FIRST + i * STEP, 90 - math.degrees(math.asin(Th / GAP)) - 1 if i < N - 1 else 88, .46)
    fx0 = FX - (NC - 1) / 2 * CX
    for r in range(NR):
        for c in range(NC): t0 = T_F + .16 + .135 * r + .035 * abs(c - NC // 2); tf = T_FLIP + .055 * math.hypot(c - 4, (r - 3.5) * 1.6); topple(ph(f'f{r}-{c}', (r + c) % 3, 9, dict(t0=t0 + .12, t1=tf + .27, cu=c, cv=r)), fx0 + c * CX, FY + r * CZ, rad(90), t0, 90, .40, tf, 1 if c >= 4 else -1)
    MID = Vector((FX, FY + NR * CZ / 2 + .05, 0))

    # ── the light: big and soft like morning, long highlights on the glass
    area('key', (-14, -8, 18), (7, 7), 5200, (0, 8, 0), '#fff1f6'); area('fill', (18, 4, 14), (10, 10), 2600, (0, 10, 0), '#e3d4ff'); area('over', (MID.x, MID.y, 26), (12, 18), 1500, MID, '#ffffff', glossy=False); window((14, -16, 20), (-3, 3, 0), size=(6, 8), panes=(2, 3), bar=.4, power=17000, dist=13, r=.25, turn=12, color='#ffdcc4')
    panel('p1', (-16, 0, 7), (3, 22), 5, (0, 6, 1), '#ffffff'); panel('p2', (15, 14, 8), (3, 26), 4, (0, 8, 1), '#ffe1ee'); panel('p3', (0, 45, 14), (26, 5), 3, (0, 8, 0), '#f1e2ff')

    # ── the words
    br = gold('gold', .17); core = mat('white', '#fffaf5', rough=.3, coat=.7); pk = mat('hot', '#f0407f', rough=.2, coat=1.0)
    r1, w1 = word('w1', 'خطوة', 2.1, .55, .035, [pk, core], 800, split=True, fit=3.5); LW = sorted(w1, key=lambda o: -o.location.x); xl = min(o.location.x - o['w'] / 2 for o in LW); sh_ = 1.05 - xl; base = min(o.location.z - max(abs(v.co.y) for v in o.data.vertices) for o in LW)
    for n_, o in enumerate(LW):
        c = o.location + Vector((sh_, 0, -base)); piv = Vector((c.x - o['w'] / 2, 0, 0)); t0 = T_PUSH + .17 * n_; rest = (70, 66, 60, 74)[n_ % 4]; ms = []
        for t in T: a = -fall(t - t0, rest, .40) if t > t0 else 0; R_ = Matrix.Rotation(rad(a), 3, 'Y'); ms.append(Matrix.LocRotScale(piv + R_ @ (c - piv), (R_ @ Matrix.Rotation(rad(90), 3, 'X')).to_quaternion(), None))
        bake_mats(o, ms)
    xr = max(o.location.x + o['w'] / 2 for o in w1) + sh_; me = D.meshes.new('ball'); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=64, v_segments=40, radius=.34); b.to_mesh(me); b.free(); bo = add('ball', me, [br], smooth_=True); bake_mats(bo, [Matrix.LocRotScale(Vector((xr + .36 + (max(0, T_PUSH - t) * 2.0 if t < T_PUSH else 1.5 * (1 - math.exp(-1.6 * (t - T_PUSH)))), 0, .34 + (1.35 * (1 - ((t + .08) / .48) ** 2) if t < .40 else 1 - ((t - T_PUSH) / .42) ** 2 if t < T_PUSH else max(0, 1.0 - 4.9 * (t - T_PUSH) ** 2, .26 * math.sin(min(1, max(0, t - T_PUSH - .452) / .42) * math.pi))))), Quaternion((0, 1, 0), t * 9), None) for t in T])
    r2, w2 = word('w2', 'تجيب الثانية', 1.5, .4, .025, [pk, core], 800, fit=5.0); W2 = Vector((-2.7, 3.2, 0)); base = min(o.location.z - max(abs(v.co.y) for v in o.data.vertices) for o in w2); r2.location = W2 - Vector((0, 0, base)); t2 = 2.70
    for n_, o in enumerate(sorted(w2, key=lambda o: -o.location.x)): c = o.location.copy(); a0 = t2 + n_ * .045; bake_mats(o, [Matrix.LocRotScale(c + Vector((0, 0, 40 if t < a0 else 4.0 * max(0, 1 - ((t - a0) / .22) ** 2) if t < a0 + .22 else .14 * max(0, math.sin(min(1, (t - a0 - .22) / .18) * math.pi)))), Euler((rad(90), 0, 0)).to_quaternion(), None) for t in T])

    gf = mat('goldf', '#f3cf90', rough=.26, metal=.55, coat=.6, emit='#e8bd78', emit_power=.38); lg, wl = logo('logo', 1.0, .30, .022, [gf, br]);
    for o in wl:
        for q in o.data.polygons: q.material_index = 0 if abs(q.normal.z) > .9 else 1
    k_ = 6.3 / lg['w']; lg.scale = (k_,) * 3; LY = MID.y - 1.2; lean = 10; lg.location = (MID.x, LY, Th + .01); lg.rotation_euler = (rad(-lean), 0, 0)
    for n_, o in enumerate(sorted(wl, key=lambda o: o.location.x)): c = o.location.copy(); a0 = T_LG + n_ * .05; bake_mats(o, [Matrix.LocRotScale(c + Vector((0, 0, 40 if t < a0 else 5.0 * max(0, 1 - ((t - a0) / .24) ** 2) if t < a0 + .24 else .10 * max(0, math.sin(min(1, (t - a0 - .24) / .18) * math.pi)))), Euler((rad(90), 0, 0)).to_quaternion(), None) for t in T])
    r3, w3 = word('nm', '@elyaweb', 1.2, .22, .016, [core, br], 700, fit=4.0); zb = min(o.location.z - max(abs(v.co.y) for v in o.data.vertices) for o in w3); r3.rotation_euler = (rad(-14), 0, 0)
    bake_mats(r3, [Matrix.LocRotScale(Vector((MID.x, LY - 2.25, Th + .01 - zb - 3.0 * (1 - spring((t - 12.05) / .8, 1.2, 5.5)) if t > 12.05 else -9)), Euler((rad(-14), 0, 0)).to_quaternion(), None) for t in T])

    # ── the camera: beside the word, along the wave of falling phones, up, straight down on the great screen, then low over it and back for the logo
    K = [[0, 6.3, -12.8, 4.3, 3.75, .2, 1.05, 45], [.78, 4.1, -8.7, 3.25, 2.95, .1, .95, 45, 'io'], [1.05, 3.6, -8.2, 3.1, 2.65, .1, .95, 45, 'lin'], [1.62, .2, -5.9, 2.7, -.9, .1, .85, 45, 'lin'], [2.30, -4.6, -5.8, 4.2, -5.3, 1.2, .55, 45, 'lin'], [2.90, -4.4, -8.3, 7.8, -3.5, 3.3, .6, 45, 'lin'], [3.45, -3.2, -8.6, 8.7, -2.65, 3.6, .7, 45, 'lin'], [4.60, -2.6, -8.6, 8.7, -2.5, 3.7, .7, 45, 'lin'], [5.38, 3.8, -6.6, 7.6, 5.6, 4.6, .3, 45, 'io']]
    F = [[0, 2.8, 0, 1], [1.15, 1.9, 0, 1], [1.66, -1, 0, .9], [2.35, -5.6, .4, .8], [2.9, -4.4, 3.0, 1], [3.4, -3, 3.2, 1], [4.6, -2.4, 3.4, 1], [5.38, 6, 3.4, .8]]
    K += [[T_F + .25, FX - .6, FY - 8.0, 9.0, FX, FY + 1.6, .3, 45, 'io'], [T_F + 1.70, MID.x, MID.y - 2.2, 25.0, MID.x, MID.y - .05, 0, 45, 'io'], [T_F + 2.45, MID.x - .3, MID.y - 3.2, 23.6, MID.x, MID.y - .05, 0, 45, 'lin'], [T_F + 3.45, MID.x - 2.6, MID.y - 9.4, 7.6, MID.x - .2, MID.y - .6, 0, 42, 'io'],
          [T_F + 4.65, MID.x + 1.7, MID.y - 9.8, 6.4, MID.x + .2, MID.y - 1.4, 0, 42, 'lin'], [T_F + 5.95, MID.x + 1.5, MID.y - 17.0, 9.6, MID.x, MID.y - .8, 1.1, 45, 'io'], [DUR, MID.x - .5, MID.y - 15.8, 8.8, MID.x, MID.y - .9, 1.1, 45, 'out']]
    F += [[T_F + .3, FX, FY + 1, .5], [T_F + 1.8, *MID], [T_F + 2.45, *MID], [T_F + 3.45, MID.x, MID.y - 2.0, 0], [T_F + 4.65, MID.x, MID.y - 2.4, 0], [T_F + 5.8, MID.x, LY, .8], [DUR, MID.x, LY, .8]]
    camera(K, DUR, .16, fstop=[[0, .7], [5.3, 1.0], [T_F + 1.7, 2.5], [T_F + 2.6, 2.5], [T_F + 3.5, 1.2], [DUR, 1.2]], focus=F, shake=[[T_PUSH, .003], [T_F + 1.45, .004], [T_LG + .24, .003]]); print('phones', N, 'T_F', round(T_F, 2), 'end', P[-1], 'heading', hd_end)


if __name__ == '__main__': run(build, DUR)
