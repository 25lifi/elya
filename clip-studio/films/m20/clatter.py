"""The sound of the wall: every flap of flaps.npz clicks at the moment it lands (about 25,000 clicks), from where it hangs, louder when the camera is near.   .venv/bin/python films/m20/clatter.py → own/m20flaps"""
import os, sys; ROOT = '/home/user/clip-studio'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ROOT, ROOT + '/films', HERE]
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from mix import fetch, SR; from core.sound import _points; from geo import *
rnd = np.random.default_rng(3); ids = ['typing_key/thock', 'knock/plastic', 'paper/card', 'tick/metal', 'tick/wood']; bank = fetch(ids); G = []
for i, (k, ln, g) in enumerate(zip(ids, (.055, .05, .045, .03, .04), (1., .8, .9, .55, .7))):
    x = bank[k].mean(1); a = max(0, _points(np.stack([x, x], 1))[0] - 40); x = x[a:a + int(.12 * SR)]
    for r in (.62, .74, .86, 1., 1.14, 1.3):
        q = np.arange(0, len(x) - 1, r); y = np.interp(q, np.arange(len(x)), x)[:int(ln * SR)]; y = np.pad(y, (0, max(0, int(ln * SR) - len(y)))); y *= np.exp(-np.arange(len(y)) / SR / (ln * .28)); G.append(sosfilt(butter(2, 240, 'high', fs=SR, output='sos'), y) * g / np.abs(y).max())
d = np.load(HERE + '/media/flaps.npz')['d']; d = d[np.abs(d[:, 2]) < 100]; t = d[:, 2] + FD; o = t > .0; d, t = d[o], t[o]; n = int(DUR * SR); out = np.zeros((n + SR, 2)); dens = np.histogram(t, np.arange(0, DUR + .05, .02))[0]; dens = np.convolve(dens, np.ones(3) / 3, 'same'); print(len(t), 'clicks; at most', int(dens.max()), 'in 20 ms')
near = np.interp(t, [0, .3, 1.5, 5, 7.6, 8.4, 9.8, 10.6, 14.8], [1.5, 1.4, 1., 1., 1., 1.25, 1.25, 1., .9]); pan = (d[:, 1] / (COLS - 1) * 2 - 1) * .8
for j in np.argsort(t):
    g = G[int(rnd.integers(len(G)))]; a = near[j] * (.55 + .9 * rnd.random()) / max(1., dens[min(len(dens) - 1, int(t[j] / .02))]) ** .32; i = int((t[j] + rnd.random() * .004) * SR); th = (pan[j] + 1) * np.pi / 4; m = min(len(g), len(out) - i)
    if m > 0: out[i:i + m, 0] += g[:m] * a * np.cos(th); out[i:i + m, 1] += g[:m] * a * np.sin(th)
out = np.tanh(out[:n] / np.quantile(np.abs(out), .9995) * .8); sf.write(ROOT + '/brands/elya/sfx/own/m20flaps.wav', out.astype(np.float32), SR); e = np.sqrt((out[:n // 740 * 740].mean(1).reshape(20, -1) ** 2).mean(1)); print('level by part', np.round(20 * np.log10(e + 1e-6)).astype(int))
