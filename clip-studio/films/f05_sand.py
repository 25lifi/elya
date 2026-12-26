"""Film 5 «من تحت الرمل»: dunes at sunset. A word stands in the sand and is swallowed: «مدفون؟». The ground lifts, breaks, and a phone as tall as a monolith comes out
with sand pouring off it, its site alive. «يبان.» rises in front of it, the sun goes down in one breath, and the screen lights the dunes: elyaweb. 14.6 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
DUR = 14.6; ART = os.path.join(HERE, 'art'); H = 7.4; PW, PT = H * .4777, H * .052; BURY = .42
T_SINK, T_SWELL, T_BREAK, T_UP, T_WORD, T_DUSK, T_NIGHT, T_LOGO = 1.15, 1.75, 2.35, 4.75, 7.35, 9.70, 11.55, 11.95
rise = lambda t: -H / 2 - .25 + (H - BURY + .25) * (0 if t < T_BREAK - .1 else .10 * smooth((t - T_BREAK + .1) / .35) + .90 * smoother((t - T_BREAK - .05) / (T_UP - T_BREAK)))      # the middle of the phone; its foot stays in the sand


def ground(x, y):
    """The dunes: long crests, a gentle side and a steep one, low where the camera flies and flat where the phone comes out."""
    def ridge(u, a=.72): f = u - np.floor(u); return np.where(f < a, .5 - .5 * np.cos(np.pi * f / a), .5 + .5 * np.cos(np.pi * (f - a) / (1 - a)))
    wx = x + 3.2 * np.sin(y * .11 + 1.0) + 1.4 * np.sin(y * .27); wy = y + 3.0 * np.sin(x * .09) + 1.2 * np.sin(x * .23 + 2)
    big = 5.2 * ridge(wy / 27 + .05 * wx / 9 + .30) * (.55 + .45 * np.sin(wx * .07 + .8)); mid = 1.5 * ridge(wy / 8.5 + wx / 31 + .1); d = np.hypot(np.maximum(0, np.abs(x) - 1.5), np.maximum(0, np.maximum(y - 1.0, -38 - y))); m = np.clip((d - 2.5) / 15, 0, 1); m = m * m * (3 - 2 * m)
    return big * m + mid * (.10 + .9 * m) * np.clip((np.hypot(x, y) - 3) / 7, 0, 1) + .05 * np.sin(x * .9 + y * .5) * np.sin(y * .8 - x * .3)


def sand_mat():
    m = mat('sand', '#dba878', rough=.92, spec=.15, sheen=.25); nt = NT(m.node_tree); I = bsdf(m).inputs; o = nt.n('TexCoord').outputs['Object']; warp = nt.n('TexNoise', Vector=o, Scale=.35, Detail=2.0).outputs['Color']
    v = nt.n('VectorMath', _operation='MULTIPLY_ADD'); nt.link(warp, v.inputs[0]); v.inputs[1].default_value = (1.6, 2.6, 0); nt.link(o, v.inputs[2]); w = nt.n('TexWave', Vector=v.outputs[0], Scale=1.05, Distortion=1.6, Detail=1.5, Detail__Scale=1.4); w.wave_type = 'BANDS'; w.bands_direction = 'Y'; w.wave_profile = 'SIN'
    fine = nt.n('TexNoise', Vector=o, Scale=46.0, Detail=3.0).outputs[0]; b1 = nt.n('Bump', Height=w.outputs[1], Strength=.55, Distance=.055); b2 = nt.n('Bump', Height=fine, Strength=.35, Distance=.012); nt.link(b1.outputs[0], b2.inputs['Normal']); nt.link(b2.outputs[0], I['Normal'])
    big = nt.n('TexNoise', Vector=o, Scale=.5, Detail=3.0).outputs[0]; k = nt.math('ADD', nt.math('MULTIPLY', w.outputs[1], .35), nt.math('MULTIPLY', big, .65)); nt.link(nt.mix(k, lin('#c99468'), lin('#ebc49a')), I['Base Color']); return m


def heavens(k, sun):
    """One sky that goes from sunset to night (k per frame), the sun's disc and glow at `sun` (a direction per frame), stars when it is dark."""
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = NT(w.node_tree); bg = nt.nt.nodes['Background']; d = nt.n('TexCoord').outputs['Generated']; z = nt.n('SeparateXYZ', Vector=d).outputs[2]; u = nt.math('DIVIDE', nt.math('ADD', z, .05), .85, clamp=True)
    day = nt.ramp(u, [(0, lin('#f2a765')), (.09, lin('#f5a568')), (.22, lin('#e08a78')), (.42, lin('#9a6d92')), (.75, lin('#4b4a80')), (1, lin('#2b2f63'))], 'EASE'); nig = nt.ramp(u, [(0, lin('#4a2a52')), (.10, lin('#33204e')), (.35, lin('#161236')), (1, lin('#07071a'))], 'EASE'); mk = nt.n('Value'); bake_sock(w, mk.outputs[0], k)
    dt = nt.n('VectorMath', _operation='DOT_PRODUCT'); nt.link(d, dt.inputs[0]); bake_sock(w, dt.inputs[1], sun); q = nt.math('MAXIMUM', dt.outputs['Value'], 0.0); above = nt.math('MULTIPLY', nt.math('ADD', nt.math('MULTIPLY', z, 60.0), .6), 1.0, clamp=True)
    gl = nt.math('ADD', nt.math('MULTIPLY', nt.math('GREATER_THAN', q, .99955), 14.0), nt.math('ADD', nt.math('MULTIPLY', nt.math('POWER', q, 420.0), 2.2), nt.math('MULTIPLY', nt.math('POWER', q, 14.0), .55))); gl = nt.math('MULTIPLY', nt.math('MULTIPLY', gl, above), nt.math('SUBTRACT', 1.0, mk.outputs[0]))
    e = nt.n('VectorMath', _operation='SCALE'); e.inputs[0].default_value = lin('#ffb35e')[:3]; nt.link(gl, e.inputs['Scale']); vo = nt.n('TexVoronoi', Vector=d, Scale=85.0); st = nt.math('MULTIPLY', nt.math('LESS_THAN', vo.outputs['Distance'], .035), nt.math('MULTIPLY', nt.math('POWER', nt.n('SeparateXYZ', Vector=vo.outputs['Color']).outputs[0], 3.0), 3.0)); st = nt.math('MULTIPLY', st, nt.math('MULTIPLY', mk.outputs[0], above))
    base = nt.mix(mk.outputs[0], day, nig); a = nt.n('VectorMath', _operation='ADD'); nt.link(base, a.inputs[0]); nt.link(e.outputs[0], a.inputs[1]); s = nt.n('CombineXYZ', X=st, Y=st, Z=st).outputs[0]; b = nt.n('VectorMath', _operation='ADD'); nt.link(a.outputs[0], b.inputs[0]); nt.link(s, b.inputs[1]); nt.link(b.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .85


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]; fl = lambda f: np.array([f(t) for t in T]); rng = np.random.default_rng(5)
    dusk = lambda t: smoother((t - T_DUSK) / (T_NIGHT - T_DUSK)); az = rad(103); sd = [Vector((math.cos(az), math.sin(az), math.tan(rad(lerp(13.5, -4.5, dusk(t)))))).normalized() for t in T]; heavens(fl(dusk), np.array([list(v) for v in sd]))
    s = D.lights.new('sun', 'SUN'); s.angle = rad(1.2); so = D.objects.new('sun', s); bpy.context.collection.objects.link(so); bake_mats(so, [Matrix.LocRotScale(v * 60, v.to_track_quat('Z', 'Y'), None) for v in sd]); bake(s, 'energy', fl(lambda t: 7.0 * (1 - smooth(dusk(t) * 1.35)))); s.color = lin('#ffb672')[:3]
    area('fill', (6, -26, 14), (16, 10), 3400, (0, 0, 2), '#ffdcc8', glossy=False); lf = D.objects['fill'].data; bake(lf, 'energy', fl(lambda t: lerp(3400, 260, dusk(t))))

    # ── the sand: fine near the phone, coarse far away; it swells, breaks, and settles in a rim round the phone's foot
    ax = lambda n, a, b, k: np.sign(np.linspace(a, b, n)) * (np.abs(np.linspace(a, b, n)) ** k); xs = ax(420, -1, 1, 2.6) * 95 + np.linspace(-1, 1, 420) * 7; ys = np.concatenate([np.linspace(-60, -9, 170, endpoint=False), np.linspace(-9, 5, 240, endpoint=False), 5 + (np.linspace(0, 1, 150) ** 2.4) * 190]); X, Y = np.meshgrid(xs, ys); Z = ground(X, Y); nx, ny = len(xs), len(ys)
    me = D.meshes.new('sand'); i = np.arange(nx * ny).reshape(ny, nx); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); me.vertices.add(nx * ny); me.vertices.foreach_set('co', np.stack([X, Y, Z], -1).ravel()); me.loops.add(len(q) * 4); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, len(q) * 4, 4, dtype=np.int32)); me.update(); sm = sand_mat(); sand = add('sand', me, [sm], smooth_=True)
    fd = np.hypot(np.maximum(0, np.abs(X) - PW / 2), np.maximum(0, np.abs(Y) - PT / 2)); lump = .82 + .18 * np.sin(X * 3.1 + 1) * np.sin(Y * 2.7) + .10 * np.sin(X * 6.3) * np.sin(Y * 5.9 + 2); mound = 1.15 * np.exp(-(X / 2.5) ** 2 - (Y / 1.45) ** 2) * lump; rim = .62 * np.exp(-((fd - .55) / .62) ** 2) * lump - .25 * np.exp(-(fd / .22) ** 2)
    sand.shape_key_add(name='base')
    for n, dz, val in (('mound', mound, fl(lambda t: smooth((t - T_SWELL) / (T_BREAK - T_SWELL + .1)) * (1 - smooth((t - T_BREAK) / .8)) + (.025 * math.sin(t * 95) if T_SWELL - .5 < t < T_BREAK else 0))), ('rim', rim, fl(lambda t: smoother((t - T_BREAK) / 1.6)))):
        k = sand.shape_key_add(name=n); k.data.foreach_set('co', np.stack([X, Y, Z + dz], -1).ravel().astype(np.float32)); k.slider_min = -1; bake(me.shape_keys, f'key_blocks["{n}"].value', val)

    # ── the phone
    off = track([[0, 0], [5.6, 0], [6.6, .22, 'expo'], [8.0, .22], [9.2, .46, 'expo'], [DUR, .46]], DUR, .03)[:, 0]; ph = phone('ph', H, os.path.join(ART, 'ph', 'travel.png'), off, frame='#a08a6c'); tilt = fl(lambda t: rad(5.5 * (1 - smooth((t - T_BREAK) / 2.6)))); turn = fl(lambda t: rad(-13 * (1 - smoother((t - T_BREAK) / 3.4))))
    bake_mats(ph, [Matrix.LocRotScale(Vector((0, 0, rise(t))), Euler((0, tilt[f], turn[f])), None) for f, t in enumerate(T)]); pg = D.materials['ph-page']; swap_mat(pg, os.path.join(ART, 'end-night.png'), fl(lambda t: smooth((t - T_LOGO) / .28))); bake_sock(pg, bsdf(pg).inputs['Emission Strength'], fl(lambda t: 1.0 * smooth((t - T_BREAK - .1) / .4) * (1 + .15 * dusk(t))))
    sp = area('spill', (0, -PT / 2 - .25, 3.6), (3.0, 6.0), 1, (0, -30, 1.0), '#ffd9b0', glossy=False); bake(sp.data, 'energy', fl(lambda t: 520 * dusk(t) * (1 - .45 * smooth((t - T_LOGO) / .3))))
    for sg, c in ((-1, '#b9a2ff'), (1, '#ffcf96')): e_ = area(f'edge{sg}', (sg * 5.2, 2.2, 5.2), (1.2, 7), 1, (0, 0, 3.6), c); bake(e_.data, 'energy', fl(lambda t: 60 + 640 * dusk(t)))
    lk = area('leak', (0, -.4, .7), (3.0, .5), 1, (0, -3, .4), '#ffe0b0', glossy=False); bake(lk.data, 'energy', fl(lambda t: 260 * smooth((t - T_SWELL - .3) / .3) * math.exp(-max(0, t - T_BREAK - .5) * 2.2)))

    # ── sand in the air: the burst, the curtain off the top edge, the streams down the glass
    gm = mat('grain', '#e6b98a', rough=.9); P, V, T0, RR, LF = [], [], [], [], []
    def put(p, v, t, r, l): P.append(p); V.append(v); T0.append(t); RR.append(r); LF.append(l)
    n = 15000; a = rng.uniform(0, 2 * math.pi, n); r0 = np.sqrt(rng.uniform(0, 1, n)); ex, ey = np.cos(a) * r0, np.sin(a) * r0; up = rng.gamma(2.2, 1.25, n); put(np.stack([ex * 1.8, ey * .55, .75 - .3 * r0], 1), np.stack([ex * rng.uniform(.4, 2.6, n), ey * rng.uniform(.8, 3.4, n), up], 1), T_BREAK - .06 + rng.exponential(.07, n), rng.uniform(.010, .030, n), rng.uniform(1.5, 2.4, n))
    n = 52000; t = T_BREAK + .10 + rng.beta(1.25, 1.9, n) * (T_UP + 1.6 - T_BREAK); zt = np.array([rise(q_) for q_ in t]) + H / 2; ok = zt > .3; side = np.where(rng.uniform(size=n) < .68, -1, 1); xx = np.clip(rng.normal(0, .55, n), -1, 1) * .5 + rng.choice([-.62, -.2, .05, .34, .7], n) * .62; xx = np.clip(xx, -.98, .98) * PW / 2 * .96; f_ = np.array([(rise(q_ + .02) - rise(q_ - .02)) / .04 for q_ in t]); put(np.stack([xx, side * (PT / 2 + .015), zt - rng.uniform(0, .12, n)], 1)[ok], np.stack([rng.normal(0, .10, n), side * rng.gamma(2.0, .16, n), f_ * .55 + rng.normal(0, .12, n)], 1)[ok], t[ok], rng.uniform(.006, .016, n)[ok], np.sqrt(2 * np.maximum(zt, .3) / 6.5)[ok] + .25)
    n = 9000; t = T_BREAK + .3 + rng.uniform(0, 3.4, n); zt = np.array([rise(q_) for q_ in t]) + H / 2; sd_ = np.where(rng.uniform(size=n) < .5, -1, 1); ok = zt > .5; put(np.stack([sd_ * (PW / 2 + .02), rng.uniform(-PT / 2, PT / 2, n), np.maximum(.2, zt - .5 - rng.exponential(.3, n))], 1)[ok], np.stack([sd_ * rng.gamma(2, .15, n), rng.normal(0, .15, n), rng.normal(.3, .2, n)], 1)[ok], t[ok], rng.uniform(.008, .022, n)[ok], np.full(ok.sum(), 1.6))
    grains('pour', np.concatenate(P), np.concatenate(V), np.concatenate(T0), gm, np.concatenate(RR), 6.5, np.concatenate(LF), floor=.02)
    n = 5000; grains('drift', np.stack([rng.uniform(-9, 9, n), rng.uniform(-24, 3, n), rng.uniform(.02, .9, n) ** 1.7], 1), np.stack([rng.uniform(1.6, 3.2, n), rng.uniform(-.5, .2, n), rng.uniform(-.02, .12, n)], 1), rng.uniform(-3, DUR, n), gm, rng.uniform(.004, .010, n), 0.0, 3.5)

    # ── the words
    stone = mat('stone', '#2a1530', rough=.28, coat=.8, coat_rough=.06); br = gold('gold', .2); ivo = mat('ivory', '#fff6e6', rough=.35, coat=.4, emit='#fff0d8', emit_power=.12)
    r1, w1 = word('w1', 'مدفون؟', 1.7, .36, .03, [ivo, stone], 800, fit=3.85); LN = 74; RL = Matrix.Rotation(rad(-LN), 3, 'X'); zb = min(o.location.z - max(abs(v.co.y) for v in o.data.vertices) for o in w1); z0 = -zb * math.cos(rad(LN)) + .18 * math.sin(rad(LN)) - .10; r1.location = (0, -5.5, z0)      # the word lies on the sand, dark and whole, and then the sand takes it
    for n_, o in enumerate(sorted(w1, key=lambda o: -o.location.x)):
        c = o.location.copy(); t1 = T_SINK + .07 * ((n_ * 5) % 7); lean = ((n_ * 37) % 11 - 5) * 1.6; dp = 2.9 + .1 * (n_ % 3)
        bake_mats(o, [Matrix.LocRotScale(RL @ c - Vector((0, 0, 1.7 * smooth(max(0, t - t1) / 1.0) ** 1.25 + .02 * t)), (Matrix.Rotation(rad(12 * smooth((t - t1) / .9)), 3, 'X') @ RL @ Matrix.Rotation(rad(90), 3, 'X')).to_quaternion() @ Quaternion((0, 0, 1), rad(lean * (.12 + 1.3 * smooth((t - t1) / .9)))), None) for t in T])
    r2, w2 = word('w2', 'يبان.', 1.6, .55, .03, [br], 800, fit=3.7); r2.location = (0, -3.3, .16)
    for n_, o in enumerate(sorted(w2, key=lambda o: -o.location.x)):
        c = o.location.copy(); t1 = T_WORD + .075 * n_; t2 = T_DUSK + .55 + .05 * n_; bake_mats(o, [Matrix.LocRotScale(c - Vector((0, 0, 3.0 * (1 - spring((t - t1) / .95, 1.25, 5.2)) if t > t1 else 3.0)) - Vector((0, 0, 3.2 * smooth((t - t2) / .9) ** 1.3)), Euler((rad(90), 0, 0)).to_quaternion() @ Quaternion((0, 0, 1), rad((((n_ * 5) % 7) - 3) * 4 * (1 - out3((t - t1) / .9)) if t > t1 else 0)), None) for t in T])
    n = 9000; w_ = rng.integers(0, 5, n); xw = rng.uniform(-1.9, 1.9, n); tw = T_WORD + .06 * (1.9 - xw) / 3.8 * 5 + rng.exponential(.07, n) + .05; grains('spray', np.stack([xw, -3.3 + rng.uniform(-.35, .35, n), np.full(n, .05)], 1), np.stack([rng.normal(0, .5, n), rng.normal(-.35, .55, n), rng.gamma(2.2, .85, n)], 1), tw, gm, rng.uniform(.008, .022, n), 6.5, 1.5, floor=.02)

    # ── the camera: a low flight over the sand, a shudder, up the glass from below, round, and back for the night
    camera([[0, 1.0, -10.9, 6.9, .1, -5.0, .2, 34], [1.15, .3, -10.3, 5.7, 0, -5.05, .2, 34, 'lin'], [2.05, -.7, -11.4, 1.35, 0, -2.0, .95, 34, 'io'], [2.40, -1.0, -11.0, 1.0, 0, -1.5, .95, 34, 'lin'], [2.75, -1.6, -10.6, .85, 0, -.6, 1.5, 32, 'lin'], [4.10, -3.1, -9.2, .70, 0, 0, 3.7, 27, 'lin'], [5.10, -2.7, -9.6, .95, 0, 0, 4.0, 28, 'lin'],
            [6.80, 2.9, -13.6, 3.0, 0, 0, 3.55, 40, 'io'], [7.6, 1.6, -14.4, 2.2, 0, 0, 3.25, 40, 'lin'], [9.60, -1.5, -15.0, 2.0, 0, 0, 3.25, 40, 'lin'], [11.6, -1.7, -15.6, 2.9, 0, 0, 3.6, 42, 'io'], [DUR, 0, -11.8, 3.6, 0, 0, 3.80, 44, 'out']], DUR, .12,
           fstop=[[0, 1.6], [2, 1.6], [3.2, 2.2], [DUR, 2.2]], focus=[[0, 0, -5.1, .4], [1.5, 0, -5.1, .4], [2.6, 0, -.3, 1], [DUR, 0, -.3, 3.5]], shake=[[T_SWELL, .0018], [T_SWELL + .3, .0025], [T_BREAK, .012], [T_BREAK + .35, .004], [T_UP - .15, .005], [T_WORD + .25, .003]])


if __name__ == '__main__': run(build, DUR)
