# where everything stands, the day, the camera, the render
PX, PY0, PY1 = .95, 2.6, 10.4                                                            # the long pool in the floor
box('floorL', FLOOR, -HX - .6, -PX, -4, YE + .5, -.3, 0, .004); box('floorR', FLOOR, PX, HX + .6, -4, YE + .5, -.3, 0, .004); box('floorA', FLOOR, -PX, PX, -4, PY0, -.3, 0, .004); box('floorB', FLOOR, -PX, PX, PY1, YE + .5, -.3, 0, .004)
box('basin', BASIN, -PX - .1, PX + .1, PY0 - .1, PY1 + .1, -.62, -.42, 0); [box('b', BASIN, *q, -.6, -.012, 0) for q in ((-PX - .02, -PX + .012, PY0, PY1), (PX - .012, PX + .02, PY0, PY1), (-PX, PX, PY0 - .02, PY0 + .012), (-PX, PX, PY1 - .012, PY1 + .02))]
me = D.meshes.new('water'); me.from_pydata([(-PX, PY0, 0), (PX, PY0, 0), (PX, PY1, 0), (-PX, PY1, 0)], [], [(0, 1, 2, 3)]); link('water', me, WATER, (0, 0, -.055))
# the left wall: deep stone piers, and between them the pierced screens
BAYS = [(-3.2, -.9), (.0, 2.3), (3.2, 5.5), (6.4, 8.7), (9.6, 11.9)]; sc = star_screen(2.3, 5.2); y = -4.
for a, b in BAYS: box('pier', PLAS, -HX - .55, -HX, y, a, 0, HZ, .012); y = b; o = link('scr', sc, None, (-HX - .07, (a + b) / 2, .02), (0, 0, rad(90))); box('head', PLAS, -HX - .55, -HX, a, b, 5.24, HZ, .006); box('sill', STONE, -HX - .55, -HX + .02, a, b, -.02, .02, .004)
box('pier', PLAS, -HX - .55, -HX, y, YE, 0, HZ, .012)
# the right wall in the chosen finish, with a niche
NY0, NY1, NZ0, NZ1 = 2.7, 4.3, .0, 3.0
box('wR1', WALL, HX, HX + .5, -4, NY0, 0, HZ, .003); box('wR2', WALL, HX, HX + .5, NY1, YE, 0, HZ, .003); box('wR3', WALL, HX, HX + .5, NY0, NY1, NZ1, HZ, .003); box('nb', OAKD, HX + .42, HX + .5, NY0, NY1, 0, NZ1, 0); box('nl', NICHE, HX + .30, HX + .33, NY0 + .06, NY1 - .06, NZ1 - .02, NZ1 - .005, 0); box('ns', STONE, HX + .02, HX + .44, NY0, NY1, .78, .84, .006)
# stairs that grow out of the right wall
for i in range(15): z = .17 + i * .172; y = 5.0 + i * .30; box('tread', STONE, HX - 1.18, HX, y, y + .33, z - .055, z + .005, .008); box('tl', COVE, HX - 1.10, HX - .02, y + .30, y + .312, z - .062, z - .056, 0)
rail = [(HX - 1.13, 5.0 + i * .30 + .16, .17 + i * .172) for i in range(15)]
for x, y, z in rail: box('bal', BRASS, x - .006, x + .006, y - .006, y + .006, z, z + .92, 0)
def tube(name, pts, r, m, cyc=False):
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); [setattr(s.points[i], 'co', (*p, 1)) for i, p in enumerate(pts)]; s.use_cyclic_u = cyc; cu.materials.append(m.m); o = D.objects.new(name, cu); C.objects.link(o); return o
tube('hand', [(x, y, z + .93) for x, y, z in rail], .018, BRASS)
# the far wall opens in a tall arch on a small court with a tree
AW, AH = 1.75, 3.0; bm = bmesh.new(); arc = [(AW * math.cos(rad(a)), AH + AW * math.sin(rad(a))) for a in np.linspace(0, 180, 49)]; ring = [(AW, 0)] + arc + [(-AW, 0)]; out = [(HX + .6, 0), (HX + .6, HZ + .3), (-HX - .6, HZ + .3), (-HX - .6, 0)]
def archwall(y0, y1, m):
    cu = D.curves.new('arch', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = (y1 - y0) / 2; cu.bevel_depth = .008; s = cu.splines.new('POLY'); P = out + [p for p in ring[::-1]]; s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (p[0], p[1], 0, 1)) for i, p in enumerate(P)]; s.use_cyclic_u = True; cu.materials.append(m.m); o = D.objects.new('arch', cu); C.objects.link(o); o.rotation_euler = (rad(90), 0, 0); o.location = (0, (y0 + y1) / 2, 0)
archwall(YE, YE + .7, PLAS); tube('archtrim', [(x * .985, YE - .006, z if z < AH else AH + (z - AH) * .985) for x, z in ring], .013, BRASS)
box('court', FLOOR, -7, 7, YE + .5, YE + 9, -.3, 0, 0); box('courtw', PLAS, -7, 7, YE + 6.2, YE + 6.6, 0, 4.4, .01); [box('cs', PLAS, a, b, YE + .7, YE + 6.4, 0, 4.4, .01) for a, b in ((-5.6, -5.2), (5.2, 5.6))]
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=1.02, radius2=1.12, depth=.46); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4], offset=.02, segments=3, affect='EDGES'); me = D.meshes.new('bed'); bm.to_mesh(me); bm.free(); link('bed', me, STONE, (0, YE + 3.1, .23), smooth=40)
if 'notree' not in A: prop('island_tree_02', (0, YE + 3.1, .40), 1.12, float(A.get('treerot', 20)), A.get('tree', 'island_tree_02'))
# the ceiling: dark slats, light behind the edges; a thin double ring of light
box('ceil', PLAS, -HX - .6, HX + .6, -4, YE + .6, HZ + .22, HZ + .4, 0); [box('slat', SLAT, -HX + .35, HX - .35, y, y + .05, HZ + .0, HZ + .14, .004) for y in np.arange(-3.6, YE - .3, .155)]; [box('cv', COVE, *q, HZ + .02, HZ + .04, 0) for q in ((-HX + .04, -HX + .09, -3.8, YE - .1), (HX - .09, HX - .04, -3.8, YE - .1))]; [box('lip', PLAS, *q, HZ - .10, HZ + .10, .004) for q in ((-HX + .22, -HX + .30, -4, YE), (HX - .30, HX - .22, -4, YE))]
for r, y, z, tl in ((1.02, 6.3, 4.35, 7), (.66, 6.5, 4.85, -9)):
    e = Euler((rad(tl), rad(tl * .6), 0)).to_matrix(); P = [Vector((0, y, z)) + e @ Vector((r * math.cos(a), r * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 96, endpoint=False)]; tube('ringb', P, .020, BRASS, True); tube('ringl', [p + Vector((0, 0, -.017)) for p in P], .011, RINGL, True)
    for k in range(3): p = P[k * 32]; tube('wire', [p, (p.x * .15, y + (p.y - y) * .15, HZ)], .0025, BRASS)
# a few things of the house
prop('ceramic_vase_02', (HX + .22, 3.35, .84), 1.35, 30); prop('ceramic_vase_01', (-2.75, 2.65, 0), 2.5, 10); prop('ceramic_vase_01', (-2.98, 3.25, 0), 1.7, 80); prop('wooden_stool_01', (HX - .55, 3.5, 0), 1.0, 25)

# ── the day ──────────────────────────────────────────────────────────────────
#  time of day → where the sun stands (azimuth of the light's source from +x, height), its colour and strength; the sky; the lamps
DAY = [(6.5, 206, 7, (1, .50, .22), 2.6, (.52, .50, .62), .30, .5), (8.0, 200, 20, (1, .74, .48), 8.5, (.58, .64, .80), .55, .0), (10., 188, 34, (1, .87, .70), 10., (.60, .70, .90), .72, 0), (13., 170, 44, (1, .92, .80), 10.5, (.62, .72, .92), .80, 0), (15.5, 156, 31, (1, .84, .62), 10., (.60, .68, .88), .70, 0), (17., 148, 17, (1, .64, .34), 8.5, (.62, .60, .70), .46, .10), (18., 142, 8, (1, .44, .18), 5.2, (.50, .44, .62), .26, .55), (18.6, 139, 2, (1, .32, .12), .6, (.22, .28, .62), .20, .92), (19.4, 140, -4, (1, .3, .1), 0, (.13, .17, .40), .07, 1.)]
def at(h):
    for a, b in zip(DAY, DAY[1:]):
        if h <= b[0]: u = clamp((h - a[0]) / (b[0] - a[0])); return [lerp(p, q, u) if not isinstance(p, tuple) else tuple(lerp(x, y, u) for x, y in zip(p, q)) for p, q in zip(a, b)]
    return DAY[-1]
sl = D.lights.new('sun', 'SUN'); so = D.objects.new('sun', sl); C.objects.link(so); sl.angle = rad(.45); w = D.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND')
for i, (a, b) in enumerate(BAYS[1:]): l = D.lights.new(f'po{i}', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = 5.2, b - a; l.cycles.is_portal = True; o = D.objects.new(f'po{i}', l); C.objects.link(o); o.location = (-HX - .52, (a + b) / 2, 2.6); o.rotation_euler = (0, rad(-90), 0)
TIMES = dict(open=(6.7, 15.2), stay=15.2, dusk=18.35)
def hour(t):
    if 'hour' in A: return float(A['hour'])
    if t < 2.6: return lerp(6.8, 14.4, clamp(t / 2.6) ** .92)                                        # the morning runs by
    if t < T_SUN0: return lerp(14.4, 15.0, sm(2.6, T_SUN0, t))
    return lerp(15.0, 18.35, sm(T_SUN0, T_SUN1, t))                                                  # the visitor's finger draws the evening
T_SUN0, T_SUN1, T_FIN, T_NIGHT = 4.55, 6.75, 7.75, 12.2
def put(t):
    if A.get('view') == 'sw': WALL.set('Specular_IOR_Level', 0.)
    h = hour(t); _, az, el, col, k, sky, ks, lamp = at(h); lamp = float(A.get('lamp', lamp)); d = Vector((math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))); so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sl.color = col; sl.energy = k if el > -1 else 0; bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = ks * 2.2
    COVE.set('Emission_Strength', 26 * lamp); RINGL.set('Emission_Strength', 46 * lamp); NICHE.set('Emission_Strength', 30 * lamp); wn_.inputs['W'].default_value = t * .35; R1.default_value = float(A['fin']) if 'fin' in A else -.5 + 13.5 * clamp((t - T_FIN) / 1.5) ** 1.35 if t > T_FIN else -9
    S.view_settings.exposure = float(A.get('ev', 0)) + lerp(.45, .95, sm(16.2, 18.4, h)) + .5 * (1 - sm(6.6, 9., h)); look(way(t))
cam = D.cameras.new('c'); co = D.objects.new('c', cam); C.objects.link(co); S.camera = co; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.clip_start = .05
#             eye                looks at           lens
VIEW = dict(sw=(1.7, 2.2, 4.3, 3.5, 2.2, 4.3, 36), low=(.10, -.70, .42, .0, 8., 2.05, 25), low2=(.0, .35, .62, .0, 8., 2.0, 25), hero=(-.35, -1.35, 1.45, .10, 8., 2.12, 25), hero2=(-.25, -.75, 1.45, .12, 8., 2.12, 25), wall=(-2.1, 1.2, 1.55, 3.3, 6.6, 2.05, 27), wall2=(-2.2, 1.9, 1.6, 3.3, 7.0, 2.05, 27))
mix = lambda a, b, u: tuple(lerp(x, y, u) for x, y in zip(a, b))
def look(v): e, g = Vector(v[:3]), Vector(v[3:6]); co.location = e; co.rotation_euler = (g - e).to_track_quat('-Z', 'Y').to_euler(); cam.lens = v[6]; cam.shift_y = .0
def way(t):
    V = VIEW
    if 'view' in A: return V[A['view']]
    a = mix(V['low'], V['low2'], clamp(t / 3.2)); b = mix(V['hero'], V['hero2'], clamp((t - 2) / 11)); c = mix(V['wall'], V['wall2'], clamp((t - 7) / 4)); v = mix(a, b, sm(1.9, 3.9, t)); return mix(v, c, sm(7.0, 8.1, t) * (1 - sm(9.75, 10.9, t)))
S.render.engine = 'CYCLES'; cy = S.cycles; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.max_bounces = 7; cy.diffuse_bounces = 4; cy.glossy_bounces = 4; cy.transmission_bounces = 4; cy.transparent_max_bounces = 12; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 5; cy.use_fast_gi = False
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
if 'crop' in A: x0, x1, y0, y1 = map(float, A['crop'].split(',')); S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x0, x1, y0, y1
os.makedirs(OUT, exist_ok=True); fps = float(A.get('fps', 30)); L = [(A.get('tag', '') + f't{float(x):05.2f}', float(x)) for x in A['t'].split(',')] if 't' in A else [(f'r{i:05d}', i / fps) for i in range(*map(int, A['range'].split(':')))]
for n, t in L:
    p = os.path.join(OUT, n + '.png')
    if os.path.exists(p) and 'redo' not in A: continue
    put(t); S.render.filepath = p; t0 = time.time(); bpy.ops.render.render(write_still=True); print('made', n, round(time.time() - t0, 1), 's', flush=True)
