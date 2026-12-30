"""m20: a wall of flaps, like an old departures board, stuck on «soon»; it turns into a working site, the owner changes the picture from a phone, a customer books a day, the language turns, elyaweb.
Units: about 40 cm, z up, the camera looks along +y, the wall is the plane y = 0.   First scapes.py, pages.cjs, flaps.py.   .venv3d/bin/python show.py --out media/DIR [--list frames] [--width 360] [--samples 12]   (60 to the second)"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from lib import *
import lib, bpy, numpy as np; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from geo import *
UI = HERE + '/media/ui/'; N = round(DUR * FPS) + 2; TT = [i / FPS for i in range(N)]; ZC = Z0 + H / 2; io = lambda t, a, b: smoother((t - a) / (b - a))

def build(): bpy.context.scene.world = None; hall(); flaps(); owner(); light(); shot()

def flaps():
    d = np.load(HERE + '/media/flaps.npz')['d']; n = len(d); g = .013; hw = CW / 2 - g; hh = CH / 2 - .006; dp = .011
    O = np.array([(-hw + .035, .012), (hw - .035, .012), (hw - .035, .055), (hw, .062), (hw, hh - .03), (hw - .012, hh - .010), (hw - .03, hh), (-hw + .03, hh), (-hw + .012, hh - .010), (-hw, hh - .03), (-hw, .062), (-hw + .035, .055)]); k = len(O)
    hx = -W / 2 + (d[:, 1] + .5) * CW; hz = Z0 + H - (d[:, 0] + .5) * CH; V = 2 * k      # a flap: its outline twice, front and back
    lx = np.tile(np.r_[O[:, 0], O[:, 0]], n); lr = np.tile(np.r_[O[:, 1], O[:, 1]], n); ld = np.tile(np.r_[np.full(k, dp / 2), np.full(k, -dp / 2)], n); co = np.stack([np.repeat(hx, V) + lx, np.zeros(n * V), np.repeat(hz, V) + lr], 1)
    fr = list(range(k)); ba = list(range(2 * k - 1, k - 1, -1)); sides = [v for i in range(k) for v in (i, i + k, (i + 1) % k + k, (i + 1) % k)]; one = np.array(fr + ba + sides); loops = (one[None] + (np.arange(n) * V)[:, None]).ravel(); tot = np.tile(np.r_[k, k, np.full(k, 4)], n); st = np.r_[0, np.cumsum(tot)[:-1]]
    me = D.meshes.new('flaps'); me.vertices.add(n * V); me.vertices.foreach_set('co', co.ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start', st); me.polygons.foreach_set('material_index', np.tile(np.r_[0, 0, np.ones(k, int)], n)); me.polygons.foreach_set('use_smooth', np.zeros(len(tot), bool)); me.update(calc_edges=True)
    # one sheet of all eight pages, four across: the front carries the old page's upper half, the back (seen after the fall) the new page's lower half
    X = np.repeat(hx, k) + np.tile(O[:, 0], n); up_ = np.repeat(hz, k) + np.tile(O[:, 1], n); dn = np.repeat(hz, k) - np.tile(O[:, 1], n)
    def at(x, z, p): p = np.repeat(p, k); return np.stack([((x + W / 2) / W + p % 4) / 4, ((z - Z0) / H + 1 - p // 4) / 2], 1)
    F = at(X, up_, d[:, 4]).reshape(n, k, 2); B = at(X, dn, d[:, 5]).reshape(n, k, 2); uv = np.zeros((n, len(one), 2)); uv[:, :k] = F; uv[:, k:2 * k] = B[:, ::-1]; me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    for nm, v in (('t0', d[:, 2]), ('tp', d[:, 3]), ('tn', d[:, 6]), ('hz', hz), ('hx', hx)): me.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', np.repeat(v, V).astype(np.float32))
    for nm, v in (('lr', lr), ('ld', ld), ('lx', lx)): me.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', v.astype(np.float32))
    m = mat('flap', rough=.36, coat=.18, coat_rough=.16, spec=.35); nt = NT(m.node_tree); b = bsdf(m); im = nt.n('TexImage', _image=sheet(), _extension='EXTEND', _interpolation='Cubic'); c = im.outputs[0]; nt.link(nt.mix(.30, c, (0, 0, 0, 1)), b.inputs['Base Color']); nt.link(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .36
    o = add('flaps', me, [m, mat('edge', '#0b0a09', rough=.6)]); mo = o.modifiers.new('fall', 'NODES'); mo.node_group = fall()
def sheet():
    f = HERE + '/media/ui/sheet.png'
    if not os.path.exists(f) or os.path.getmtime(f) < max(os.path.getmtime(UI + f'p{i}.png') for i in range(8)):
        import subprocess; subprocess.run(['ffmpeg', '-v', 'error', '-y', *[a for i in range(8) for a in ('-i', UI + f'p{i}.png')], '-filter_complex', '[0][1][2][3]hstack=4[a];[4][5][6][7]hstack=4[b];[a][b]vstack', f], check=True)
    return D.images.load(f)
def fall():
    """Every point turned about its own hinge by the time: rests, falls faster and faster, knocks, settles. A flap that is covered is folded away into its hinge."""
    G = D.node_groups.new('fall', 'GeometryNodeTree'); G.is_modifier = True
    G.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); G.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); new = G.nodes.new; L = G.links.new; i, o = new('NodeGroupInput'), new('NodeGroupOutput')
    def M(op, *a):
        q = new('ShaderNodeMath'); q.operation = op
        for j, v in enumerate(a):
            if isinstance(v, (int, float)): q.inputs[j].default_value = v
            else: L(v, q.inputs[j])
        return q.outputs[0]
    def A(n_): q = new('GeometryNodeInputNamedAttribute'); q.data_type = 'FLOAT'; q.inputs['Name'].default_value = n_; return [s for s in q.outputs if s.type == 'VALUE' and s.enabled][0]
    cl = lambda v: M('MINIMUM', M('MAXIMUM', v, 0.), 1.); t = M('SUBTRACT', new('GeometryNodeInputSceneTime').outputs['Seconds'], 1 / FPS); t0, tp, tn = A('t0'), A('tp'), A('tn'); s = M('SUBTRACT', t, t0); u = cl(M('DIVIDE', s, FD)); w = M('MAXIMUM', M('SUBTRACT', s, FD), 0.)
    lean = M('MULTIPLY', M('MULTIPLY', cl(M('DIVIDE', M('SUBTRACT', M('SUBTRACT', t, tp), .04), .05)), M('SUBTRACT', 1., u)), .022); kick = M('MULTIPLY', M('MULTIPLY', M('EXPONENT', M('MULTIPLY', w, -26.)), M('ABSOLUTE', M('SINE', M('MULTIPLY', w, 44.)))), .30)
    a = M('SUBTRACT', M('ADD', M('MULTIPLY', M('POWER', u, 1.75), math.pi), lean), kick); on = M('MULTIPLY', M('GREATER_THAN', t, tp), M('LESS_THAN', t, tn)); r, dd = M('MULTIPLY', A('lr'), on), M('MULTIPLY', A('ld'), on); ca, sa = M('COSINE', a), M('SINE', a)
    y = M('SUBTRACT', M('MULTIPLY', M('SUBTRACT', 1., on), .06), M('ADD', M('MULTIPLY', r, sa), M('MULTIPLY', dd, ca))); z = M('ADD', A('hz'), M('SUBTRACT', M('MULTIPLY', r, ca), M('MULTIPLY', dd, sa))); x = M('ADD', A('hx'), M('MULTIPLY', A('lx'), on))
    c = new('ShaderNodeCombineXYZ'); L(x, c.inputs[0]); L(y, c.inputs[1]); L(z, c.inputs[2]); sp = new('GeometryNodeSetPosition'); L(i.outputs[0], sp.inputs['Geometry']); L(c.outputs[0], sp.inputs['Position']); L(sp.outputs[0], o.inputs[0]); return G

def hall():
    wl = tex_mat('conc', 'concrete_wall_008', .035, tint='#3d3732', rough_mul=.9, bump=.5); fl = tex_mat('floor', 'concrete_floor_worn_001', .05, tint='#57504a', rough_mul=.42, bump=.12, coat=.55, coat_rough=.10); blk = mat('box', '#060505', rough=.8); st = mat('steel', '#2a2622', rough=.34, metal=1., grain=[2., .05])
    a = rbox('wall', (150, 2, 90), .05, 2, wl); a.location = (0, 4.2, 44); f = rbox('floor', (150, 130, 1), .02, 2, fl); f.location = (0, -60, -.5); c = rbox('case', (W + .3, 1.6, H + .3), .03, 2, blk); c.location = (0, .95, ZC)
    q = .55
    for i, (x, z, sx, sz) in enumerate(((0, Z0 - q / 2 - .06, W + 2 * q + .12, q), (0, Z0 + H + q / 2 + .06, W + 2 * q + .12, q), (-W / 2 - q / 2 - .06, ZC, q, H + .12), (W / 2 + q / 2 + .06, ZC, q, H + .12))): b = rbox(f'fr{i}', (sx, 2.5, sz), .06, 3, st); b.location = (x, .80, z)
    for s in (-1, 1): b = rbox('leg', (.9, 1.6, Z0), .05, 3, st); b.location = (s * (W / 2 - 1.5), 1.1, Z0 / 2 - .5)
    lt = mat('strip', '#000000', emit='#ffd9a4', emit_power=16.)      # a line of light behind the frame, on the concrete
    for s in (-1, 1): b = rbox('ln', (.10, .10, H), .02, 2, lt); b.location = (s * (W / 2 + .30), 2.75, ZC)
    b = rbox('ln', (W, .10, .10), .02, 2, lt); b.location = (0, 2.75, Z0 + H + .30)

PH = dict(w=3.55, k=3.55 / 390)
def owner():
    """The owner's phone, held up in front of the wall for a moment: a picture is chosen, and the wall follows."""
    w = PH['w']; h = w * 844 / 390; root = empty('own'); ti = mat('band', '#8b7c68', rough=.26, metal=1., grain=[30, .04]); gl = mat('bk', '#0b0908', rough=.1, coat=1.); hold = empty('own-h', parent=root); hold.rotation_euler = (rad(90), 0, 0)
    slab('band', w + .26, h + .26, .42, .60, .10, ti, hold); slab('face', w + .16, h + .16, .05, .56, .015, gl, hold, (0, 0, .20)); m = mat('ed', rough=.08, coat=1.); nt = NT(m.node_tree); b = bsdf(m); v = nt.n('Value'); v.name = 'on'; tx = lambda f: nt.n('TexImage', _image=D.images.load(UI + f + '.png'), _extension='EXTEND').outputs[0]
    c = nt.mix(v.outputs[0], tx('ed0'), tx('ed1')); b.inputs['Base Color'].default_value = (0, 0, 0, 1); nt.link(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .92; bake_sock(m, v.outputs[0], np.array([1. if t >= T['pick'] else 0. for t in TT]))
    s = slab('scr', w, h, .01, .47, 0., m, hold, (0, 0, .232)); uv_plane(s, w, h); i = slab('isle', 1.0, .28, .012, .139, .003, mat('isle', '#010101', rough=.1), hold, (0, h / 2 - .32, .242))
    rg = mat('ring', '#000000', emit='#ffffff', emit_power=1.6); q = add('ring', curve_mesh('ring', [rrect(1, 1, .5, 24, 2.), rrect(.86, .86, .43, 24, 2.)], .01, 0), [rg], hold); a = T['pick']
    bake_mats(q, [Matrix.Translation((.35, h / 2 - (74 + 84 + 186 + 86) * PH['k'], .30)) @ Matrix.Scale(max(.001, (.35 + .75 * out3((t - a + .02) / .32)) if a - .02 < t < a + .34 else .001), 4) for t in TT]); bake_sock(rg, bsdf(rg).inputs['Emission Strength'], np.array([1.8 * (1 - clamp((t - a) / .32)) for t in TT]))
    M = []
    for t in TT:
        a_, b_ = T['pick'] - 1.0, T['pick'] + .62; u = out3((t - a_) / .55); v_ = in3((t - b_) / .5); p = Vector((-1.45, -21.2, 14.5)).lerp(Vector((-1.25, -21.2, 14.7)), clamp((t - a_) / 1.6)) + Vector((-1.2, 0, -9.5)) * (1 - u) + Vector((-1.5, 2., -10.5)) * v_
        dip = .06 * math.exp(-((t - T['pick'] - .03) / .05) ** 2); M.append(Matrix.Translation(p + Vector((0, dip, 0))) @ Euler_(-7 + 12 * (1 - u) - 14 * v_, 0, 9 - 5 * clamp((t - a_) / 1.6)) if a_ <= t <= b_ + .5 else Matrix.Translation((0, 40, -60)))
    bake_mats(root, M)
def Euler_(x, y, z): from mathutils import Euler; return Euler((rad(x), rad(y), rad(z))).to_matrix().to_4x4()

def light():
    from mathutils import Color
    k = area('key', (-17, -30, 46), (14, 14), 15500, look=(0, 0, 14), color='#fff0dc'); r = area('rim', (21, -10, 24), (4, 26), 5200, look=(0, 0, 15), color='#ffd2a0'); f = area('fill', (0, -55, 20), (50, 34), 7500, look=(0, 0, 14), color='#dfe6ff'); f.visible_glossy = False; k.visible_glossy = True
    a = area('graze', (0, -5.5, Z0 + H + 7), (17, 2.5), 3300, look=(0, 0, ZC), color='#ffeccf')

def shot():
    # from, to, aim at both ends, azimuth, elevation, distance
    ST = [(0., .30, (3.4, 0, 15.6), (2.6, 0, 15.7), 47, 41, -4, -3, 5.0, 7.5), (1.55, 2.45, (0, 0, 17.4), (0, 0, 17.5), 13, 9, -3, -2, 50, 48), (3.35, 4.75, (0, 0, 18.6), (0, 0, 18.6), -10, -15, -3, -4, 48, 45.5), (5.15, 5.95, (-.1, 0, 17.0), (0, 0, 17.2), 0, -1, 0, 0, 37, 37.4), (6.75, 7.50, (0, 0, 18.5), (0, 0, 18.5), 8, 12, -3, -3, 47, 45.5), (7.98, 8.72, (1.7, 0, 11.4), (1.4, 0, 11.3), 15, 11, 2, 3, 27, 26.), (9.12, 9.80, (0, 0, 12.6), (0, 0, 12.5), 3, 0, 1, 1, 37.5, 36.5), (10.55, 11.75, (0, 0, 18.5), (0, 0, 18.5), -14, -9, -4, -3, 47, 46), (12.9, 14.8, (0, 0, 17.8), (0, 0, 17.7), 5, 0, -2, -1, 51, 48.5)]
    def at(S, t): a, b, p0, p1, z0, z1, e0, e1, d0, d1 = S; u = max(-.3, min(1.3, (t - a) / (b - a))); return [*Vector(p0).lerp(Vector(p1), u), lerp(z0, z1, u), lerp(e0, e1, u), lerp(d0, d1, u)]
    V = []
    for t in TT:
        i = max([k for k in range(len(ST)) if t >= ST[k][0]] or [0]); v = at(ST[i], t)
        if i + 1 < len(ST) and t > ST[i][1]: v2 = at(ST[i + 1], t); u = smoother((t - ST[i][1]) / (ST[i + 1][0] - ST[i][1])); v = [lerp(a, b, u) for a, b in zip(v, v2)]
        V.append(v)
    c = D.cameras.new('cam'); o = D.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.sensor_width = 36; c.clip_end = 900; c.clip_start = .1; c.lens = 50; loc, q, fo, ap = [], [], [], []
    for k, (x, y, z, az, el, d) in enumerate(V):
        t = TT[k]; a = Vector((x, y, z)); e = a + Vector((math.sin(rad(az)) * math.cos(rad(el)), -math.cos(rad(az)) * math.cos(rad(el)), math.sin(rad(el)))) * d; loc.append(e); q.append((a - e).to_track_quat('-Z', 'Y')); near = io(t, T['pick'] - .95, T['pick'] - .55) * (1 - io(t, T['pick'] + .05, T['pick'] + .42)); fo.append(lerp(d, 16.0, near)); ap.append(lerp(lerp(.16, .9, smooth((d - 8) / 20)), .11, near))
    for k in range(1, len(q)):
        if q[k].dot(q[k - 1]) < 0: q[k].negate()
    o.rotation_mode = 'QUATERNION'; bake(o, 'location', np.array(loc)); bake(o, 'rotation_quaternion', np.array(q)); c.dof.use_dof = True; bake(c, 'dof.focus_distance', np.array(fo)); bake(c, 'dof.aperture_fstop', np.array(ap)); S = bpy.context.scene; S.render.use_motion_blur = True; S.render.motion_blur_shutter = 1. if '--prev' in sys.argv else .5

if __name__ == '__main__': run(build, DUR, samples=16, look='AgX', contrast='Medium High Contrast', exposure=.25, bounces=4, quality='BALANCED')
