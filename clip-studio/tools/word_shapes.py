"""Arabic (or any) text → outline polygons, shaped properly (joined letters, dots), for extruding in Blender.

    <python with uharfbuzz + fontTools> tools/word_shapes.py "موقعك" out.json [--font path.ttf] [--wght 700]

HarfBuzz (uharfbuzz, Apache-2.0) shapes the text with the font (default: Alexandria, OFL), fontTools draws each glyph's outline,
curves are flattened to points, shapely (BSD-3) merges the overlaps. Output (font units, x right, y up, the word's box starting at 0, 0):
    {"w", "h", "shapes": [{"pts": [[x, y]…], "holes": [[[x, y]…]…], "glyph": i}…]}   (one shape per filled outline, its holes inside it)
"""
import json, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.varLib.instancer import instantiateVariableFont
from shapely.geometry import LineString, Polygon      # shapely (BSD-3)
from shapely.geometry.polygon import orient
from shapely.ops import polygonize, unary_union

args = sys.argv[1:]; text, out = args[0], args[1]
font_path = args[args.index('--font') + 1] if '--font' in args else '/root/.local/share/fonts/alexandria/Alexandria[wght].ttf'
wght = float(args[args.index('--wght') + 1]) if '--wght' in args else 700.0


class Flat(BasePen):
    def __init__(self, gs, dx, dy, steps=10):
        super().__init__(gs); self.dx, self.dy, self.steps, self.cs, self.cur = dx, dy, steps, [], []
    def _moveTo(self, p): self.cur = [(p[0] + self.dx, p[1] + self.dy)]
    def _lineTo(self, p): self.cur.append((p[0] + self.dx, p[1] + self.dy))
    def _curveToOne(self, p1, p2, p3):
        p0 = (self.cur[-1][0] - self.dx, self.cur[-1][1] - self.dy)
        for i in range(1, self.steps + 1):
            t = i / self.steps; a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            self.cur.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0] + self.dx, a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1] + self.dy))
    def _closePath(self):
        if len(self.cur) > 2: self.cs.append(self.cur)
        self.cur = []
    _endPath = _closePath


blob = hb.Blob.from_file_path(font_path); face = hb.Face(blob); font = hb.Font(face); font.set_variations({'wght': wght})
buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(font, buf, {})
tt = instantiateVariableFont(TTFont(font_path), {'wght': wght}) if 'fvar' in TTFont(font_path) else TTFont(font_path)
gs = tt.getGlyphSet(); order = tt.getGlyphOrder()


def area(c): return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1]))
def solid(contours):
    """One glyph's outlines → its filled area by the font's own rule (non-zero winding), right also where a stroke crosses itself (the medial heh and ain)."""
    edges = [LineString([c[k - 1], c[k]]) for c in contours for k in range(len(c)) if c[k - 1] != c[k]]; keep = []
    for f in polygonize(unary_union(edges)):
        q = f.representative_point(); w = 0
        for c in contours:
            for (x1, y1), (x2, y2) in zip(c[-1:] + c[:-1], c):
                if (y1 > q.y) != (y2 > q.y) and q.x < (x2 - x1) * (q.y - y1) / (y2 - y1) + x1: w += 1 if y2 > y1 else -1
        if w: keep.append(f)
    return unary_union(keep)


glyphs, x = [], 0
for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
    pen = Flat(gs, x + pos.x_offset, pos.y_offset); gs[order[info.codepoint]].draw(pen); x += pos.x_advance
    if pen.cs: glyphs.append(solid(pen.cs))
MIN_SHAPE, MIN_HOLE = 1500, 1200          # slivers left by the font's own overlaps (font units², a dot is about 10,000): dropped
def parts(g):      # → [(outline, [holes])…], overlaps closed by a hair so joined letters are one body
    g = g.buffer(1.2, join_style='mitre').buffer(-1.2, join_style='mitre').simplify(.35); ps = [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > MIN_SHAPE]
    return [([list(q) for q in orient(p).exterior.coords[:-1]], [[list(q) for q in h.coords[:-1]] for h in orient(p).interiors if Polygon(h).area > MIN_HOLE]) for p in ps]


word = parts(unary_union(glyphs)); xs = [q[0] for o, _ in word for q in o]; ys = [q[1] for o, _ in word for q in o]; x0, y0 = min(xs), min(ys)
mv = lambda c: [[round(p[0] - x0, 1), round(p[1] - y0, 1)] for p in c]
res = {'text': text, 'w': round(max(xs) - x0, 1), 'h': round(max(ys) - y0, 1), 'shapes': [{'pts': mv(o), 'holes': [mv(h) for h in hs]} for o, hs in word]}
if '--glyphs' in args: res['glyphs'] = [{'loops': [mv(c) for o, hs in parts(g) for c in [o] + hs]} for g in glyphs]      # every letter on its own as well (they overlap at the joins): for words whose letters move apart
json.dump(res, open(out, 'w'), ensure_ascii=False); print(f"{len(res['shapes'])} shapes, {sum(len(s['holes']) for s in res['shapes'])} holes, {res['w']}x{res['h']}")
