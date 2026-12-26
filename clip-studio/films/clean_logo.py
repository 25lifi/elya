"""The traced logo → clean solid outlines (self-crossings filled, the e's crossbar put back) and the gold mask for the cube face."""
import json, pathops
G = json.load(open('/home/user/clip-studio/brands/elya/art/logo.json')); out = []
def path(loops):
    p = pathops.Path(); pen = p.getPen()
    for lp in loops:
        a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(lp, lp[1:] + lp[:1])); lp = lp if a > 0 else lp[::-1]; pen.moveTo(lp[0]); [pen.lineTo(q) for q in lp[1:]]; pen.closePath()
    p.simplify(fix_winding=False); return p
for s in G['shapes']:
    e = len(s.get('holes', [])) == 1 and s['holes'][0] and max(q[1] for q in s['holes'][0]) - min(q[1] for q in s['holes'][0]) < 30      # an e: its "hole" is the crossbar
    p = path([s['pts']] + (s['holes'] if e else []))
    loops = [[list(map(float, pt)) for op, a in c for pt in a[-1:]] for c in [list(c.segments) for c in p.contours]]
    if not e and s.get('holes'): loops += s['holes']
    loops = [l for l in loops if len(l) > 2]; loops.sort(key=lambda l: -(max(q[0] for q in l) - min(q[0] for q in l))); out.append({'color': s['color'], 'pts': loops[0], 'holes': [l for l in loops[1:]]})
    print(s['color'], [ (len(l), round(min(q[0] for q in l)), round(max(q[0] for q in l)), round(min(q[1] for q in l)), round(max(q[1] for q in l))) for l in loops])
json.dump(dict(G, shapes=out), open('/home/user/clip-studio/films/art/logo.json', 'w'))
