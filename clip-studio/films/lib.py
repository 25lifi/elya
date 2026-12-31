"""The 3D films' own toolbox (Blender 5.3, Cycles on the CPU). Every film is one script, films/fNN_*.py, that builds its scene with these pieces and
calls run(build). Everything in the picture is geometry: objects, screens, words and logo. Units: metres-like, camera looks towards +y, z is up.

  .venv3d/bin/python films/f01_cube.py --out DIR [--frames a,b[,step]] [--scale 50] [--samples 12] [--draft]
Several processes may work on one DIR: every frame is claimed by a small lock file, finished frames are skipped."""
import bpy, bmesh, json, math, os, random, subprocess, sys, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
D = bpy.data; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); FPS = 60
rad = math.radians


# ── time ───────────────────────────────────────────────────────────────────────
def clamp(u): return max(0.0, min(1.0, u))
def lerp(a, b, u): return a + (b - a) * u
def smooth(u): u = clamp(u); return u * u * (3 - 2 * u)
def smoother(u): u = clamp(u); return u * u * u * (u * (6 * u - 15) + 10)
def out3(u): return 1 - (1 - clamp(u)) ** 3
def out5(u): return 1 - (1 - clamp(u)) ** 5
def in3(u): return clamp(u) ** 3
def back(u, s=1.4): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1
def spring(u, f=2.2, d=5.0): u = clamp(u); return 1 - math.exp(-d * u) * math.cos(2 * math.pi * f * u) * (1 - u)
def expo(u): u = clamp(u); return 0 if u == 0 else 1 if u == 1 else (2 ** (20 * u - 10) / 2 if u < .5 else (2 - 2 ** (-20 * u + 10)) / 2)
EASE = {'io': smooth, 'ioo': smoother, 'out': out3, 'snap': out5, 'in': in3, 'back': back, 'lin': clamp, 'expo': expo}
def seg(t, a, b, e='io'): return EASE[e]((t - a) / max(1e-9, b - a))


def track(keys, dur, blur=0.0):
    """[[t, values…, ease?]…] → (N, k) array, a value per frame; ease shapes the way from the previous key; blur (seconds) rounds the joins so no
    movement starts or stops with a jerk."""
    N = round(dur * FPS) + 2; k = len([v for v in keys[0][1:] if not isinstance(v, str)]); out = np.zeros((N, k))
    for f in range(N):
        t = f / FPS
        if t <= keys[0][0]: out[f] = keys[0][1:1 + k]; continue
        j = next((i for i in range(1, len(keys)) if keys[i][0] >= t), None)
        if j is None: out[f] = keys[-1][1:1 + k]; continue
        a, b = keys[j - 1], keys[j]; e = b[1 + k] if len(b) > 1 + k else 'io'; u = seg(t, a[0], b[0], e); out[f] = [lerp(x, y, u) for x, y in zip(a[1:1 + k], b[1:1 + k])]
    if blur:
        s = blur * FPS; r = int(3 * s) + 1; w = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); w /= w.sum(); p = np.pad(out, ((r, r), (0, 0)), mode='edge')
        out = np.stack([np.convolve(p[:, i], w, 'valid') for i in range(k)], 1)
    return out


def bake(idb, path, arr, index=None):
    """A value per frame on any property (object, camera, socket owner): array (N,) or (N, k)."""
    arr = np.asarray(arr, float); arr = arr[:, None] if arr.ndim == 1 else arr
    ad = idb.animation_data_create()
    if not ad.action:
        act = D.actions.new(idb.name + '-a'); sl = act.slots.new(id_type=idb.id_type, name=idb.name); ad.action = act; ad.action_slot = sl
        act.layers.new('l').strips.new(type='KEYFRAME')
    cb = ad.action.layers[0].strips[0].channelbag(ad.action_slot, ensure=True); n = len(arr); idx = [index] if index is not None else range(arr.shape[1])
    for c, i in enumerate(idx):
        fc = cb.fcurves.find(path, index=i)
        if fc: cb.fcurves.remove(fc)
        if np.ptp(arr[:, c]) < 1e-9 and False: continue
        fc = cb.fcurves.new(path, index=i); fc.keyframe_points.add(n); co = np.empty(2 * n); co[0::2] = np.arange(1, n + 1); co[1::2] = arr[:, c]
        fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', np.ones(n, np.int32)); fc.update()


def bake_sock(mat, sock, arr): bake(mat.node_tree, sock.path_from_id('default_value'), arr)          # a material's (or the world's) value over time


def bake_mats(o, mats):
    """An object's own matrix for every frame, from a list of Matrix."""
    o.rotation_mode = 'QUATERNION'; L, Q, S = [], [], []; q0 = None
    for m in mats:
        l, q, s = m.decompose()
        if q0 is not None and q0.dot(q) < 0: q.negate()
        q0 = q; L.append(l); Q.append(q); S.append(s)
    bake(o, 'location', np.array(L)); bake(o, 'rotation_quaternion', np.array(Q))
    if np.ptp(np.array(S)) > 1e-5: bake(o, 'scale', np.array(S))
    else: o.scale = S[0]


# ── colour and matter ─────────────────────────────────────────────────────────
def lin(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [a]


class NT:
    """Short hand for shader nodes."""
    def __init__(s, nt): s.nt = nt
    def n(s, kind, **k):
        x = s.nt.nodes.new('ShaderNode' + kind)
        for a, v in k.items():
            if a.startswith('_'): setattr(x, a[1:], v)
            else:
                sk = x.inputs[a.replace('__', ' ')] if not a.startswith('i') or not a[1:].isdigit() else x.inputs[int(a[1:])]
                if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sk)
                else: sk.default_value = v
        return x
    def link(s, a, b): s.nt.links.new(a, b)
    def math(s, op, a, b=0.0, c=0.0, clamp=False):
        x = s.nt.nodes.new('ShaderNodeMath'); x.operation = op; x.use_clamp = clamp
        for sk, v in zip(x.inputs, (a, b, c)):
            if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sk)
            else: sk.default_value = v
        return x.outputs[0]
    def mix(s, f, a, b):
        x = s.nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'
        for sk, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sk)
            else: sk.default_value = v
        return x.outputs[2]
    def ramp(s, f, stops, interp='LINEAR'):
        x = s.nt.nodes.new('ShaderNodeValToRGB'); x.color_ramp.interpolation = interp; el = x.color_ramp.elements
        while len(el) < len(stops): el.new(0.5)
        for e, (p, c) in zip(el, stops): e.position = p; e.color = c if len(c) == 4 else (*c, 1)
        s.nt.links.new(f, x.inputs['Fac']); return x.outputs['Color']


def mat(name, color='#808080', rough=0.4, metal=0.0, coat=0.0, coat_rough=0.03, spec=0.5, sheen=0.0, aniso=0.0, emit=None, emit_power=0.0, trans=0.0, ior=1.5, bump=None, grain=None):
    """A principled material. bump = [scale, strength] fine noise in the surface; grain = [scale, amount] the roughness breathes a little (nothing real is even)."""
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); b = nt.nt.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = lin(color) if isinstance(color, str) else color; I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = coat_rough
    I['Specular IOR Level'].default_value = spec; I['Sheen Weight'].default_value = sheen; I['Anisotropic'].default_value = aniso; I['Transmission Weight'].default_value = trans; I['IOR'].default_value = ior
    if emit: I['Emission Color'].default_value = lin(emit); I['Emission Strength'].default_value = emit_power
    if bump or grain:
        tc = nt.n('TexCoord')
        if bump: nz = nt.n('TexNoise', Vector=tc.outputs['Object'], Scale=bump[0], Detail=6.0); bp = nt.n('Bump', Height=nz.outputs[0], Strength=bump[1], Distance=0.01); nt.link(bp.outputs[0], I['Normal'])
        if grain: nz = nt.n('TexNoise', Vector=tc.outputs['Object'], Scale=grain[0], Detail=5.0); mr = nt.n('MapRange', Value=nz.outputs[0], To__Min=rough - grain[1], To__Max=rough + grain[1]); nt.link(mr.outputs[0], I['Roughness'])
    return m


def bsdf(m): return m.node_tree.nodes['Principled BSDF']


GOLD = dict(color='#e2b266', rough=0.2, metal=1.0)
def gold(name='gold', rough=0.2, **k): return mat(name, **dict(GOLD, rough=rough, **k))


def image(path, nt, uv=None, ext='CLIP', cs='sRGB', interp='Cubic'):
    im = D.images.load(path, check_existing=True); im.colorspace_settings.name = cs; t = nt.n('TexImage', _image=im, _extension=ext, _interpolation=interp)
    if uv is not None: nt.link(uv, t.inputs['Vector'])
    return t


def screen_mat(name, path, power=1.0, coat=1.0, page=None, rough=0.12):
    """A lit display under glass, on the mesh's UV. page = [page height / visible height, offsets per frame 0..1]: a long page scrolls behind the glass."""
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); b = bsdf(m); uv = nt.n('UVMap').outputs[0]; I = b.inputs
    if page:
        k, off = page; mp = nt.n('Mapping'); nt.link(uv, mp.inputs['Vector']); mp.inputs['Scale'].default_value = (1, 1 / k, 1); mp.inputs['Location'].default_value = (0, 1 - 1 / k, 0); uv = mp.outputs[0]
        arr = np.array([(0, 1 - 1 / k - o * (1 - 1 / k), 0) for o in off]); bake(m.node_tree, mp.inputs['Location'].path_from_id('default_value'), arr)
    t = image(path, nt, uv, ext='EXTEND'); I['Base Color'].default_value = (0.004, 0.004, 0.005, 1); I['Roughness'].default_value = rough; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = 0.02
    nt.link(t.outputs['Color'], I['Emission Color']); I['Emission Strength'].default_value = power; m.cycles.emission_sampling = 'NONE'; return m


def tex_mat(name, tex, scale=.5, tint='#ffffff', gamma=1.0, rough=None, rough_mul=1.0, bump=.4, coat=0.0, coat_rough=.05, turn=(0, 0, 0), sheen=0.0, spec=.5):
    """A photographed surface (assets/tex/<tex>, Poly Haven CC0) laid on the object from all six sides, so no UV is needed. scale = repeats per unit."""
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); b = bsdf(m); I = b.inputs; mp = nt.n('Mapping', Vector=nt.n('TexCoord').outputs['Object'], Rotation=[rad(a) for a in turn], Scale=(scale,) * 3)
    def im(f, cs): t = image(os.path.join(ROOT, 'assets/tex', tex, f + '.jpg'), nt, mp.outputs[0], 'REPEAT', cs, 'Linear'); t.projection = 'BOX'; t.projection_blend = .15; return t.outputs['Color']
    c = nt.n('Gamma', Color=im('diff', 'sRGB'), Gamma=gamma).outputs[0]; x = nt.nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.link(c, x.inputs[6]); x.inputs[7].default_value = lin(tint); nt.link(x.outputs[2], I['Base Color'])
    if rough is None: nt.link(nt.math('MULTIPLY', im('rough', 'Non-Color'), rough_mul), I['Roughness'])
    else: I['Roughness'].default_value = rough
    if bump: nm = nt.n('Bump', Height=nt.n('RGBToBW', Color=im('nor', 'Non-Color')).outputs[0], Strength=bump, Distance=.01); nt.link(nm.outputs[0], I['Normal'])
    I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = coat_rough; I['Sheen Weight'].default_value = sheen; I['Specular IOR Level'].default_value = spec; return m


def marble(name, base='#f4f1ec', vein='#8d8a88', scale=.55, rough=.12, amount=.75, coat=.5, gold_vein=False):
    """Polished marble: long bent veins, faint clouds."""
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); I = bsdf(m).inputs; v = nt.n('Mapping', Vector=nt.n('TexCoord').outputs['Object'], Rotation=(.5, .35, .7), Scale=(scale,) * 3).outputs[0]
    warp = nt.n('TexNoise', Vector=v, Scale=1.6, Detail=5.0, Roughness=.55); vv = nt.n('VectorMath', _operation='ADD'); sc = nt.n('VectorMath', _operation='SCALE'); nt.link(warp.outputs['Color'], sc.inputs[0]); sc.inputs['Scale'].default_value = 1.5; nt.link(v, vv.inputs[0]); nt.link(sc.outputs[0], vv.inputs[1])
    n1 = nt.n('TexNoise', Vector=vv.outputs[0], Scale=1.1, Detail=7.0, Roughness=.5).outputs[0]; n2 = nt.n('TexNoise', Vector=vv.outputs[0], Scale=3.1, Detail=6.0, Roughness=.5).outputs[0]
    line = lambda n, w: nt.n('MapRange', Value=nt.math('ABSOLUTE', nt.math('SUBTRACT', n, .5)), From__Min=0.0, From__Max=w, To__Min=1.0, To__Max=0.0, _interpolation_type='SMOOTHSTEP').outputs[0]
    k = nt.math('MULTIPLY', nt.math('ADD', nt.math('MULTIPLY', line(n1, .055), .8), nt.math('MULTIPLY', line(n2, .03), .35)), amount, clamp=True); cloud = nt.math('MULTIPLY', nt.n('TexNoise', Vector=v, Scale=.8, Detail=3.0).outputs[0], .16)
    nt.link(nt.mix(nt.math('ADD', k, cloud, clamp=True), lin(base), lin(vein)), I['Base Color']); I['Roughness'].default_value = rough; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .03
    if gold_vein: nt.link(k, I['Metallic'])
    return m


# ── shapes ─────────────────────────────────────────────────────────────────────
def add(name, me, mats=(), parent=None, smooth_=False):
    o = D.objects.new(name, me); bpy.context.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    if smooth_: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if parent: o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = D.objects.new(name, None); bpy.context.collection.objects.link(o); o.location = loc; o.parent = parent; return o


def shade(o, angle=35):
    me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=rad(angle)); return o


def rbox(name, size, r=0.05, seg_=4, m=None, loc=(0, 0, 0), parent=None):
    """A box with rounded edges."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if r: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg_, profile=0.5, affect='EDGES', clamp_overlap=True)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(name, me, [m] if m else [], parent); o.location = loc; return shade(o)


def rrect(w, h, r, n=12, sup=2.6):
    """A rounded rectangle with softly running corners (a superellipse, as on real devices), counter-clockwise."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(n + 1):
            a = rad(a0 + 90 * i / n); c, s = math.cos(a), math.sin(a); pts.append((cx + r * math.copysign(abs(c) ** (2 / sup), c), cy + r * math.copysign(abs(s) ** (2 / sup), s)))
    return pts


BEVEL_SAFE = True
def clean(loops, bevel):
    """A letter's outline made safe to round: no slits or loops, corners as soft as the rounding needs, and the rounding made smaller when a stroke is too thin for it.
    Blender's own inset folds over itself at tight corners (holes in letters, thin lines flying out). Returns (loops, bevel)."""
    from shapely.geometry import Polygon, MultiPolygon
    from shapely.ops import unary_union
    P = Polygon(loops[0]).buffer(0)
    for h in loops[1:]: P = P.symmetric_difference(Polygon(h).buffer(0))      # a loop inside is a hole, a loop beside it is a dot
    parts = lambda g: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > 0]; size = max(P.bounds[2] - P.bounds[0], P.bounds[3] - P.bounds[1]); speck = (size * .004) ** 2
    P = unary_union([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > speck]) for q in parts(P) if q.area > speck]); shape = lambda g: (len(parts(g)), sum(len(q.interiors) for q in parts(g)))
    A, n0, b = P.area, shape(P), bevel
    for _ in range(24):
        r = b * 1.08; Q = P.buffer(-r, quad_segs=10).buffer(r, quad_segs=10); Q = Q.buffer(.5 * b, quad_segs=8).buffer(-.5 * b, quad_segs=8)
        if shape(Q) == n0 and shape(P.buffer(-1.25 * b)) == n0 and Q.area > .985 * A: break
        b *= .85
    Q = Q.simplify(size * 2e-4); return [list(l.coords)[:-1] for q in parts(Q) for l in [q.exterior, *q.interiors]], b


def curve_mesh(name, loops, depth, bevel=0.0, bres=4, res=1):
    """Outlines (outer and holes) extruded ±depth/2 along z, edges rounded by `bevel`."""
    if BEVEL_SAFE and bevel:      # a thin mark (the little sign inside a kaf) breaks when the rounding eats its whole stroke
        ar = lambda l: abs(sum(l[i - 1][0] * l[i][1] - l[i][0] * l[i - 1][1] for i in range(len(l)))) / 2; pe = sum(math.dist(l[i - 1], l[i]) for l in loops for i in range(len(l))); th = 2 * (ar(loops[0]) - sum(ar(l) for l in loops[1:])) / max(pe, 1e-9); bevel = min(bevel, .24 * th) if bevel > .34 * th else bevel
    F = 6.0 / max(1e-6, max(max(p[i] for l in loops for p in l) - min(p[i] for l in loops for p in l) for i in (0, 1)))      # filled at a big size: small letters lose parts otherwise
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(0.0, depth / 2 - bevel) * F; cu.bevel_depth = bevel * F; cu.bevel_resolution = bres; cu.offset = -bevel * F
    for pts in loops:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True; sp.points.foreach_set('co', [v for p in pts for v in (p[0] * F, p[1] * F, 0, 1)])
    o = D.objects.new(name, cu); bpy.context.collection.objects.link(o); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o, do_unlink=True); me.name = name; me.transform(Matrix.Scale(1 / F, 4))
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    return me


def letter(name, loops, depth, bevel, bres):
    """One letter (or joined letters) as a solid with rounded edges, from its cleaned outline."""
    if bevel: loops, bevel = clean(loops, bevel)
    return curve_mesh(name, loops, depth, bevel, bres)


def slab(name, w, h, d, r, bevel=0.01, m=None, parent=None, loc=(0, 0, 0), sup=2.6, n=12):
    return_ = add(name, curve_mesh(name, [rrect(w, h, r, n, sup)], d, bevel), [m] if m else [], parent); return_.location = loc; return shade(return_, 30)


def uv_plane(o, w, h, axis=(0, 1)):
    """UV of a flat-ish mesh from its own x, y: the whole picture over w × h."""
    me = o.data; uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); u = np.stack([co[li, axis[0]] / w + .5, co[li, axis[1]] / h + .5], 1); uv.data.foreach_set('uv', u.ravel()); return o


def cyl(name, r, h, m=None, loc=(0, 0, 0), rot=(0, 0, 0), seg_=64, bevel=0.0, parent=None, r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg_, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6 and abs(abs(e.verts[0].co.z) - h / 2) < 1e-6], offset=bevel, segments=4, profile=0.5, affect='EDGES')
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = add(name, me, [m] if m else [], parent); o.location = loc; o.rotation_euler = [rad(v) for v in rot]; return shade(o)


def lathe(name, prof, m=None, seg_=96, loc=(0, 0, 0), parent=None):
    """A profile [(r, z)…] turned around z."""
    vs = [(r * math.cos(2 * math.pi * k / seg_), r * math.sin(2 * math.pi * k / seg_), z) for r, z in prof for k in range(seg_)]; fs = []
    for i in range(len(prof) - 1):
        for k in range(seg_): a = i * seg_ + k; b = i * seg_ + (k + 1) % seg_; fs.append((a, b, b + seg_, a + seg_))
    me = D.meshes.new(name); me.from_pydata(vs, [], fs); me.validate(); o = add(name, me, [m] if m else [], parent); o.location = loc; return shade(o)


def tube(name, pts, r, m=None, cyclic=False, parent=None, res=6):
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    sp.points.foreach_set('co', [v for p in pts for v in (*p, 1)]); sp.use_smooth = True; o = D.objects.new(name, cu); bpy.context.collection.objects.link(o)
    if m: cu.materials.append(m)
    o.parent = parent; return o


def tubes(name, lines, r, m=None, parent=None, res=5):
    """Many rods or wires as one object."""
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    for pts in lines: sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.points.foreach_set('co', [float(v) for p in pts for v in (*p, 1)]); sp.use_smooth = True
    o = D.objects.new(name, cu); bpy.context.collection.objects.link(o); o.parent = parent
    if m: cu.materials.append(m)
    return o


def path_of(parts, step=.02, soft=.12):
    """Point lists joined → evenly spaced points with rounded joins; returns (points, arc length at the end of each part)."""
    raw = np.concatenate([np.asarray(p, float) for p in parts]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(raw, axis=0), axis=1))]; ends = [d[sum(len(q) for q in parts[:i + 1]) - 1] for i in range(len(parts))]; keep = np.r_[True, np.diff(d) > 1e-9]
    n = int(d[-1] / step) + 1; s = np.linspace(0, d[-1], n); P = np.stack([np.interp(s, d[keep], raw[keep, i]) for i in range(3)], 1); g = soft / step; r = int(3 * g) + 1; w = np.exp(-.5 * (np.arange(-r, r + 1) / g) ** 2); w /= w.sum()
    a, b = P[0] - P[1], P[-1] - P[-2]; pad = np.concatenate([P[0] + a * np.arange(r, 0, -1)[:, None], P, P[-1] + b * np.arange(1, r + 1)[:, None]]); return np.stack([np.convolve(pad[:, i], w, 'valid') for i in range(3)], 1), ends


def rails(name, P, ball, m, wire=.032, tie=.55, step=.02):
    """Two brass rods that carry a ball whose centre follows P, with cross ties."""
    T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; L = np.cross(T_, [0, 0, 1]); L /= np.linalg.norm(L, axis=1)[:, None]; U = np.cross(L, T_); q = (ball + wire); A, B = P - U * q * .66 + L * q * .75, P - U * q * .66 - L * q * .75; k = max(1, int(.04 / step))
    tubes(name, [A[::k], B[::k]], wire, m); n = int(tie / step); tubes(name + '-ties', [[A[i] - U[i] * wire, A[i] - U[i] * .11 - L[i] * .05, B[i] - U[i] * .11 + L[i] * .05, B[i] - U[i] * wire] for i in range(n // 2, len(P), n)], wire * .62, m); return T_, L, U


# ── words and logo: real letters ──────────────────────────────────────────────
def word(name, text, size, depth=0.2, bevel=0.012, mats=(), wght=700, parent=None, font=None, split=False, fit=None):
    """Arabic or Latin words, one mesh per joined group of letters (split=True: one per letter, for letters that move apart), standing upright on z = 0, facing −y,
    centred on x; fit = the widest it may be. size = height of the font's line in units. Returns (root, [letter objects]); a letter's origin is its own centre."""
    import hashlib; key = hashlib.sha1(f'{text}|{wght}|{font}'.encode()).hexdigest()[:12]; f = os.path.join(HERE, 'art', 'words', key + '.json')
    if not os.path.exists(f): subprocess.run([os.path.join(ROOT, '.venvtext/bin/python'), os.path.join(ROOT, 'tools/word_shapes.py'), text, f, '--glyphs', '--wght', str(wght)] + (['--font', font] if font else []), check=True, capture_output=True)
    G = json.load(open(f)); k = size / 1000.0; k = min(k, fit / G['w']) if fit else k; root = empty(name, parent=parent); outs = []
    for i, lps in enumerate([gl['loops'] for gl in G['glyphs']] if split else [[q['pts']] + q['holes'] for q in G['shapes']]):
        loops = [[(x * k - G['w'] * k / 2, y * k) for x, y in lp] for lp in lps]
        if not loops: continue
        xs = [p[0] for lp in loops for p in lp]; ys = [p[1] for lp in loops for p in lp]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        o = add(f'{name}-{i}', letter(f'{name}-{i}', [[(x - cx, y - cy) for x, y in lp] for lp in loops], depth, bevel, 3), mats, root); shade(o, 30); o.rotation_euler = (rad(90), 0, 0); o.location = (cx, 0, cy)
        if len(mats) > 1:
            for p in o.data.polygons: p.material_index = 0 if abs(p.normal.z) > .9 else 1
        o['w'] = max(xs) - min(xs); outs.append(o)
    root['w'] = G['w'] * k; return root, outs


def logo(name, height, depth=0.25, bevel=0.02, mats=(), parent=None):
    """The traced elyaweb logo as solid letters: upright, facing −y, standing on z = 0."""
    G = json.load(open(os.path.join(HERE, 'art/logo.json'))); k = height / G['h']; root = empty(name, parent=parent); outs = []
    for i, sh in enumerate(G['shapes']):
        if sh.get('hole'): continue
        loops = [[((x - G['w'] / 2) * k, (G['h'] - y) * k) for x, y in lp] for lp in [sh['pts']] + sh.get('holes', [])]; xs = [p[0] for p in loops[0]]; ys = [p[1] for p in loops[0]]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        o = add(f'{name}-{i}', letter(f'{name}-{i}', [[(x - cx, y - cy) for x, y in lp] for lp in loops], depth, bevel, 4), mats, root); shade(o, 30); o.rotation_euler = (rad(90), 0, 0); o.location = (cx, 0, cy); outs.append(o)
    root['w'] = G['w'] * k; return root, outs


# ── the phone ──────────────────────────────────────────────────────────────────
def phone(name, H=2.6, page=None, off=None, power=1.0, frame='#8d8478', back='#1a1216', parent=None, dur=None, cover=None):
    """A modern phone, our own generic design: metal band, front and back glass, lit screen, buttons, camera island. Upright, screen towards −y, centred.
    page = a long page picture; off = scroll position 0..1 per frame."""
    W = H * 0.4777; T = H * 0.052; R = H * 0.078; root = empty(name, parent=parent); hold = empty(name + '-h', parent=root); hold.rotation_euler = (rad(90), 0, 0)      # built flat (x, y), then stood up
    ti = mat(name + '-band', frame, rough=0.27, metal=1.0, grain=[60, 0.05]); gl = mat(name + '-glass', '#050406', rough=0.05, coat=1.0); bk = mat(name + '-back', back, rough=0.35, coat=0.6, coat_rough=0.12); blk = mat(name + '-black', '#020203', rough=0.25)
    slab(name + '-band', W, H, T, R, T * 0.26, ti, hold); slab(name + '-front', W - T * .34, H - T * .34, T * .1, R - T * .17, T * .03, gl, hold, (0, 0, T * .47)); slab(name + '-rear', W - T * .3, H - T * .3, T * .12, R - T * .15, T * .04, bk, hold, (0, 0, -T * .48))
    b = H * 0.0125; sw, sh = W - T * .34 - 2 * b, H - T * .34 - 2 * b; scr = add(name + '-screen', D.meshes.new_from_object(slab('tmp', sw, sh, 0.002 * H, R - T * .17 - b, 0.0)), [], hold); D.objects.remove(D.objects['tmp'], do_unlink=True); scr.location = (0, 0, T * .525); uv_plane(scr, sw, sh)
    if page:
        from_ = D.images.load(page, check_existing=True); iw, ih = from_.size; k = (ih / iw) / (sh / sw); scr.data.materials.clear(); scr.data.materials.append(screen_mat(name + '-page', page, power, page=[k, off if off is not None else [0.0] * 2])); root['k'] = k
    isl = cyl(name + '-hole', H * .0095, .002 * H, blk, (0, sh / 2 - H * .021, T * .535), seg_=32, parent=hold)
    for y, l in ((H * .19, H * .035), (H * .11, H * .062), (H * .035, H * .062)): rbox(f'{name}-b{y:.2f}', (T * .16, l, T * .34), T * .06, 3, ti, (-W / 2 - T * .03, y, 0), hold)
    rbox(name + '-pw', (T * .16, H * .095, T * .34), T * .06, 3, ti, (W / 2 + T * .03, H * .1, 0), hold)
    slab(name + '-isl', W * .42, W * .42, T * .22, W * .13, T * .05, bk, hold, (W * .24, H / 2 - W * .27, -T * .6)); lens = mat(name + '-lens', '#040408', rough=0.02, coat=1.0)
    for dx, dy in ((-.09, .09), (.09, -.09)): cyl(name + '-ring', W * .085, T * .2, ti, (W * .24 + dx * W, H / 2 - W * .27 + dy * W, -T * .74), seg_=48, bevel=T * .03, parent=hold); cyl(name + '-lens', W * .068, T * .21, lens, (W * .24 + dx * W, H / 2 - W * .27 + dy * W, -T * .75), seg_=48, parent=hold)
    root['w'], root['t'], root['sw'], root['sh'] = W, T, sw, sh; return root


def laptop(name, W=4.0, page=None, off=None, metal='#3a3532', parent=None):
    """A thin laptop, our own generic design. Root at the middle of its foot, front towards −y. Returns root; root children: name-lid (rotation x: 0 = shut, −108° = open)."""
    H = W * .66; T = W * .022; root = empty(name, parent=parent); al = mat(name + '-al', metal, rough=.34, metal=1.0, grain=[30, .04]); kb = mat(name + '-kb', '#0a0909', rough=.5); gl = mat(name + '-gl', '#040404', rough=.05, coat=1.0)
    slab(name + '-base', W, H, T, W * .045, T * .22, al, root, (0, 0, T / 2)); slab(name + '-well', W * .87, H * .47, T * .06, W * .012, 0, kb, root, (0, H * .17, T * 1.0)); slab(name + '-pad', W * .36, H * .30, T * .05, W * .014, T * .01, mat(name + '-pad', metal, rough=.24, metal=1.0), root, (0, -H * .28, T * 1.0))
    bm = bmesh.new(); kw, kh = W * .87 / 14.2, H * .47 / 6.15
    for r in range(6):
        x = -W * .435 + kw * .1
        while x < W * .435 - kw * .5:
            w_ = kw * (.9 if not (r == 0 and abs(x + kw * 2.5) < kw * 2.6) else .9); w_ = kw * 5.4 if r == 0 and -kw * 3.2 < x < -kw * 2.0 else w_; res = bmesh.ops.create_cube(bm, size=1); vs = res['verts']; bmesh.ops.scale(bm, vec=(w_ * .93, kh * .84, T * .16), verts=vs); bmesh.ops.translate(bm, vec=(x + w_ / 2, -H * .065 + kh * (r + .52) + 0, T * 1.09), verts=vs); x += w_ + kw * .1
    me = D.meshes.new(name + '-keys'); bm.to_mesh(me); bm.free(); ko = add(name + '-keys', me, [mat(name + '-key', '#141212', rough=.42)], root); bv = ko.modifiers.new('b', 'BEVEL'); bv.width = T * .05; bv.segments = 2
    lid = empty(name + '-lid', (0, H / 2, T * 1.12), root); t = T * .62; slab(name + '-lidb', W, H, t, W * .045, t * .25, al, lid, (0, -H / 2, t / 2)); slab(name + '-glass', W * .985, H * .978, t * .08, W * .038, 0, gl, lid, (0, -H / 2, -t * .02)).rotation_euler = (rad(180), 0, 0)
    sw, sh_ = W * .955, W * .955 / 1.6; scr = slab(name + '-scr', sw, sh_, t * .02, W * .02, 0, None, lid, (0, -H / 2 - (H * .978 - sh_) * .0, -t * .08)); uv_plane(scr, sw, sh_); scr.rotation_euler = (rad(180), 0, 0)
    if page: iw, ih = D.images.load(page, check_existing=True).size; scr.data.materials.append(screen_mat(name + '-page', page, 1.0, page=[(ih / iw) / (sh_ / sw), off if off is not None else [0.0] * 2])); cyl(name + '-cam', W * .004, t * .05, kb, (0, -H / 2 - (H * .489 + sh_ / 2) / 2, -t * .06), seg_=20, parent=lid)
    root['h'], root['t'], root['sh'] = H, T, sh_; return root


def grains(name, p0, vel, t0, m, radius=.03, g=9.8, life=3.0, drag=0.0, floor=None):
    """Thousands of small round grains (sand, sparks, dust) on ballistic paths, as one point cloud moved by geometry nodes: grain i leaves p0[i] at t0[i] with vel[i].
    radius: number or one per grain. floor: they stop at this height."""
    n_ = len(p0); me = D.meshes.new(name); me.vertices.add(n_); me.vertices.foreach_set('co', np.asarray(p0, float).ravel()); rad_ = np.full(n_, radius) if np.isscalar(radius) else np.asarray(radius, float); lf = np.full(n_, life) if np.isscalar(life) else np.asarray(life, float)
    for nme, ty, arr in (('vel', 'FLOAT_VECTOR', vel), ('t0', 'FLOAT', t0), ('rr', 'FLOAT', rad_), ('life', 'FLOAT', lf)): a = me.attributes.new(nme, ty, 'POINT'); a.data.foreach_set('vector' if ty == 'FLOAT_VECTOR' else 'value', np.asarray(arr, float).ravel())
    ng = D.node_groups.new(name, 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n = ng.nodes; L = ng.links.new; mt = NT(ng)
    def attr(k, ty='FLOAT'): a = n.new('GeometryNodeInputNamedAttribute'); a.data_type = ty; a.inputs['Name'].default_value = k; return next(q for q in a.outputs if q.enabled and q.name == 'Attribute')
    gi, go = n.new('NodeGroupInput'), n.new('NodeGroupOutput'); u = mt.math('SUBTRACT', n.new('GeometryNodeInputSceneTime').outputs['Seconds'], attr('t0')); alive = mt.math('MULTIPLY', mt.math('GREATER_THAN', u, 0.0), mt.math('LESS_THAN', u, attr('life'))); fade = mt.math('SUBTRACT', 1.0, mt.math('POWER', mt.math('DIVIDE', u, attr('life'), clamp=True), 6.0))
    w = u if not drag else mt.math('DIVIDE', mt.math('SUBTRACT', 1.0, mt.math('EXPONENT', mt.math('MULTIPLY', u, -drag))), drag); sc = n.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; L(attr('vel', 'FLOAT_VECTOR'), sc.inputs[0]); L(w, sc.inputs['Scale'])
    ad = n.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; L(n.new('GeometryNodeInputPosition').outputs[0], ad.inputs[0]); L(sc.outputs[0], ad.inputs[1]); sx = n.new('ShaderNodeSeparateXYZ'); L(ad.outputs[0], sx.inputs[0]); z = mt.math('SUBTRACT', sx.outputs[2], mt.math('MULTIPLY', mt.math('MULTIPLY', u, u), g / 2)); z = mt.math('MAXIMUM', z, floor) if floor is not None else z
    cb = n.new('ShaderNodeCombineXYZ'); L(sx.outputs[0], cb.inputs[0]); L(sx.outputs[1], cb.inputs[1]); L(z, cb.inputs[2]); mp = n.new('GeometryNodeMeshToPoints'); L(gi.outputs[0], mp.inputs['Mesh']); L(cb.outputs[0], mp.inputs['Position']); L(mt.math('MULTIPLY', mt.math('MULTIPLY', attr('rr'), alive), fade), mp.inputs['Radius'])
    sm = n.new('GeometryNodeSetMaterial'); L(mp.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = m; L(sm.outputs[0], go.inputs[0]); o = add(name, me, [m]); o.modifiers.new('g', 'NODES').node_group = ng; return o


def swap_mat(m, path, value, power=1.0):
    """A lit screen (screen_mat) that changes to another whole picture: value per frame 0 → 1."""
    nt = NT(m.node_tree); I = bsdf(m).inputs; old = I['Emission Color'].links[0].from_socket; t = image(path, nt, nt.n('UVMap').outputs[0], 'EXTEND'); x = nt.nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; nt.link(old, x.inputs[6]); nt.link(t.outputs['Color'], x.inputs[7]); nt.link(x.outputs[2], I['Emission Color']); bake_sock(m, x.inputs[0], value)


def sky(stops, sun=None, sun_color='#ffb060', glow=(60, 2.0, 7, .35), power=1.0):
    """A painted sky: colours by height [[sin(elevation), '#hex']…], and the sun's glow round a direction."""
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = NT(w.node_tree); bg = nt.nt.nodes['Background']; d = nt.n('TexCoord').outputs['Generated']; z = nt.n('SeparateXYZ', Vector=d).outputs[2]
    lo, hi = stops[0][0], stops[-1][0]; c = nt.ramp(nt.math('DIVIDE', nt.math('SUBTRACT', z, lo), hi - lo, clamp=True), [((p - lo) / (hi - lo), lin(h)) for p, h in stops], 'EASE')
    if sun:
        s = Vector(sun).normalized(); dt = nt.n('VectorMath', _operation='DOT_PRODUCT'); nt.link(d, dt.inputs[0]); dt.inputs[1].default_value = s; q = nt.math('MAXIMUM', dt.outputs['Value'], 0.0); k = nt.math('ADD', nt.math('MULTIPLY', nt.math('POWER', q, glow[0]), glow[1]), nt.math('MULTIPLY', nt.math('POWER', q, glow[2]), glow[3]))
        e = nt.n('VectorMath', _operation='SCALE'); e.inputs[0].default_value = lin(sun_color)[:3]; nt.link(k, e.inputs['Scale']); a = nt.n('VectorMath', _operation='ADD'); nt.link(c, a.inputs[0]); nt.link(e.outputs[0], a.inputs[1]); c = a.outputs[0]
    nt.link(c, bg.inputs[0]); bg.inputs[1].default_value = power; return w


# ── light and place ────────────────────────────────────────────────────────────
def area(name, loc, size, power, look=(0, 0, 0), color='#ffffff', shape='RECTANGLE', cam=False, glossy=True, spread=180):
    l = D.lights.new(name, 'AREA'); l.shape = shape; l.size, l.size_y = size; l.energy = power; l.color = lin(color)[:3]; l.spread = rad(spread); o = D.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; o.visible_glossy = glossy; return o


def panel(name, loc, size, strength, look=(0, 0, 0), color='#ffffff', fall=0.35, diffuse=False):
    """A softbox that is seen in reflections (and lights if diffuse=True): bright in the middle, soft at the edges: the long highlights of product films."""
    me = D.meshes.new(name); w, h = size; me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); nt.nt.nodes.clear()
    g = nt.n('TexCoord').outputs['Object']; sp = nt.n('SeparateXYZ', Vector=g); e = 1.0
    ax = nt.math('MULTIPLY', nt.math('ABSOLUTE', sp.outputs[0]), 2 / w); ay = nt.math('MULTIPLY', nt.math('ABSOLUTE', sp.outputs[1]), 2 / h)
    fx = nt.n('MapRange', Value=ax, From__Min=1.0, From__Max=1.0 - fall, _interpolation_type='SMOOTHSTEP').outputs[0]; fy = nt.n('MapRange', Value=ay, From__Min=1.0, From__Max=1.0 - fall, _interpolation_type='SMOOTHSTEP').outputs[0]
    em = nt.n('Emission', Color=lin(color), Strength=nt.math('MULTIPLY', nt.math('MULTIPLY', fx, fy), strength)); ge = nt.n('NewGeometry'); tr = nt.n('BsdfTransparent'); mx = nt.n('MixShader', Fac=ge.outputs['Backfacing']); nt.link(em.outputs[0], mx.inputs[1]); nt.link(tr.outputs[0], mx.inputs[2]); out = nt.n('OutputMaterial'); nt.link(mx.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = 'AUTO' if diffuse else 'NONE'; o = add(name, me, [m]); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False; o.visible_shadow = False; o.visible_diffuse = diffuse; return o


def flag(name, loc, size, look=(0, 0, 0), color='#050406'):
    """A black card that only reflections see: it draws the dark edges and lines that make metal and lacquer look solid in a bright room."""
    w, h = size; me = D.meshes.new(name); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); nt.nt.nodes.clear()
    nt.link(nt.n('Emission', Color=lin(color), Strength=1.0).outputs[0], nt.n('OutputMaterial').inputs[0]); m.cycles.emission_sampling = 'NONE'; o = add(name, me, [m]); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('Z', 'Y').to_euler()
    o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False; return o


def window(loc, look, size=(5, 7), panes=(2, 3), bar=.28, power=9000, color='#ffe9c8', dist=9.0, r=.16, turn=0):
    """Sun through a window: a small strong light behind a frame that only throws shadows; bright panes fall across the wall and the floor."""
    l = D.lights.new('sunny', 'SPOT'); l.energy = power; l.color = lin(color)[:3]; l.shadow_soft_size = r; l.spot_size = rad(70); l.spot_blend = 0.1; o = D.objects.new('sunny', l); bpy.context.collection.objects.link(o); o.location = loc; o.visible_glossy = False
    d = (Vector(look) - Vector(loc)).normalized(); q = d.to_track_quat('-Z', 'Y'); o.rotation_euler = q.to_euler(); w, h = size; W = 60
    loops = [[(-W, -W), (W, -W), (W, W), (-W, W)]]; pw, ph = (w - bar * (panes[0] - 1)) / panes[0], (h - bar * (panes[1] - 1)) / panes[1]
    loops += [[(x, y), (x + pw, y), (x + pw, y + ph), (x, y + ph)] for i in range(panes[0]) for j in range(panes[1]) for x, y in [(-w / 2 + i * (pw + bar), -h / 2 + j * (ph + bar))]]
    f = add('window', curve_mesh('window', loops, .02), [mat('window', '#000000', rough=1)]); f.location = Vector(loc) + d * dist; f.rotation_euler = (q @ Euler((0, 0, rad(turn))).to_quaternion()).to_euler(); f.visible_camera = f.visible_glossy = f.visible_diffuse = f.visible_transmission = False; return o


def world(color='#ffffff', power=0.5, hdri=None, hdri_power=0.6, turn=0, cam=None):
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = NT(w.node_tree); bg = nt.nt.nodes['Background']
    if hdri:
        et = nt.n('TexEnvironment', _image=D.images.load(os.path.join(ROOT, 'assets/hdri', hdri))); mp = nt.n('Mapping', Vector=nt.n('TexCoord').outputs['Generated'], Rotation=(0, 0, rad(turn))); nt.link(mp.outputs[0], et.inputs[0]); nt.link(et.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = hdri_power
    else: bg.inputs[0].default_value = lin(color); bg.inputs[1].default_value = power
    if cam:
        cb = nt.n('Background', Color=lin(cam)); lp = nt.n('LightPath'); mx = nt.n('MixShader', Fac=lp.outputs['Is Camera Ray']); nt.link(bg.outputs[0], mx.inputs[1]); nt.link(cb.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], nt.nt.nodes['World Output'].inputs[0])
    return w


def cove(m, w=80, front=-30, back_=14, r=9, h=40, z=0.0):
    """A studio floor that rolls up into its wall without an edge."""
    prof = [(front, z), (back_ - r, z)] + [(back_ - r + r * math.sin(rad(a)), z + r - r * math.cos(rad(a))) for a in range(4, 91, 4)] + [(back_, z + h)]
    vs = [(x, y, zz) for y, zz in prof for x in (-w / 2, w / 2)]; fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]; me = D.meshes.new('cove'); me.from_pydata(vs, [], fs); return add('cove', me, [m], smooth_=True)


# ── camera ─────────────────────────────────────────────────────────────────────
def camera(keys, dur, blur=0.07, fstop=None, focus=None, shutter=0.5, roll=None, shake=None, ease='io', rise=None):
    """keys [[t, px, py, pz, tx, ty, tz, lens, ease]…]: position, target and lens (36 mm tall sensor), eased from key to key and then rounded in time (blur, seconds)
    so speed never jumps. fstop: number or [[t, f]…]; focus: None = the target, or [[t, x, y, z]…]; shake [[t, amount]…]: small impacts.
    rise: the picture is lifted by this part of its height (number or [[t, part]…]), a lens shift: words stay above TikTok's own text and nothing else changes."""
    keys = [k if isinstance(k[-1], str) else [*k, ease] for k in keys]; a = track(keys, dur, blur); N = len(a); cd = D.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = 0.02; cd.clip_end = 500
    cam = D.objects.new('cam', cd); bpy.context.collection.objects.link(cam); bpy.context.scene.camera = cam; rl = track(roll, dur, blur)[:, 0] if roll else np.zeros(N); P, T = a[:, :3].copy(), a[:, 3:6]
    ms = []; rng = np.random.default_rng(3); ph = rng.uniform(0, 6.28, 6)
    for f in range(N):
        p, t = Vector(P[f]), Vector(T[f]); q = (t - p).to_track_quat('-Z', 'Y'); tt = f / FPS; dx = dy = 0.0
        for s in (shake or []):
            if tt >= s[0]: u = tt - s[0]; e = .8 * s[1] * math.exp(-u * 7) * smooth(u / .05); dx += .8 * e * math.sin(u * 31); dy += e * math.sin(u * 37)      # it starts from rest: a blow is felt, the picture never jumps
        q = q @ Euler((dy, dx, rad(rl[f]))).to_quaternion(); ms.append(Matrix.LocRotScale(p, q, None))
    bake_mats(cam, ms); bake(cd, 'lens', a[:, 6]); cd.dof.use_dof = fstop is not None
    if rise: bake(cd, 'shift_y', -(track(rise, dur, blur)[:, 0] if isinstance(rise, list) else np.full(N, float(rise))))
    if fstop is not None:
        fs = track(fstop, dur, blur)[:, 0] if isinstance(fstop, list) else np.full(N, float(fstop)); bake(cd, 'dof.aperture_fstop', fs); fp = track(focus, dur, blur) if focus else T
        d = [max(0.05, (Vector(fp[f]) - Vector(P[f])).dot((Vector(T[f]) - Vector(P[f])).normalized())) for f in range(N)]; bake(cd, 'dof.focus_distance', np.array(d)); cd.dof.aperture_blades = 9
    sc = bpy.context.scene; sc.render.use_motion_blur = shutter > 0; sc.render.motion_blur_shutter = shutter or 0.5; cam['path'] = 1; return cam, a


# ── render ─────────────────────────────────────────────────────────────────────
TRANSP = 8
def run(build, dur, samples=4, look='Khronos PBR Neutral', contrast='None', exposure=0.1, bounces=3, noise=0.05, light_tree=False, quality='BALANCED', passes=None):
    arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d; t0 = time.time()
    for o in list(D.objects): D.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene; r = sc.render; r.fps = FPS; N = round(dur * FPS); sc.frame_start, sc.frame_end = 1, N; build()
    r.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = int(arg('--samples', samples)); cy.use_adaptive_sampling = '--noadapt' not in sys.argv; cy.adaptive_threshold = float(arg('--noise', noise)); cy.adaptive_min_samples = min(8, cy.samples); cy.use_light_tree = light_tree and '--notree' not in sys.argv
    cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.denoising_prefilter = arg('--pre', 'ACCURATE'); cy.denoising_quality = arg('--dq', quality); cy.sample_clamp_indirect = 6.0; cy.blur_glossy = 0.6; cy.seed = 0; cy.use_animated_seed = True
    bounces = int(arg('--bounces', bounces)); cy.max_bounces = bounces; cy.diffuse_bounces = int(arg('--diffuse', 1)); cy.glossy_bounces = 3; cy.transmission_bounces = bounces; cy.transparent_max_bounces = int(arg('--transp', TRANSP)); cy.caustics_reflective = cy.caustics_refractive = False
    rw = int(arg('--width', 1080)); r.resolution_x, r.resolution_y, r.resolution_percentage = rw, int(arg('--height', round(rw * 16 / 9))), int(arg('--scale', 100)); r.use_persistent_data = True; r.film_transparent = '--alpha' in sys.argv; r.dither_intensity = 1.0; r.filter_size = 1.3; r.threads_mode = 'FIXED' if arg('--threads') else 'AUTO'
    if arg('--threads'): r.threads = int(arg('--threads'))
    if '--noblur' in sys.argv: r.use_motion_blur = False
    if arg('--border'): r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = [float(x) for x in arg('--border').split(',')]; r.use_border = True; r.use_crop_to_border = False      # only this part is drawn, the rest stays empty
    vs = sc.view_settings; vs.view_transform = arg('--view', look); vs.look = arg('--look', contrast) if arg('--look', contrast) == 'None' or not vs.view_transform.startswith('AgX') else 'AgX - ' + arg('--look', contrast); vs.exposure = float(arg('--exposure', exposure))
    im = r.image_settings; im.file_format = 'PNG'; im.color_mode = 'RGBA' if '--alpha' in sys.argv else 'RGB'; im.color_depth = '8'; im.compression = 40; out = arg('--out'); os.makedirs(out, exist_ok=True)
    if arg('--save'): bpy.ops.wm.save_as_mainfile(filepath=arg('--save'))
    fr = [int(x) for x in arg('--frames', f'0,{N},1').split(',')] if '--list' not in sys.argv else None; todo = [int(x) for x in arg('--list').split(',')] if fr is None else range(fr[0], fr[1], fr[2] if len(fr) > 2 else 1); print(f'built in {time.time() - t0:.1f}s', flush=True)
    for i in todo:
        f = os.path.join(out, f'f{i:05d}.png'); lk = f + '.lock'
        if os.path.exists(f): continue
        try: os.close(os.open(lk, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        t1 = time.time(); sc.frame_set(i + 1); r.filepath = f[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(f[:-4] + '.part.png', f); os.remove(lk); print(f'frame {i} {time.time() - t1:.1f}s', flush=True)
