"""The house of m16: the entrance hall of a villa that is not built yet, path-traced. One continuous take; the sun, the lamps, the wall's finish and the camera are functions of the film's clock t.
 .venv3d/bin/python villa.py OUTDIR --t=0,1.5 | --range=a:b[:step] --fps=30  [--w=840 --h=1200] [--crop=x0,x1,y0,y1] [--spp=48]   → rNNNNN.png"""
import bpy, bmesh, sys, os, math, time, random, numpy as np
from mathutils import Vector, Matrix, Euler
A = {a[2:].split('=')[0]: a.split('=', 1)[1] if '=' in a else '1' for a in sys.argv[2:] if a.startswith('--')}; OUT = sys.argv[1]; D = bpy.data; rad = math.radians
W, H, SPP = int(A.get('w', 840)), int(A.get('h', 1200)), int(A.get('spp', 48)); HERE = os.path.dirname(os.path.abspath(__file__)); SC = os.path.join(HERE, 'media', ''); TX = '/home/user/clip-studio/assets/tex/'
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
clamp = lambda u, a=0., b=1.: max(a, min(b, u)); lerp = lambda a, b, u: a + (b - a) * u
def sm(a, b, t): u = clamp((t - a) / (b - a)); return u * u * u * (u * (6 * u - 15) + 10)
def lin(h): v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]


# ── materials: everything is mapped in the world's own metres ────────────────
class Mat:
    def __init__(s, name, col=(.5, .5, .5), rough=.5, metal=0., **k):
        s.m = D.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.n = s.t.nodes; s.b = next(x for x in s.n if x.type == 'BSDF_PRINCIPLED'); s.set('Base_Color', col); s.set('Roughness', rough); s.set('Metallic', metal); [s.set(a, v) for a, v in k.items()]
    def set(s, a, v): i = s.b.inputs[a.replace('_', ' ')]; i.default_value = (*v, 1) if isinstance(v, (list, tuple)) and len(v) == 3 and i.type == 'RGBA' else v; return s
    def node(s, ty, **k): x = s.n.new('ShaderNode' + ty); [setattr(x, a, v) for a, v in k.items()]; return x
    def link(s, a, b): s.t.links.new(a, b)
    def math(s, op, a, b=None, c=None):
        x = s.node('Math', operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if hasattr(v, 'is_linked'): s.link(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def pos(s, scale=(1, 1, 1), rot=(0, 0, 0)): g = s.node('NewGeometry'); m = s.node('Mapping'); m.inputs['Scale'].default_value = scale; m.inputs['Rotation'].default_value = rot; s.link(g.outputs['Position'], m.inputs[0]); return m.outputs[0]
    def img(s, path, v, cs='sRGB'): x = s.node('TexImage', projection='BOX'); x.image = D.images.load(path, check_existing=True); x.image.colorspace_settings.name = cs; x.projection_blend = .08; s.link(v, x.inputs[0]); return x.outputs[0]
    def noise(s, v, scale, detail=4, rough=.55, dist=0.): x = s.node('TexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist; s.link(v, x.inputs['Vector']); return x.outputs[0]
    def ramp(s, f, *st):
        x = s.node('ValToRGB'); e = x.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (p, c) in zip(e, st): q.position = p; q.color = (*c, 1) if len(c) == 3 else c
        s.link(f, x.inputs[0]); return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.node('Mix', data_type='RGBA', blend_type=mode)
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, 'is_linked'): s.link(v, x.inputs[i])
            else: x.inputs[i].default_value = (*v, 1) if isinstance(v, (tuple, list)) and len(v) == 3 else v
        return x.outputs[2]
    def bump(s, h, dist=.002, strength=.6): b = s.node('Bump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; s.link(h, b.inputs['Height']); s.link(b.outputs[0], s.b.inputs['Normal'])
def travertine(m, v):       # warm beds of stone, darker seams, small pores in rows
    warp = m.noise(v, .8, 3); w2 = m.node('VectorMath', operation='ADD'); m.link(v, w2.inputs[0]); c = m.node('CombineXYZ'); m.link(m.math('MULTIPLY', warp, .16), c.inputs[2]); m.link(c.outputs[0], w2.inputs[1])
    st = m.node('Mapping'); st.inputs['Scale'].default_value = (.35, .35, 9.); m.link(w2.outputs[0], st.inputs[0]); a = m.noise(st.outputs[0], 1.1, 7, .62); st2 = m.node('Mapping'); st2.inputs['Scale'].default_value = (3.2, 3.2, 26.); m.link(w2.outputs[0], st2.inputs[0]); p = m.noise(st2.outputs[0], 2.2, 3, .6)
    col = m.ramp(a, (.28, lin('#b59b7c')), (.45, lin('#cfb999')), (.58, lin('#dccab0')), (.76, lin('#c9b191'))); pore = m.ramp(p, (.30, (0, 0, 0)), (.37, (1, 1, 1))); return m.mix(1., col, m.mix(.55, (1, 1, 1), pore, 'MULTIPLY'), 'MULTIPLY'), pore
DEEP = ('#03110c', '#0a3023', '#15503a', '#2f7259', '#5f9a80'); RICH = ('#0b402f', '#15634a', '#247e61', '#449d80', '#8dc9b1')
def green(m, v, cs=DEEP):   # green marble with pale veins
    q = m.node('VectorMath', operation='ADD'); n0 = m.node('TexNoise'); n0.inputs['Scale'].default_value = .8; n0.inputs['Detail'].default_value = 2.5; m.link(v, n0.inputs['Vector']); k = m.node('VectorMath', operation='SCALE'); k.inputs['Scale'].default_value = .55; m.link(n0.outputs[1], k.inputs[0]); m.link(v, q.inputs[0]); m.link(k.outputs[0], q.inputs[1]); u = q.outputs[0]
    def net(sc, w, seed, br):       # a broken network of thin veins, wider here and hairline there
        o = m.node('VectorMath', operation='ADD'); m.link(u, o.inputs[0]); o.inputs[1].default_value = (seed, seed * 1.7, seed * .6); x = m.node('TexVoronoi', feature='DISTANCE_TO_EDGE'); x.inputs['Scale'].default_value = sc; m.link(o.outputs[0], x.inputs['Vector']); k = m.math('MULTIPLY_ADD', m.noise(v, sc * 1.3, 3), 2.2, -.55); e = m.math('MAXIMUM', m.math('MULTIPLY', k, w), .0015); y = m.math('SUBTRACT', 1., m.math('DIVIDE', x.outputs[0], e)); y = m.math('MAXIMUM', y, 0.); return m.math('MULTIPLY', m.math('POWER', y, .6), m.ramp(m.noise(v, sc * .8, 2), (br, (0, 0, 0)), (br + .12, (1, 1, 1))))
    base = m.ramp(m.noise(u, 1.5, 9, .66), *zip((.30, .48, .62, .76, .90), map(lin, cs))); ve = m.math('ADD', m.math('ADD', net(.62, .021, 3.1, .36), m.math('MULTIPLY', net(1.7, .014, 7.7, .42), .7)), m.math('MULTIPLY', net(4.6, .016, 1.3, .48), .45)); return m.mix(m.math('MINIMUM', m.math('MULTIPLY', ve, .80), .84), base, lin('#dfe8dc'))
def joints(m, col, su, sv, ax, w=.0025, dark=.35):
    """Fine joints between big slabs, on the two axes of the wall or floor; each slab a touch lighter or darker."""
    g = m.node('NewGeometry'); sp = m.node('SeparateXYZ'); m.link(g.outputs['Position'], sp.inputs[0]); L = []; ids = []
    for a, s in zip(ax, (su, sv)):
        u = m.math('DIVIDE', sp.outputs[a], s); f = m.math('FRACT', u); L.append(m.math('LESS_THAN', m.math('MINIMUM', f, m.math('SUBTRACT', 1., f)), w / s)); ids.append(m.math('FLOOR', u))
    j = m.math('MAXIMUM', *L); wn = m.node('TexWhiteNoise', noise_dimensions='2D'); c = m.node('CombineXYZ'); m.link(ids[0], c.inputs[0]); m.link(ids[1], c.inputs[1]); m.link(c.outputs[0], wn.inputs['Vector']); tone = m.math('MULTIPLY_ADD', wn.outputs[0], .16, .90); cc = m.node('CombineColor'); [m.link(tone, cc.inputs[i]) for i in range(3)]; return m.mix(j, m.mix(1., col, cc.outputs[0], 'MULTIPLY'), [x * dark for x in (.5, .42, .34)]), j, c.outputs[0]

FLOOR = Mat('floor', rough=.17, Specular_IOR_Level=.5); v = FLOOR.pos((1, 1, 1), (rad(90), 0, 0)); c_, p_ = travertine(FLOOR, FLOOR.pos((.8, .8, .8), (rad(82), 0, rad(12)))); c_ = FLOOR.mix(.62, c_, lin('#cfc0a8')); c_, j_, _ = joints(FLOOR, c_, 1.35, 1.35, (0, 1)); FLOOR.link(c_, FLOOR.b.inputs['Base Color']); FLOOR.link(FLOOR.math('MULTIPLY_ADD', FLOOR.noise(FLOOR.pos(), 3., 4), .16, .09), FLOOR.b.inputs['Roughness'])
PLAS = Mat('plaster', rough=.82); n_ = PLAS.noise(PLAS.pos(), 1.6, 6); PLAS.link(PLAS.ramp(n_, (.3, lin('#ddccb4')), (.7, lin('#ebdfcb'))), PLAS.b.inputs['Base Color']); PLAS.bump(PLAS.noise(PLAS.pos(), 24, 6), .0025, .5)
OAKD = Mat('dark wood', rough=.42); t_ = OAKD.img(TX + 'smoked_walnut_veneer/diff.jpg', OAKD.pos((.55, .55, .55), (0, rad(90), 0))); OAKD.link(OAKD.mix(1., t_, lin('#8a6a4e'), 'MULTIPLY'), OAKD.b.inputs['Base Color'])
SLAT = Mat('slats', rough=.45); t_ = SLAT.img(TX + 'smoked_walnut_veneer/diff.jpg', SLAT.pos((.5, .5, .5), (0, 0, rad(90)))); SLAT.link(SLAT.mix(1., t_, lin('#a98866'), 'MULTIPLY'), SLAT.b.inputs['Base Color'])
SCREEN = Mat('mashrabiya', rough=.40); t_ = SCREEN.img(TX + 'black_walnut_veneer_02/diff.jpg', SCREEN.pos((.9, .9, .9))); SCREEN.link(SCREEN.mix(1., t_, lin('#a58468'), 'MULTIPLY'), SCREEN.b.inputs['Base Color'])
BRASS = Mat('brass', (.80, .55, .25), .20, 1.); BASIN = Mat('basin', rough=.25); BASIN.link(BASIN.mix(.35, green(BASIN, BASIN.pos()), lin('#0b2c22')), BASIN.b.inputs['Base Color']); STONE = Mat('stone', rough=.55); STONE.link(travertine(STONE, STONE.pos())[0], STONE.b.inputs['Base Color'])
WATER = Mat('water', (1, 1, 1), 0., Transmission_Weight=1., IOR=1.33); wn_ = WATER.node('TexNoise', noise_dimensions='4D'); wn_.inputs['Scale'].default_value = 2.6; wn_.inputs['Detail'].default_value = 2; WATER.link(WATER.pos(), wn_.inputs['Vector']); WATER.bump(wn_.outputs[0], .010, .16)
# the wall whose finish the visitor changes: travertine → green marble, spreading from where it was touched
WALL = Mat('finish', rough=.3); vw = WALL.pos(); ta, po = travertine(WALL, vw); ta, ja, _ = joints(WALL, ta, 1.4, 2.1, (1, 2)); gm = green(WALL, WALL.pos((.8, .8, .8), (rad(35), 0, 0)), RICH); gm, jb, _ = joints(WALL, gm, 1.4, 2.1, (1, 2), .002, .1); wd = WALL.img(TX + 'black_walnut_veneer_02/diff.jpg', WALL.pos((.6, .6, .6), (rad(90), 0, 0)))
wd = WALL.mix(1., wd, lin('#c7a27c'), 'MULTIPLY')
def spread():
    g = WALL.node('NewGeometry'); d = WALL.node('VectorMath', operation='DISTANCE'); WALL.link(g.outputs['Position'], d.inputs[0]); d.inputs[1].default_value = TAP; r = WALL.math('MULTIPLY_ADD', WALL.noise(vw, 1.1, 5), 1.7, d.outputs['Value']); R = WALL.node('Value'); R.outputs[0].default_value = -9; x = WALL.node('MapRange'); WALL.link(r, x.inputs[0]); WALL.link(R.outputs[0], x.inputs[2]); WALL.link(WALL.math('SUBTRACT', R.outputs[0], .28), x.inputs[1]); x.inputs[3].default_value = 1; x.inputs[4].default_value = 0; return x.outputs[0], R.outputs[0]
TAP = (3.5, 6.2, 1.9); f1, R1 = spread(); WALL.link(WALL.mix(f1, ta, gm), WALL.b.inputs['Base Color']); WALL.link(WALL.math('MULTIPLY_ADD', f1, -.26, .34), WALL.b.inputs['Roughness'])
def glow(name, col, k): m = Mat(name, (0, 0, 0)); m.set('Emission_Color', col); m.set('Emission_Strength', k); return m
WARM = (1., .70, .42); COVE = glow('cove', WARM, 0); RINGL = glow('ringlight', (1., .80, .58), 0); NICHE = glow('niche', WARM, 0)


# ── building ─────────────────────────────────────────────────────────────────
def link(name, me, m, loc=(0, 0, 0), rot=(0, 0, 0), smooth=0, par=None):
    o = D.objects.new(name, me); C.objects.link(o); o.location = loc; o.rotation_euler = rot; o.parent = par
    if m and not me.materials: me.materials.append(m.m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=rad(smooth))
    return o
def box(name, m, x0, x1, y0, y1, z0, z1, bv=.006):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((lerp(x0, x1, v.co.x + .5), lerp(y0, y1, v.co.y + .5), lerp(z0, z1, v.co.z + .5)))) for v in bm.verts]
    if bv: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bv, .45 * min(x1 - x0, y1 - y0, z1 - z0)), segments=2, profile=.5, affect='EDGES')
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); return link(name, me, m)
HX, YE, HZ = 3.5, 13.0, 6.4          # half the hall's width, the far wall, the ceiling
def star_screen(w, h, cell=.44, strap=.019, dep=.045):
    """A mashrabiya: eight-pointed stars with crosses between, a small star and spokes inside each, in a frame. Lies in x (width) and z (height)."""
    P, F = [], []
    def bar(a, b, s=strap):
        a, b = Vector(a), Vector(b); d = (b - a); L = d.length
        if L < 1e-5: return
        d /= L; n = Vector((-d.y, d.x)) * s / 2; a, b = a - d * s * .3, b + d * s * .3; k = len(P)
        for y in (-dep / 2, dep / 2): P.extend([(q.x, y, q.y) for q in (a + n, b + n, b - n, a - n)])
        F.extend([(k, k + 1, k + 2, k + 3), (k + 7, k + 6, k + 5, k + 4)] + [(k + i, k + 4 + i, k + 4 + (i + 1) % 4, k + (i + 1) % 4) for i in range(4)])
    nx, nz = round(w / cell), round(h / cell); cx, cz = w / nx, h / nz; ri = math.cos(rad(45)) / math.cos(rad(22.5)); pt = lambda o, r, a, sx=1, sz=1: (o[0] + r * math.cos(rad(a)) * sx, o[1] + r * math.sin(rad(a)) * sz)
    for i in range(nx):
        for j in range(nz):
            o = (-w / 2 + (i + .5) * cx, (j + .5) * cz); R = cx / 2; k = cz / cx
            for q in range(16): r0, r1 = (R if q % 2 == 0 else R * ri), (R if q % 2 else R * ri); bar(pt(o, r0, 22.5 * q, 1, k), pt(o, r1, 22.5 * (q + 1), 1, k))
            rr = R * .40
            for q in range(16): r0, r1 = (rr if q % 2 == 0 else rr * ri), (rr if q % 2 else rr * ri); bar(pt(o, r0, 22.5 * q, 1, k), pt(o, r1, 22.5 * (q + 1), 1, k), strap * .7)
            for q in range(8): bar(pt(o, rr, 45 * q, 1, k), pt(o, R if q % 2 == 0 else R, 45 * q, 1, k), strap * .7)
    for a, b in (((-w / 2, 0), (w / 2, 0)), ((-w / 2, h), (w / 2, h)), ((-w / 2, 0), (-w / 2, h)), ((w / 2, 0), (w / 2, h))): bar(a, b, .075)
    me = D.meshes.new('screen'); me.from_pydata(P, [], F); me.materials.append(SCREEN.m); return me
def prop(name, loc, scale=1., rz=0, keep=None):
    b4 = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{SC}ph/{name}/{name}.gltf'); new = [o for o in D.objects if o not in b4]; E = D.objects.new(name, None); C.objects.link(E)
    for o in new:
        if o.parent is None: o.parent = E
    ms = [o for o in new if o.type == 'MESH']; bpy.context.view_layer.update(); print(name, [(o.name, [round(v, 2) for v in o.matrix_world.translation], [round(v, 2) for v in o.dimensions]) for o in ms][:8])
    if keep is not None:
        k = [o for o in ms if keep in o.name]; [D.objects.remove(o) for o in ms if o not in k]
        for o in k: o.location = (0, 0, 0)
    E.location = loc; E.scale = (scale,) * 3; E.rotation_euler = (0, 0, rad(rz)); return E
exec(open(os.path.join(HERE, 'villa_set.py')).read())
