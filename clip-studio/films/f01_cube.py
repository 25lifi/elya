"""Film 1 «المكعب»: an ivory studio, a black-lacquer and gold puzzle cube whose faces are six real sites, scrambled. It solves itself, shows its faces, bursts
open around a phone, closes again on the elyaweb mark. 14.4 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
DUR = 14.9; ART = os.path.join(HERE, 'art'); Q = '--draft' in sys.argv
T_SOLVE, T_BURST, T_IN, T_LOCK, T_LAND = 5.70, 8.25, 11.80, 12.30, 12.72; CZ = 3.55
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
# the moves that solve it: (axis, layer, quarter turns, start, length)
MOVES = [(X, 1, 1, .10, .36), (Z, 1, -1, .52, .36), (Y, -1, 1, .94, .36), (X, -1, -1, 1.36, .36),
         (Z, -1, 1, 2.30, .32), (X, 1, -1, 2.66, .30), (Y, -1, -1, 2.99, .28), (Z, 1, 1, 3.30, .26), (X, 0, 1, 3.59, .25), (Y, 1, 1, 3.87, .23), (Z, 1, 1, 4.12, .21), (X, 1, 1, 4.35, .20), (Y, -1, 1, 4.57, .19), (X, -1, 1, 4.78, .18), (Z, -1, -1, 4.98, .17),
         (Z, 1, -1, 5.34, .36)]
HITS = [m[3] + m[4] * .86 for m in MOVES]
FACES = {'F': (-Y, X, Z, 'cafe'), 'R': (X, Y, Z, 'flowers'), 'B': (Y, -X, Z, 'travel'), 'L': (-X, -Y, Z, 'sweets'), 'U': (Z, X, Y, 'perfume'), 'D': (-Z, X, -Y, 'salon')}

# the burst: a small shift for each piece (in the cube's own space) so that none goes through the floor or into its neighbour; worked out over all its frames
NUDGE = {(-1,-1,0): (-1.24, -0.2, 0.03), (-1,-1,1): (-0.18, -0.16, -0.05), (-1,0,-1): (-0.03, -0.03, 0.69), (-1,0,1): (-0.02, 0.06, 0.23), (-1,1,1): (-0.5, 0.02, -0.47), (0,-1,-1): (-0.38, -1.04, 0.33), (0,-1,0): (0.2, 0.6, -0.0), (0,-1,1): (-0.12, -0.75, 0.56), (0,0,-1): (-0.0, 0.01, 1.0), (0,1,-1): (-0.03, -0.02, -0.01), (0,1,1): (0.45, 0.32, 0.33), (1,-1,-1): (-0.13, 0.28, 0.23), (1,-1,0): (-0.02, -0.09, -0.24), (1,-1,1): (0.47, 0.22, -0.29), (1,0,-1): (-0.09, 0.19, 0.31), (1,0,1): (-0.02, -0.03, 0.02), (1,1,-1): (-0.07, 0.26, 0.06)}


def turn_ease(u): u = clamp(u); return smoother(u / .86) if u < .86 else 1 + .035 * math.sin((u - .86) / .14 * math.pi)


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]
    world('#fff6ea', 0.5); cv = mat('ivory', '#fbf1e0', rough=0.42, spec=0.35, grain=[1.5, 0.05]); cove(cv, front=-40, back_=13, r=9)
    area('key', (-7, -9, 13), (3.5, 3.5), 1500, (0, 0, 2.5), '#fff3e2'); window((-13, -15, 15), (1.5, 9, 4.2), size=(3.6, 5.0), power=15000, dist=14, r=.22, turn=12); area('fill', (10, -8, 6), (6, 9), 200, (0, 0, 3), '#ffe9d2'); area('top', (0, 2, 14), (9, 5), 500, (0, 0, 3), '#ffffff')
    panel('p1', (-9, -7, 7), (3.2, 12), 9, (0, 0, 3.5)); panel('p2', (9, -5, 6), (1.6, 12), 7, (0, 0, 3.5), '#ffe7c8'); panel('p3', (0, -4, 13), (10, 3), 6, (0, 0, 3)); panel('p4', (4, -16, 5), (1.2, 9), 3, (0, 0, 3.5))
    flag('n1', (-5, -11, 5), (3, 14), (0, 0, 3.5)); flag('n2', (6.5, -9, 4), (2.6, 14), (0, 0, 3.5)); flag('n3', (0, -14, 11), (16, 3.5), (0, 0, 3.5)); flag('n4', (0, -6, .06), (9, 3), (0, -6, 9))
    lac = mat('lacquer', '#0b080c', rough=0.13, coat=1.0, coat_rough=0.02); au = gold('gold-in', 0.24, grain=[14, 0.07]); au2 = gold('gold-word', 0.17); plum = mat('plum', '#2a0c3a', rough=0.2, coat=1.0); edge = mat('plum-edge', '#5b2a86', rough=0.62)      # satin sides: glossy ones mirror the beige wall and vanish into it
   

    # ── the cube
    cube = empty('cube'); swap = np.array([1.0 if t > 12.02 else 0.0 for t in T]); mats = {}
    for k, (n, r_, u_, site) in FACES.items():
        m = screen_mat('face-' + site, os.path.join(ART, 'sq', site + '.png'), 0.96, coat=0.7, rough=0.16); mats[k] = m
        if k == 'F':      # while the pieces rush back it becomes the brand's face: gold letters let into black lacquer
            nt = NT(m.node_tree); a = bsdf(m); b = nt.n('BsdfPrincipled'); tx = image(os.path.join(ART, 'logo-mask.png'), nt, nt.n('UVMap').outputs[0], ext='EXTEND', cs='Non-Color'); mk = tx.outputs['Color']
            nt.link(nt.mix(mk, lin('#0b080c'), lin('#ecc07a')), b.inputs['Base Color']); nt.link(mk, b.inputs['Metallic']); b.inputs['Roughness'].default_value = 0.16; b.inputs['Coat Weight'].default_value = .6; nt.link(nt.math('MULTIPLY', mk, 0.18), b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = lin('#e8b45f')
            mx = nt.n('MixShader'); nt.link(a.outputs[0], mx.inputs[1]); nt.link(b.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], next(n for n in nt.nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0]); bake_sock(m, mx.inputs[0], swap)
    body = rbox('body', (.985, .985, .985), .085, 5, lac).data; tile = curve_mesh('tile', [rrect(.875, .875, .11, 10)], .075, .022, 4); inner = curve_mesh('inner', [rrect(.84, .84, .12, 8)], .05, .015, 3)
    D.objects.remove(D.objects['body'], do_unlink=True); pieces = []
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                p = Vector((x, y, z))
                if p.length < .1: continue
                root = empty(f'c{x}{y}{z}', parent=cube); o = add('b', body, [], root)
                for k, (n, r_, u_, site) in FACES.items():
                    out = n.dot(p) > .5; me = (tile if out else inner).copy(); q = add('t' if out else 'i', me, [mats[k] if out else au], root); R = Matrix((r_, u_, n)).transposed(); q.matrix_basis = Matrix.Translation(n * (.49 if out else .472)) @ R.to_4x4(); shade(q, 30)
                    if out:
                        cu, cv_ = r_.dot(p), u_.dot(p); uv = me.uv_layers.new(name='UVMap'); vs = me.vertices
                        for lp in me.loops: c = vs[lp.vertex_index].co; uv.data[lp.index].uv = ((cu + 1.5 + c.x / .875 * .93) / 3, (cv_ + 1.5 + c.y / .875 * .93) / 3)
                pieces.append((root, p))
    # every piece's place in the cube over time
    rot = lambda a, th: Matrix.Rotation(th, 3, a); st = [Matrix.Identity(3) for _ in pieces]
    for a, l, q, *_ in reversed(MOVES):
        for i, (_, p) in enumerate(pieces):
            if round((st[i] @ p).dot(a)) == l: st[i] = rot(a, -q * math.pi / 2) @ st[i]
    states = [list(st)]
    for a, l, q, *_ in MOVES:
        st = [rot(a, q * math.pi / 2) @ m if round((m @ p).dot(a)) == l else m for m, (_, p) in zip(st, pieces)]; states.append(st)
    rng = random.Random(5); spin = [(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized(), rng.uniform(.7, 1.6), rng.uniform(.75, 1.25)) for _ in pieces]
    for i, (o, p) in enumerate(pieces):
        ms = []
        for t in T:
            j = sum(1 for m in MOVES if m[3] + m[4] <= t); R = states[j][i]
            if j < len(MOVES) and t > MOVES[j][3]:
                a, l, q, t0, d = MOVES[j]
                if round((R @ p).dot(a)) == l: R = rot(a, q * math.pi / 2 * turn_ease((t - t0) / d)) @ R
            loc = R @ p; e = 0.0
            if t > T_BURST: e = out5((t - T_BURST) / 1.5) * (1 + .05 * (t - T_BURST)) * (1 - expo((t - T_IN) / (T_LOCK - T_IN)))
            if e > 0:      # the burst: a wide shell around the phone, open towards the camera
                ax, sp, far = spin[i]; d = loc.normalized(); tgt = Vector((d.x * 3.1, d.y * 3.0 + 1.6, d.z * 3.7)) * far
                side = 1.0 if tgt.x > .05 or (abs(tgt.x) <= .05 and i % 2) else -1.0; tgt = rot(Z, .15 * (t - T_BURST) * min(1, e)) @ tgt
                if tgt.y < 3.2 and abs(tgt.z) < 3.3: c_ = 2.15 - .25 * max(0, tgt.y); tgt.x = side * (c_ + .28 * math.log1p(math.exp((side * tgt.x - c_) / .28)))      # none in front of the screen
                tgt = tgt + Vector(NUDGE.get(tuple(round(v) for v in p), (0, 0, 0)))
                loc = loc.lerp(tgt, e); R = rot(ax, e * sp * (1.0 + .55 * (t - T_BURST))) @ R
            ms.append(Matrix.LocRotScale(loc, R.to_quaternion(), None))
        bake_mats(o, ms)
    # the whole cube: it floats, leans against its own turns, spins to show its faces, closes, lands
    yaw = track([[0, 24], [1.6, 30, 'lin'], [2.3, 20], [5.3, -34, 'lin'], [5.75, -28, 'out'], [6.3, -26, 'lin'], [6.72, -112, 'expo'], [7.1, -116, 'lin'], [7.52, -204, 'expo'], [7.95, -209, 'lin'], [8.4, -290, 'in'], [9.6, -330, 'out'], [11.8, -352, 'lin'], [12.62, -720 - 0, 'snap'], [DUR, -728, 'io']], DUR, .03)[:, 0]
    pit = track([[0, 12], [2.3, 16], [5.3, 20, 'lin'], [5.75, 15, 'out'], [8.2, 13, 'lin'], [9.4, 0], [DUR, 0]], DUR, .06)[:, 0]; zz = track([[0, CZ], [T_LOCK, CZ + .1, 'lin'], [T_LOCK + .12, CZ + .18, 'out'], [T_LAND, 1.5, 'in'], [T_LAND + .1, 1.62, 'out'], [T_LAND + .2, 1.5, 'in'], [DUR, 1.5]], DUR)[:, 0]; ms = []
    for f, t in enumerate(T):
        q = Matrix.Rotation(rad(pit[f]), 3, 'X') @ Matrix.Rotation(rad(yaw[f]), 3, 'Z')
        for (a, l, qn, t0, d), h in zip(MOVES, HITS):
            if h < t < h + .5: k = t - h; q = q @ rot(a, -qn * .055 * math.exp(-k * 10) * math.sin(k * 26))
        bob = .06 * math.sin(t * 1.7) * (1 - seg(t, 11.6, 12.2)); ms.append(Matrix.LocRotScale(Vector((0, 0, zz[f] + bob)), q.to_quaternion(), None))
    bake_mats(cube, ms)

    # ── the phone inside
    off = track([[0, 0.0], [9.35, 0.0], [10.15, .20, 'expo'], [10.45, .20], [11.25, .47, 'expo'], [DUR, .47]], DUR, .03)[:, 0]
    ph = phone('phone', 4.3, os.path.join(ART, 'ph', 'cafe.png'), off, 1.0, frame='#caa36a', back='#120d14'); ms = []
    for t in T:
        s = 0.0 if t < T_BURST + .02 else lerp(.42, 1.0, back(seg(t, T_BURST, T_BURST + .62, 'lin'), 1.1)) * (1 - .62 * in3(seg(t, T_IN, T_IN + .30, 'lin'))); s = 0.0 if t > T_IN + .32 else s
        yw = lerp(-200, -14, out3((t - T_BURST) / 1.05)) + 20 * smooth((t - 9.1) / 2.7); ms.append(Matrix.LocRotScale(Vector((0, -.3, CZ + .12 + .05 * math.sin(t * 1.7))), Euler((rad(-3), 0, rad(yw))).to_quaternion(), Vector((max(s, 1e-4),) * 3)))
    bake_mats(ph, ms)
    core = area('core', (0, .2, CZ), (.8, .8), 1, (0, -5, CZ), '#ffd38a', shape='DISK'); bake(core.data, 'energy', np.array([900 * math.exp(-max(0, t - T_BURST) * 4.2) * (t >= T_BURST - .02) + 260 * math.exp(-abs(t - T_LOCK) * 9) for t in T]))

    # ── the words: solid letters standing on the floor
    wy = -2.7
    def fly(outs, t_in, t_out, drop, power, seed, jumble=0.0, suck=False):
        rnd = random.Random(seed)
        for n, o in enumerate(sorted(outs, key=lambda o: -o.location.x)):
            c = o.location.copy(); j = Vector((rnd.uniform(-.05, .05), rnd.uniform(-.12, .12), rnd.uniform(.0, .28))) * jumble; jr = [rad(rnd.uniform(-13, 13) * jumble), rad(rnd.uniform(-20, 20) * jumble), rad(rnd.uniform(-22, 22) * jumble)]; ti = t_in + n * .055; v = Vector((c.x * .9 + rnd.uniform(-1, 1), rnd.uniform(-7, -2), rnd.uniform(5, 8))) * power; w = Vector([rnd.uniform(-9, 9) for _ in range(3)]); ms = []
            for t in T:
                l = c + j; e = Vector(jr)
                if t < ti: l = l + Vector((0, 0, 40))
                elif t < ti + .9:
                    u = t - ti; h = drop * max(0, 1 - (u / .24) ** 2) if u < .24 else .16 * drop / 3 * max(0, math.sin(min(1, (u - .24) / .2) * math.pi)); l = l + Vector((0, 0, h)); e = e + Vector((0, rad(3) * math.sin(u * 30) * math.exp(-u * 8), 0))
                if jumble:
                    for h_ in HITS:
                        if h_ < t < h_ + .28: k = (t - h_) / .28; l = l + Vector((0, 0, .16 * math.sin(k * math.pi) * (.5 + rnd.random() * 0 + (n % 3) * .3))); e = e + Vector((0, 0, rad(5) * math.sin(k * math.pi) * (1 if n % 2 else -1)))
                if t > t_out:
                    u = t - t_out
                    if suck: k = in3(u / .42); l = l.lerp(Vector((0, -wy, CZ)), k); e = e + w * k * .4
                    else: l = l + v * u + Vector((0, 0, -11 * u * u)); e = e + w * u
                sc_ = 1.0 if not suck or t <= t_out else max(1e-4, 1 - in3((t - t_out) / .42))
                if t > t_out + 1.3: l = Vector((0, 0, 40)); sc_ = 1.0
                ms.append(Matrix.LocRotScale(l, (Euler(e).to_matrix() @ Matrix.Rotation(rad(90), 3, 'X')).to_quaternion(), Vector((sc_,) * 3)))
            bake_mats(o, ms)
    r1, w1 = word('w1', 'ملخبط؟', .98, .34, .02, [plum], 800, split=True, fit=2.75); r1.location = (0, wy, .02); fly(w1, -2, T_SOLVE, 0, 1.0, 11, jumble=.75)
    r2, w2 = word('w2', 'مرتّب.', 1.25, .36, .022, [au2], 800, fit=2.9); r2.location = (0, wy, .02); fly(w2, T_SOLVE + .16, T_BURST, 5, 1.1, 4)
    r3, w3 = word('w3', 'كل شي بمكانه', .92, .26, .016, [plum, edge], 800, fit=3.3); r3.location = (0, wy, .02); fly(w3, 9.35, T_IN + .02, 5, 1.0, 8, suck=True)
    r4, w4 = word('w4', '@elyaweb', .62, .16, .01, [plum, edge], 700, fit=2.35); r4.location = (0, -4.3, .02); fly(w4, T_LAND + .12, 99, 5, 1.0, 9)

    # ── the camera: a macro glide over the turning layers, a whip out, one long orbit, in to the phone, out to the mark
    _, path = camera(rise=[[0, .075], [5.6, .075], [6.6, .125], [11.6, .125], [12.6, .075], [15, .075]], keys=[[0.0, 3.9, -5.6, 6.1, .75, -1.0, 4.2, 42], [1.62, -1.2, -6.3, 4.3, -.35, -1.0, 3.6, 42, 'lin'], [2.28, -4.1, -13.0, 3.3, 0, 0, 2.66, 50, 'expo'], [5.30, 1.9, -12.0, 4.7, 0, 0, 2.76, 50, 'lin'], [5.76, 1.7, -11.4, 4.3, 0, 0, 2.80, 50, 'out'], [8.2, .2, -11.8, 2.7, 0, 0, 2.82, 50, 'lin'],
            [8.95, 0, -13.4, 3.1, 0, 0, 2.72, 50, 'out'], [11.75, 1.1, -11.6, 3.5, 0, 0, 2.80, 50, 'lin'], [12.72, -.4, -13.6, 2.5, 0, 0, 2.05, 50, 'io'], [DUR, 0, -11.3, 2.5, 0, 0, 1.75, 50, 'out']], dur=DUR, blur=.085, fstop=[[0, .14], [1.6, .14], [2.3, .5], [DUR, .5]],
           focus=[[0, 1.2, -1.5, 4.5], [1.6, -.4, -1.5, 3.8], [2.3, 0, -1.6, 3.2], [8.4, 0, -1.6, 3.2], [9.0, 0, -.6, 3.5], [11.8, 0, -.6, 3.5], [12.6, 0, -1.8, 1.6], [DUR, 0, -1.8, 1.6]], shake=[[T_SOLVE, .006], [T_BURST, .008], [T_LAND, .009]])

    for r in (r1, r2, r3, r4): bake(r, 'rotation_euler', np.array([.75 * math.atan2(p[0], -(p[1] - wy)) for p in path]), index=2); bake(r, 'location', np.array([.8 * p[0] * wy / p[1] * (r is not r4) for p in path]), index=0)      # the words keep facing the camera, and its middle


if __name__ == '__main__': run(build, DUR)
