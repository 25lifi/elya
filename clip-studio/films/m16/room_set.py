# where everything stands, the light, the stations, the render
def tablet():
    G = D.objects.new('tablet', None); C.objects.link(G); G.location = BASE; G.rotation_euler = (rad(LEAN), 0, 0); w, h = SW + .0125, SH + .0125; c = (0, h / 2, 0)
    link('body', slab(w, h, .0058, .0118, .0016, 14, 5), TI, G, (0, h / 2, -.0058)); link('glass', slab(w - .0016, h - .0016, .0004, .0110, .0002, 14), GLASS, G, (0, h / 2, -.0002)); s = D.objects.new('screen', None); C.objects.link(s); s.parent = G; s.location = (0, h / 2, .00025); emitters(s, SW, SH, GX, GY, GR[2:], .0002, 3.2)
    W = tmat('stand', 'smoked_walnut_veneer', 3, (.6, .1), .4); st = link('stand', slab(.115, .150, .0100, .005, .0014, 8), W, G, (0, h * .52, -.0161)); box_uv(st, 5); link('lip', slab(.09, .0040, .0135, .0012, .0008), BRASS, G, (0, -.0030, -.0125))
    for x in (-.035, .035): rod('leg', (x, .100, -.012), (x, .108, .066), .0028, BRASS)
    return s
tablet()
SCREEN = mat('msh', (.80, .78, .74), .7); CARD = mat('card', (.86, .85, .82), .75); CARD2 = mat('card2', (.80, .78, .73), .8); PAPER = mat('paper', (.86, .83, .77), .85)
OAK = tmat('table', 'smoked_walnut_veneer', 1, (.55, .18), .35, (.86, .70, .56)); o = link('table', slab(2.2, 1.1, .036, .010, .003, 6), OAK, None, (0, .06, -.036)); box_uv(o, 1.3)
def sheet(png, w, h, loc, rz, curl=0., side=1, z=.0006):          # a drawing on paper, one corner lifting
    n = 60; V = []; F = []; U = []
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n, j / n; q = max(0, (u if side > 0 else 1 - u) + v - 1.55); V.append(((u - .5) * w - side * q * q * curl * .5, (v - .5) * h - q * q * curl * .5, z + curl * q * q * 1.6 + .0004 * math.sin(u * 7 + v * 5) ** 2)); U.append((u, v))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; me = D.meshes.new('sheet'); me.from_pydata(V, [], F); u = me.uv_layers.new(name='uv')
    for p in me.polygons:
        for li in p.loop_indices: u.data[li].uv = U[me.loops[li].vertex_index]
    m = mat('sheet', rough=.88); t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); im = t.nodes.new('ShaderNodeTexImage'); im.image = D.images.load(png); t.links.new(im.outputs[0], b.inputs['Base Color']); return link('sheet', me, m, None, loc, (0, 0, rad(rz)), smooth=60)
sheet(PL2, .594, .420, (-.030, .085, 0), -7, .35, -1); sheet(PL2, .420, .297, (.215, -.150, .0012), 11, .22, 1)
# the white model of the house on its board, its sun-screens, the arch, the stairs, the court with its tree
def model(loc, rz, k=1.):
    M = D.objects.new('model', None); C.objects.link(M); M.location = loc; M.rotation_euler = (0, 0, rad(rz)); M.scale = (k,) * 3; q = lambda *a, m=CARD, b=.0003: cube('mdl', m, *a, bv=b, par=M)
    q(-.150, .150, -.105, .105, 0, .006, m=CARD2); H = .062; t = .003; z = .006
    # the hall (roof lifted off), rooms at its sides
    q(-.040, -.040 + t, -.100, -.070, z, z + H); q(-.040, -.040 + t, -.012, .000, z, z + H); q(-.040, -.040 + t, .058, .066, z, z + H); q(-.040, -.040 + t, -.070, -.012, z + H - .010, z + H); q(-.040, -.040 + t, .000, .058, z + H - .010, z + H)
    for y in (-.070, .000):                                                                             # the screens: a fine lattice
        for i in range(9): yy = y + .0036 + i * .0064; rod('lat', (-.0385, yy, z), (-.0385, yy, z + H - .010), .00055, CARD, 6).parent = M
        for j in range(8): zz = z + .003 + j * .0064; rod('lat', (-.0385, y, zz), (-.0385, y + .058, zz), .00055, CARD, 6).parent = M
        for a in range(-7, 9):
            for s in (1, -1):
                y0, y1 = a * .0064, a * .0064 + .052; p = [(max(0, y0), max(0, -y0)), (min(.058, y1), .052 - max(0, y1 - .058))]
                if p[1][0] - p[0][0] < .004: continue
                f = lambda u: y + (u if s > 0 else .058 - u); rod('lat', (-.0385, f(p[0][0]), z + p[0][1]), (-.0385, f(p[1][0]), z + p[1][1]), .00038, CARD, 5).parent = M
    q(.040, .040 + t, -.100, .066, z, z + H); [q(.040 - .013, .040, -.030 + i * .0052, -.030 + i * .0052 + .0056, z + .002 + i * .0032, z + .0032 + i * .0032, b=.0001) for i in range(15)]
    q(-.012, .012, -.075, .035, z, z + .0006, m=mat('pool', (.10, .16, .17), .08), b=0)
    # the far wall with its arch
    P = [(.020 * math.cos(rad(a)), .034 + .020 * math.sin(rad(a))) for a in range(0, 181, 9)]; cu = D.curves.new('arch', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = t / 2; s = cu.splines.new('POLY'); Q = [(.043, 0), (.043, H), (-.040, H), (-.040, 0), (-.020, 0)] + P[::-1] + [(.020, 0)]; s.points.add(len(Q) - 1); [setattr(s.points[i], 'co', (*p, 0, 1)) for i, p in enumerate(Q)]; s.use_cyclic_u = True
    dg_ = D.objects.new('tmp', cu); C.objects.link(dg_); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(dg_); D.objects.remove(dg_); link('archw', me, CARD, M, (0, .066, z), (rad(90), 0, 0), smooth=0)
    q(-.140, -.043, -.095, .040, z, z + .040); q(-.128, -.050, -.085, .020, z + .040, z + .0425); q(.046, .140, -.060, .095, z, z + .050); q(.060, .130, -.040, .070, z + .050, z + .0525); q(.046, .120, -.095, -.063, z, z + .030)
    for x0, x1, y in ((-.130, -.105, -.0952), (-.095, -.070, -.0952), (.060, .085, -.0952), (.092, .112, -.0952)): q(x0, x1, y - .0003, y + .0005, z + .010, z + .026, m=mat('win', (.16, .17, .18), .2), b=0)
    for x, y, r in ((0, .086, .0135), (-.128, .062, .012), (-.108, .080, .009), (-.080, .066, .011)):
        rod('trk', (x, y, z), (x, y, z + .022), .0009, CARD, 8).parent = M; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=r)
        for v in bm.verts: v.co *= 1 + .16 * math.sin(v.co.x * 900 + 1) * math.sin(v.co.y * 1100) * math.sin(v.co.z * 1000 + 2) + .05 * math.sin(v.co.x * 2600) * math.sin(v.co.z * 2900)
        me = D.meshes.new('crown'); bm.to_mesh(me); bm.free(); link('crown', me, CARD2, M, (x, y, z + .022 + r * .8), smooth=60)
    return M
model((.052, .285, .0012), -9, 1.12)
# samples of stone and wood, laid as they do in a studio
def vmat(name, fn, rough):      # the same stones as in the house, by the villa's own recipes
    m = VM(name, rough=rough); p = m.node('TexCoord').outputs['Object']; mp = m.node('Mapping'); mp.inputs['Scale'].default_value = (8,) * 3; mp.inputs['Rotation'].default_value = (rad(75), 0, rad(20)); m.link(p, mp.inputs[0]); c = fn(m, mp.outputs[0]); m.link(c[0] if isinstance(c, tuple) else c, m.b.inputs['Base Color']); return m.m
vs = open(os.path.join(HERE, 'villa.py')).read(); ns = dict(D=D, bpy=bpy); a_ = vs.index('class Mat:'); b_ = vs.index('def joints('); exec("def lin(h): v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]\n" + vs[a_:b_], ns); VM = ns['Mat']
TRAV, GREEN = vmat('trav', ns['travertine'], .5), vmat('green', ns['green'], .09); WAL = tmat('wal', 'black_walnut_veneer_02', 9, (.6, .1), .4, (1.1, .9, .75))
for m_, x, y, z, w, d, h, rz in ((TRAV, .150, .045, .0010, .072, .072, .0085, 8), (GREEN, .163, -.030, .0010, .072, .072, .0085, 8), (WAL, .128, -.012, .0100, .046, .070, .0065, 21), (BRASS, .176, .034, .0098, .030, .060, .0022, -14)): o = link('smp', slab(w, d, h, .0014, .0007, 4), m_, None, (x, y, z), (0, 0, rad(rz))); m_ is WAL and box_uv(o, 9)
# rolled sheets, pencils, the scale, a cup
for x, y, z, r, a in ((-.190, .235, .0165, .0155, 62), (-.222, .262, .0135, .0125, 66), (-.196, .262, .0385, .0115, 58)):
    d = Vector((math.cos(rad(a)), math.sin(rad(a)), 0)) * .21; V, F = [], []; n = 96
    for e in (-1, 1): V += [tuple(Vector((x, y, z)) + d * e + Vector((-math.sin(rad(a)), math.cos(rad(a)), 0)) * (rr_ := r * (1 - .010 * k / 8)) * math.cos(k * .20) + Vector((0, 0, 1)) * rr_ * math.sin(k * .20)) for k in range(n)]
    F = [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)]; me = D.meshes.new('roll'); me.from_pydata(V, [], F); link('roll', me, PAPER, None, smooth=60); c0 = Vector((x, y, z)) - d * .15; rod('band', c0 - d * .012, c0 + d * .012, r * 1.02, mat('band', (.05, .05, .055), .6), 48)
LEAD = mat('lead', (.03, .03, .035), .4); GRN = mat('grn', (.010, .045, .032), .28); WOOD = mat('wood', (.62, .42, .25), .6)
for x, y, a, z in ((-.128, -.090, 78, .0052), (-.146, -.076, 70, .0052)):
    u = Vector((math.cos(rad(a)), math.sin(rad(a)), 0)); p = Vector((x, y, z)); rod('pen', p, p + u * .150, .0036, GRN if x > -.13 else LEAD, 6); rod('tip', p, p - u * .016, .0036, WOOD, 6, .0008); rod('ld', p - u * .0145, p - u * .0185, .0009, LEAD, 10, .0003); rod('cap', p + u * .150, p + u * .156, .0037, BRASS, 24)
o = link('scale', slab(.255, .026, .0022, .001, .0006, 3), mat('steel', (.62, .62, .63), .30, 1.), None, (.120, -.182, .0022), (0, 0, rad(11))); tk = bmesh.new()
for i in range(121): L_ = .0085 if i % 10 == 0 else .0062 if i % 5 == 0 else .0042; x = -.120 + i * .002; vs_ = [tk.verts.new((x + a * .00016, .0125 - b * L_, .00225)) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; tk.faces.new(vs_)
me = D.meshes.new('ticks'); tk.to_mesh(me); tk.free(); link('ticks', me, LEAD, None, (.120, -.182, .0022), (0, 0, rad(11)), smooth=0)
PORC = mat('porcelain', (.86, .84, .80), .12, Coat_Weight=.6); GOLDR = mat('gold rim', (.86, .60, .26), .18, 1.); COF = mat('coffee', (.30, .15, .045), .04)
CX, CY = -.152, .060; lathe('cup', [(0, .0030), (.013, .0030), (.0135, 0), (.0150, 0), (.0155, .003), (.021, .012), (.0265, .026), (.0300, .044), (.0290, .0445), (.0255, .027), (.0200, .0135), (.012, .0060), (0, .0055)], PORC, (CX, CY, .0085)); lathe('rim', [(.0298, .0425), (.0303, .0442), (.0295, .0450), (.0287, .0442), (.0288, .0425)], GOLDR, (CX, CY, .0085)); lathe('cof', [(0, .0370), (.0280, .0370)], COF, (CX, CY, .0085))
lathe('saucer', [(0, .0035), (.022, .0035), (.024, .0055), (.044, .0095), (.0460, .0100), (.0465, .0092), (.028, .0015), (.026, 0), (0, 0)], PORC, (CX, CY, .0030)); lathe('srim', [(.0448, .0099), (.0465, .0104), (.0470, .0092), (.0452, .0090)], GOLDR, (CX, CY, .0030))
# the room: a plastered wall behind, the tall window on the left with its shade of stars
WALL = tmat('wall', 'plastered_wall_04', 1, (.5, .45), .6, (.86, .74, .62)); o = link('wall', plane(4.6, 3.4), WALL, None, (.95, 1.25, .9), (rad(90), 0, 0), smooth=0); [setattr(d, 'uv', (d.uv[0] * 3.6, d.uv[1] * 2.1)) for d in o.data.uv_layers[0].data]
FLR = mat('floorr', (.20, .16, .13), .5); link('flr', plane(7, 7), FLR, None, (0, -1, -.76), smooth=0); WX = -1.35; SIDE = mat('side', (.62, .55, .47), .9)
WY0, WY1, WZ0, WZ1 = -.95, .95, .03, 1.75; cube('w1', SIDE, WX - .16, WX, -3, WY0, -.8, 2.6, 0); cube('w2', SIDE, WX - .16, WX, WY1, 1.26, -.8, 2.6, 0); cube('w3', SIDE, WX - .16, WX, WY0, WY1, -.8, WZ0, 0); cube('w4', SIDE, WX - .16, WX, WY0, WY1, WZ1, 2.6, 0)
ns2 = dict(D=D, bpy=bpy, bmesh=bmesh, Vector=Vector, math=math, rad=rad); a_ = vs.index('def star_screen('); exec(vs[a_:vs.index('def prop(')].replace('me.materials.append(SCREEN.m); ', ''), ns2)
SHADE = mat('shade', (.10, .055, .03), .5); sm_ = ns2['star_screen'](1.9, 1.72, .27, .016, .02); o = link('shade', sm_, SHADE, None, (WX + .02, 0, WZ0), (0, 0, rad(90)), smooth=0)

# ── light ────────────────────────────────────────────────────────────────────
w = D.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .22; w.lightgroup = 'room'
area('sky', (WX - .05, 0, .95), (0, .05, .1), 1.7, 1.6, 26, (1, 1, 1)); area('bounce', (.9, -1.5, 1.7), (0, .1, 0), 1.6, 1.2, 7, (1, .95, .88))
def lampg(name, loc, look, w_, h_, e, col): o = area(name, loc, look, w_, h_, e, col); o.lightgroup = 'lamp'; o.visible_glossy = False; return o
lampg('lamp', (.46, .52, .62), (.08, .20, 0), .16, .16, 9, (1, .62, .32)); lampg('lampw', (.55, 1.05, .75), (.35, 1.25, .30), .3, .1, 7, (1, .60, .30))
sl = D.lights.new('sun', 'SUN'); so = D.objects.new('sun', sl); C.objects.link(so); sl.angle = rad(.53)
def sun(s):          # where the sun is for a step s of the finger: afternoon → the last light; its colour, its strength
    el = lerp(37, 2.2, s ** .92); az = lerp(156, 188, s); d = Vector((math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))); so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); u = clamp(s * 1.15); sl.color = tuple(lerp(a, b, u ** 1.2) for a, b in zip((1, .86, .66), (1, .36, .12))); sl.energy = 9 * (1 - .35 * s) * (1 - clamp((s - .84) / .15)); return sl.energy
cam = D.cameras.new('c'); co = D.objects.new('c', cam); C.objects.link(co); S.camera = co; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24
CAMS = dict(a=((.055, -.80, .74), (.004, .058, .015), 33), b=((-.36, -.66, .40), (.022, .060, .030), 34), c=((.011, -.2475, .546), (0, -.0013, .0431), 42))
W, H = int(A.get('w', 720)), int(A.get('h', 1280)); S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.render.engine = 'CYCLES'; cy = S.cycles; cy.samples = int(A.get('spp', 128)); cy.use_adaptive_sampling = False; cy.max_bounces = 7; cy.diffuse_bounces = 4; cy.glossy_bounces = 3; cy.transparent_max_bounces = 40; cy.transmission_bounces = 3; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.use_denoising = False; S.render.use_persistent_data = True; VL.cycles.denoising_store_passes = True; VL.use_pass_z = True
def setcam(k): e, g, f = CAMS[k]; e, g = Vector(e), Vector(g); co.location = e; co.rotation_euler = (g - e).to_track_quat('-Z', 'Y').to_euler(); cam.angle_y = rad(f); cam.clip_start = .02
os.makedirs(OUT, exist_ok=True); bpy.context.view_layer.update()
def lamps(on):
    for x in D.objects:
        if x.type == 'LIGHT' and x is not so: x.hide_render = not on
    if not on: bg.inputs[1].default_value = 0
    for x in D.objects:
        if x.name in GR[2:]: x.hide_render = not on
if 'look' in A:
    r, g, b = map(float, A['look'].split(',')); sun(float(A.get('s', 0))); q = float(A.get('lamp', 0))
    for m in D.materials:
        if m.name in GR[2:]: next(x for x in m.node_tree.nodes if x.type == 'EMISSION').inputs[0].default_value = (r, g, b, 1)
    for x in D.objects:
        if x.name in GR[2:]: x.visible_camera = True
        if x.type == 'LIGHT' and x is not so: x.data.energy *= q if x.lightgroup == 'lamp' else float(A.get('sky', 1))
    bg.inputs[1].default_value *= float(A.get('sky', 1)); cy.use_denoising = True; cy.use_adaptive_sampling = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = float(A.get('ev', 0))
    for k in A['cam'].split(','): setcam(k); S.render.filepath = os.path.join(OUT, f"look-{k}{A.get('tag', '')}.png"); t0 = time.time(); bpy.ops.render.render(write_still=True); print('made', k, round(time.time() - t0, 1), flush=True)
elif 'sun' in A:                         # the sun alone: one picture per step, linear light kept as a square root in 8 bits (÷ SMAX)
    lamps(False); SK_ = A.get('scam', 'a'); SD_ = 'sun' if SK_ == 'a' else 'sun-' + SK_; setcam(SK_); cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; S.render.image_settings.media_type = 'IMAGE'; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '16'; n = int(A.get('n', 66)); os.makedirs(OUT + '/' + SD_, exist_ok=True)
    for i in range(*map(int, A['sun'].split(':'))):
        p = f'{OUT}/{SD_}/s{i:03d}.exr'
        if os.path.exists(p): continue
        sun(qn(i / n)); S.render.filepath = p; t0 = time.time(); bpy.ops.render.render(write_still=True); print('sun', i, round(time.time() - t0, 1), flush=True)
elif 'cam' in A:                         # the plates: one denoised picture per lamp group, and how far everything is
    so.hide_render = True; exec(open(os.path.join(HERE, '..', 'm15', 'room_set.py')).read().split("    ng = D.node_groups")[1].split("if 'mesh' in A:")[0].join(["ng = D.node_groups", ""]).replace('\n    ', '\n'))
if 'mesh' in A:
    exec("if 1:" + open(os.path.join(HERE, '..', 'm15', 'room_set.py')).read().split("if 'mesh' in A:")[1].split('\n', 1)[1].join(['\n', '']).replace("GR[1:]", "GR[2:]").replace("('screen', 'pscreen')", "('screen',)").replace('[SW, SH, PW, PH]', '[SW, SH]'))
