"""The car's own sound, made from its real speed in the film (drive.json, one row per 10 ms): a low electric growl, a whine, the tyres.
Usage: python ev.py drive.json out.wav"""
import json, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR, DUR = 48000, 14.8
v = np.array(json.load(open(sys.argv[1])))[:, 0]; n = int(DUR * SR); t = np.arange(n) / SR; tv = np.arange(len(v)) / 100
sp = np.interp(t, tv, np.convolve(v, np.ones(9) / 9, 'same')); r = np.random.default_rng(7)
bump = lambda a, up, dn, h: h * np.clip((t - a) / up, 0, 1) * np.where(t > a + up, np.exp(-np.maximum(0, t - a - up) / dn), 1) * (t > a)
rev = bump(5.46, .10, .10, 1.9) + bump(5.64, .10, .14, 2.3)                       # two presses on the pedal, with the lamps
idle = np.clip((t - .10) / .5, 0, 1) * (1 - np.clip((t - 9.55) / .55, 0, 1))
rpm = .55 * np.clip((t - .10) / .8, 0, 1) + rev + .82 * sp; k = int(.03 * SR); rpm = np.convolve(rpm, np.hanning(k) / np.hanning(k).sum(), 'same')
load = np.clip(np.gradient(sp, t) * .06 + .35 + .16 * sp + .30 * rev, .12, 1.35); load = np.convolve(load, np.hanning(k) / np.hanning(k).sum(), 'same')
f0 = 46 + 30 * rpm; out = np.zeros((n, 2))
for c, det in enumerate((-.0025, .0025)):
    ph = 2 * np.pi * np.cumsum(f0 * (1 + det) * (1 + .004 * np.sin(2 * np.pi * 5.3 * t + c))) / SR; x = np.zeros(n)
    for h in range(1, 17): x += np.sin(ph * h + (h * 1.7 + c * .4) % 6.28) / h ** (.95 - .35 * np.clip(load, 0, 1))
    x *= 1 + .38 * np.sin(ph * .5) + .14 * np.sin(ph * 1.5 + 1); x = np.tanh(x * (.75 + .8 * load)) * (.20 + .80 * load)
    wh = (np.sin(ph * 9.0) + .5 * np.sin(ph * 13.5 + 1) + .25 * np.sin(ph * 18)) * np.clip(rpm / 3, 0, 1) ** 1.3 * .10
    ty = r.standard_normal(n); lo = sosfilt(butter(2, [90, 620], 'band', fs=SR, output='sos'), ty); hi = sosfilt(butter(2, [1200, 4200], 'band', fs=SR, output='sos'), ty)
    roll = np.clip(sp / 3, 0, 1) ** 1.2; out[:, c] = (x * .55 + wh) * idle + (lo * 1.5 + hi * .20) * roll * .55
out = sosfilt(butter(3, 70, 'high', fs=SR, output='sos'), out, axis=0); out = sosfilt(butter(1, 7500, 'low', fs=SR, output='sos'), out, axis=0)
out[-2400:] *= np.linspace(1, 0, 2400)[:, None]; out /= np.abs(out).max() / .8; sf.write(sys.argv[2], out, SR, subtype='PCM_16'); print('ok', out.shape)
