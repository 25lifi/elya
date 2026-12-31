"""m24: the 500 colours: 20 hues across, 25 steps from light to dark; and which of them are the reds. python colours.py OUT.json writes them for the phone's page."""
import json, math, sys
HUES = [262, 278, 294, 310, 326, 340, 353, 14, 22, 30, 42, 56, 72, 90, 110, 134, 156, 182, 212, 238]; ROWS = 25; COLS = 20; REDS = (7, 8, 9); FOUND = (8, 20)
def rgb(L, C, h):      # OKLCH → linear sRGB
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h)); l, m, s = (L + .3963377774 * a + .2158037573 * b) ** 3, (L - .1055613458 * a - .0638541728 * b) ** 3, (L - .0894841775 * a - 1.2914855480 * b) ** 3
    return 4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.7076147010 * s
def colour(c, r):
    q = r / (ROWS - 1); h = HUES[c]; L = .93 - .67 * q ** .92; lo, hi = 0., .4
    for _ in range(24):
        C = (lo + hi) / 2; ok = all(-.0005 <= v <= 1.0005 for v in rgb(L, C, h)); lo, hi = (C, hi) if ok else (lo, C)
    return [max(0., min(1., v)) for v in rgb(L, min(lo * .94, .245), h)]
def hexa(c): return '#' + ''.join(f'{round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)):02x}' for v in c)
if __name__ == '__main__': json.dump(dict(cols=COLS, rows=ROWS, reds=REDS, found=FOUND, hex=[[hexa(colour(c, r)) for c in range(COLS)] for r in range(ROWS)]), open(sys.argv[1], 'w'))
