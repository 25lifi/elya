"""Film 3 «الكرة الذهبية»: a walnut wall, white marble and brass rails. A golden ball passes «فكرة», spirals down, leaps in slow motion on to a button; a laptop opens
on the site; the ball leaps once more and becomes the star of the elyaweb logo. 14.8 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
DUR = 14.8; ART = os.path.join(HERE, 'art'); R = .22; ZB = .5
T_LIP, T_HIT, T_LID, T_WORD, T_LOGO, T_HOP, T_STAR = 5.70, 7.10, 7.22, 8.15, 11.95, 12.70, 13.35
arc = lambda cx, cy, r, a0, a1, z0, z1, n=60: [(cx + r * math.cos(rad(a)), cy + r * math.sin(rad(a)), lerp(z0, z1, i / n)) for i in range(n + 1) for a in [lerp(a0, a1, i / n)]]
PARTS = [[(-3.0, -.9, 8.86), (.55, -.9, 8.42)], arc(.55, .15, 1.05, -90, 990, 8.42, 5.52, 260), [(.55, -.9, 5.52), (1.55, -.9, 5.36)], arc(1.55, -1.5, .6, 90, -90, 5.36, 5.10), [(1.55, -2.1, 5.10), (-.6, -2.1, 4.70)], arc(-.6, -1.5, .6, -90, -360, 4.70, 3.98), [(0, -1.5, 3.98), (0, -2.0, 3.62), (0, -2.45, 3.50), (0, -2.8, 3.60)]]
P, ENDS = path_of(PARTS); LIP = P[-1]; BTN = Vector((0, -4.1, ZB + .20)); YL = -9.0; LEAN = 14      # the logo stands well in front of the plinth, against the dark table


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]; fl = lambda f: np.array([f(t) for t in T])
    world('#ffe9cf', .32); wal = tex_mat('walnut', 'black_walnut_veneer_02', .42, '#b9a18a', 1.45, rough_mul=.75, bump=.25, coat=.35, coat_rough=.12, turn=(0, 90, 0)); tab = tex_mat('table', 'black_walnut_veneer_02', .3, '#94806c', 1.6, rough_mul=.55, bump=.15, coat=.8, coat_rough=.05)
    mar = marble('marble', scale=.42); br = gold('brass', .17, grain=[30, .03]); br2 = gold('brass-soft', .28); ivory = mat('ivory', '#fff4e2', rough=.3, coat=.5); dark = mat('dark', '#120906', rough=.4)
    for i in range(-5, 6): rbox(f'plank{i}', (1.585, .2, 16), .02, 2, wal, (i * 1.6 + .8, 3.0, 7.9))
    rbox('table', (40, 26, .4), 0, 1, tab, (0, -7, -.2)); rbox('gap', (30, .1, 16), 0, 1, dark, (0, 3.12, 7.9))
    area('key', (-7, -9, 11), (3.4, 3.4), 1300, (0, 0, 4), '#fff0d8'); window((-11, -13, 15), (.6, 3, 5.4), size=(4.2, 7.5), panes=(2, 4), bar=.32, power=15000, dist=12, r=.2, turn=10, color='#ffdcae'); area('fill', (8, -9, 5), (5, 8), 170, (0, 0, 4), '#ffd7b0')
    panel('p1', (-8, -9, 7), (2.4, 15), 7, (0, 0, 5)); panel('p2', (8, -7, 6), (1.2, 15), 6, (0, 0, 5), '#ffdfb4'); panel('p3', (0, -9, 15), (12, 3), 5, (0, 0, 4)); fr = area('front', (-3.2, -13.5, 5.2), (3.4, 2.4), 1, (0, -5.5, .7), '#fff0dc', glossy=False); bake(fr.data, 'energy', fl(lambda t: 1500 * smooth((t - 6.2) / 1.4) + 2600 * smooth((t - 11.8) / .9))); fr.data.spread = rad(80); panel('g1', (0, -27, 3.4), (14, 6), 3.4, (0, -9, .8), '#ffe6bd', fall=.7); n1 = flag('n1', (-3, -15, 6), (4, 16), (0, 0, 5)); bake(n1, 'location', fl(lambda t: -3 - 9 * smooth((t - 11.4) / .8)), index=0); flag('n2', (5.5, -13, 5), (3.4, 16), (0, 0, 5))

    # ── the run: rails, a marble column, brackets to the wall
    rails('rail', P, R, br); at = lambda x, y, z0, z1: P[np.argmin(np.abs(P[:, 0] - x) + np.abs(P[:, 1] - y) + 5 * np.maximum(0, np.maximum(z0 - P[:, 2], P[:, 2] - z1)))]
    lathe('column', [(0, 5.0), (.80, 5.0), (.80, 5.12), (.62, 5.2), (.58, 5.3), (.58, 8.75), (.62, 8.85), (.78, 8.92), (.78, 9.06), (0, 9.06)], mar, loc=(.55, .15, 0)); lathe('col-ring', [(.585, 5.30), (.625, 5.30), (.625, 5.36), (.585, 5.36)], br, loc=(.55, .15, 0)); lathe('col-ring2', [(.585, 8.70), (.625, 8.70), (.625, 8.76), (.585, 8.76)], br, loc=(.55, .15, 0))
    rbox('shelf', (2.3, 3.6, .16), .03, 4, mar, (.55, 1.1, 4.92)); rbox('ledge', (1.7, 3.0, .12), .025, 4, mar, (-1.55, 1.45, 8.75))
    rods = []
    for x, y, z0, z1 in ((-2.55, -.9, 8.5, 9), (-.55, -.9, 8.3, 9), (1.25, -.9, 5, 5.6), (-1.2, -1.5, 3.8, 4.8), (.6, -2.1, 4.6, 5.2)): q = at(x, y, z0, z1); rods.append([(q[0], q[1], q[2] - .30), (q[0], 2.9, q[2] - .30)]); rods.append([(q[0], q[1], q[2] - .30), (q[0], q[1], q[2] - .20)])
    for k in range(9): a = -90 + 120 * k + 30; z = lerp(8.42, 5.52, (a + 90) / 1080) - .24; rods.append([(.55 + .5 * math.cos(rad(a)), .15 + .5 * math.sin(rad(a)), z - .1), (.55 + 1.0 * math.cos(rad(a)), .15 + 1.0 * math.sin(rad(a)), z)])
    tubes('rods', rods, .03, br2)

    # ── the plinth, the button, the laptop
    rbox('plinth', (5.0, 6.8, ZB), .05, 5, mar, (0, -1.65, ZB / 2)); rbox('plinth-line', (5.03, 6.83, .035), .01, 2, br, (0, -1.65, .10)); lathe('btn-ring', [(.40, 0), (.56, 0), (.56, .05), (.52, .08), (.44, .08), (.40, .05)], br, loc=(0, BTN.y, ZB))
    glow = mat('btn', '#ffe9c4', rough=.25, coat=.8, emit='#ffc978', emit_power=0); bake_sock(glow, bsdf(glow).inputs['Emission Strength'], fl(lambda t: .06 + (1.6 * math.exp(-max(0, t - T_HIT) * 2.2) + .35) * (t >= T_HIT)))
    btn = lathe('btn', [(0, .20), (.30, .20), (.355, .18), (.38, .14), (.385, 0), (0, 0)], glow, loc=(0, BTN.y, ZB)); press = fl(lambda t: -.10 * (smooth((t - T_HIT) / .04) - .55 * smooth((t - T_HIT - .10) / .25)) * (t > T_HIT) + .10 * (smooth((t - T_HOP + .02) / .05)) * (t > T_HOP - .02)); bake(btn, 'location', ZB + press, index=2)
    off = track([[0, 0], [8.95, 0], [9.75, .30, 'expo'], [10.25, .30], [11.10, .62, 'expo'], [DUR, .62]], DUR, .03)[:, 0]; lt = laptop('lap', 4.0, os.path.join(ART, 'dt', 'sweets.png'), off); lt.location = (0, .15, ZB); lid = D.objects['lap-lid']
    bake(lid, 'rotation_euler', fl(lambda t: rad(-106 * (1 - math.exp(-5.2 * max(0, t - T_LID)) * math.cos(4.6 * max(0, t - T_LID))) if t > T_LID else -.6)), index=0); pg = D.materials['lap-page']; bake_sock(pg, bsdf(pg).inputs['Emission Strength'], fl(lambda t: .98 * smooth((t - T_LID - .28) / .25)))
    sp = area('spill', (0, .8, ZB + 1.6), (3.4, 1.8), 1, (0, -4, ZB), '#c9d4ff', glossy=False); bake(sp.data, 'energy', fl(lambda t: 16 * smooth((t - T_LID - .3) / .4)))

    # ── the ball: rolls with its true spin, leaps, rests, leaps on to the logo
    bm_ = D.materials.new('ball'); bm_.use_nodes = True; nt = NT(bm_.node_tree); I = bsdf(bm_).inputs; xyz = nt.n('SeparateXYZ', Vector=nt.n('TexCoord').outputs['Object']); near = lambda v, c, w: nt.math('LESS_THAN', nt.math('ABSOLUTE', nt.math('SUBTRACT', nt.math('ABSOLUTE', v), c)), w)
    k = nt.math('MAXIMUM', near(xyz.outputs[2], 0, .0085), nt.math('MAXIMUM', near(xyz.outputs[0], .165, .006), near(xyz.outputs[0], .185, .004))); nt.link(nt.mix(k, lin('#e6b566'), lin('#1c0d06')), I['Base Color']); nt.link(nt.math('SUBTRACT', 1.0, k), I['Metallic']); nt.link(nt.math('ADD', .10, nt.math('MULTIPLY', k, .25)), I['Roughness'])
    me = D.meshes.new('ball'); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=96, v_segments=64, radius=R); b.to_mesh(me); b.free(); ball = add('ball', me, [bm_], smooth_=True)
    e = ENDS; roll = track([[0, .62], [1.10, 2.02, 'lin'], [1.55, e[0] - .1, 'lin'], [3.95, e[1] - .4, 'lin'], [4.35, e[3] - .3, 'lin'], [4.72, e[4] - .3, 'lin'], [5.32, e[5] - .2, 'lin'], [T_LIP, e[6], 'lin'], [T_LIP + 1, e[6] + 4.5, 'lin']], DUR, .11)[:, 0]
    air = track([[T_LIP, 0], [T_LIP + .28, .24, 'lin'], [T_LIP + 1.02, .60, 'lin'], [T_HIT, 1, 'lin'], [T_HIT + .3, 1.9, 'lin']], DUR, .06)[:, 0]; rest = Vector((0, BTN.y, ZB + .20 + R)); b0 = LIP; vz = 2.70; g_ = b0[2] - rest.z + vz
    lg_w = 2.75; G = json.load(open(os.path.join(ART, 'logo.json'))); kk = lg_w / G['w']; st = G['shapes'][-1]['pts']; star = Vector((((min(p[0] for p in st) + max(p[0] for p in st)) / 2 - G['w'] / 2) * kk, YL, (G['h'] - (min(p[1] for p in st) + max(p[1] for p in st)) / 2) * kk + .02)); star.y += star.z * math.sin(rad(LEAN)); star.z *= math.cos(rad(LEAN)); pos = []; scl = []
    for f, t in enumerate(T):
        s = 1.0
        if t < T_LIP and roll[f] < e[6]: i = roll[f] / .02; j = min(int(i), len(P) - 2); q = Vector(P[j]).lerp(Vector(P[j + 1]), i - j)
        elif t < T_HIT: u = clamp(air[f]); q = Vector((0, lerp(b0[1], rest.y, u), b0[2] + vz * u - g_ * u * u))
        else:
            v = t - T_HIT; h = 0
            for a, d, am in ((.06, .34, .34), (.40, .20, .11), (.60, .12, .03)): h = max(h, am * 4 * ((v - a) / d) * (1 - (v - a) / d)) if a < v < a + d else h
            q = rest + Vector((0, 0, h + press[f]))
        if t > T_HOP: u = clamp((t - T_HOP) / (T_STAR - T_HOP)); q = Vector((lerp(0, star.x, u), lerp(rest.y, star.y, u), lerp(rest.z, star.z, u) + 4 * 1.7 * u * (1 - u))); s = lerp(1, .30, smooth(u)); s = 1e-3 if t > T_STAR else s
        pos.append(q); scl.append(s)
    ms = []; Q = Quaternion((1, 0, 0), rad(35))
    for f in range(nf):
        if f and T[f] < T_LIP + .02 or T_HOP < T[f] < T_STAR:
            d = pos[f] - pos[f - 1]; ax = Vector((0, 0, 1)).cross(d)
            if ax.length > 1e-6: Q = Quaternion(ax.normalized(), d.length / R * (1 if T[f] < T_HOP else .5)) @ Q
        elif f and T[f] < T_HIT: Q = Quaternion((1, 0, 0), (air[f] - air[f - 1]) * 9) @ Q
        ms.append(Matrix.LocRotScale(pos[f], Q, Vector((scl[f],) * 3)))
    bake_mats(ball, ms)

    # ── the words
    r1, w1 = word('w1', 'فكرة', .62, .2, .014, [ivory], 800, fit=1.25); r1.location = (-1.52, .18, 8.82)
    r2, w2 = word('w2', 'موقع.', 1.0, .28, .018, [ivory, br], 800, fit=2.35); r2.location = (0, -2.55, ZB + .01)
    for n, o in enumerate(sorted(w2, key=lambda o: -o.location.x)):
        c = o.location.copy(); t1 = T_WORD + n * .06; t2 = 11.62 + n * .05; ms = []
        for t in T:
            h = 40 if t < t1 or t > t2 + .7 else 3.6 * max(0, 1 - ((t - t1) / .22) ** 2) if t < t1 + .22 else .13 * max(0, math.sin(min(1, (t - t1 - .22) / .18) * math.pi)); v = max(0, t - t2); ms.append(Matrix.LocRotScale(c + Vector((0, 0, h + (6 * v + 14 * v * v))), Euler((rad(90 + 260 * v * v), 0, rad(160 * v * v))).to_quaternion(), None))
        bake_mats(o, ms)
    r3, w3 = logo('logo', lg_w / G['w'] * G['h'], .2, .016, [br]); r3.location = (0, YL, .02); r3.rotation_euler = (rad(-LEAN), 0, 0)      # leaning back a little, so the gold sees the light and not the dark table
   
    for n, o in enumerate(w3):
        c = o.location.copy(); hgt = max(abs(v.co.y) for v in o.data.vertices); base = c.z - hgt; t1 = T_LOGO + n * .055; ms = []; last = n == len(w3) - 1
        for t in T:
            if last: s = 0 if t < T_STAR else spring((t - T_STAR) / .7, 2.2, 5); a = 0 if t < T_STAR else 180 * (1 - out3((t - T_STAR) / .8)); ms.append(Matrix.LocRotScale(c, (Matrix.Rotation(rad(90), 3, 'X') @ Matrix.Rotation(rad(a), 3, 'Z')).to_quaternion(), Vector((max(s, 1e-3) * 1.5,) * 3))); continue
            a = -90 * (1 - spring((t - t1) / .75, 1.5, 5.5)) if t > t1 else -90; piv = Vector((c.x, 0, base)); M = Matrix.Rotation(rad(a), 3, 'X'); l = piv + M @ (c - piv); ms.append(Matrix.LocRotScale(l if t > t1 - .02 else l - Vector((0, 0, 3)), (M @ Matrix.Rotation(rad(90), 3, 'X')).to_quaternion(), None))
        bake_mats(o, ms)
    fl_ = area('flash', (star.x, star.y - .5, star.z + .2), (.3, .3), 1, star, '#ffe2a8'); bake(fl_.data, 'energy', fl(lambda t: 60 * math.exp(-max(0, t - T_STAR) * 6) * (t >= T_STAR)))
    r4, w4 = word('w4', '@elyaweb', .5, .12, .010, [ivory], 700, fit=1.75); r4.location = (0, YL - .85, .02)
    for n, o in enumerate(sorted(w4, key=lambda o: o.location.x)): c = o.location.copy(); t1 = T_STAR + .12 + n * .035; bake_mats(o, [Matrix.LocRotScale(c + Vector((0, 0, 40 if t < t1 else 1.8 * max(0, 1 - ((t - t1) / .18) ** 2))), Euler((rad(90), 0, 0)).to_quaternion(), None) for t in T])

    # ── the camera: beside the ball, around the column, along the front, under the leap, into the screen, back to the logo
    bp = lambda t: pos[min(nf - 1, round(t * FPS))]; K = []
    K += [[0, -1.95, -4.05, 9.22, -1.62, .1, 8.96, 50, 'lin'], [1.12, -1.66, -4.4, 9.24, -1.46, .1, 8.94, 50, 'lin'], [1.50, .1, -5.1, 9.2, -.05, -.3, 8.65, 50, 'lin']]      # the ball rolls in front of the word, both whole in the picture
    trk = lambda t, k, x, y: (lerp(x, bp(t).x, k), lerp(y, bp(t).y, k), bp(t).z)
    K += [*[[t, x, y, bp(t).z + dz, *trk(t, k, .55, -.2), 50, 'lin'] for t, x, y, dz, k in ((1.90, 1.5, -6.3, 1.0, .42), (2.6, 1.7, -6.9, .9, .14), (3.1, .6, -7.0, .8, .14), (3.7, .2, -7.1, .7, .2), (4.2, .4, -7.6, .6, .72), (4.75, 0, -7.7, .5, .8), (5.2, .4, -7.5, .1, .6))], [6.1, 1.5, -7.3, 1.7, 0, -3.0, 3.35, 50, 'lin'], [6.75, 1.3, -7.7, 1.5, 0, -3.7, 2.55, 50, 'lin'], [T_HIT, 1.0, -8.0, 1.7, 0, -4.0, 1.15, 50, 'io'],
          [8.1, .25, -11.0, 2.7, 0, -.4, 2.05, 50, 'io'], [11.5, -.55, -10.2, 2.9, 0, -.4, 2.05, 50, 'lin'], [12.55, .8, -18.4, 3.7, 0, -6, 1.05, 50, 'io'], [DUR, 0, -17.5, 3.5, .02, -6, .98, 50, 'out']]
    F = [[0, -1.9, -.7, 8.8], [1.05, -1.5, -.25, 8.8], [1.55, *bp(1.55)]] + [[2.0, .5, -.8, 7.9], [3.7, .5, -.9, 5.9], [4.2, 1.6, -1.5, 5.2], [4.7, .2, -2.1, 4.9], [5.2, -.9, -1.5, 4.2], [6.1, 0, -3.0, 3.6], [6.75, 0, -3.6, 2.6], [T_HIT, 0, -4.1, .9], [8.1, 0, 1.0, 2.0], [11.5, 0, 1.0, 2.0], [12.5, 0, -8.6, .6], [DUR, 0, -9, .6]]
    camera(K, DUR, .10, fstop=[[0, 1.5], [1.3, 1.5], [2.4, 1.0], [5.5, .9], [7.1, .9], [8.1, 1.6], [11.5, 1.6], [12.4, 1.1], [DUR, 1.1]], focus=F, shake=[[T_HIT, .008], [T_STAR, .003]])


if __name__ == '__main__': run(build, DUR)
