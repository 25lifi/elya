"""The shop's hero picture for m15: a solitaire standing in silk, path-traced. One continuous take; every value is a function of the time s on the page.
 .venv3d/bin/python ring.py OUTDIR --t=0,1.5 | --range=a:b --fps=30  [--w=1280 --h=800] [--crop=x0,x1,y0,y1] [--spp=96] [--cloth=c.npz]   → rNNNNN.png"""
import bpy, bmesh, sys, os, math, time, numpy as np
from mathutils import Vector, Matrix, Euler
A = {a[2:].split('=')[0]: a.split('=', 1)[1] if '=' in a else '1' for a in sys.argv[2:] if a.startswith('--')}; OUT = sys.argv[1]; D = bpy.data
W, H, SPP = int(A.get('w', 1280)), int(A.get('h', 800)), int(A.get('spp', 96)); HERE = os.path.dirname(os.path.abspath(__file__)); rad = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
clamp = lambda u, a=0., b=1.: max(a, min(b, u)); lerp = lambda a, b, u: a + (b - a) * u
def sm(a, b, t): u = clamp((t - a) / (b - a)); return u * u * u * (u * (6 * u - 15) + 10)
def lin(h): v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]


# ── materials ────────────────────────────────────────────────────────────────
class Mat:
    def __init__(s, name, **k):
        s.m = D.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.n = s.t.nodes; s.b = next(x for x in s.n if x.type == 'BSDF_PRINCIPLED'); [s.set(a, v) for a, v in k.items()]
    def set(s, a, v): i = s.b.inputs[a.replace('_', ' ')]; i.default_value = (*v, 1) if isinstance(v, (list, tuple)) and len(v) == 3 and i.type == 'RGBA' else v; return s
    def node(s, t, **k): x = s.n.new('ShaderNode' + t); [setattr(x, a, v) for a, v in k.items()]; return x
    def link(s, a, b): s.t.links.new(a, b)
GOLD = Mat('gold', Base_Color=(1.0, .60, .235), Metallic=1., Roughness=.055)
def engrave(png, span=rad(40), half=.175):
    """Cuts the name into the inside of the foot: angle along the hoop and distance across it pick the point of the mask. Returns the value that uncovers it, right to left."""
    m = GOLD; tc = m.node('TexCoord'); sp = m.node('SeparateXYZ'); m.link(tc.outputs['Object'], sp.inputs[0]); M = lambda op, a, b=None, c=None: (lambda x: ([m.link(v, x.inputs[i]) if hasattr(v, 'is_linked') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b, c)) if v is not None], x.outputs[0])[1])(m.node('Math', operation=op))
    X, Y, Z = (sp.outputs[i] for i in range(3)); an = M('ARCTAN2', X, M('MULTIPLY', Z, -1.)); u = M('MULTIPLY_ADD', an, .5 / span, .5); v = M('MULTIPLY_ADD', Y, .5 / half, .5); r = M('SQRT', M('ADD', M('MULTIPLY', X, X), M('MULTIPLY', Z, Z))); cx = m.node('CombineXYZ'); m.link(u, cx.inputs[0]); m.link(v, cx.inputs[1])
    im = m.node('TexImage'); im.image = D.images.load(png); im.image.colorspace_settings.name = 'Non-Color'; im.extension = 'CLIP'; im.interpolation = 'Cubic'; m.link(cx.outputs[0], im.inputs[0]); rv = m.node('Value'); rv.outputs[0].default_value = 2.
    on = M('MULTIPLY', M('LESS_THAN', r, 1.052), M('SMOOTHSTEP' if 0 else 'GREATER_THAN', u, M('SUBTRACT', 1., rv.outputs[0]))); k = M('MULTIPLY', im.outputs[0], on); bp = m.node('Bump'); bp.invert = True; bp.inputs['Strength'].default_value = 1.; bp.inputs['Distance'].default_value = .016; m.link(k, bp.inputs['Height']); m.link(bp.outputs[0], m.b.inputs['Normal'])
    mx = m.node('Mix', data_type='RGBA'); mx.inputs[6].default_value = m.b.inputs['Base Color'].default_value; mx.inputs[7].default_value = (.030, .010, .003, 1); m.link(k, mx.inputs[0]); m.link(mx.outputs[2], m.b.inputs['Base Color']); inn = M('LESS_THAN', r, 1.052); m.link(M('MULTIPLY_ADD', k, .3, M('MULTIPLY_ADD', inn, .085, .055)), m.b.inputs['Roughness']); return rv.outputs[0]
GEM = Mat('gem', Base_Color=(1, 1, 1), Transmission_Weight=1., Roughness=0., IOR=2.05, Transmission_Dispersion_Scale=1., Transmission_Dispersion_Abbe_Number=22.)
PAVE = Mat('pave', Base_Color=(1, 1, 1), Transmission_Weight=1., Roughness=0., IOR=2.1, Transmission_Dispersion_Scale=1., Transmission_Dispersion_Abbe_Number=26.)
SILK = Mat('silk', Roughness=.36, Anisotropic=.6, Specular_IOR_Level=.7, Sheen_Weight=.25, Sheen_Roughness=.4, Metallic=.18)
def dye(m):
    """Two colours of silk; the second spreads out from the ring as its radius grows."""
    g = m.node('NewGeometry'); ln = m.node('VectorMath', operation='LENGTH'); m.link(g.outputs['Position'], ln.inputs[0]); nz = m.node('TexNoise'); nz.inputs['Scale'].default_value = .55; nz.inputs['Detail'].default_value = 3; m.link(g.outputs['Position'], nz.inputs['Vector']); ad = m.node('Math', operation='MULTIPLY_ADD'); m.link(nz.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 3.4; m.link(ln.outputs['Value'], ad.inputs[2]); mr = m.node('MapRange', interpolation_type='SMOOTHERSTEP'); m.link(ad.outputs[0], mr.inputs['Value']); mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0; mx = m.node('Mix', data_type='RGBA'); m.link(mr.outputs[0], mx.inputs[0]); m.link(mx.outputs[2], m.b.inputs['Base Color']); m.link(mx.outputs[2], m.b.inputs['Sheen Tint'])
    def f(a, b, r): mx.inputs[6].default_value = (*a, 1); mx.inputs[7].default_value = (*b, 1); mr.inputs['From Min'].default_value = r - .9; mr.inputs['From Max'].default_value = r
    return f


def add(name, me, m, parent=None, smooth=True):
    o = D.objects.new(name, me); C.objects.link(o); me.materials.append(m.m); o.parent = parent
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o


# ── a brilliant: the stone is what is left of a cylinder after every facet plane has cut it ─────────────────────────────────────
def brilliant(nseg=64, table=.56, ca=34.5, pa=40.9, star=.5, gird=.03, low=.78, oval=1.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=nseg, radius1=1, radius2=1, depth=2.4)
    def cut(p, n): g = bm.verts[:] + bm.edges[:] + bm.faces[:]; r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=p, plane_no=n, clear_outer=True, dist=1e-6); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]; e and bmesh.ops.holes_fill(bm, edges=e, sides=0)
    def tri(a, b, c, up): n = (b - a).cross(c - a).normalized(); return a, (n if n.z * up > 0 else -n)
    az = lambda k, r, z: Vector((r * math.cos(rad(k)), r * math.sin(rad(k)), z)); tc, tp = math.tan(rad(ca)), math.tan(rad(pa)); zt = gird + (1 - table) * tc; te = table * math.cos(rad(22.5)); rs = te + star * (1 - te); zs = zt - (rs - te) * math.tan(rad(21))
    cut(Vector((0, 0, zt)), Vector((0, 0, 1))); tip = lambda k: az(k, rs, zs); Q = lambda k: az(k, .0001 + (1 - low), -gird - (1 - (1 - low) * math.cos(rad(22.5))) * tp)
    for i in range(8):
        k = i * 45; cut(az(k, 1, gird), Vector((math.sin(rad(ca)) * math.cos(rad(k)), math.sin(rad(ca)) * math.sin(rad(k)), math.cos(rad(ca))))); cut(az(k, 1, -gird), Vector((math.sin(rad(pa)) * math.cos(rad(k)), math.sin(rad(pa)) * math.sin(rad(k)), -math.cos(rad(pa)))))
        cut(*tri(az(k, table, zt), az(k + 45, table, zt), tip(k + 22.5), 1))
        for d in (0, 22.5): a, b = az(k + d, 1, 0), az(k + d + 22.5, 1, 0); up, dn = Vector((0, 0, gird)), Vector((0, 0, -gird)); cut(*tri(a + up, b + up, tip(k + 22.5), 1)); cut(*tri(a + dn, b + dn, Q(k + 22.5), -1))
    bmesh.ops.scale(bm, vec=(oval, 1, 1), verts=bm.verts[:]); bmesh.ops.dissolve_limit(bm, angle_limit=rad(.3), verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = D.meshes.new('gem'); bm.to_mesh(me); bm.free(); return me


# ── the band: a comfort-fit hoop, wide at the foot and drawn in under the stone. Angle 0 = foot (−z), π = stone (+z); its axis is y ──────────
R0 = 1.0
def band():
    n, m = 360, 40; V, F, U = [], [], []
    for i in range(n):
        a = 2 * math.pi * i / n; top = .5 - .5 * math.cos(a); w = lerp(.255, .135, top ** 1.3); th = lerp(.105, .135, top ** 2)
        for j in range(m):
            b = 2 * math.pi * j / m; c, s = math.cos(b), math.sin(b); p = 2.6; q = (abs(c) ** p + abs(s) ** p) ** (-1 / p); y, r = w * q * c, q * s
            r = R0 + .055 + (r * th * .62 + .012 if r > 0 else r * .055 * (1 - .15 * (y / w) ** 2)); V.append((r * math.sin(a), y, -r * math.cos(a)))
    for i in range(n):
        for j in range(m): F.append((i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m))
    me = D.meshes.new('band'); me.from_pydata(V, [], F); me.validate(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); return me


def tube(pts, radii, seg=20):
    """A smooth rod through these points (Catmull-Rom), round at both ends."""
    P = [Vector(p) for p in pts]; Q, R = [], []; n = 14
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n + (i == len(P) - 2)): u = k / n; Q.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)); R.append(lerp(radii[i], radii[i + 1], u))
    T0 = (Q[1] - Q[0]).normalized(); T1 = (Q[-1] - Q[-2]).normalized(); r0, r1 = R[0], R[-1]
    Q = [Q[0] - T0 * r0 * math.cos(x) for x in (0.05, .5, 1.0)] + Q + [Q[-1] + T1 * r1 * math.cos(x) for x in (1.0, .5, .05)]; R = [r0 * math.sin(x) for x in (.05, .5, 1.0)] + R + [r1 * math.sin(x) for x in (1.0, .5, .05)]
    V, F = [], []; up = Vector((0, 1, 0)) if abs(T0.y) < .9 else Vector((1, 0, 0)); N = T0.cross(up).normalized()
    for i, q in enumerate(Q):
        t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized(); N = (N - t * N.dot(t)).normalized(); B = t.cross(N); V += [tuple(q + (N * math.cos(2 * math.pi * j / seg) + B * math.sin(2 * math.pi * j / seg)) * R[i]) for j in range(seg)]
    for i in range(len(Q) - 1): F += [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for j in range(seg)]
    F += [tuple(range(seg))[::-1], tuple((len(Q) - 1) * seg + j for j in range(seg))]; me = D.meshes.new('rod'); me.from_pydata(V, [], F); return me


def ring():
    E = D.objects.new('ring', None); C.objects.link(E); b = add('band', band(), GOLD, E); r = .50; ov = 1.24; zg = R0 + .60
    g = add('stone', brilliant(oval=ov), GEM, E, False); g.scale = (r, r, r); g.location = (0, 0, zg)
    for i in range(4):      # claws: from the band, out under the girdle, over the crown
        a = rad(45 + 90 * i); u = Vector((math.cos(a) * ov ** .85, math.sin(a), 0)); u2 = Vector((u.x * .28, u.y * .24, 0)); add('claw', tube([(u2.x, u2.y, R0 + .04), (u.x * r * .60, u.y * r * .60, zg - .30), (u.x * r * 1.015, u.y * r * 1.015, zg - .02), (u.x * r * .985, u.y * r * .985, zg + .055), (u.x * r * .83, u.y * r * .83, zg + .135)], [.050, .044, .040, .042, .030]), GOLD, E)
    for z, k in ((zg - .285, .60), (zg - .13, .84)):        # the two rails of the basket
        n = 72; V, F = [], []; m = 14
        for i in range(n):
            a = 2 * math.pi * i / n; c = Vector((math.cos(a) * ov * r * k, math.sin(a) * r * k, z)); nn = Vector((math.cos(a), math.sin(a) * ov, 0)).normalized()
            for j in range(m): q = 2 * math.pi * j / m; V.append(tuple(c + nn * .026 * math.cos(q) + Vector((0, 0, .030 * math.sin(q)))))
        F = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]; me = D.meshes.new('rail'); me.from_pydata(V, [], F); add('rail', me, GOLD, E)
    sm_ = brilliant(32, table=.58); sm_.materials.append(PAVE.m); bd = D.meshes.new('bead'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); bm.to_mesh(bd); bm.free(); bd.materials.append(GOLD.m); bd.polygons.foreach_set('use_smooth', [True] * len(bd.polygons))
    for s in (-1, 1):       # small stones along both shoulders, each held by beads of gold
        for i in range(9):
            a = math.pi + s * rad(23 + i * 7.35); top = .5 - .5 * math.cos(a); th = lerp(.105, .135, top ** 2); rr = R0 + .055 + th * .62 + .012; q = .058; n = Vector((math.sin(a), 0, -math.cos(a))); M = Matrix.Rotation(math.pi - a, 4, 'Y') if 0 else n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            o = D.objects.new('p', sm_); C.objects.link(o); o.parent = E; o.matrix_local = Matrix.Translation(n * (rr + .006)) @ M @ Matrix.Diagonal((q, q, q, 1))
            for y in (-1, 1):
                a2 = a + s * rad(3.67); n2 = Vector((math.sin(a2), 0, -math.cos(a2))); o = D.objects.new('b', bd); C.objects.link(o); o.parent = E; o.location = n2 * (rr + .008) + Vector((0, y * .044, 0)); o.scale = (.0165,) * 3
    return E


def silk(p):
    z = np.load(p); n = int(z['n']); me = D.meshes.new('silk'); me.from_pydata(z['v'].tolist(), [], z['f'].tolist()); o = add('silk', me, SILK); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2; uv = me.uv_layers.new(name='uv'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.stack([(li % n) / (n - 1), (li // n) / (n - 1)], -1).astype(np.float32).ravel()); return o


def panel(name, loc, look, w, h, e, col=(1, 1, 1), cam=False):
    l = D.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; l.color = col; o = D.objects.new(name, l); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; return o


exec(open(os.path.join(HERE, 'ring_take.py')).read())
