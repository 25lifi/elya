"""contact sheet: python sheet.py DIR OUT.png CELL_W COLS [from:to:step over the sorted files]"""
import sys, glob, cv2, numpy as np
D, out, w, c = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); F = sorted(glob.glob(D + '/f*[0-9].png')); F = F[slice(*[int(v) if v else None for v in sys.argv[5].split(':')])] if len(sys.argv) > 5 else F; I = []
for f in F: i = cv2.imread(f); i = cv2.resize(i, (w, round(i.shape[0] * w / i.shape[1])), interpolation=cv2.INTER_AREA); cv2.putText(i, f[-9:-4], (3, 12), 0, .38, (60, 60, 255), 1, cv2.LINE_AA); I.append(i)
while len(I) % c: I.append(np.zeros_like(I[0]))
cv2.imwrite(out, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)])); print(len(F))
