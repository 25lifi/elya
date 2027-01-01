"""The mean colour of every page, for the light the screen gives to the room → media/ui/light.json"""
import cv2, glob, json, numpy as np
json.dump([[float(v) for v in ((cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_8)[..., ::-1] / 255.) ** 2.2).mean((0, 1))] for f in sorted(glob.glob('media/page/s*.jpg'))[::2]], open('media/ui/light.json', 'w'))
x = cv2.imread('media/ui/k0.png')[236:478]; ys, xs = np.where(x.sum(2) < 330); w = [int(xs.min()), int(xs.max()) + 1, int(ys.min()) + 236, int(ys.max()) + 237]; json.dump(w, open('media/ui/box.json', 'w')); print(w)      # the greeting's ink on the page
