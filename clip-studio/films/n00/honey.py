"""n00 honey: a honey shop's page is a real comb. Honey falls into its cells and glows with the light of the screen. Centimetres; the page's glass is z = 0, its top is +y.
/home/user/clip-studio/.venv3d/bin/python honey.py --out media/hs --width 540 --samples 24 --list 0 --noblur"""
import os, sys, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import lib; from lib import *; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import real; real.PH = '/home/user/clip-studio/films/ph'; from real import *
from shapely.geometry import Polygon; from shapely.ops import unary_union; from skimage.measure import marching_cubes; from scipy.ndimage import gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); A = HERE + '/media/art/'; C = json.load(open(HERE + '/cells.json')); s = 6.75 / 390; R = C['R'] * s; HW = R * math.sqrt(3); WALL = .13; HGT = .74
px = lambda x, y: ((x - 195) * s, (422 - y) * s); pos = lambda c: (c['x'] * HW, px(0, C['y0'])[1] - c['r'] * R * 1.5)
hexa = lambda x, y, r: Polygon([(x + r * math.sin(k * math.pi / 3), y + r * math.cos(k * math.pi / 3)) for k in range(6)])
TB = -.84
def mesh(name, v, f):
    v = np.asarray(v, np.float64); f = np.asarray(f); me = D.meshes.new(name)
    if f.shape[1] == 3 and np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0: f = f[:, ::-1]      # a closed shape looks outwards
    me.from_pydata(v.tolist(), [], f.tolist()); return me

def honey_mat(name, col, dens):
    """Clear, thick, amber. The light of the page comes up through it; shadow rays pass, tinted."""
    m = D.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); b = bsdf(m); b.inputs['Transmission Weight'].default_value = 1; b.inputs['Roughness'].default_value = .0; b.inputs['IOR'].default_value = 1.47; b.inputs['Base Color'].default_value = (1, 1, 1, 1)
    o = m.node_tree.nodes['Material Output']; lp = nt.n('LightPath'); tr = nt.n('BsdfTransparent', Color=(1, .93, .78, 1)); mx = nt.n('MixShader', Fac=lp.outputs['Is Shadow Ray']); nt.link(b.outputs[0], mx.inputs[1]); nt.link(tr.outputs[0], mx.inputs[2]); nt.link(mx.outputs[0], o.inputs['Surface'])
    va = nt.n('VolumeAbsorption', Color=lin(col), Density=dens); nt.link(va.outputs[0], o.inputs['Volume']); return m

def phone_():
    ti = mat('ti', '#7a5a34', rough=.25, metal=1.); gl = mat('bezel', '#050302', rough=.05, coat=1., coat_rough=.02)
    slab('body', 7.24, 15.09, .80, 1.12, .16, ti, loc=(0, 0, -.425), n=20); slab('front', 7.10, 14.95, .10, 1.06, .045, gl, loc=(0, 0, -.052), n=20); slab('isle', 1.95, .52, .012, .259, .003, mat('isle', '#020203', rough=.08), loc=(0, px(0, 27)[1], .012))
    p = slab('page', 6.75, 844 * s, .006, .93, 0, None, loc=(0, 0, .002), n=20); uv_plane(p, 6.75, 844 * s); m = mat('page', rough=.35, coat=0, spec=.12); nt = NT(m.node_tree); b = bsdf(m); t = nt.n('TexImage', _image=D.images.load(A + 'honey.png'), _extension='EXTEND', _interpolation='Cubic'); nt.link(t.outputs[0], b.inputs['Emission Color']); b.inputs['Base Color'].default_value = (.02, .015, .01, 1); b.inputs['Emission Strength'].default_value = .95
    p.data.materials.clear(); p.data.materials.append(m)
    for x, y, h in ((3.64, 2.6, 1.7), (-3.64, 3.6, .55), (-3.64, 2.35, 1.05), (-3.64, 1.05, 1.05)): rbox(f'btn{y}', (.09, h, .30), .035, 3, ti, (x, y, -.42))

def comb():
    page = Polygon(rrect(6.75 - .16, 844 * s - .16, .85, 12)); wax = mat('wax', '#d98a14', rough=.38, coat=.25, coat_rough=.25, spec=.5); b = bsdf(wax); b.inputs['Subsurface Weight'].default_value = .85; b.inputs['Subsurface Radius'].default_value = (.8, .34, .05); b.inputs['Subsurface Scale'].default_value = .35
    nt = NT(wax.node_tree); n = nt.n('TexNoise', Scale=5., Detail=6., Roughness=.6); bp = nt.n('Bump', Height=n.outputs[0], Strength=.35, Distance=.05); nt.link(bp.outputs[0], b.inputs['Normal'])
    cs = C['cells']; cover = unary_union([hexa(*pos(c), R * 1.045) for c in cs]).buffer(-.02).buffer(.06).intersection(page); hol = []
    for c in cs:
        h = hexa(*pos(c), R - WALL / math.sqrt(3) * 1.15).buffer(-.10).buffer(.10).intersection(page.buffer(-WALL * .8)); c['poly'] = h; hol.append(h)
    P = cover.difference(unary_union(hol)); P = [P] if P.geom_type == 'Polygon' else list(P.geoms); loops = []
    for g in P: loops += [list(g.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in g.interiors]
    o = add('comb', curve_mesh('comb', loops, HGT, .045, 3), [wax]); o.location = (0, 0, HGT / 2 + .004); shade(o, 40)

def fill(c, i, m):
    """The honey of one cell: a prism that touches the walls; its top is drawn up a little at the wall and swells in the middle."""
    P = c['poly'].buffer(.018); g = .045; x0, y0, x1, y1 = P.bounds; from shapely import contains_xy, distance, points
    X, Y = np.meshgrid(np.arange(x0 - .1, x1 + .1, g), np.arange(y0 - .1, y1 + .1, g)); pts = points(X.ravel(), Y.ravel()); ins = contains_xy(P, X.ravel(), Y.ravel()); d = distance(P.exterior, pts) * np.where(ins, 1, -1); d = d.reshape(X.shape); lv = c['lv'] * HGT; z = np.arange(-.05, HGT + .5, g); V = np.empty((len(z), *X.shape), np.float32)
    top = lv + .11 * np.clip(d / .55, 0, 1) ** .6 + .05 * np.exp(-np.clip(d, 0, 9) / .06) + .02 * (fbm(X * 1.3 + i * 9, Y * 1.3, 3, 5) - .5)
    for k, zz in enumerate(z): V[k] = np.minimum(np.minimum(d, top - zz), zz - .012)
    v, f, _, _ = marching_cubes(V, 0); v = np.stack([x0 - .1 + v[:, 2] * g, y0 - .1 + v[:, 1] * g, z[0] + v[:, 0] * g], 1); o = add(f'h{i}', mesh(f'h{i}', v, f[:, ::-1]), [m], smooth_=True); return o

def prism(c, X, Y, Z):
    from shapely import contains_xy, distance, points
    P = c['poly'].buffer(.018); x, y = X[0].ravel(), Y[0].ravel(); d = (distance(P.exterior, points(x, y)) * np.where(contains_xy(P, x, y), 1, -1)).reshape(X[0].shape).astype(np.float32); lv = c['lv'] * HGT
    top = lv + .11 * np.clip(d / .55, 0, 1) ** .6 + .05 * np.exp(-np.clip(d, 0, 9) / .06); return -np.minimum(np.minimum(d[None], top[None] - Z), Z - .012)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def blob(name, m, lo, hi, g, fn, rev=True):
    ax = [np.arange(lo[i], hi[i], g, np.float32) for i in range(3)]; Z, Y, X = np.meshgrid(ax[2], ax[1], ax[0], indexing='ij'); V = fn(X, Y, Z); v, f, _, _ = marching_cubes(-V, 0); v = np.stack([lo[0] + v[:, 2] * g, lo[1] + v[:, 1] * g, lo[2] + v[:, 0] * g], 1); return add(name, mesh(name, v, f[:, ::-1]), [m], smooth_=True)
def capsule(X, Y, Z, a, b, ra, rb):
    a, b = np.array(a, np.float32), np.array(b, np.float32); ab = b - a; h = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / float(ab @ ab), 0, 1); return np.sqrt((X - a[0] - h * ab[0]) ** 2 + (Y - a[1] - h * ab[1]) ** 2 + (Z - a[2] - h * ab[2]) ** 2) - (ra + (rb - ra) * h)

def pour(c, m):
    """The rope of honey: thin above, it folds into coils where it lands and sinks into the full cell."""
    x, y = pos(c); lv = c['lv'] * HGT + .10; pts = []; n = 90
    for k in range(n): u = k / (n - 1); a = u * 2 * math.pi * 3.3 + 1.; r = lerp(.44, .20, u); pts.append((x + r * math.cos(a), y + r * math.sin(a), lv - .02 + .66 * u))
    def fn(X, Y, Z):
        V = smin(prism(c, X, Y, Z), np.sqrt(((X - x) / 1.25) ** 2 + ((Y - y) / 1.25) ** 2 + ((Z - lv + .30) / .8) ** 2) - .47, .16)
        for a, b, k in zip(pts, pts[1:], range(n)): V = smin(V, capsule(X, Y, Z, a, b, .150, .150), .05)
        a = pts[-1]
        for i in range(12): b = (x + (a[0] - x) * .72, y + (a[1] - y) * .72, a[2] + .16); V = smin(V, capsule(X, Y, Z, a, b, .15 - .001 * i, .15 - .001 * (i + 1)), .04); a = b
        return V
    blob('coil', m, (x - 1.5, y - 1.65, -.05), (x + 1.5, y + 1.65, lv + 2.4), .034, fn)
    v, f = [], []; na = 32; zs = np.concatenate([[lv + 2.2], np.linspace(lv + 2.5, 46, 160)])
    for zz in zs:
        w = .137 - .030 * smooth((zz - 3) / 12) + .004 * math.sin(zz * 2.1); cx = x + .02 * math.sin(zz * .5); 
        for j in range(na): a = 2 * math.pi * j / na; v.append((cx + w * math.cos(a), y + w * math.sin(a), zz))
    for i in range(len(zs) - 1):
        for j in range(na): f.append((i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j))
    add('rope', mesh('rope', v, f), [m], smooth_=True)

def over(m):
    """It is too full on the right: the honey goes over the wall as one smooth lip, runs down the phone's side and spreads on the wood."""
    g = .05
    def path(y0, w0, wid, reach):      # points, half width of the sheet, thickness
        K = [((2.10, HGT - .34), w0 * .5, .16), ((2.60, HGT - .10), w0 * .8, .18), ((3.05, HGT + .06), w0 * .85, .17), ((3.50, HGT - .02), w0 * .72, .16), ((3.69, HGT - .30), w0 * .55, .16), ((3.77, .10), w0 * .42, .15), ((3.79, -.25), w0 * .40, .15), ((3.84, -.58), w0 * .55, .17), ((4.05, TB + .10), w0 * .9, .15)]; P = []
        for (a, wa, ra), (b, wb, rb) in zip(K, K[1:]):
            for u in np.linspace(0, 1, 5)[:-1]: P.append((lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(wa, wb, u), lerp(ra, rb, u)))
        return y0, P, (4.35 + reach * .55, y0 - .35, wid, reach)
    A_ = [path(-1.35, .62, 1.35, 1.35), path(1.05, .34, .62, .55)]
    def fn(X, Y, Z):
        V = np.minimum(prism(C['cells'][6], X, Y, Z), prism(C['cells'][10], X, Y, Z))
        for y0, P, (cx, cy, wy, wx) in A_:
            for (x1, z1, w1, r1), (x2, z2, w2, r2) in zip(P, P[1:]):      # a flat rope: a rounded bar across y, swept along the path
                dx, dz = x2 - x1, z2 - z1; h = np.clip(((X - x1) * dx + (Z - z1) * dz) / (dx * dx + dz * dz), 0, 1); w = w1 + (w2 - w1) * h; r = r1 + (r2 - r1) * h; qy = np.maximum(np.abs(Y - y0 + .05 * (1 - h)) - w, 0); V = smin(V, np.sqrt((X - x1 - h * dx) ** 2 + (Z - z1 - h * dz) ** 2 + qy ** 2 * .7) - r, .16 if x1 < 3.1 else .07)
            th = np.arctan2(Y - cy, X - cx); wob = 1 + .10 * np.sin(th * 2 + cx) + .07 * np.sin(th * 3 + 1); q = np.sqrt(((X - cx) / (wx * wob)) ** 2 + ((Y - cy) / (wy * wob)) ** 2); e = np.sqrt(np.clip((q - 1) * min(wx, wy) + .26, 0, None) ** 2 + np.clip(Z - TB, 0, None) ** 2) - .27; V = smin(V, e, .30)
        return np.maximum(V, TB + .004 - Z)
    blob('over', m, (1.0, -5.2, TB - .05), (7.4, 3.4, 1.4), g, fn)

def table():
    m = surf('wood', 'american_walnut_veneer', .045, tint='#7d6248', gamma=1.9, rough_mul=.9, bump=.5, dist=.02, coat=.12, coat_rough=.25, turn=(0, 0, 90)); add('table', mesh('table', [(-90, -60, 0), (90, -60, 0), (90, 140, 0), (-90, 140, 0)], [(0, 1, 2, 3)]), [m]).location = (0, 0, TB)
    # the dipper, honey on its grooves
    w = mat('dip', '#a8713c', rough=.55); nt = NT(w.node_tree); nn = nt.n('TexNoise', Scale=1.6, Detail=6., Distortion=1.2); nt.link(nt.mix(nn.outputs[0], lin('#7d4c22'), lin('#c08a4e')), bsdf(w).inputs['Base Color']); G = empty('dipper'); prof = [(0, 0), (.45, .05)]
    for k in range(7): z = .12 + k * .36; q = 1.02 * math.sin(math.pi * (k + 1.1) / 8.2) ** .55; prof += [(q * .72, z), (q, z + .05), (q, z + .19), (q * .72, z + .24)]
    prof += [(.34, 2.75), (.30, 3.2), (.27, 9.5), (.34, 11.8), (.25, 12.1), (0, 12.15)]; lathe('dipper-w', prof, w, 72, parent=G); G.location = (-6.6, 9.5, TB + 1.02); G.rotation_euler = (rad(88), rad(0), rad(-64))

def light():
    """Evening: the room is dark, the page lights the honey from below, a warm rim from behind draws its edge."""
    area('rimL', (-15, 19, 9), (6, 12), 5200, look=(0, 0, .8), color='#ffc27a'); area('rimR', (15, 17, 7), (4, 10), 3000, look=(0, 0, .8), color='#ffb060'); area('key', (-13, -7, 17), (7, 7), 1500, look=(0, 0, .5), color='#ffe4c2'); area('wash', (2, 34, 12), (40, 10), 900, look=(0, 12, -1), color='#ffb877')
    panel('win', (-12, 16, 12), (4, 15), 6.5, look=(0, 0, .5), color='#fff0d6', fall=.5); panel('winr', (14, 11, 10), (3, 14), 5., look=(0, 0, .5), color='#ffe6c2', fall=.5); panel('top', (0, 24, 17), (22, 5), 3.2, look=(0, 0, .5), color='#ffdca8', fall=.5)
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = NT(w.node_tree); bg = nt.nt.nodes['Background']; et = nt.n('TexEnvironment', _image=D.images.load('/home/user/clip-studio/assets/hdri/studio_small_09_2k.hdr')); nt.link(et.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .05

def build():
    phone_(); comb(); table(); light(); M = {}
    for i, c in enumerate(C['cells']):
        if c['lv'] <= 0 or i in (6, 8, 10): continue
        k = (c['c'], c['d']); M.setdefault(k, honey_mat(f'hon{len(M)}', c['c'], c['d'])); fill(c, i, M[k])
    pour(C['cells'][8], honey_mat('hp', '#ffe012', 2.3)); over(honey_mat('hov', '#ffe012', 2.9))
    camera([[0, 1.5, -15.6, 13.4, .62, .55, .4, 49]], 1, fstop=3.2, focus=[[0, .9, -.9, .9]], shutter=0)
if __name__ == '__main__': run(build, 1, samples=24, bounces=10, exposure=.1)
