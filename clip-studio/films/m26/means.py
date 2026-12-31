"""The page's mean colour at every moment, in linear light: what the screen gives to the room; before the pull it is the old page. .venv/bin/python means.py"""
import cv2, json, os, numpy as np
def mean(f): a = cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_8)[..., ::-1].astype(np.float32) / 255; return [round(float(v), 4) for v in (a ** 2.2).mean((0, 1))]
old = mean('media/ui/old.png'); o = [mean(f) if os.path.exists(f := f'media/pagef/s{2 * k + 1:04d}.jpg') and k >= 100 else old for k in range(576)]; json.dump(o, open('media/ui/mean.json', 'w')); print(len(o), o[0], o[-1])
