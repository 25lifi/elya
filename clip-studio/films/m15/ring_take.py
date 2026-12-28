# the take: where the ring stands, the lamps, the lens, and what changes with time (the film's own clock)
SC = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'media', '')
E = ring(); K = silk(A.get('cloth', SC + 'c1.npz')); K.scale = (1.6, 1.6, 1.4); NAME = engrave(SC + 'name.png'); DYE = dye(SILK)
E.location = (0, .35, 1.15); E.rotation_euler = (rad(24), rad(4), rad(16))
w = D.worlds.new('w'); S.world = w; w.use_nodes = True; wn, wl = w.node_tree.nodes, w.node_tree.links; bg = next(x for x in wn if x.type == 'BACKGROUND'); env = wn.new('ShaderNodeTexEnvironment'); env.image = D.images.load('/home/user/clip-studio/assets/hdri/studio_small_09_2k.hdr'); mp = wn.new('ShaderNodeMapping'); tc = wn.new('ShaderNodeTexCoord'); wl.new(tc.outputs['Generated'], mp.inputs['Vector']); wl.new(mp.outputs['Vector'], env.inputs['Vector']); wl.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .20; mp.inputs['Rotation'].default_value = (0, 0, rad(40))
b2 = wn.new('ShaderNodeBackground'); lp = wn.new('ShaderNodeLightPath'); mxs = wn.new('ShaderNodeMixShader'); wo = next(x for x in wn if x.type == 'OUTPUT_WORLD'); wl.new(lp.outputs['Is Camera Ray'], mxs.inputs[0]); b3 = wn.new('ShaderNodeBackground'); b3.inputs[1].default_value = .62; wl.new(env.outputs[0], b3.inputs[0]); mx3 = wn.new('ShaderNodeMixShader'); wl.new(lp.outputs['Is Transmission Ray'], mx3.inputs[0]); wl.new(bg.outputs[0], mx3.inputs[1]); wl.new(b3.outputs[0], mx3.inputs[2]); wl.new(mx3.outputs[0], mxs.inputs[1]); wl.new(b2.outputs[0], mxs.inputs[2]); wl.new(mxs.outputs[0], wo.inputs[0])
panel('key', (-4.6, 1.4, 5.0), (0, 0, 1.2), 2.6, .8, 620, (1, .95, .88)); panel('rim', (4.2, 3.4, 3.0), (0, 0, 1.3), .5, 3.2, 300, (.86, .93, 1)); panel('strip', (3.0, -4.2, 3.4), (0, 0, 1.6), .22, 2.8, 130); panel('face', (-.6, -5.6, 6.8), (0, 0, 2.0), 1.5, 1.1, 170, (1, .98, .95)); FOOT = panel('foot', (.0, 1.1, 6.6), (0, .8, .2), 4.4, 2.2, 46, (1, .95, .88))
for i, (x, y, z) in enumerate(((-1.8, -5, 5.2), (1.6, -4.4, 6.2), (-3.4, -3.2, 3.2), (2.6, -2.2, 6.0), (.2, -6.4, 3.0), (-2.6, -1.0, 6.6), (3.6, -4.6, 4.8))): panel(f's{i}', (x, y, z), (0, 0, 2.2), .24, .24, 34)      # points for the stone to throw back
cam = D.cameras.new('c'); co = D.objects.new('c', cam); C.objects.link(co); S.camera = co; cam.sensor_width = 36
S.render.engine = 'CYCLES'; cy = S.cycles; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .025; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.max_bounces = 14; cy.transmission_bounces = 12; cy.glossy_bounces = 6; cy.diffuse_bounces = 3; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 8; cy.blur_glossy = .3
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
if 'crop' in A: x0, x1, y0, y1 = map(float, A['crop'].split(',')); S.render.use_border = S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x0, x1, y0, y1
SK = dict(d=lin('#9a8d82'), e=lin('#02432f'), r=lin('#560a13')); GM = dict(d=(1, 1, 1), e=(.03, .78, .40), r=(1., .03, .10)); mix = lambda a, b, u: tuple(lerp(x, y, u) for x, y in zip(a, b))
#            target            az   el   d     lens fstop focus
VIEW = dict(macro0=(.27, -.25, 2.52, -100, 40, 5.6, 85, 1.0, -.12), macro=(.24, -.22, 2.30, -86, 33, 8.3, 85, 1.0, -.2), hero=(0, .1, 1.52, -90, 27, 13.2, 85, .9, -.4), hero2=(0, .1, 1.52, -84, 28, 12.9, 85, .9, -.4), name=(-.10, .66, .52, -79, 40, 5.2, 85, 1.0, .22), name2=(-.10, .66, .52, -75, 41, 4.9, 85, 1.0, .22), phone=(.08, .1, 1.18, -92, 28, 15.2, 85, .9, -.4), phone2=(.08, .1, 1.18, -80, 29, 14.6, 85, .9, -.4))
def look(v): x, y, z, az, el, d, lens, f, focus = v; a, e = rad(az), rad(el); g = Vector((x, y, z)); cam.lens = lens; co.location = g + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * d; co.rotation_euler = (g - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.dof.use_dof = True; cam.dof.focus_distance = d + focus; cam.dof.aperture_fstop = f
TE, TR, TN, TB = 4.75, 6.20, 7.05, 10.10       # emerald, ruby, to the name, back again
def way(t):
    V = VIEW; q = lambda a, b, u: mix(V[a] if isinstance(a, str) else a, V[b] if isinstance(b, str) else b, u)
    if 'phone' in A: return q('phone', 'phone2', clamp((t - 10.4) / 5))
    m = q('macro0', 'macro', clamp(t / 2.6)); h = q('hero', 'hero2', clamp((t - 2) / 6)); n = q('name', 'name2', clamp((t - 7.5) / 3)); u = sm(1.55, 3.55, t); v = list(q(m, h, u)); v[5] = math.exp(lerp(math.log(m[5]), math.log(h[5]), u)); k = sm(TN, 8.25, t) * (1 - sm(TB, 11.35, t)); return mix(v, n, k)
def put(t):
    FOOT.data.energy = lerp(9, 46, sm(TN, 8.0, t) * (1 - sm(TB, 11.0, t)))
    look(way(t)); a, b, t0 = ('d', 'e', TE) if t < TR else ('e', 'r', TR); r = 1.2 + 10.5 * clamp((t - t0) / 1.0) ** 1.3 if t > t0 else 0; DYE(SK[a], SK[b], r); GEM.set('Base_Color', mix(GM[a], GM[b], sm(t0 - .02, t0 + .26, t)))
    f = clamp((t - t0) / .9); f = f * f * (3 - 2 * f); c = mix(SK[a], SK[b], f); b2.inputs[0].default_value = (*[x * .16 for x in c], 1); NAME.default_value = 1.25 * clamp((t - 8.35) / 1.25) if t < TB + 3 else 2
    E.rotation_euler = (rad(24), rad(4), rad(16 - 5 * math.sin((t - 2) * .5)))
os.makedirs(OUT, exist_ok=True); fps = float(A.get('fps', 30)); L = [(A.get('tag', '') + f't{float(x):.2f}', float(x)) for x in A['t'].split(',')] if 't' in A else [(f'r{i:05d}', i / fps) for i in range(*map(int, A['range'].split(':')))]
for n, t in L:
    p = os.path.join(OUT, n + '.png')
    if os.path.exists(p) and 'redo' not in A: continue
    put(t); S.render.filepath = p; t0 = time.time(); bpy.ops.render.render(write_still=True); print('made', n, round(time.time() - t0, 1), 's', flush=True)
