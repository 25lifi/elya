"""The room of m15: a laptop and a phone on a walnut desk at night, path-traced from a few stations. One render gives the room's own light and, apart, what each patch of
the two screens throws on it (light groups), so any page can light the room afterwards. .venv3d/bin/python room.py OUTDIR --cam=A,B,… [--w=720 --h=1280 --spp=128] | --mesh"""
import bpy, bmesh, sys, os, math, time, json, struct, numpy as np
from mathutils import Vector, Matrix, Euler
A = {a[2:].split('=')[0]: a.split('=', 1)[1] if '=' in a else '1' for a in sys.argv[2:] if a.startswith('--')}; OUT = sys.argv[1]; D = bpy.data; SC = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'media', ''); TX = '/home/user/clip-studio/assets/tex/'; rad = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection; VL = S.view_layers[0]; VL.name = 'v'
GX, GY = 4, 3; GR = ['room'] + [f's{i}' for i in range(GX * GY)] + ['p0', 'p1']
for g in GR: VL.lightgroups.add(name=g)
def mat(name, col=(.5, .5, .5), rough=.5, metal=0., **k):
    m = D.materials.new(name); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m
def tmat(name, folder, scale, rough=(1, 0), nor=.5, tint=(1, 1, 1), spec=.5, rot=0):
    m = mat(name); t = m.node_tree; n, l = t.nodes, t.links; b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); b.inputs['Specular IOR Level'].default_value = spec; tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; mp.inputs['Rotation'].default_value = (0, 0, rad(rot)); l.new(tc.outputs['UV'], mp.inputs['Vector'])
    def im(f, cs): x = n.new('ShaderNodeTexImage'); x.image = D.images.load(TX + folder + '/' + f); x.image.colorspace_settings.name = cs; l.new(mp.outputs[0], x.inputs[0]); return x.outputs[0]
    mu = n.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; l.new(im('diff.jpg', 'sRGB'), mu.inputs[6]); mu.inputs[7].default_value = (*tint, 1); l.new(mu.outputs[2], b.inputs['Base Color'])
    r = n.new('ShaderNodeMath'); r.operation = 'MULTIPLY_ADD'; l.new(im('rough.jpg', 'Non-Color'), r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = rough; l.new(r.outputs[0], b.inputs['Roughness']); nm = n.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nor; l.new(im('nor.jpg', 'Non-Color'), nm.inputs['Color']); l.new(nm.outputs[0], b.inputs['Normal']); return m
ALU = mat('alu', (.50, .50, .52), .30, 1.); ALUD = mat('alud', (.42, .42, .44), .22, 1.); BLK = mat('blk', (.006, .006, .007), .45); GLASS = mat('glass', (.004, .004, .005), .06, Specular_IOR_Level=.5); FELT = mat('felt', (.02, .02, .022), .8); BRASS = mat('brass', (.78, .52, .22), .24, 1.); TI = mat('ti', (.34, .32, .30), .28, 1.)
def link(name, me, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=35):
    o = D.objects.new(name, me); C.objects.link(o); o.parent = par; o.location = loc; o.rotation_euler = rot
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=rad(smooth))
    return o
def rrect(w, d, r, n=10):
    P = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)): P += [(cx + r * math.cos(rad(a0 + 90 * i / n)), cy + r * math.sin(rad(a0 + 90 * i / n))) for i in range(n + 1)]
    return P
def slab(w, d, h, r, bv, n=10, seg=3):
    """A plate with round corners and soft edges, standing on z = 0."""
    L = []
    for i in range(seg + 1): a = math.pi / 2 * i / seg; L.append((bv * (1 - math.sin(a)), bv * (1 - math.cos(a))))
    prof = [(ins, z) for ins, z in L] + [(ins, h - z) for ins, z in L[::-1]]; V, F = [], []; k = 4 * (n + 1)
    for ins, z in prof: V += [(x, y, z) for x, y in rrect(w - 2 * ins, d - 2 * ins, max(r - ins, 1e-4), n)]
    for i in range(len(prof) - 1): F += [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for j in range(k)]
    F += [tuple(range(k))[::-1], tuple((len(prof) - 1) * k + j for j in range(k))]; me = D.meshes.new('slab'); me.from_pydata(V, [], F); return me
def plane(w, h, r=0): me = D.meshes.new('pl'); P = rrect(w, h, r) if r else [(w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)]; me.from_pydata([(x, y, 0) for x, y in P], [], [tuple(range(len(P)))]); u = me.uv_layers.new(name='uv'); [setattr(u.data[i], 'uv', (P[i][0] / w + .5, P[i][1] / h + .5)) for i in range(len(P))]; return me
def emitters(par, w, h, gx, gy, names, z, power):
    """A screen as patches of light that fade into one another (tents), one light group each; every patch lets the others through."""
    for i, g in enumerate(names):
        ix, iy = i % gx, i // gx; m = D.materials.new(g); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; n.clear(); o = n.new('ShaderNodeOutputMaterial'); ad = n.new('ShaderNodeAddShader'); em = n.new('ShaderNodeEmission'); tr = n.new('ShaderNodeBsdfTransparent'); l.new(em.outputs[0], ad.inputs[0]); l.new(tr.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], o.inputs[0]); tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['UV'], sp.inputs[0]); fc = []
        for ax, k, c in ((0, gx, ix), (1, gy, iy)):
            a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; l.new(sp.outputs[ax], a.inputs[0]); a.inputs[1].default_value = k; a.inputs[2].default_value = -.5; b = n.new('ShaderNodeClamp'); l.new(a.outputs[0], b.inputs[0]); b.inputs[2].default_value = max(k - 1, 1e-4); d = n.new('ShaderNodeMath'); d.operation = 'SUBTRACT'; l.new(b.outputs[0], d.inputs[0]); d.inputs[1].default_value = c if k > 1 else 0; e = n.new('ShaderNodeMath'); e.operation = 'ABSOLUTE'; l.new(d.outputs[0], e.inputs[0]); f = n.new('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.use_clamp = True; f.inputs[0].default_value = 1; l.new(e.outputs[0], f.inputs[1]); fc.append(f.outputs[0])
        q = n.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; l.new(fc[0], q.inputs[0]); l.new(fc[1], q.inputs[1]); bf = n.new('ShaderNodeNewGeometry'); q2 = n.new('ShaderNodeMath'); q2.operation = 'MULTIPLY_ADD'; l.new(bf.outputs['Backfacing'], q2.inputs[0]); q2.inputs[1].default_value = -1; q2.inputs[2].default_value = 1; q3 = n.new('ShaderNodeMath'); q3.operation = 'MULTIPLY'; l.new(q.outputs[0], q3.inputs[0]); l.new(q2.outputs[0], q3.inputs[1]); q4 = n.new('ShaderNodeMath'); q4.operation = 'MULTIPLY'; q4.inputs[1].default_value = power; l.new(q3.outputs[0], q4.inputs[0]); l.new(q4.outputs[0], em.inputs['Strength'])
        m.cycles.emission_sampling = 'FRONT'; ob = link(g, plane(w, h), m, par, (0, 0, z + i * 2e-5), smooth=0); ob.lightgroup = g; ob.visible_camera = False; ob.visible_shadow = False
SW, SH = .3020, .18875; LEAN = 20; HY, HZ = .1065, .0128; LC = HZ      # the laptop's glass; the hinge
PW, PH = .0660, .1430; PPOS = Vector((-.232, -.045, .0135)); PYAW, PLEAN = 9, 14
def laptop():
    G = D.objects.new('laptop', None); C.objects.link(G); link('base', slab(.312, .221, .0112, .0115, .0026, 12, 5), ALU, G, (0, 0, .0012)); z = .0012 + .0112
    for x in (-.12, .12):
        for y in (-.09, .09): link('foot', slab(.02, .008, .0014, .0035, .0003), BLK, G, (x, y, 0))
    K = json.load(open(SC + 'keys.json')); kw, kh = K['W'], K['H']; ky = .0385; link('well', slab(kw + .0044, kh + .0044, .0002, .0045, .00006), BLK, G, (0, ky, z - .00005)); bm = bmesh.new()
    for x, y, w, h in K['K']:
        me = slab(w - .0027, h - .0027, .00115, .0016, .00028, 4, 2); me.transform(Matrix.Translation((-kw / 2 + x + w / 2, kh / 2 - y - h / 2, .0002))); bm.from_mesh(me)
    me = D.meshes.new('keys'); bm.to_mesh(me); bm.free(); m = mat('key', (.012, .012, .013), .46); t = m.node_tree; n, l = t.nodes, t.links; b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / kw, 1 / kh, 1); mp.inputs['Location'].default_value = (.5, .5, 0); im = n.new('ShaderNodeTexImage'); im.image = D.images.load(SC + 'keys.png'); im.image.colorspace_settings.name = 'Non-Color'; l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], im.inputs[0]); ge = n.new('ShaderNodeNewGeometry'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(ge.outputs['Normal'], sp.inputs[0]); up = n.new('ShaderNodeMath'); up.operation = 'GREATER_THAN'; up.inputs[1].default_value = .8; l.new(sp.outputs[2], up.inputs[0]); mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l.new(im.outputs[0], mu.inputs[0]); l.new(up.outputs[0], mu.inputs[1]); e = n.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = .16; l.new(mu.outputs[0], e.inputs[0]); l.new(e.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1, .97, .92, 1); m.cycles.emission_sampling = 'NONE'
    o = link('keys', me, m, G, (0, ky, z)); o.lightgroup = 'room'; link('pad', slab(.1290, .0800, .0003, .0060, .0001), ALUD, G, (0, -.0610, z - .00012)); link('padgap', slab(.1302, .0812, .0001, .0066, .00003), BLK, G, (0, -.0610, z - .00004))
    H = D.objects.new('lid', None); C.objects.link(H); H.parent = G; H.location = (0, HY, HZ); H.rotation_euler = (rad(90 - LEAN), 0, 0)       # local: x right, y up the lid, z towards the eye
    link('lidback', slab(.312, .2135, .0044, .0115, .0018, 12, 4), ALU, H, (0, .2135 / 2 + .001, -.0044)); link('lidglass', slab(.3085, .2095, .0003, .0098, .0001, 12), GLASS, H, (0, .2135 / 2 + .001, -.0001)); link('hinge', slab(.26, .009, .008, .002, .0015), BLK, G, (0, HY + .001, .0060))
    s = D.objects.new('screen', None); C.objects.link(s); s.parent = H; s.location = (0, .2135 / 2 + .0035, .00025); emitters(s, SW, SH, GX, GY, GR[1:1 + GX * GY], .0002, 3.2); return s
def phone():
    G = D.objects.new('phone', None); C.objects.link(G); G.location = PPOS; G.rotation_euler = (0, 0, rad(PYAW)); H = D.objects.new('ph', None); C.objects.link(H); H.parent = G; H.rotation_euler = (rad(90 - PLEAN), 0, 0); h = .1495
    link('pbody', slab(.0715, h, .0080, .0115, .0022, 14, 5), TI, H, (0, h / 2, -.0080)); link('pglass', slab(.0692, h - .0023, .0004, .0104, .0002, 14), GLASS, H, (0, h / 2, -.0002)); s = D.objects.new('pscreen', None); C.objects.link(s); s.parent = H; s.location = (0, h / 2, .00025); emitters(s, PW, PH, 1, 2, ['p0', 'p1'], .0002, 3.2)
    W = tmat('stand', 'smoked_walnut_veneer', 3, (.6, .1), .4); st = link('stand', slab(.086, .062, .0165, .006, .0014, 8), W, G, (0, .010, -PPOS.z)); box_uv(st, 2.2); link('lip', slab(.050, .0030, .0085, .0010, .0006), BRASS, G, (0, -.0125, -PPOS.z + .0165)); link('back', slab(.030, .0026, .085, .0011, .0008), BRASS, G, (0, .0300, -PPOS.z + .010), (rad(-PLEAN), 0, 0)); return s
def box_uv(o, k):
    me = o.data; u = me.uv_layers.new(name='uv') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; u.data[li].uv = ((v.y, v.z), (v.x, v.z), (v.x, v.y))[a]
    for d in u.data: d.uv = (d.uv[0] * k, d.uv[1] * k)
def prop(name, loc, scale=1., rz=0, keep=None, tilt=0):
    b4 = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{SC}ph/{name}/{name}.gltf'); new = [o for o in D.objects if o not in b4]; E = D.objects.new(name, None); C.objects.link(E)
    for o in new:
        if o.parent is None: o.parent = E
    ms = [o for o in new if o.type == 'MESH']; bpy.context.view_layer.update(); print(name, [(o.name, [round(v, 3) for v in o.matrix_world.translation], [round(v, 3) for v in o.dimensions]) for o in ms])
    if keep: [D.objects.remove(o) for o in ms if o.name.split('.')[0] not in keep and o.name not in keep]; ms = [o for o in D.objects if o not in b4 and o.type == 'MESH']
    if keep and len(ms) == 1: ms[0].location = (0, 0, 0)
    E.location = loc; E.scale = (scale,) * 3; E.rotation_euler = (rad(tilt), 0, rad(rz)); return E
def area(name, loc, look, w, h, e, col): l = D.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; l.color = col; o = D.objects.new(name, l); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.lightgroup = 'room'; return o

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'room_set.py')).read())
