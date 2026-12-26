"""«نفس العطر»: one bottle, one camera, seven places. The bottle and the camera never move by a pixel; only what is around them changes.
  .venv3d/bin/python films/m05_set.py --place dune --out DIR [--width 540] [--samples 64] [--only key]   (--only: one light of the place, for lights that travel)
  --place mask: the bottle alone, white on black (what stands in front of the big words)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
PLACE = arg('--place', 'lux'); ONLY = arg('--only')
random.seed(7); np.random.seed(7)


def glass(name, tint='#ffffff', ior=1.5, rough=0.0, absorb=None, dens=1.0, shadow='#d8d2cc'):
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); nt.nt.nodes.clear(); g = nt.n('BsdfGlass', Color=lin(tint), Roughness=rough, IOR=ior); tr = nt.n('BsdfTransparent', Color=lin(shadow)); lp = nt.n('LightPath'); mx = nt.n('MixShader', Fac=lp.outputs['Is Shadow Ray']); nt.link(g.outputs[0], mx.inputs[1]); nt.link(tr.outputs[0], mx.inputs[2])
    out = nt.n('OutputMaterial'); nt.link(mx.outputs[0], out.inputs['Surface'])
    if absorb: v = nt.n('VolumeAbsorption', Color=lin(absorb), Density=dens); nt.link(v.outputs[0], out.inputs['Volume'])
    return m


VIEW = dict(cheap=('AgX', .7), lux=('AgX', .5), dune=('AgX', .25), rose=('Khronos PBR Neutral', -.1), water=('AgX', .35), pop=('Khronos PBR Neutral', -.25), oud=('AgX', .6), mask=('Standard', 0))
GLOW = dict(cheap=(.55, '#e8b070'), lux=(2.2, '#ff9a30'), dune=(2.4, '#ffa63c'), rose=(1.7, '#ffb488'), water=(2.6, '#ffc266'), pop=(1.9, '#ffb02e'), oud=(2.0, '#ff6a1c'), mask=(0, '#000000'))
W, DP, H, BASE = 1.56, .74, 1.92, .27                                                             # body width, depth, height, the thick foot of the glass
def bottle():
    r = empty('bottle'); r.rotation_euler = (0, 0, rad(-17)); g = glass('g')
    rbox('body', (W, DP, H), .085, 8, g, (0, 0, H / 2), r)
    top = H - .13; lv = H - .34
    rbox('liquid', (W - .26, DP - .24, lv - BASE), .05, 5, glass('liq', tint='#f6cb86', ior=.94, absorb='#f2b050', dens=.62, shadow='#e6a55c'), (0, 0, (lv + BASE) / 2), r)
    rbox('gap', (W - .26, DP - .24, top - lv - .004), .035, 5, glass('gap', ior=1 / 1.5), (0, 0, (top + lv) / 2 + .002), r)
    # the photographer's trick: a small lit card right behind the liquid, seen only through it
    gl, gc = GLOW.get(PLACE, (1.0, '#ffb14e')); gl = 0 if ONLY and ONLY != 'base' else gl; me = D.meshes.new('card'); a, b = (W - .34) / 2, (lv - BASE) / 2; me.from_pydata([(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b)], [], [(0, 1, 2, 3)]); cm = D.materials.new('card'); cm.use_nodes = True; nt = NT(cm.node_tree); nt.nt.nodes.clear()
    sp = nt.n('SeparateXYZ', Vector=nt.n('TexCoord').outputs['Object']); rr = nt.math('POWER', nt.math('ADD', nt.math('POWER', nt.math('DIVIDE', nt.math('SUBTRACT', sp.outputs[0], .12), a * 1.25), 2), nt.math('POWER', nt.math('DIVIDE', nt.math('ADD', sp.outputs[2], .22), b * 1.35), 2)), .5); f = nt.n('MapRange', Value=rr, From__Min=0.0, From__Max=1.0, To__Min=1.0, To__Max=.04, _interpolation_type='SMOOTHSTEP').outputs[0]
    nt.link(nt.n('Emission', Color=lin(gc), Strength=nt.math('MULTIPLY', f, gl)).outputs[0], nt.n('OutputMaterial').inputs[0]); cm.cycles.emission_sampling = 'NONE'; co = add('card', me, [cm], r); co.location = (0, DP / 2 - .10, (lv + BASE) / 2); co.visible_camera = co.visible_diffuse = co.visible_glossy = co.visible_shadow = False
    gd = mat('gd', '#e8b866', rough=.16, metal=1, grain=[7, .04]); lb = mat('lb', '#f0cb84', rough=.22, metal=1, emit='#ffcf7a', emit_power=0 if ONLY and ONLY != 'base' else .8); dk = mat('dk', '#08070a', rough=.09, coat=1, coat_rough=.02)
    cyl('ring', .275, .07, gd, (0, 0, H + .03), bevel=.016, parent=r, seg_=128); cyl('neck', .215, .12, gd, (0, 0, H + .11), bevel=.01, parent=r, seg_=128)
    n = 48; loops = [[(.40 * (1 - .045 * (.5 - .5 * math.cos(k / 6 * 2 * math.pi)) ** 1.6) * math.cos(2 * math.pi * (i + k / 6) / n), .40 * (1 - .045 * (.5 - .5 * math.cos(k / 6 * 2 * math.pi)) ** 1.6) * math.sin(2 * math.pi * (i + k / 6) / n)) for i in range(n) for k in range(6)]]   # a fluted cap
    c = add('cap', curve_mesh('cap', loops, .62, .014), [dk], r); c.location = (0, 0, H + .17 + .31); shade(c, 40)
    cyl('capband', .408, .055, gd, (0, 0, H + .20), bevel=.012, parent=r, seg_=128); cyl('captop', .345, .02, gd, (0, 0, H + .795), bevel=.006, parent=r, seg_=128)
    # the name in gold on the front of the glass
    wr, _ = word('name', 'أثر', .58, .012, .003, [lb], wght=700, parent=r, font=arg('--font', os.path.join(HERE, 'm05/amiri.ttf'))); wr.location = (0, -DP / 2 - .004, .80)
    for z in (.66,): rbox('line', (.34, .006, .007), 0, 1, lb, (0, -DP / 2 - .004, z), r)
    return r


def soft(name, loc, size, power, look=(0, 0, 1.2), color='#ffffff', **k):
    if ONLY and ONLY not in (name, 'base'): return
    return area(name, loc, size, power, look, color, **k)
def strip(name, loc, size, s, look=(0, 0, 1.2), color='#ffffff', **k):
    if ONLY and ONLY != name: return
    return panel(name, loc, size, s, look, color, **k)


def drape(name, m, w=16, y0=-7, y1=9, n=220, amp=.10, lift=6.5, seed=3, flat=1.5):
    """Cloth that lies under the bottle and climbs up behind it, in long soft folds; flat where the bottle stands."""
    r = np.random.default_rng(seed); u = np.linspace(-w / 2, w / 2, n); s = np.linspace(0, 1, n); U, V = np.meshgrid(u, s); Y = np.where(V < .55, y0 + (3.2 - y0) * V / .55, 3.2 + 1.9 * np.sin((V - .55) / .45 * math.pi / 2)); Z = np.where(V < .55, 0, lift * (1 - np.cos((V - .55) / .45 * math.pi / 2)) * 1.25)
    h = sum(a * np.sin(U * fx + Y * fy + 1.4 * np.sin(Y * .5 + p) + p) for a, fx, fy, p in [(1, 1.1, .35, .4), (.6, 2.3, -.5, 1.9), (.35, 4.1, .7, 3.1), (.2, 6.3, -1.2, .2)]); h = np.abs(h) ** .8 * np.sign(h)
    k = np.clip((np.hypot(U, Y * 1.3) - flat * .62) / flat, 0, 1); k = k * k * (3 - 2 * k); d = h * amp * k; Y2 = Y - d * (V > .55) * 1.5; Z2 = Z + d * (V <= .55) + np.abs(d) * .2 - .004
    vs = np.stack([U, Y2, Z2], -1).reshape(-1, 3); q = np.arange(n * n).reshape(n, n); f = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); me = D.meshes.new(name); me.from_pydata(vs.tolist(), [], f.tolist()); return add(name, me, [m], smooth_=True)


def ground(name, m, fn, w=26, y0=-8, y1=30, n=420):
    x = np.linspace(-w / 2, w / 2, n); y = y0 + (y1 - y0) * np.linspace(0, 1, n) ** 1.5; X, Y = np.meshgrid(x, y); Z = fn(X, Y); vs = np.stack([X, Y, Z], -1).reshape(-1, 3); q = np.arange(n * n).reshape(n, n); f = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4)
    me = D.meshes.new(name); me.from_pydata(vs.tolist(), [], f.tolist()); return add(name, me, [m], smooth_=True)
def flatten(X, Y, r0=1.0, r1=2.6): k = np.clip((np.hypot(X, Y) - r0) / (r1 - r0), 0, 1); return k * k * (3 - 2 * k)


def petal(m, s):
    n = 20; vs = []; fs = []
    for i in range(n):
        for j in range(n): a, b = i / (n - 1), j / (n - 1) * 2 - 1; wd = math.sin(math.pi * min(1, a * .92 + .05)) ** .55 * (.55 + .35 * a); vs.append((b * wd * s, a * 1.5 * s, (.30 * b * b * (1 - .3 * a) + .30 * (a - .5) ** 2 + .015 * math.sin(6 * b + 4 * a)) * s))
    for i in range(n - 1):
        for j in range(n - 1): q = i * n + j; fs.append((q, q + 1, q + n + 1, q + n))
    me = D.meshes.new('petal'); me.from_pydata(vs, [], fs); return add('petal', me, [m], smooth_=True)


# ── the places ─────────────────────────────────────────────────────────────────
def cheap():
    """A phone's flash on a plastic table: flat, hard, a little green."""
    world('#dfe4d8', .55); cove(mat('paper', '#e4e6da', rough=.6), back_=2.6, r=.5); area('flash', (.9, -8.2, 3.6), (.10, .10), 1500, (0, 0, 1.3), '#f4fff0')
def lux():
    world('#000000', 0); rbox('slab', (3.7, 2.5, .30), .03, 3, mat('mb', '#050406', rough=.07, coat=1, bump=[1.2, .02]), (0, .1, -.15)); rbox('edge', (3.72, 2.52, .022), .008, 2, mat('eg', '#e8b866', rough=.2, metal=1), (0, .1, -.17))
    ground('floor', mat('fl', '#050406', rough=.13, coat=1), lambda X, Y: X * 0 - .75)
    for i in range(9): a = rad(-80 + 20 * i); strip(f's{i}', (3.7 * math.sin(a), -3.7 * math.cos(a) + .2, 1.6), (.95, 4.2), 5.0, (0, 0, 1.3), '#fff0da', diffuse=True, fall=.85)
    soft('rimL', (-3.4, 2.6, 2.4), (.5, 4), 150, (0, 0, 1.2), '#ffd9a0'); soft('rimR', (3.4, 2.6, 2.4), (.5, 4), 150, (0, 0, 1.2), '#ffd9a0')
def dune():
    m = mat('sand', '#dba36c', rough=.9, bump=[90, .35], spec=.2); rn = np.random.default_rng(2)
    def fn(X, Y): k = flatten(X, Y, .8, 1.9); far = np.clip((Y - 4) / 16, 0, 1); w = .052 * np.sin(5.2 * (Y * .9 + .35 * np.sin(X * .9)) + X * 1.3) ** 1 * (1 - far); return k * (w + .35 * np.sin(X * .45 + 1.1) * np.sin(Y * .35)) + far * (1.7 * np.exp(-((X - 4.5 + .25 * Y) / 5) ** 2) + .8 * np.exp(-((X + 6 - .1 * Y) / 4) ** 2)) - .03
    ground('dunes', m, fn, w=34, y1=34); sky([(-.08, '#ffd9a6'), (.05, '#ffc283'), (.14, '#f2935c'), (.24, '#b5718a'), (.6, '#5d5f95')], sun=(-.135, .97, .085), sun_color='#ffc070', glow=(420, 5.0, 26, .75), power=.62)
    l = D.lights.new('sun', 'SUN'); l.energy = 10.5; l.angle = rad(1.2); l.color = lin('#ffb163')[:3]; o = D.objects.new('sun', l); bpy.context.collection.objects.link(o); o.rotation_euler = Vector((.80, -.52, -.30)).to_track_quat('-Z', 'Y').to_euler(); soft('fill', (3.2, -5.5, 3.4), (3, 3), 130, (0, 0, 1.2), '#ffdcb0'); soft('glow', (-2.4, 3.4, 1.6), (2, 3), 220, (0, 0, 1.0), '#ff9a3d')
def rose():
    world('#f7c3cb', .55); drape('silk', mat('silk', '#eeA3b2'.lower(), rough=.36, sheen=.6, spec=.6), amp=.30, seed=5); p = [mat(f'p{i}', c, rough=.55, sheen=.3) for i, c in enumerate(('#d9385f', '#ef6f8d', '#f59bb0'))]
    for i in range(46):
        a, d = random.uniform(0, 6.28), random.uniform(1.25, 3.6); x, y = d * math.cos(a), d * math.sin(a) * .8 - .1
        if y > 2.6 or (abs(x) < .75 and y < -.2 and y > -2.2 and random.random() < .8): continue
        q = petal(random.choice(p), random.uniform(.20, .36)); q.location = (x, y, .06 + random.random() * .08); q.rotation_euler = (random.uniform(-.35, .35), random.uniform(-.4, .4), random.uniform(0, 6.28))
    soft('key', (-3.6, -2.6, 5.2), (3.2, 3.2), 420, (0, 0, .8), '#fff1ec'); soft('side', (3.4, -.6, 2.4), (.8, 3.6), 120, (0, 0, 1.2), '#ffe2e2'); soft('back', (.6, 2.9, 3.4), (3, 2), 180, (0, 0, 1.2), '#ffd0c8')
def water():
    world('#8fd3e6', .75, cam='#5fb9d6'); m = glass('wt', '#e9fbff', ior=1.33, shadow='#d4f2fa')
    rp = [(-1.8, 1.3, .9), (2.2, -.5, .7), (0, 0, 1.4)]
    def fn(X, Y): r = np.hypot(X, Y); z = .030 * np.sin(r * 9.5) * np.exp(-r * .42); z = z + .016 * np.sin(np.hypot(X + 2.4, Y - 1.7) * 11) + .012 * np.sin(np.hypot(X - 3, Y + 1) * 13) + .010 * np.sin(X * 3.1 + Y * 2.3); return z + .10
    ground('water', m, fn, w=22, y1=18, n=640); ground('bed', mat('bed', '#2fa3c4', rough=.55, bump=[2.2, .3]), lambda X, Y: X * 0 - .30, w=60, y1=44, n=8)
    ic = glass('ice', '#f2fdff', ior=1.31, rough=.02, shadow='#e0f7ff')
    for x, y, s, a in [(-1.28, .25, .62, 20), (-1.05, -.72, .44, 55), (1.30, -.35, .56, 38), (1.55, .62, .70, 12), (-1.9, .95, .72, 70), (.98, -1.0, .30, 15)]: b = rbox('ice', (s, s, s * .92), .07 * s, 4, ic, (x, y, s * .36), None); b.rotation_euler = (rad(random.uniform(-9, 9)), rad(random.uniform(-9, 9)), rad(a)); 
    l = D.lights.new('sun', 'SUN'); l.energy = 4.2; l.angle = rad(1.5); l.color = lin('#fffbe8')[:3]; o = D.objects.new('sun', l); bpy.context.collection.objects.link(o); o.rotation_euler = Vector((.55, .75, -.80)).to_track_quat('-Z', 'Y').to_euler(); soft('back', (0, 4.6, 2.9), (6, 3.4), 520, (0, 0, .8), '#eafcff'); soft('side', (-3.6, -1, 2.4), (.7, 3.8), 110, (0, 0, 1.2), '#ffffff')
def pop():
    world('#ff7a3a', .35); c = mat('or', '#ff4a14', rough=.55); cyl('step', 1.55, .30, mat('yl', '#ffc21a', rough=.45), (0, .15, -.15), bevel=.02, seg_=160)
    cy = cyl('disc', 1.75, .12, mat('pk', '#ff8fb4', rough=.5), (.55, 2.6, 2.35), (90, 0, 0), bevel=.02, seg_=160); cove(c, back_=3.2, r=1.2, z=-.30)
    l = D.lights.new('sun', 'SUN'); l.energy = 5.6; l.angle = rad(.35); l.color = lin('#fff3dc')[:3]; o = D.objects.new('sun', l); bpy.context.collection.objects.link(o); o.rotation_euler = Vector((.74, .62, -.78)).to_track_quat('-Z', 'Y').to_euler(); soft('side', (-3.4, -1.2, 2.4), (.6, 3.8), 90, (0, 0, 1.2)); soft('back', (1.2, 2.9, 1.2), (2.2, 2.4), 120, (0, 0, 1), '#ffd070')
def oud():
    world('#170404', .5); b = cove(mat('bk', '#2a0b06', rough=.9), back_=7, r=2.5, z=-.35); soft('wall', (0, 5.2, .2), (5, .6), 260, (0, 7, 3.2), '#ff5a1e'); rk = mat('coal', '#0c0a0a', rough=.62, bump=[5, .7], spec=.5); 
    ground('ash', mat('ash', '#120b0a', rough=.75, bump=[9, .6]), lambda X, Y: flatten(X, Y, .9, 2.2) * (.10 * np.sin(X * 2.1 + 1) * np.sin(Y * 1.7) + .05 * np.sin(X * 5.3 + Y * 4.1)) - .01)
    wd = tex_mat('wood', 'black_walnut_veneer_02', scale=1.3, tint='#a5673f', bump=.8, rough=.6)
    for i in range(34):
        a = random.uniform(0, 6.28); d = random.uniform(1.18, 3.2); x, y = d * math.cos(a), d * math.sin(a) * .85 + .1; s = random.uniform(.20, .55)
        if abs(x) < .7 and y < -.3 and y > -2.3: continue
        if i % 2: bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=s * .55); [setattr(v, 'co', v.co * (1 + .34 * math.sin(v.co.x * 9 / s + i) * math.sin(v.co.y * 7 / s + 2 * i) + random.uniform(-.05, .05))) for v in bm.verts]; me = D.meshes.new('rk'); bm.to_mesh(me); bm.free(); o = add('rk', me, [rk]); shade(o, 28); o.location = (x, y, s * .22)
        else: o = rbox('chip', (s * 1.9, s * .42, s * .30), .02, 2, wd, (x, y, s * .16)); 
        o.rotation_euler = (random.uniform(-.4, .4), random.uniform(-.3, .3), random.uniform(0, 6.28))
    soft('ember', (0, 3.2, .7), (4.6, 1.1), 420, (0, 0, .9), '#ff4a12'); soft('back', (1.4, 3.6, 3.6), (1.8, 2.4), 190, (0, 0, 1.4), '#ff8a3c'); soft('side', (-3.3, -1.0, 2.6), (.5, 3.8), 95, (0, 0, 1.2), '#ffcf9e'); soft('low', (2.8, -2.2, 1.0), (.4, 2.6), 40, (0, 0, 1.0), '#ff7a3a')
def mask():
    world('#000000', 0, cam='#000000')


def build():
    bottle(); globals()[PLACE.split('-')[0]]()
    if PLACE == 'mask':
        w = D.materials.new('w'); w.use_nodes = True; nt = NT(w.node_tree); nt.nt.nodes.clear(); nt.link(nt.n('Emission', Color=(1, 1, 1, 1), Strength=1.0).outputs[0], nt.n('OutputMaterial').inputs[0])
        for o in D.objects:
            if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(w)
    camera([[0, 0, -9.6, 2.15, 0, 0, 1.62, 58]], 1 / 60, blur=0)


if __name__ == '__main__': run(build, 1 / 60, samples=int(arg('--samples', 96)), look=VIEW.get(PLACE, ('AgX', 0))[0], contrast='Medium High Contrast', exposure=float(arg('--ev', VIEW.get(PLACE, ('', .2))[1])), bounces=12, noise=.02, quality='HIGH')
