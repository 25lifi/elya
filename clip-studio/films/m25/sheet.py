import sys, glob, cv2, numpy as np
out, bg, cols, w = sys.argv[1], [int(sys.argv[2][i:i + 2], 16) for i in (4, 2, 0)], int(sys.argv[3]), int(sys.argv[4]); fs = [f for a in sys.argv[5:] for f in sorted(glob.glob(a))]; ims = []
for f in fs:
    a = cv2.imread(f, -1).astype(np.float32); a = cv2.resize(a, (w, round(w * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)
    if a.shape[2] == 4: k = a[..., 3:] / 255; a = a[..., :3] * k + np.array(bg, np.float32) * (1 - k)
    ims.append(a)
while len(ims) % cols: ims.append(ims[-1] * 0)
cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]))
