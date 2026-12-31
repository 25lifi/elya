"""The page's mean colour at every moment, in linear light: what the screen gives to the room. .venv/bin/python means.py"""
import cv2, glob, json, numpy as np
fs = sorted(glob.glob('media/pagef/s*.jpg'))[::2]; o = []
for f in fs: a = cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_8)[..., ::-1].astype(np.float32) / 255; o.append([round(float(v), 4) for v in (a ** 2.2).mean((0, 1))])
json.dump(o, open('media/ui/mean.json', 'w')); print(len(o), o[0], o[-1])
