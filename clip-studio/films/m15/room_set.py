# where everything stands, the lamps, the stations, the render
laptop(); phone()
WAL = tmat('desk', 'black_walnut_veneer_02', 1, (.55, .12), .35, (.92, .84, .78)); o = link('desk', slab(2.4, 1.24, .034, .012, .003, 6), WAL, None, (0, -.08, -.034)); box_uv(o, 1.15)
WALL = tmat('wall', 'plastered_wall_04', 1, (.5, .45), .8, (.40, .36, .34)); o = link('wall', plane(5, 3.2), WALL, None, (0, .74, .9), (rad(90), 0, 0), smooth=0); [setattr(d, 'uv', (d.uv[0] * 3.1, d.uv[1] * 2)) for d in o.data.uv_layers[0].data]
prop('calathea_orbifolia_01', (.150, .43, .178), .46, -35, ('calathea_orbifolia_01_a',)); prop('ceramic_vase_03', (.150, .43, 0), .48, 20); prop('round_spectacles', (.232, -.135, .0), .95, 205)
w = D.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.20, .28, .5, 1); bg.inputs[1].default_value = .010; w.lightgroup = 'room'
area('lamp', (.98, .40, .95), (.40, .74, .34), .14, .14, 15, (1, .58, .28)); area('fill', (-1.5, -1.2, 1.6), (0, .1, 0), 1.2, 1.2, 7, (.60, .72, 1)); area('edge', (-.80, .60, .72), (0, .05, .1), .5, .10, 5.0, (.70, .80, 1)); area('wash', (-.55, .30, 1.45), (-.2, .74, .5), .6, .1, 3.0, (1, .66, .40))
cam = D.cameras.new('c'); co = D.objects.new('c', cam); C.objects.link(co); S.camera = co; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24
#            eye                    looks at              vertical angle
CAMS = dict(a=((.16, -1.17, .455), (.005, .05, .105), 34), b=((-.40, -.66, .235), (-.135, .06, .100), 36), c=((-.20, -1.34, .47), (-.055, .05, .095), 34))
W, H = int(A.get('w', 720)), int(A.get('h', 1280)); S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
S.render.engine = 'CYCLES'; cy = S.cycles; cy.samples = int(A.get('spp', 128)); cy.use_adaptive_sampling = False; cy.max_bounces = 8; cy.diffuse_bounces = 4; cy.glossy_bounces = 4; cy.transparent_max_bounces = 40; cy.transmission_bounces = 6; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.use_denoising = False; S.render.use_persistent_data = True; VL.cycles.denoising_store_passes = True; VL.use_pass_z = True
def setcam(k): e, g, f = CAMS[k]; e, g = Vector(e), Vector(g); co.location = e; co.rotation_euler = (g - e).to_track_quat('-Z', 'Y').to_euler(); cam.angle_y = rad(f); cam.clip_start = .02
os.makedirs(OUT, exist_ok=True); bpy.context.view_layer.update()
if 'look' in A:                          # a quick picture as the eye would see it, the screens shining in one colour
    r, g, b = map(float, A['look'].split(','))
    for m in D.materials:
        if m.name in GR[1:]: next(x for x in m.node_tree.nodes if x.type == 'EMISSION').inputs[0].default_value = (r, g, b, 1)
    for x in D.objects:
        if x.name in GR[1:]: x.visible_camera = True
    cy.use_denoising = True; cy.use_adaptive_sampling = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = float(A.get('ev', 0))
    for k in A['cam'].split(','): setcam(k); S.render.filepath = os.path.join(OUT, f'look-{k}.png'); t0 = time.time(); bpy.ops.render.render(write_still=True); print('made', k, round(time.time() - t0, 1), flush=True)
elif 'cam' in A:                         # the plates: one denoised picture per lamp group, and how far everything is
    ng = D.node_groups.new('cp', 'CompositorNodeTree'); S.compositing_node_group = ng; S.render.use_compositing = True; n, l = ng.nodes, ng.links; rl = n.new('CompositorNodeRLayers'); ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); go = n.new('NodeGroupOutput'); l.new(rl.outputs['Image'], go.inputs[0]); outs = []
    f = n.new('CompositorNodeOutputFile'); f.format.media_type = 'IMAGE'; f.format.file_format = 'OPEN_EXR'; f.format.color_depth = '16'; f.format.exr_codec = 'ZIP'; f.directory = OUT
    for g in GR:
        d = n.new('CompositorNodeDenoise'); l.new(rl.outputs['Combined_' + g], d.inputs['Image']); l.new(rl.outputs['Denoising Albedo'], d.inputs['Albedo']); l.new(rl.outputs['Denoising Normal'], d.inputs['Normal']); f.file_output_items.new('RGBA', g); l.new(d.outputs[0], f.inputs[g])
    f.file_output_items.new('FLOAT', 'z'); l.new(rl.outputs['Depth'], f.inputs['z'])
    for k in A['cam'].split(','): setcam(k); f.file_name = ''; f.directory = os.path.join(OUT, 'plate-' + k) + '/'; S.render.filepath = os.path.join(OUT, f'beauty-{k}.png'); t0 = time.time(); bpy.ops.render.render(write_still=True); print('made', k, round(time.time() - t0, 1), flush=True)
if 'mesh' in A:                          # everything's shape for the film page (plain triangles in the world), where the screens are, and the stations
    dg = bpy.context.evaluated_depsgraph_get(); V, I, base = [], [], 0
    for o in D.objects:
        if o.type != 'MESH' or o.name in GR[1:] or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); V.append(v.astype(np.float32)); I.append(t + base); base += n; print('shape', o.name, n, len(t) // 3); e.to_mesh_clear()
    V = np.concatenate(V); I = np.concatenate(I).astype(np.uint32); open(os.path.join(OUT, 'geo.bin'), 'wb').write(V.tobytes() + I.tobytes()); out = dict(nv=len(V), ni=len(I), cams={}, W=W, H=H)
    for k in CAMS: setcam(k); bpy.context.view_layer.update(); out['cams'][k] = dict(m=[list(r) for r in co.matrix_world], fov=CAMS[k][2])
    for k in ('screen', 'pscreen'): out[k] = [list(r) for r in D.objects[k].matrix_world]
    out['size'] = [SW, SH, PW, PH]; json.dump(out, open(os.path.join(OUT, 'room.json'), 'w')); print(out['nv'], out['ni'])
