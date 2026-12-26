"""Film 9 «العلبة»: a diamond close to the lens, behind it a velvet jewellery box with golden light leaking from its lid; the lid springs open, gold bursts out, and a phone rises from the
velvet like a ring among pearls and diamonds. «أول انطباع» «ما يتكرر.» The lid closes on the elyaweb logo in gold. 14.0 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
DUR = 14.0; ART = os.path.join(HERE, 'art'); BW, BD, BH = 4.3, 3.4, 1.45; HP = 3.6
T_FLY, T_RISE, T_W1, T_W2, T_SINK, T_CLOSE, T_NAME = 1.15, 2.35, 3.35, 6.60, 10.15, 11.25, 11.75


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]; fl = lambda f: np.array([f(t) for t in T]); rng = np.random.default_rng(9)
    world('#2a0a12', .55); vel = tex_mat('velvet', 'velour_velvet', .55, '#7d1230', 1.0, rough=.62, bump=.35, sheen=1.0, spec=.25); bsdf(vel).inputs['Sheen Tint'].default_value = lin('#ff7d8f'); bsdf(vel).inputs['Sheen Roughness'].default_value = .35
    vin = tex_mat('velvet-in', 'velour_velvet', .8, '#4d0a1c', 1.0, rough=.6, bump=.35, sheen=1.0, spec=.25); bsdf(vin).inputs['Sheen Tint'].default_value = lin('#ff8a8a'); sat = mat('satin', '#f3dcc0', rough=.32, sheen=.6, aniso=.6, coat=.15, grain=[8, .06]); br = gold('gold', .16); lac = mat('lacquer', '#2a0410', rough=.09, coat=1.0, coat_rough=.02, spec=.6)
    rbox('floor', (70, 70, .2), 0, 1, lac, (0, 0, -.1))
    # the curtain behind: deep folds of velvet
    xs, zs = np.linspace(-15, 15, 420), np.linspace(-.1, 16, 24); fold = lambda x, z: .55 * math.sin(x * 2.35 + .5 * math.sin(x * .7)) * (.75 + .25 * z / 16) + .16 * math.sin(x * 5.1 + 1.3) + .10 * math.sin(z * .5 + x); vs = [(x, 7.2 + fold(x, z), z) for z in zs for x in xs]; nx = len(xs); me = D.meshes.new('curtain'); me.from_pydata(vs, [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(zs) - 1) for i in range(nx - 1)]); add('curtain', me, [vel], smooth_=True)
    th = np.linspace(rad(100), rad(248), 520); vs = [((11.5 + fold(q * 11, z)) * math.cos(q), (11.5 + fold(q * 11, z)) * math.sin(q) - 1, z) for z in zs for q in th]; nx = len(th); me = D.meshes.new('curtain2'); me.from_pydata(vs, [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(zs) - 1) for i in range(nx - 1)]); add('curtain2', me, [vel], smooth_=True)
    lm = mat('lamp', '#ffcf8a', emit='#ffb65a', emit_power=9); lm.cycles.emission_sampling = 'NONE'; lme = D.meshes.new('lampm'); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=12, v_segments=8, radius=.07); b.to_mesh(lme); b.free(); lme.materials.append(lm)
    for i in range(64): q = rad(float(rng.uniform(150, 246))); R = float(rng.uniform(7.0, 10.2)); o = D.objects.new('lamp', lme); bpy.context.collection.objects.link(o); o.location = (R * math.cos(q), R * math.sin(q) - 1, float(rng.uniform(.5, 5.6))); o.scale = (float(rng.uniform(.6, 1.3)),) * 3
    area('left', (-3, -3, 9), (3, 3), 900, (-9, -4, 2), '#ff9a86', glossy=False)

    # ── the box: velvet walls, a gold rim, two soft rolls with a slot between them, a lid lined in satin
    shell = lambda name, w, h, r, t, d, z, m, par=None, bev=.05: (lambda o: (setattr(o, 'location', (0, 0, z)), shade(o, 30))[1])(add(name, curve_mesh(name, [rrect(w, h, r, 16), rrect(w - 2 * t, h - 2 * t, max(.05, r - t), 16)], d, bev, 5), [m], par))
    shell('base', BW, BD, .42, .17, BH, BH / 2 + .06, vel); slab('bottom', BW - .1, BD - .1, .12, .38, .03, vel, None, (0, 0, .10)); shell('rim', BW + .05, BD + .05, .44, .23, .06, BH + .07, br, None, .022); shell('foot', BW + .08, BD + .08, .45, .3, .07, .035, br, None, .02)
    for s in (-1, 1): o = rbox(f'roll{s}', (BW - .40, 1.30, 1.15), .46, 10, vin, (0, s * .755, .72)); shade(o, 60)
    lid = empty('lid', (0, BD / 2, BH + .12)); shell('lid-s', BW, BD, .42, .17, .52, .27, vel, lid).location = (0, -BD / 2, .27); o = slab('lid-t', BW, BD, .20, .42, .08, vel, lid, (0, -BD / 2, .56)); o = rbox('lid-in', (BW - .42, BD - .42, .34), .15, 8, sat, (0, -BD / 2, .40), lid); shade(o, 60); shell('lid-r', BW + .05, BD + .05, .44, .22, .05, .02, br, lid, .02).location = (0, -BD / 2, .02)
    ang = lambda t: -(1.5 + 1.3 * smooth((t - .42) / .10) + 105.2 * smoother((t - .62) / 1.15) + 3.0 * math.exp(-max(0, t - 1.77) * 4) * math.sin(max(0, t - 1.77) * 14)) * (1 - smooth(clamp((t - T_CLOSE + .72) / .72) ** 1.7)) - (1.6 * math.exp(-(t - T_CLOSE) * 9) * abs(math.sin((t - T_CLOSE) * 22)) if t > T_CLOSE else 0); bake(lid, 'rotation_euler', fl(lambda t: rad(ang(t))), index=0)
    cl = rbox('clasp', (.46, .10, .30), .045, 5, br, (0, -BD - .02, .05), lid); o = cyl('clasp-b', .075, .07, br, (0, -BD - .09, .0), (rad(90), 0, 0), bevel=.02, parent=lid)
    # the logo on the lid, read from the front
    lf = mat('gold-front', '#f6d59a', rough=.30, metal=.45, coat=.5, emit='#f0c987', emit_power=.42); r1, w1 = logo('logo', .5, .05, .008, [lf, br], lid);
    for o_ in w1:      # bright fronts: plain gold only mirrors the dark ceiling here
        for q_ in o_.data.polygons: q_.material_index = 0 if abs(q_.normal.z) > .9 else 1
    k_ = 3.3 / r1['w']; r1.scale = (k_, k_, 1.0); r1.rotation_euler = (rad(-90), 0, 0); r1.scale = (k_, 1.0, k_); r1.location = (0, -BD / 2 - .24, .685)

    st = json.load(open(os.path.join(ART, 'logo.json')))['shapes'][-1]['pts']; sx_, sy_ = [p[0] for p in st], [p[1] for p in st]; ks = .46 / (max(sx_) - min(sx_)); o = add('star', letter('star', [[((x - (max(sx_) + min(sx_)) / 2) * ks, -(y - (max(sy_) + min(sy_)) / 2) * ks) for x, y in st]], .05, .012, 4), [br]); o.rotation_euler = (rad(90), 0, 0); o.location = (0, -BD / 2 - .02, .86); shade(o, 30)
    for i, (x, y, z, w, h, q) in enumerate(((5.6, -8.6, 2.6, .6, 1.8, 60), (1.2, -9.4, 3.4, 1.6, .5, 50), (6.4, -4.6, 1.6, .5, 1.6, 50), (3.6, -3.0, 6.0, 1.2, 1.2, 30), (-1.5, -7.5, .9, .4, 1.4, 45))): panel(f'spk{i}', (x, y, z), (w, h), q, (2.45, -3.35, .15), ('#fff6ea', '#ffd59a', '#ffc7d6', '#ffffff', '#ffe0b0')[i])      # small bright cards that only the stones and the gold can see

    # ── the light: gold from the front, a rim behind, a glow from the slot
    gp = panel('sun', (0, -17, 4.6), (9, 9), 9, (0, 0, 1.4), '#ffb85c', fall=.9); area('sunl', (0, -13, 5), (4, 4), 1500, (0, 0, 1.2), '#ffc67d', glossy=False); area('key', (-6.5, -6, 8), (2.6, 2.6), 900, (0, 0, 1.4), '#ffe3c0'); area('rim', (6, 5, 7), (1.2, 5), 1100, (0, 0, 1.6), '#ff9d7a'); area('cur', (0, 2.5, 13), (12, 2), 1500, (0, 8, 3), '#ff9a86', glossy=False)
    pt = panel('top', (0, 5.8, 10.6), (11, 6), 6, (0, -.24, 2.25), '#ffe0b0', fall=.5); [bake(pt, 'scale', fl(lambda t: 1 - .999 * smooth((t - 9.55) / .75)), index=k_) for k_ in (0, 1)];      # closed before the camera climbs, or the floor shows it as a pale patch
    p1 = panel('p1', (-7, -7, 5), (1.2, 12), 9, (0, 0, 1.5), '#fff0dc', fall=.95); bake(p1, 'scale', fl(lambda t: 1.0), index=0); panel('p2', (7, -6, 4), (.8, 12), 8, (0, 0, 1.5), '#ffd6b0'); gl = area('slot', (0, 0, .9), (2.2, .25), 1, (0, 0, 9), '#ffc978', glossy=False); up = lambda t: smooth((t - T_RISE + .3) / .5) * (1 - smooth((t - T_SINK - .5) / .5)); bake(gl.data, 'energy', fl(lambda t: 150 * up(t)))
    lk = area('leak', (0, -.35, 1.05), (3.3, 2.3), 1, (0, 0, 9), '#ffb347', glossy=False); bake(lk.data, 'energy', fl(lambda t: lerp(420, 60, smooth((t - 1.2) / 1.6)) * (1 - smooth((t - T_SINK) / .8)) + 1e-3))      # the light kept in the box: a thin line under the lid, then it pours out

    # ── the phone, risen like a ring
    off = track([[0, 0], [5.1, 0], [6.1, .13, 'io'], [7.7, .13], [8.7, .29, 'io'], [DUR, .29]], DUR, .03)[:, 0]; ph = phone('ph', HP, os.path.join(ART, 'ph', 'abaya.png'), off, frame='#d9ab62', back='#4d0a1c'); hz = lambda t: lerp(-.52, BH + HP / 2 - .42, spring((t - T_RISE) / 1.5, .8, 5.0) if t > T_RISE else 0) if t < T_SINK else lerp(BH + HP / 2 - .42, -.62, in3((t - T_SINK) / .55)); yaw = track([[0, 0], [T_RISE, -200], [T_RISE + 1.7, 0, 'out'], [6.5, 14, 'io'], [9.8, -12, 'io'], [T_SINK + .5, 0, 'io'], [DUR, 0]], DUR, .08)[:, 0]
    bake_mats(ph, [Matrix.LocRotScale(Vector((0, 0, hz(t))), Euler((0, 0, rad(yaw[f]))), Vector((1 if .9 < t < T_CLOSE else 1e-3,) * 3)) for f, t in enumerate(T)]); pg = D.materials['ph-page']; bsdf(pg).inputs['Specular IOR Level'].default_value = .12; bsdf(pg).inputs['Coat Weight'].default_value = .10; bake_sock(pg, bsdf(pg).inputs['Emission Strength'], fl(lambda t: .95 * smooth((t - T_RISE - .55) / .4)))

    # ── pearls and diamonds
    prl = mat('pearl', '#fff1e4', rough=.17, coat=1.0, coat_rough=.05, sheen=.4, spec=.7); me = D.meshes.new('prl'); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=20, radius=1); b.to_mesh(me); b.free(); me.materials.append(prl); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    def strand(pts, r):
        P = np.array(pts, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for q in np.arange(0, s[-1], r * 2.04): o = D.objects.new('pearl', me); bpy.context.collection.objects.link(o); o.location = [float(np.interp(q, s, P[:, i])) for i in range(3)]; o.scale = (r,) * 3
    a = np.linspace(0, 1, 200); strand(np.stack([-3.6 + 1.5 * a + .35 * np.sin(a * 7), -2.35 - .75 * np.sin(a * 5.2) - .3 * a, np.full(200, .11)], 1), .11); strand(np.stack([3.3 - 1.0 * a + .35 * np.sin(a * 6.5 + 1), -2.2 - 1.0 * a + .35 * np.cos(a * 7), np.full(200, .085)], 1), .085); strand(np.stack([1.0 + 1.0 * np.sin(a * 3.4), -1.15 + .62 * a - .25 * np.sin(a * 6), 1.33 + .05 * np.sin(a * 20) * 0 + .0 * a], 1), .075)
    dm = mat('diamond', '#eef5ff', rough=.015, metal=.55, coat=1.0); nt_ = NT(dm.node_tree); fa = nt_.n('Attribute', _attribute_type='GEOMETRY', _attribute_name='fc').outputs['Color']; I_ = bsdf(dm).inputs; nt_.link(fa, I_['Base Color']); nt_.link(fa, I_['Emission Color']); I_['Emission Strength'].default_value = .42; pal = np.array([lin(c)[:3] + (1,) if len(lin(c)) == 3 else tuple(lin(c)[:3]) + (1,) for c in ('#ffffff', '#ffffff', '#f4f8ff', '#cfe0ff', '#8ea6de', '#4a4468', '#2a2238', '#ffe2b0', '#ffc9dd', '#ffffff')], float)      # every facet has its own light, like a cut stone
    n = 16; prof = [(0, .30), (.30, .30), (.50, .16), (.56, .06), (.56, .03), (0, -.42)]
    def gem(x, y, z, r, rot):
        vs, fs = [], []
        for i, (q, h) in enumerate(prof): vs += [(q * math.cos(2 * math.pi * (k + .5 * (i % 2)) / n), q * math.sin(2 * math.pi * (k + .5 * (i % 2)) / n), h) for k in range(n)]
        for i in range(len(prof) - 1):
            for k in range(n): a, b_, c, d = i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k; fs += [(a, b_, c), (a, c, d)]
        m_ = D.meshes.new('gem'); m_.from_pydata(vs, [], fs); m_.validate(); at_ = m_.attributes.new('fc', 'FLOAT_COLOR', 'FACE'); at_.data.foreach_set('color', pal[rng.integers(0, len(pal), len(m_.polygons))].ravel()); o = add('gem', m_, [dm]); o.location = (x, y, z); o.scale = (r,) * 3; o.rotation_euler = rot; return o
    for i, (x, y, r) in enumerate(((-2.75, -2.95, .36), (-2.05, -3.45, .20), (2.45, -3.35, .30), (3.05, -2.75, .18), (-3.35, -2.2, .16), (1.75, -3.85, .15), (-1.35, -3.85, .13), (3.3, -1.7, .24))): gem(x, y, r * .33, r, (rad(112), rad(8 * i), rad(47 * i)))
    for i, (x, y, z, r) in enumerate(((-1.35, -.72, 1.42, .20), (-.95, -1.02, 1.37, .12), (-1.62, -1.08, 1.33, .10), (1.55, .55, 1.42, .16), (-1.5, .75, 1.42, .14))): o = gem(x, y, z, r, (rad(20 + 9 * i), rad(12), 0)); bake(o, 'rotation_euler', fl(lambda t: rad(40 * i + 5 * t)), index=2)
    gm = mat('dust', '#ffd9a0', emit='#ffc06a', emit_power=5); gm.cycles.emission_sampling = 'NONE'; k = 520; burst = 1500; q_ = rng.uniform(0, 2 * math.pi, burst); sp_ = rng.gamma(2.0, .55, burst); grains('burst', np.stack([rng.uniform(-1.8, 1.8, burst), rng.uniform(-1.5, 1.0, burst), np.full(burst, 1.35)], 1), np.stack([sp_ * np.cos(q_) * .8, sp_ * np.sin(q_) * .6 - .7, rng.gamma(3.0, 1.15, burst) + .8], 1), .80 + rng.exponential(.22, burst), gm, rng.uniform(.005, .017, burst), 3.4, 2.7, floor=.012)
    grains('dust', np.stack([rng.uniform(-4, 4, k), rng.uniform(-6, 4, k), rng.uniform(.2, 5.5, k)], 1), np.stack([rng.normal(0, .10, k), rng.normal(0, .10, k), rng.normal(.10, .08, k)], 1), rng.uniform(-6, DUR, k), gm, rng.uniform(.004, .011, k), 0.0, 6.0)

    # ── the words, in gold, on the lacquer in front
    ivory = mat('ivory', '#fff2de', rough=.25, coat=.6, emit='#fff1d8', emit_power=.25)
    wedge = mat('word-edge', '#4a1c0c', rough=.5)      # satin sides: polished ones doubled the letters
    def fallin(name, text, size, fit, t1, t2, y):
        r, w = word(name, text, size, .20, .012, [ivory, wedge], 800, fit=fit); r.location = (0, y, .012); base = min(o.location.z - max(abs(v.co.y) for v in o.data.vertices) for o in w)
        for n_, o in enumerate(sorted(w, key=lambda o: -o.location.x)):
            c = o.location - Vector((0, 0, base)); a0 = t1 + .06 * n_; b0 = t2 + .03 * n_; ms = []
            for t in T: u = spring((t - a0) / .7, 1.5, 5) if t > a0 else 0; d = smooth((t - b0) / .28); q = Quaternion((1, 0, 0), rad(-90 * (1 - u) + 88 * d)); s = 1 if t > a0 and d < 1 else 1e-3; ms.append(Matrix.LocRotScale(q @ c, q @ Quaternion((1, 0, 0), rad(90)), Vector((s,) * 3)))
            bake_mats(o, ms)
    fallin('w2', 'أول انطباع', .9, 2.7, T_W1, T_W2 - .30, -3.2); fallin('w3', 'ما يتكرر.', .9, 2.45, T_W2, T_SINK - .1, -3.2); fallin('w4', '@elyaweb', .8, 2.5, T_NAME, 99, -3.0)

    # ── the camera: low by a diamond, past it to the clasp, back as the box opens, round the phone, up over the closed lid
    camera(rise=[[0, 0], [2.5, 0], [3.7, .05], [5.8, .05], [7.2, .13], [10.6, .13], [11.6, .055], [15, .055]], keys=[[0, 3.75, -5.75, .36, 2.05, -3.0, .60, 45], [.80, 2.9, -7.3, .85, .55, -1.7, 1.35, 45, 'lin'], [1.75, 2.2, -9.2, 1.75, .1, -.5, 1.95, 45, 'lin'], [3.0, 1.4, -10.4, 2.8, 0, 0, 1.80, 45, 'lin'], [4.2, .6, -11.0, 2.7, 0, -.4, 1.85, 45, 'io'], [6.5, -1.7, -10.7, 2.4, 0, -.4, 1.85, 45, 'lin'], [9.9, 1.3, -10.3, 2.7, 0, -.4, 1.85, 45, 'lin'],
            [11.3, .3, -8.6, 6.4, 0, -.7, 1.0, 45, 'io'], [DUR, 0, -7.0, 7.9, 0, -.62, 1.05, 45, 'out']], dur=DUR, blur=.13,
           fstop=[[0, .8], [1.0, .9], [3.0, 1.3], [DUR, 1.5]], focus=[[0, 2.45, -3.35, .3], [.28, 2.45, -3.35, .3], [.68, .2, -1.8, 1.5], [1.6, 0, -1, 1.8], [2.6, 0, -.2, 1.8], [4.0, 0, -.8, 2], [10.2, 0, -.8, 2], [11.3, 0, -1.4, 2.0], [DUR, 0, -1.6, 2.0]], shake=[[T_CLOSE, .010], [T_RISE + .1, .003]])


if __name__ == '__main__': run(build, DUR)
