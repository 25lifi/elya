"""m20: when every flap of the wall falls, from which page to which (numpy only; the scene and the sound read the same table).   python flaps.py → media/flaps.npz
A place is a stack: the flap in front shows the old page's upper half, falls, and its back is the new page's lower half."""
import os, sys, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from geo import *
rnd = np.random.default_rng(7); pg = [cv2.imread(f'{HERE}/media/ui/p{i}.png').astype(np.float32) for i in range(8)]; h, w = pg[0].shape[0] // ROWS, pg[0].shape[1] // COLS
cell = lambda im: im.reshape(ROWS, h, COLS, w, 3).transpose(0, 2, 1, 3, 4); diff = lambda a, b: np.abs(cell(pg[a]) - cell(pg[b])).max((2, 3, 4)) > 14      # the places where two pages differ
X = (np.arange(COLS) + .5)[None].repeat(ROWS, 0); Y = (np.arange(ROWS) + .5)[:, None].repeat(COLS, 1) * CH / CW; far = lambda x, y: np.hypot(X - x, Y - y * CH / CW); J = lambda s: rnd.random((ROWS, COLS)) * s
ev = [[[] for _ in range(COLS)] for _ in range(ROWS)]; now = np.full((ROWS, COLS), BLANK)
def turn(to, land, n, mask=None, via=(BLANK, SOON, NIGHT, DUSK, EN), gap=GAP):
    """Every place of the mask falls n times and stops on the page `to` at the time `land`."""
    for r in range(ROWS):
        for c in range(COLS):
            if mask is not None and not mask[r, c]: continue
            k = int(n[r, c]); seq = [int(rnd.choice(via)) for _ in range(k - 1)] + [to]; a = now[r, c]
            for i, p in enumerate(seq): ev[r][c].append((land[r, c] - FD - (k - 1 - i) * gap * (1 + .5 * (i == k - 1)), a, p)); a = p
            now[r, c] = to
turn(SOON, .42 + .024 * (COLS - X) + .006 * Y + J(.22), 9 + J(7), via=(BLANK, BLANK, BLANK, NIGHT, EN, DUSK))
for t in (1.55, 1.84, 2.02, 2.24): one = np.zeros((ROWS, COLS), bool); one[15:18, 14:16] = J(1)[15:18, 14:16] < .7; turn(BLANK, np.full((ROWS, COLS), t) + J(.05), np.ones((ROWS, COLS)), one); turn(SOON, np.full((ROWS, COLS), t + .10) + J(.03), np.ones((ROWS, COLS)), one)      # a few places that would like to go on
turn(NIGHT, T['live'] + .22 + .030 * far(16, 19) + J(.20), 3 + J(3.99))
turn(DUSK, T['pic'] + .16 + .026 * far(29, 22) + J(.14), 1 + J(2.6), diff(NIGHT, DUSK), via=(BLANK, NIGHT, DUSK))
turn(DAY, T['day'] + .16 + .03 * far(20, 27) + J(.05), 2 + J(1.5), diff(DUSK, DAY), via=(BLANK,)); turn(BOOK, T['book'] + .16 + .026 * (COLS - X) + J(.05), 2 + J(1.5), diff(DAY, BOOK), via=(BLANK, DAY))
turn(EN, T['en'] + .20 + .030 * X + .004 * Y + J(.12), 2 + J(2.6), via=(BLANK, BOOK, EN))
turn(BRAND, T['brand'] + .22 + .032 * far(16, 17.5) + J(.16), 3 + J(2.99), via=(BLANK, BRAND, BRAND, EN))
rows = []
for r in range(ROWS):
    for c in range(COLS):
        E = sorted(ev[r][c], key=lambda e: e[0]); ts = [e[0] for e in E]
        for i in range(1, len(ts)): ts[i] = max(ts[i], ts[i - 1] + .045)      # never two at once
        rows.append((r, c, -9., -99., E[0][1], E[0][1], ts[0] + FD))      # what lies at the bottom before the first fall
        for i, e in enumerate(E): rows.append((r, c, ts[i], ts[i - 1] if i else -99., e[1], e[2], (ts[i + 1] + FD) if i + 1 < len(E) else 999.))
        rows.append((r, c, 999., ts[-1], E[-1][2], E[-1][2], 9999.))      # and what stays at the top after the last
D = np.array(rows, np.float64); np.savez(HERE + '/media/flaps.npz', d=D); print(len(D), 'flaps;', [int((np.abs(D[:, 2] - t - .5) < .75).sum()) for t in (0, T['live'], T['pic'], T['day'], T['book'], T['en'], T['brand'])], 'falls around each turn; changed places', [int(diff(a, b).sum()) for a, b in ((NIGHT, DUSK), (DUSK, DAY), (DAY, BOOK))])
