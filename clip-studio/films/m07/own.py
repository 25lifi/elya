"""own sounds for «نبض» (all synthesis): monitor beep, flat line, a capacitor charging, an electric arc, the lub and the dub"""
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; D = '/home/user/clip-studio/brands/elya/sfx/own/'; R = np.random.default_rng(7); tt = lambda s: np.arange(int(s * SR)) / SR
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def lp(x, a, o=2): return sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x)
def out(n, x, w=0.0):
    x = x / np.abs(x).max() * .9; k = int(.0004 * SR * w); l = x; r = np.roll(x, k) if k else x; sf.write(D + n + '.wav', np.stack([l, r], 1).astype('float32'), SR); print(n, round(len(x) / SR, 2))
def tone(t, f): return np.sin(2 * np.pi * f * t) + .22 * np.sin(4 * np.pi * f * t + .4) + .07 * np.sin(6 * np.pi * f * t)
t = tt(.20); e = np.minimum(1, t / .004) * np.minimum(1, np.maximum(0, (.115 - t) / .03 + .0)); e = np.maximum(e, 0); out('beep', lp(tone(t, 932) * e, 5200))
t = tt(2.2); e = np.minimum(1, t / .01) * np.minimum(1, (2.2 - t) / .25); out('flat', lp(tone(t, 932) * (1 + .03 * np.sin(2 * np.pi * 5.2 * t)) * e, 4200))
t = tt(1.40); f = 180 * (2 ** (t / 1.4 * 4.3)); ph = 2 * np.pi * np.cumsum(f) / SR; e = np.minimum(1, t / .08) * (.25 + .75 * (t / 1.4) ** 1.4) * np.minimum(1, (1.4 - t) / .006); x = (np.sin(ph) + .35 * np.sin(2 * ph) + .25 * np.sin(ph * 1.503)) * e + bp(R.standard_normal(len(t)), 2500, 8000) * .10 * e ** 2 + .30 * np.sin(2 * np.pi * 100 * t) * e; out('charge', lp(x, 7500), 1)
t = tt(.75); g = np.zeros(len(t)); k = 0.0
while k < .70: n = int(k * SR); m = int(R.uniform(.001, .006) * SR); g[n:n + m] += R.uniform(.4, 1.0) * np.exp(-k * 4.2) * np.linspace(1, 0, len(g[n:n + m])); k += R.exponential(.0075 + .02 * k)
x = bp(R.standard_normal(len(t)), 1200, 9500) * g + .5 * np.sign(np.sin(2 * np.pi * 118 * t)) * lp(g, 60) * np.exp(-t * 6); out('arc', lp(x, 9000), 2)
def thump(d, f0, f1, k, n): t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * 38); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * k) * np.minimum(1, t / .003); return x + lp(R.standard_normal(len(t)), 420) * np.exp(-t * 55) * n
out('lub', np.tanh(thump(.55, 128, 47, 9.5, 2.2) * 1.7)); out('dub', np.tanh(thump(.38, 170, 66, 15, 1.7) * 1.5))
