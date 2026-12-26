"""Film 4 «لوحة المطار»: a hall in black and amber, a wall of 2,320 real split flaps. A count-down on one flap (٣ ٢ ١), then the whole wall takes off: «مشروعك على
وشك الإقلاع», three sites arriving flap by flap, the elyaweb logo. The flaps are one mesh turned by geometry nodes, so every one of them really moves. 14.4 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
DUR = 14.4; ART = os.path.join(HERE, 'art'); C, R, CW, CH = 40, 58, .16, .19; W, H = C * CW, R * CH; Z0 = .55; N = 11; FL = .135; HC, HR = 20, 29      # the count-down cell (column, row from the top)
hx, hz = (HC + .5) * CW - W / 2, Z0 + H - (HR + .5) * CH
def times():
    """When every flap turns over, for each of its ten turns: waves over the wall, a little uneven, never two at once on one flap."""
    rng = np.random.default_rng(11); c, r = np.meshgrid(np.arange(C), np.arange(R)); x, z = (c + .5) / C - .5, (r + .5) / R - .5; d = np.hypot(x * W - hx, (z * H + (hz - Z0 - H / 2))) ; j = lambda a: rng.uniform(-a, a, c.shape); hero = (c == HC) & (r == HR); T = np.zeros((R, C, N - 1))
    T[..., 0] = np.where(hero, .52, rng.uniform(.15, .75, c.shape)); T[..., 1] = np.where(hero, 1.06, rng.uniform(.8, 1.3, c.shape)); T[..., 2] = np.where(hero, 1.56, 1.58 + d * .10 + j(.03)); T[..., 3] = T[..., 2] + .17 + rng.uniform(0, .35, c.shape)
    T[..., 4] = 4.28 + (x + .5) * .55 + (z + .5) * .55 + j(.05); T[..., 5] = T[..., 4] + .15 + rng.uniform(0, .12, c.shape); T[..., 6] = 6.95 + (.5 - x) * 1.0 + .10 * np.sin(z * 9) + j(.03); T[..., 7] = 9.10 + (.5 - z) * 1.05 + .10 * np.sin(x * 8) + j(.03)
    e = np.hypot(x * W, z * H); T[..., 8] = 11.15 + (e.max() - e) / e.max() * .75 + j(.05); T[..., 9] = T[..., 8] + .15 + rng.uniform(0, .15, c.shape); return T


def board(name, cells, tf, m):
    """The flaps of these cells as one mesh. Each cell: upper plate, lower plate, the turning flap (front, back, rim). UV = its place in the whole picture."""
    r_, g = .012, .0035; w, h = CW / 2 - g, CH / 2 - g; o = [(-w, .002)] + [(-w + r_ - r_ * math.cos(a), h - r_ + r_ * math.sin(a)) for a in np.linspace(0, math.pi / 2, 4)] + [(w - r_ + r_ * math.sin(a), h - r_ + r_ * math.cos(a)) for a in np.linspace(0, math.pi / 2, 4)] + [(w, .002)]; n = len(o); th = .0045
    V, F, UV, K, HG, TF = [], [], [], [], [], []
    for (r, c) in cells:
        cx, cz = (c + .5) * CW - W / 2, Z0 + H - (r + .5) * CH; u = lambda x: (cx + x + W / 2) / W; v = lambda z: (cz + z - Z0) / H
        def face(pts, uv, k): b = len(V); V.extend(pts); F.append(list(range(b, b + len(pts)))); UV.extend(uv); K.extend([k] * len(pts)); HG.extend([(cx, 0, cz)] * len(pts)); TF.extend([tf[r, c]] * len(pts))
        face([(cx + x, .012, cz + z) for x, z in o][::-1], [(u(x), v(z)) for x, z in o][::-1], 0); face([(cx + x, .012, cz - z) for x, z in o], [(u(x), v(-z)) for x, z in o], 1)
        face([(cx + x, -th, cz + z) for x, z in o][::-1], [(u(x), v(z)) for x, z in o][::-1], 2); face([(cx + x, th, cz + z) for x, z in o], [(u(x), v(-z)) for x, z in o], 3)
        for i in range(n): a, b = o[i], o[(i + 1) % n]; face([(cx + a[0], -th, cz + a[1]), (cx + b[0], -th, cz + b[1]), (cx + b[0], th, cz + b[1]), (cx + a[0], th, cz + a[1])], [(u(0), v(z * .0 + .5 * h)) for _, z in (a, b, b, a)], 4)
    me = D.meshes.new(name); me.from_pydata(V, [], F); uvl = me.uv_layers.new(name='UVMap'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uvl.data.foreach_set('uv', np.array(UV)[li].ravel())
    for nme, ty, arr in [('kind', 'FLOAT', np.array(K, float)), ('hinge', 'FLOAT_VECTOR', np.array(HG))] + [(f'tf{i}', 'FLOAT', np.array(TF)[:, i]) for i in range(N - 1)]: at = me.attributes.new(nme, ty, 'POINT'); at.data.foreach_set('vector' if ty == 'FLOAT_VECTOR' else 'value', arr.ravel())
    ob = add(name, me, [m]); ob.modifiers.new('flip', 'NODES').node_group = flipper(); return ob


def flipper():
    """Geometry nodes: time → which turn a flap is in, its angle, and the picture each of its faces shows."""
    if 'flipper' in D.node_groups: return D.node_groups['flipper']
    ng = D.node_groups.new('flipper', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n = ng.nodes; L = ng.links.new
    gi, go = n.new('NodeGroupInput'), n.new('NodeGroupOutput'); tm = n.new('GeometryNodeInputSceneTime').outputs['Seconds']; mt = NT(ng)
    def attr(k, ty='FLOAT'): a = n.new('GeometryNodeInputNamedAttribute'); a.data_type = ty; a.inputs['Name'].default_value = k; return next(s for s in a.outputs if s.enabled and s.name == 'Attribute')
    ix, last = None, None
    for i in range(N - 1):
        a = attr(f'tf{i}'); on = mt.math('GREATER_THAN', tm, a); v = mt.math('SUBTRACT', mt.math('MULTIPLY', mt.math('ADD', a, 100.0), on), 100.0); ix = on if ix is None else mt.math('ADD', ix, on); last = v if last is None else mt.math('MAXIMUM', last, v)
    u = mt.math('MINIMUM', mt.math('DIVIDE', mt.math('SUBTRACT', tm, last), FL), 1.0); ang = mt.math('MULTIPLY', mt.math('POWER', u, 1.7), math.pi); k = attr('kind'); isf = mt.math('GREATER_THAN', k, 1.5); old = mt.math('MULTIPLY', mt.math('GREATER_THAN', k, .5), mt.math('LESS_THAN', k, 2.5))
    sh_ = mt.math('MAXIMUM', mt.math('SUBTRACT', ix, old), 0.0); st = n.new('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT'; st.domain = 'POINT'; st.inputs['Name'].default_value = 'pic'; L(gi.outputs[0], st.inputs['Geometry']); L(sh_, next(s for s in st.inputs if s.enabled and s.name == 'Value'))
    vr = n.new('ShaderNodeVectorRotate'); vr.rotation_type = 'X_AXIS'; L(n.new('GeometryNodeInputPosition').outputs[0], vr.inputs['Vector']); L(attr('hinge', 'FLOAT_VECTOR'), vr.inputs['Center']); L(mt.math('MULTIPLY', ang, isf), vr.inputs['Angle'])
    sp = n.new('GeometryNodeSetPosition'); L(st.outputs[0], sp.inputs['Geometry']); L(vr.outputs[0], sp.inputs['Position']); L(sp.outputs[0], go.inputs[0]); return ng


def flap_mat(name, path, region=(0, 0, 1, 1), glow=.42):
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); I = bsdf(m).inputs; s = nt.n('SeparateXYZ', Vector=nt.n('UVMap').outputs[0]); pic = nt.n('Attribute', _attribute_name='pic').outputs['Fac']; x0, y0, w, h = region
    u = nt.math('DIVIDE', nt.math('ADD', nt.math('ROUND', pic), nt.math('DIVIDE', nt.math('SUBTRACT', s.outputs[0], x0), w)), N); v = nt.math('DIVIDE', nt.math('SUBTRACT', s.outputs[1], y0), h); t = image(path, nt, nt.n('CombineXYZ', X=u, Y=v).outputs[0], 'EXTEND', interp='Linear')
    nt.link(t.outputs['Color'], I['Base Color']); nt.link(t.outputs['Color'], I['Emission Color']); I['Emission Strength'].default_value = glow; I['Roughness'].default_value = .38; I['Specular IOR Level'].default_value = .45; m.cycles.emission_sampling = 'NONE'; return m


def build():
    nf = round(DUR * FPS) + 2; T = [f / FPS for f in range(nf)]; fl = lambda f: np.array([f(t) for t in T]); tf = times()
    world('#2a1c10', .35); blk = mat('frame', '#0a0908', rough=.3, coat=.7, coat_rough=.08); floor = mat('floor', '#0b0907', rough=.13, spec=.6, coat=.5, coat_rough=.04, grain=[1.5, .05]); wallm = mat('hall', '#14100c', rough=.6); br = gold('brass', .2)
    rbox('floor', (60, 60, .2), 0, 1, floor, (0, -14, -.1)); rbox('hall', (60, .2, 30), 0, 1, wallm, (0, 1.6, 15))
    out = [(-W / 2 - .16, Z0 - .16), (W / 2 + .16, Z0 - .16), (W / 2 + .16, Z0 + H + .16), (-W / 2 - .16, Z0 + H + .16)]; inn = [(-W / 2 - .01, Z0 - .01), (W / 2 + .01, Z0 - .01), (W / 2 + .01, Z0 + H + .01), (-W / 2 - .01, Z0 + H + .01)]
    o = add('rim', curve_mesh('rim', [out, inn], .5, .03, 4), [blk]); o.rotation_euler = (rad(90), 0, 0); o.location = (0, .05, 0); shade(o, 30); o = add('rim-line', curve_mesh('rim-line', [[(x * 1.004, z) for x, z in inn], inn], .02, .002, 1), [br]) if False else None
    rbox('backing', (W + .1, .1, H + .1), 0, 1, mat('back', '#050404', rough=.8), (0, .12, Z0 + H / 2))
    hero = {(r, c) for r in range(27, 32) for c in range(18, 23)}; big = [(r, c) for r in range(R) for c in range(C) if (r, c) not in hero]
    board('wall', big, tf, flap_mat('wall', os.path.join(ART, 'board/wall.png'))); board('near', sorted(hero), tf, flap_mat('near', os.path.join(ART, 'board/hero.png'), (18 / C, 1 - 32 / R, 5 / C, 5 / R)))
    # light: one long strip grazing down the wall (every flap throws its own little shadow), a soft front, amber pools in the hall
    area('graze', (0, -1.5, Z0 + H + 1.3), (7, .35), 900, (0, .3, 4.2), '#ffe3b8'); area('up', (0, -1.6, .15), (6, .3), 90, (0, .2, 5), '#ffb45a'); area('front', (-5, -9, 9), (4, 4), 420, (0, 0, 6), '#fff2df'); area('side', (7, -4, 7), (1, 8), 200, (0, 0, 6), '#ff9d3c')
    nl = area('nearlight', (hx - .5, -.75, hz + .55), (.25, .25), 1, (hx, 0, hz), '#ffe2b5'); bake(nl.data, 'energy', fl(lambda t: 5.5 * (1 - smooth((t - 1.6) / .5))))
    for i, x in enumerate((-4.6, 4.6)): m = mat(f'neon{i}', '#ffffff', emit='#ff9a2e', emit_power=9); m.cycles.emission_sampling = 'NONE'; rbox(f'neon{i}', (.05, .05, 9.4), .02, 3, m, (x, .6, 5.6)); area(f'neonl{i}', (x, .2, 5.6), (.2, 9), 130, (x * .4, 6, 5.6), '#ff9a2e', glossy=False)
    zc = Z0 + H / 2
    camera([[0, hx + .13, -.50, hz - .12, hx, 0, hz - .002, 50], [1.50, hx + .05, -.43, hz - .05, hx, 0, hz, 50, 'lin'], [1.72, hx + .06, -.50, hz - .06, hx, 0, hz, 50, 'io'], [2.62, 2.2, -17.4, 4.0, 0, 0, zc - .35, 50, 'expo'], [4.15, .9, -16.4, 4.6, 0, 0, zc - .1, 50, 'lin'],
            [4.95, -3.3, -3.6, 3.6, .5, 0, 6.6, 42, 'io'], [5.35, -2.9, -3.9, 4.6, .5, 0, 6.8, 42, 'lin'], [6.10, -.6, -16.2, 5.4, 0, 0, zc + .3, 50, 'io'], [6.85, -.1, -15.6, 5.6, 0, 0, zc + .35, 50, 'lin'], [7.55, 3.5, -3.8, 8.2, -.5, 0, 6.5, 42, 'io'], [7.95, 3.1, -4.2, 7.6, -.5, 0, 6.1, 42, 'lin'], [8.65, .6, -16.2, 5.5, 0, 0, zc + .3, 50, 'io'], [9.05, .3, -15.6, 5.5, 0, 0, zc + .3, 50, 'lin'],
            [9.75, .4, -4.4, 1.2, 0, 0, 6.6, 38, 'io'], [10.15, .2, -5.0, 1.7, 0, 0, 6.6, 40, 'lin'], [10.85, 0, -16.0, 5.3, 0, 0, zc + .2, 50, 'io'], [11.25, 0, -15.8, 5.3, 0, 0, zc + .1, 50, 'lin'], [12.4, -.9, -18.0, 4.6, 0, 0, zc - .25, 50, 'io'], [DUR, 0, -16.6, 5.5, 0, 0, zc + .25, 50, 'out']], DUR, .10,
           fstop=[[0, 1.5], [1.6, 1.5], [2.5, 1.4], [4.2, 1.4], [4.9, .8], [5.4, .8], [6.1, 1.4], [6.9, 1.4], [7.5, .8], [8, .8], [8.7, 1.4], [9.1, 1.4], [9.7, .9], [10.2, .9], [10.9, 1.4], [DUR, 1.4]],
           focus=[[0, hx, -.02, hz], [1.7, hx, -.02, hz], [2.5, 0, 0, zc], [4.2, 0, 0, zc], [4.95, -.2, 0, 6.2], [5.4, -.2, 0, 6.2], [6.1, 0, 0, zc], [6.9, 0, 0, zc], [7.55, .2, 0, 6.6], [8, .2, 0, 6.6], [8.7, 0, 0, zc], [9.1, 0, 0, zc], [9.75, 0, 0, 5.6], [10.2, 0, 0, 5.6], [10.9, 0, 0, zc], [DUR, 0, 0, zc]], shake=[[.52 + FL, .0006], [1.06 + FL, .0006], [1.56 + FL, .002]])


if __name__ == '__main__': run(build, DUR)
