"""The glass of «خطوة», made from the pieces themselves (events.json: when each one lands, where, how big): the break, the slow air, the rain of pieces on the desk, and all of it backwards when the page heals.
Usage: python ev.py events.json out.wav"""
import json, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR, DUR = 48000, 14.6; E = json.load(open(sys.argv[1])); T = E['T']; n = int(DUR * SR); out = np.zeros((n, 2)); r = np.random.default_rng(11)
RAT = np.array([1, 2.32, 3.86, 5.41, 7.1])
def ping(area, dec=1., pitch=1., bright=1.):
    f = np.clip(900 / np.sqrt(np.sqrt(area) + .02), 900, 6200) * pitch * r.uniform(.8, 1.25); m = int(SR * .42 * dec); t = np.arange(m) / SR; x = np.zeros(m)
    for k, q in enumerate(RAT):
        g = f * q * r.uniform(.985, 1.015)
        if g < 17000: x += np.sin(2 * np.pi * g * t + r.uniform(0, 6.28)) * np.exp(-t / (.052 * dec / (1 + .55 * k))) * bright ** k / (1 + .55 * k)
    c = r.standard_normal(m) * np.exp(-t / .0022) * .7; return (x * .5 + c) * np.minimum(1, t / .0006)
def put(x, at, db, pan):
    i = int(at * SR); x = x[:max(0, n - i)] * 10 ** (db / 20); a = (np.clip(pan, -1, 1) + 1) * np.pi / 4; out[i:i + len(x), 0] += x * np.cos(a); out[i:i + len(x), 1] += x * np.sin(a)
# the break: everything within a tenth of a second, then stretched and lowered while time is slow
for i in range(150): put(ping(r.uniform(.002, .06), .7, r.uniform(.8, 1.2)), T['brk'] + r.exponential(.028), -13 + r.normal(0, 3), r.uniform(-.9, .7))
b = r.standard_normal(int(.5 * SR)); b = sosfilt(butter(2, [900, 11000], 'band', fs=SR, output='sos'), b) * np.exp(-np.arange(len(b)) / SR / .055); put(b, T['brk'], -7, -.2)
for i in range(70): at = T['brk'] + .16 + r.power(.55) * (T['slow'] - T['brk'] - .1); put(ping(r.uniform(.004, .09), 3.2, r.uniform(.20, .42), .75), at, -27 + r.normal(0, 2.5) + 3 * (r.random() < .12), r.uniform(-1, 1))
# the rain: each piece when it lands, the big ones lower and louder
for t, x, a in E['glass']:
    if t > T['heal']: continue
    p = x / 2.2; put(ping(a, 1.1, 1.), t, -15 + 8 * np.log10(max(a, .003) / .02), p)
    if r.random() < .7: put(ping(a * .5, .8, 1.15), t + r.uniform(.05, .13), -23, p)
# backwards: thin at first, then all at once, shut by one clean note (that one is in the cues)
H0, H1 = T['heal'], T['healed']
for i in range(130):
    u = r.beta(3.2, 1.5); x = ping(r.uniform(.003, .06), 1.0, r.uniform(.75, 1.15))[::-1].copy(); at = H0 + u * (H1 - H0) - len(x) / SR
    if at > H0 - .25: put(x, at, -22 + 7 * u, r.uniform(-1, 1) * (1 - .6 * u))
out = sosfilt(butter(2, 380, 'high', fs=SR, output='sos'), out, axis=0); out = np.tanh(out * 1.1); out /= np.abs(out).max() / .82; sf.write(sys.argv[2], out, SR, subtype='PCM_16'); print('ok', out.shape, len(E['glass']), 'pieces')
