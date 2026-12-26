"""The photoreal toolbox (g-films): scanned things and photographed places (films/ph, Poly Haven CC0), true surfaces, a hand-held camera, dust.
Built on lib.py; everything is still one script per film."""
from lib import *
PH = os.path.join(HERE, 'ph')


# ── noise on arrays ───────────────────────────────────────────────────────────
def _h(ix, iy, s): n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def vnoise(x, y, s=0):
    x, y = np.asarray(x, float), np.asarray(y, float); ix, iy = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - ix, y - iy; u, v = fx ** 3 * (fx * (6 * fx - 15) + 10), fy ** 3 * (fy * (6 * fy - 15) + 10)
    return (_h(ix, iy, s) * (1 - u) + _h(ix + 1, iy, s) * u) * (1 - v) + (_h(ix, iy + 1, s) * (1 - u) + _h(ix + 1, iy + 1, s) * u) * v
def fbm(x, y, o=5, s=0, gain=.5):
    a, r, w = 1.0, 0, 0
    for i in range(o): c, d = math.cos(.6 * i), math.sin(.6 * i); r = r + a * vnoise((x * c - y * d) * 2 ** i, (x * d + y * c) * 2 ** i, s + i * 17); w += a; a *= gain
    return r / w                      # 0..1, mean about .5
def ridge(x, y, o=4, s=0): return 1 - np.abs(2 * fbm(x, y, o, s) - 1) * 2
def sstep(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


# ── scanned things ────────────────────────────────────────────────────────────
def scan(name, height=None, m=None, loc=(0, 0, 0), rot=0, parent=None, width=None, only=None):
    """A Poly Haven model as one empty with its meshes: standing on z = 0, centred, scaled to `height` (or `width`), optionally all of one material."""
    before = set(D.objects); f = [x for x in os.listdir(os.path.join(PH, name)) if x.endswith('.gltf')][0]; bpy.ops.import_scene.gltf(filepath=os.path.join(PH, name, f)); new = [o for o in D.objects if o not in before]; ms = [o for o in new if o.type == 'MESH' and (not only or (any(k in o.name for k in only) if only[0][0] != '-' else not any(k[1:] in o.name for k in only)))]
    bpy.context.view_layer.update(); root = empty(name + '-root'); P = np.array([list(o.matrix_world @ Vector(c)) for o in ms for c in o.bound_box]); lo, hi = P.min(0), P.max(0); k = (height / (hi[2] - lo[2])) if height else (width / (hi[0] - lo[0])) if width else 1.0
    fit = Matrix.Scale(k, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    for o in ms:
        mw = fit @ o.matrix_world; o.parent = root; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = mw
        if m: o.data.materials.clear(); o.data.materials.append(m)
    for o in new:
        if o not in ms: D.objects.remove(o, do_unlink=True)
    root.location = loc; root.rotation_euler = (0, 0, rad(rot)); root.parent = parent; root['h'] = float((hi[2] - lo[2]) * k); root['w'] = float((hi[0] - lo[0]) * k); root['d'] = float((hi[1] - lo[1]) * k); return root


def phmap(nt, tex, vec, f, cs, box=True):
    p = next(os.path.join(PH, tex, x) for x in sorted(os.listdir(os.path.join(PH, tex))) if x.startswith(f)); t = image(p, nt, vec, 'REPEAT', cs, 'Linear')
    if box: t.projection = 'BOX'; t.projection_blend = .25
    return t.outputs['Color']


def surf(name, tex, scale=1.0, tint='#ffffff', gamma=1.0, rough_mul=1.0, bump=1.0, dist=.01, coat=0.0, coat_rough=.1, sheen=0.0, spec=.5, turn=(0, 0, 0), uv=False, sat=1.0):
    """A photographed surface (films/ph/<tex>), from all six sides (or on the UV). scale = repeats per unit; the relief comes from its displacement picture."""
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); I = bsdf(m).inputs; tc = nt.n('UVMap').outputs[0] if uv else nt.n('TexCoord').outputs['Object']; v = nt.n('Mapping', Vector=tc, Rotation=[rad(a) for a in turn], Scale=(scale,) * 3).outputs[0]; b = not uv
    c = nt.n('Gamma', Color=phmap(nt, tex, v, 'diffuse', 'sRGB', b), Gamma=gamma).outputs[0]; c = nt.n('HueSaturation', Color=c, Saturation=sat).outputs[0]; x = nt.nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.link(c, x.inputs[6]); x.inputs[7].default_value = lin(tint) if isinstance(tint, str) else tint; nt.link(x.outputs[2], I['Base Color'])
    nt.link(nt.math('MULTIPLY', phmap(nt, tex, v, 'rough', 'Non-Color', b), rough_mul), I['Roughness'])
    if bump: bp = nt.n('Bump', Height=phmap(nt, tex, v, 'displacement', 'Non-Color', b), Strength=bump, Distance=dist); nt.link(bp.outputs[0], I['Normal'])
    I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = coat_rough; I['Sheen Weight'].default_value = sheen; I['Specular IOR Level'].default_value = spec; return m


def place(hdri, power=1.0, turn=0, sun_cap=None, power_track=None, gamma=None, sat=None):
    """A photographed place as the sky (films/ph/<hdri>)."""
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = NT(w.node_tree); bg = nt.nt.nodes['Background']; et = nt.n('TexEnvironment', _image=D.images.load(os.path.join(PH, hdri))); mp = nt.n('Mapping', Vector=nt.n('TexCoord').outputs['Generated'], Rotation=(0, 0, rad(turn))); nt.link(mp.outputs[0], et.inputs[0]); c = et.outputs[0]
    if sun_cap: v = nt.n('VectorMath', _operation='MINIMUM'); nt.link(c, v.inputs[0]); v.inputs[1].default_value = (sun_cap,) * 3; c = v.outputs[0]      # our own sun takes over: the photographed one is dimmed
    if sat is not None: c = nt.n('HueSaturation', Color=c, Saturation=sat).outputs[0]
    if gamma: c = nt.n('Gamma', Color=c, Gamma=gamma).outputs[0]      # deeper evening: the dim parts sink, the lamps stay
    nt.link(c, bg.inputs[0]); bg.inputs[1].default_value = power
    if power_track is not None: bake(w.node_tree, bg.inputs[1].path_from_id('default_value'), power_track)
    return w


def sun(dir_, power=4.0, color='#fff0dc', size=.6):
    l = D.lights.new('sun', 'SUN'); l.energy = power; l.color = lin(color)[:3]; l.angle = rad(size); o = D.objects.new('sun', l); bpy.context.collection.objects.link(o); o.rotation_euler = (-Vector(dir_)).to_track_quat('-Z', 'Y').to_euler(); return o      # dir_: where the sun stands


# ── a camera held by a person ─────────────────────────────────────────────────
def hand(keys, dur, blur=.12, sway=.02, tilt=.35, jolt=None, seed=5, freq=1.0, **k):
    """camera() with a hand under it: slow sway of the body, small fast tremor, jolts [[t, degrees]…] when something happens."""
    cam, a = camera(keys, dur, blur, **k); N = len(a); t = np.arange(N) / FPS; rng = np.random.default_rng(seed)
    def wob(fs, amp): return sum(A * np.sin(2 * math.pi * f * freq * t + p) for f, A, p in zip(fs, amp, rng.uniform(0, 6.28, len(fs))))
    dp = np.stack([wob([.31, .73, 1.6], [1, .45, .12]) * sway for _ in range(3)], 1); da = np.stack([wob([.42, .97, 2.3, 5.1], [1, .5, .16, .05]) * tilt for _ in range(3)], 1); da[:, 2] *= .6
    for j in (jolt or []): u = np.clip(t - j[0], 0, None); e = j[1] * np.exp(-u * 6) * np.clip(u / .04, 0, 1); da[:, 0] += e * np.sin(u * 34); da[:, 1] += .7 * e * np.sin(u * 27 + 1); da[:, 2] += .4 * e * np.sin(u * 23)
    ms = []; g = lambda path, i: cam.animation_data.action.layers[0].strips[0].channelbag(cam.animation_data.action_slot).fcurves.find(path, index=i)
    for f in range(N):
        l = Vector([g('location', i).evaluate(f + 1) for i in range(3)]); q = Quaternion([g('rotation_quaternion', i).evaluate(f + 1) for i in range(4)]); ms.append(Matrix.LocRotScale(l + Vector(dp[f]), q @ Euler([rad(v) for v in da[f]]).to_quaternion(), None))
    bake_mats(cam, ms); return cam, a


# ── dust: lit puffs ───────────────────────────────────────────────────────────
def puff_art(n=6, size=256, light=(-.75, -.35, .55), shade_=(.42, .40, .44), lit=(1.0, .9, .76), seed=1):
    """Small pictures of real-looking dust clouds: a ball of 3D noise, light marched through it. → art/puff-*.png (RGBA)"""
    out = []; S = 72; g = np.linspace(-1, 1, S); X, Y, Z = np.meshgrid(g, g, g, indexing='ij'); L = np.array(light) / np.linalg.norm(light)
    from scipy.ndimage import zoom, gaussian_filter, map_coordinates
    for i in range(n):
        f = os.path.join(HERE, 'art', f'puff-{seed}-{i}.png'); out.append(f)
        if os.path.exists(f): continue
        r = np.random.default_rng(seed * 100 + i); d = np.zeros((S,) * 3); a = 1
        for o in (3, 6, 12, 24): z = zoom(r.random((o + 3,) * 3), S / o, order=3)[8:8 + S, 8:8 + S, 8:8 + S] if False else zoom(r.random((o,) * 3), S / o, order=1)[:S, :S, :S]; d += a * gaussian_filter(z, S / o * .28); a *= .62
        d = (d - d.mean()) / d.std(); R = np.sqrt(X ** 2 + Y ** 2 + Z ** 2); den = np.clip(1.15 - R * 1.55 + d * .33, 0, 1) * 7.0; T = np.zeros_like(den); st = 2.2 / S
        for k in range(1, 15): p = [(X + L[0] * k * .09 + 1) / 2 * (S - 1), (Y + L[1] * k * .09 + 1) / 2 * (S - 1), (Z + L[2] * k * .09 + 1) / 2 * (S - 1)]; T += map_coordinates(den, p, order=1, cval=0) * .09
        lt = np.exp(-T * 1.1); al = 1 - np.exp(-den * st * 1.6); tr = np.ones((S, S)); C = np.zeros((S, S)); A = np.zeros((S, S))
        for y in range(S): C += tr * al[:, y, :] * lt[:, y, :]; A += tr * al[:, y, :]; tr *= 1 - al[:, y, :]
        q = C / np.maximum(A, 1e-4); im = np.zeros((S, S, 4)); 
        for c in range(3): im[..., c] = shade_[c] + (lit[c] - shade_[c]) * q
        im[..., 3] = A * sstep(1.0, .72, np.sqrt(X[:, 0, :] ** 2 + Z[:, 0, :] ** 2)); im = np.stack([zoom(im[..., c], size / S, order=3) for c in range(4)], -1); im = np.clip(np.transpose(im, (1, 0, 2)), 0, 1)      # rows = height, bottom first
        b = D.images.new('puff', size, size, alpha=True); b.pixels.foreach_set(im.astype(np.float32).ravel()); b.filepath_raw = f; b.file_format = 'PNG'; b.save(); D.images.remove(b)
    return out


def puffs(name, items, cam_a, arts, tint='#d8b48c', dens=.8, glow=1.0):
    """items [[t0, life, (x, y, z), (vx, vy, vz), size0, size1, density]…]: every puff turns to the camera, grows, drifts and thins out."""
    mats_ = []
    for i, f in enumerate(arts):
        m = D.materials.new(f'{name}{i}'); m.use_nodes = True; nt = NT(m.node_tree); nt.nt.nodes.clear(); t = image(f, nt, nt.n('UVMap').outputs[0], 'EXTEND'); oi = nt.n('ObjectInfo'); x = nt.nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.link(t.outputs['Color'], x.inputs[6]); x.inputs[7].default_value = lin(tint)
        em = nt.n('Emission', Color=x.outputs[2], Strength=1.0 if hasattr(glow, '__len__') else glow); (bake_sock(m, em.inputs['Strength'], glow) if hasattr(glow, '__len__') else None); tr = nt.n('BsdfTransparent'); mx = nt.n('MixShader', Fac=nt.math('MULTIPLY', nt.math('MULTIPLY', t.outputs['Alpha'], oi.outputs['Alpha']), dens, clamp=True)); nt.link(tr.outputs[0], mx.inputs[1]); nt.link(em.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], nt.n('OutputMaterial').inputs[0]); m.cycles.emission_sampling = 'NONE'; mats_.append(m)
    rng = np.random.default_rng(9); N = len(cam_a); me0 = [None] * len(arts)
    for i, (t0, life, p, v, s0, s1, de) in enumerate(items):
        k = i % len(arts)
        if me0[k] is None: me = D.meshes.new(f'{name}m{k}'); me.from_pydata([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(mats_[k]); me0[k] = me
        o = D.objects.new(f'{name}-{i}', me0[k]); bpy.context.collection.objects.link(o); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; t = np.arange(N) / FPS; u = np.clip((t - t0) / life, 0, 1); dr = 1 - np.exp(-np.clip(t - t0, 0, None) * 1.3); a = np.where((t >= t0) & (t < t0 + life), sstep(0, .10, u) * (1 - sstep(.35, 1, u)) * de, 0)
        P = np.array(p)[None] + np.array(v)[None] * dr[:, None] / 1.3; sz = s0 + (s1 - s0) * (1 - (1 - u) ** 2.2); r0 = rng.uniform(-.25, .25); w = rng.uniform(-.12, .12); fl = rng.choice([1])
        ms = []
        for f in range(N): d = (Vector(cam_a[f, :3]) - Vector(P[f])); q = d.to_track_quat('Z', 'Y'); ms.append(Matrix.LocRotScale(Vector(P[f]), q @ Euler((0, 0, r0 + w * t[f])).to_quaternion(), Vector((sz[f] * fl, sz[f], 1)) if a[f] > .002 else Vector((1e-4,) * 3)))
        bake_mats(o, ms); bake(o, 'color', a, 3)


# ── thread, yarn, embroidery: real curves ─────────────────────────────────────
def threads(name, P, counts, radius, mats, t0=None, c0=None, tint=None):
    """Many threads as one curves object. P (n, 3) all points, counts per thread, radius per point (or number); t0 per thread = the moment it is sewn, c0 = where it starts from; tint per thread 0..1 (attribute 'tint')."""
    cu = D.hair_curves.new(name); cu.add_curves([int(c) for c in counts]); P = np.asarray(P, np.float32); n = len(P); cu.position_data.foreach_set('vector', P.ravel()); r = np.full(n, radius, np.float32) if np.isscalar(radius) else np.asarray(radius, np.float32)
    a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', r); rep = np.repeat(np.arange(len(counts)), counts)
    if t0 is not None: b = cu.attributes.new('t0', 'FLOAT', 'POINT'); b.data.foreach_set('value', np.asarray(t0, np.float32)[rep]); c = cu.attributes.new('c0', 'FLOAT_VECTOR', 'POINT'); c.data.foreach_set('vector', np.asarray(c0, np.float32)[rep].ravel())
    if tint is not None: b = cu.attributes.new('tint', 'FLOAT', 'CURVE'); b.data.foreach_set('value', np.asarray(tint, np.float32))
    o = D.objects.new(name, cu); bpy.context.collection.objects.link(o); [cu.materials.append(m) for m in (mats if isinstance(mats, (list, tuple)) else [mats])]; return o


def polys_of(text=None, w=None, h=None, wght=700, logo_=False, at=(0, 0)):
    """The outlines of words (or of the elyaweb logo) as shapely polygons, scaled to a width or height and centred at a point."""
    import hashlib; from shapely.geometry import Polygon; from shapely.ops import unary_union; from shapely import affinity
    if logo_: G = json.load(open(os.path.join(HERE, 'art/logo.json'))); sh = [[[(x, -y) for x, y in l] for l in [s['pts']] + s.get('holes', [])] for s in G['shapes'] if not s.get('hole')]
    else:
        f = os.path.join(HERE, 'art', 'words', hashlib.sha1(f'{text}|{wght}|{None}'.encode()).hexdigest()[:12] + '.json')
        if not os.path.exists(f): subprocess.run([os.path.join(ROOT, '.venvtext/bin/python'), os.path.join(ROOT, 'tools/word_shapes.py'), text, f, '--glyphs', '--wght', str(wght)], check=True, capture_output=True)
        sh = [[s['pts']] + s['holes'] for s in json.load(open(f))['shapes']]
    out = []
    for loops in sh:
        P = Polygon(loops[0]).buffer(0)
        for l in loops[1:]: P = P.symmetric_difference(Polygon(l).buffer(0))
        out += [q for q in (P.geoms if hasattr(P, 'geoms') else [P]) if q.geom_type == 'Polygon' and q.area > 1e-6]
    U = unary_union(out); x0, y0, x1, y1 = U.bounds; k = w / (x1 - x0) if w else h / (y1 - y0); return [affinity.translate(affinity.scale(q, k, k, origin=((x0 + x1) / 2, (y0 + y1) / 2)), at[0] - (x0 + x1) / 2, at[1] - (y0 + y1) / 2) for q in out]


def satin(polys, angle=62, gap=.045, lmax=1.25, height=.11, z=.05, seed=2):
    """Satin stitch: every polygon filled with threads side by side; long spans are broken in a brick pattern. Returns points, counts, start points, middles."""
    from shapely import affinity; from shapely.geometry import LineString; rng = np.random.default_rng(seed); P, C, S0, M = [], [], [], []; a = rad(angle); ca, sa = math.cos(a), math.sin(a); u = np.linspace(0, 1, 7); prof = 1 - np.abs(2 * u - 1) ** 3.2
    for q in polys:
        r = affinity.rotate(q, -angle, origin=(0, 0)); x0, y0, x1, y1 = r.bounds
        for i, y in enumerate(np.arange(y0 + gap / 2, y1, gap)):
            g = r.intersection(LineString([(x0 - 1, y), (x1 + 1, y)]))
            for s in (g.geoms if hasattr(g, 'geoms') else [g]):
                if s.is_empty or s.geom_type != 'LineString' or s.length < .03: continue
                (a0, _), (b0, _) = s.coords[0], s.coords[-1]; a0, b0 = min(a0, b0), max(a0, b0); L = b0 - a0
                cuts = [a0, b0] if L < lmax * 1.5 else [a0] + [c for c in np.arange(math.floor(a0 / lmax) * lmax + (i % 4) * lmax / 4, b0, lmax) if a0 + .3 < c < b0 - .3] + [b0]
                for c, d in zip(cuts, cuts[1:]):
                    c += rng.uniform(-.02, .02); d += rng.uniform(-.02, .02); xs = c + (d - c) * u; ys = np.full(7, y) + rng.uniform(-.006, .006); h = height * min(1, (d - c) / .35) * rng.uniform(.9, 1.08); p = np.stack([xs * ca - ys * sa, xs * sa + ys * ca, z - .10 + (h + .10) * prof], 1); P.append(p); C.append(7); S0.append(p[0]); M.append(p[3])
    return np.concatenate(P), np.array(C), np.array(S0), np.array(M)


def running(path, st=.62, gap=.26, height=.10, z=.05, closed=True, jit=.02, seed=4):
    """A running stitch along a polyline. Returns points, counts, start points, distance along the line."""
    Q = np.asarray(path, float); Q = np.concatenate([Q, Q[:1]]) if closed else Q; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(1, round(d[-1] / (st + gap))); k = d[-1] / n; rng = np.random.default_rng(seed); u = np.linspace(0, 1, 7); P, S0, A = [], [], []
    for i in range(n): s = i * k + (k * st / (st + gap)) * u; e = rng.uniform(-jit, jit, 2); p = np.stack([np.interp(s, d, Q[:, 0]) + e[0], np.interp(s, d, Q[:, 1]) + e[1], z - .13 + (height + .13) * (1 - np.abs(2 * u - 1) ** 4)], 1); P.append(p); S0.append(p[0]); A.append(i * k)
    return np.concatenate(P), np.full(n, 7), np.array(S0), np.array(A)


def woven(x0, x1, y0, y1, pitch=.16, step=.045, amp=.042, seed=6, block=12):
    """A herringbone cloth made of two-ply yarns, warp and weft. Returns points, counts, tint (0..1 warp, 2..3 weft)."""
    rng = np.random.default_rng(seed); nx, ny = int((x1 - x0) / pitch), int((y1 - y0) / pitch); P, C, T_ = [], [], []
    up = lambda i, j: (((i + np.where((i // block) % 2 == 0, j, -j)) % 4) < 2) * 2.0 - 1
    def yarn(idx, n_other, a0, warp):
        s = np.arange(0, n_other * pitch, step); q = s / pitch - .5; j = np.floor(q).astype(int); f = q - j; g = f * f * (3 - 2 * f); v = up(np.full_like(j, idx), j) * (1 - g) + up(np.full_like(j, idx), j + 1) * g if warp else -(up(j, np.full_like(j, idx)) * (1 - g) + up(j + 1, np.full_like(j, idx)) * g)
        o = a0 + (idx + .5) * pitch + .012 * np.sin(s * 1.7 + idx) ; ph = rng.uniform(0, 6.28); ti = rng.random()
        for k in (0, 1): w = 2 * math.pi * s / .30 + ph + k * math.pi; r = .034; a, z = o + r * np.cos(w), amp * v + r * np.sin(w); P.append(np.stack([a, y0 + s, z], 1) if warp else np.stack([x0 + s, a, z], 1)); C.append(len(s)); T_.append(ti + (0 if warp else 2))
    for i in range(nx): yarn(i, ny, x0, True)
    for j in range(ny): yarn(j, nx, y0, False)
    return np.concatenate(P), np.array(C), np.array(T_)


def cloth_gn(objs, press, dents=(), wave=None):
    """One set of geometry nodes on everything that lies on the cloth: threads are sewn at their t0; dents [(x, y, width, track)…] pull the cloth down; wave = (x, y, t0, speed, width, height, reach)."""
    ng = D.node_groups.new('cloth', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n = ng.nodes; L = ng.links.new; mt = NT(ng); M = mt.math
    def attr(k, ty='FLOAT'): a = n.new('GeometryNodeInputNamedAttribute'); a.data_type = ty; a.inputs['Name'].default_value = k; return next(q for q in a.outputs if q.enabled and q.name == 'Attribute'), next(q for q in a.outputs if q.name == 'Exists')
    gi, go = n.new('NodeGroupInput'), n.new('NodeGroupOutput'); T = n.new('GeometryNodeInputSceneTime').outputs['Seconds']; t0, has = attr('t0'); c0, _ = attr('c0', 'FLOAT_VECTOR'); g = M('DIVIDE', M('SUBTRACT', T, t0), .055, clamp=True); g = M('SUBTRACT', 1.0, M('MULTIPLY', M('SUBTRACT', 1.0, g), has)); ps = n.new('GeometryNodeInputPosition').outputs[0]
    mx = n.new('ShaderNodeMix'); mx.data_type = 'VECTOR'; L(g, mx.inputs[0]); L(c0, mx.inputs[4]); L(ps, mx.inputs[5]); p = mx.outputs[1]; sx = n.new('ShaderNodeSeparateXYZ'); L(p, sx.inputs[0]); z = sx.outputs[2]
    def dist(x, y): a, b = M('SUBTRACT', sx.outputs[0], x), M('SUBTRACT', sx.outputs[1], y); return M('SQRT', M('ADD', M('MULTIPLY', a, a), M('MULTIPLY', b, b)))
    for x, y, w, tr in dents: v = n.new('ShaderNodeValue'); bake(ng, v.outputs[0].path_from_id('default_value'), tr); q = M('DIVIDE', dist(x, y), w); z = M('ADD', z, M('MULTIPLY', v.outputs[0], M('EXPONENT', M('MULTIPLY', M('MULTIPLY', q, q), -1.0))))
    if wave: x, y, t_, sp, w, h, reach = wave; r = dist(x, y); c = M('MULTIPLY', M('SUBTRACT', T, t_), sp); q = M('DIVIDE', M('SUBTRACT', r, c), w); e = M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('MULTIPLY', q, q), -1.0)), M('MULTIPLY', M('GREATER_THAN', T, t_), M('MULTIPLY', M('EXPONENT', M('DIVIDE', r, -reach)), M('SUBTRACT', 1.0, M('EXPONENT', M('MULTIPLY', M('MULTIPLY', r, r), -.07)))))); z = M('ADD', z, M('MULTIPLY', e, h))
    cb = n.new('ShaderNodeCombineXYZ'); L(sx.outputs[0], cb.inputs[0]); L(sx.outputs[1], cb.inputs[1]); L(z, cb.inputs[2]); st = n.new('GeometryNodeSetPosition'); L(gi.outputs[0], st.inputs['Geometry']); L(cb.outputs[0], st.inputs['Position']); de = n.new('GeometryNodeDeleteGeometry'); de.domain = 'POINT'; L(st.outputs[0], de.inputs['Geometry']); L(M('LESS_THAN', g, .001), de.inputs['Selection']); L(de.outputs[0], go.inputs[0])
    for o in objs: o.modifiers.new('cloth', 'NODES').node_group = ng
    return ng


def morph_gn(o, k, t_on=0):
    """Threads with two shapes: 'tall' (behind the needle) and their own (pulled tight); k per frame 1 → 0. Every point shows from its own moment t0."""
    ng = D.node_groups.new('morph', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n = ng.nodes; L = ng.links.new; mt = NT(ng)
    def attr(k_, ty='FLOAT'): a = n.new('GeometryNodeInputNamedAttribute'); a.data_type = ty; a.inputs['Name'].default_value = k_; return next(q for q in a.outputs if q.enabled and q.name == 'Attribute')
    gi, go = n.new('NodeGroupInput'), n.new('NodeGroupOutput'); v = n.new('ShaderNodeValue'); bake(ng, v.outputs[0].path_from_id('default_value'), k); mx = n.new('ShaderNodeMix'); mx.data_type = 'VECTOR'; L(v.outputs[0], mx.inputs[0]); L(n.new('GeometryNodeInputPosition').outputs[0], mx.inputs[4]); L(attr('tall', 'FLOAT_VECTOR'), mx.inputs[5])
    st = n.new('GeometryNodeSetPosition'); L(gi.outputs[0], st.inputs['Geometry']); L(mx.outputs[1], st.inputs['Position']); de = n.new('GeometryNodeDeleteGeometry'); de.domain = 'POINT'; L(st.outputs[0], de.inputs['Geometry']); L(mt.math('LESS_THAN', n.new('GeometryNodeInputSceneTime').outputs['Seconds'], attr('t0')), de.inputs['Selection']); L(de.outputs[0], go.inputs[0]); o.modifiers.new('m', 'NODES').node_group = ng
