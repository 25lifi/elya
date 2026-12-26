"""Is every letter's mesh sound? Compares the flat front of each 3D letter with its outline: missing or extra surface, points flung outside.
.venv3d/bin/python films/letters.py [f07 …]      (all films when none is named)"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, lib, bpy
H = os.path.dirname(os.path.abspath(__file__)); want = sys.argv[1:]; bad = tot = 0; orig = lib.curve_mesh; last = []; raw = []; letter0 = lib.letter
area = lambda l: sum(l[i - 1][0] * l[i][1] - l[i][0] * l[i - 1][1] for i in range(len(l))) / 2
def spy(name, loops, depth, bevel=0.0, *a, **k): me = orig(name, loops, depth, bevel, *a, **k); last.append((name, loops, depth, bevel, me)); return me
lib.curve_mesh = spy
def lspy(name, loops, depth, bevel, bres): n = len(last); me = letter0(name, loops, depth, bevel, bres); last[n] = last[n] + (loops,); return me
lib.letter = lspy
def inside(p, loops):
    c = np.zeros(len(p), bool)
    for l in loops:
        a = np.array(l); b = np.roll(a, 1, 0)
        for (x1, y1), (x2, y2) in zip(a, b): q = (y1 > p[:, 1]) != (y2 > p[:, 1]); c[q] ^= p[q, 0] < (x2 - x1) * (p[q, 1] - y1) / (y2 - y1) + x1
    return c
for fn in sorted(glob.glob(H + '/f[0-9][0-9]_*.py')):
    fid = os.path.basename(fn)[:3]
    if want and fid not in want: continue
    s = open(fn).read(); calls = re.findall(r"(?:stand_)?word\('([\w-]+)', '([^']+)', ([\d.]+), ([\d.]+), (-?[\d.]+)", s); last.clear(); fits = {m[0]: float(m[1]) for m in re.findall(r"word\('([\w-]+)', [^\n]*?fit=([\d.]+)", s)}
    for nm, text, a, b, c in calls:
        st = "stand_word('" + nm in s; w = re.search(r"word\('" + nm + r"', [^\n]*?\], (\d{3})", s)
        lib.word(nm, text, float(a), *((.12, .008) if st else (float(b), float(c))), [], 800 if st or not w else int(w[1]), split='split=True' in s.split("word('" + nm)[1].split(';')[0], fit=float(b) if st else fits.get(nm))
    m = re.search(r"logo\('[\w-]+', [^\n;]*?, ([\d.]+), ([\d.]+), \[", s); lib.logo('logo', .8, *(map(float, m.groups()) if m else (.2, .016)))
    from shapely.geometry import Polygon
    def pol(ls):
        P = Polygon(ls[0]).buffer(0)
        for h in ls[1:]: P = P.symmetric_difference(Polygon(h).buffer(0))
        return P
    for rec in last:
        if len(rec) < 6: continue
        name, loops, depth, bevel, me, first = rec; want_ = pol(first); same = len(getattr(want_, 'geoms', [0])) == len(getattr(pol(loops), 'geoms', [0])); inset = want_.buffer(-bevel, join_style=2); n = len(me.polygons); nz = np.empty(n * 3); me.polygons.foreach_get('normal', nz); ar = np.empty(n); me.polygons.foreach_get('area', ar); ce = np.empty(n * 3); me.polygons.foreach_get('center', ce); ce = ce.reshape(-1, 3); fr = (nz.reshape(-1, 3)[:, 2] > .98) & (ce[:, 2] > depth / 2 - .02 * bevel - 1e-6)
        got = ar[fr].sum(); exp = inset.area; out = ar[fr][~inside(ce[fr][:, :2], first)].sum() / want_.area; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); x0, y0, x1, y1 = want_.bounds; size = max(x1 - x0, y1 - y0); fly = max(co[:, 0].max() - x1, x0 - co[:, 0].min(), co[:, 1].max() - y1, y0 - co[:, 1].min()) / size; tot += 1; e = got / exp
        if not same or out > .004 or e < .95 or got > 1.003 * want_.area or fly > .01: bad += 1; print(f'LETTER {fid} {name}: front {e * 100:.0f} % of what it should be, {out * 100:.1f} % outside the outline, sticks out {fly * 100:.1f} % of its size, bevel {bevel:.4f}' + ('' if same else ' · PART MISSING'))
print(f'LETTERS {tot} looked at, {bad} faulty')
