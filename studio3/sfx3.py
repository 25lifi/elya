"""Élya studio v3 sound effects, synthesised in code (original, no samples): hit, swish, pop, tap, tick, shimmer, rise."""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; rng = np.random.default_rng(23); out = sys.argv[1]
t = lambda d: np.arange(int(SR * d)) / SR
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
hp = lambda x, f: sosfilt(butter(2, f, 'highpass', fs=SR, output='sos'), x)
def st(x, pan=None):
    if pan is None: return np.stack([x, x], 1)
    return np.stack([x * (1 - pan), x * pan], 1)
def save(n, x): sf.write(f'{out}/{n}.wav', (x / (np.abs(x).max() + 1e-9) * 0.85).astype(np.float32), SR)
# swish: airy band-passed noise sweeping and panning right->left (RTL feel)
d = 0.42; tt = t(d); n = rng.standard_normal(len(tt)); env = np.sin(np.pi * (tt / d) ** 0.7) ** 2
x = np.zeros(len(tt)); seg = 12
for i in range(seg):
    s, e = i * len(tt) // seg, (i + 1) * len(tt) // seg; c = 900 + 5200 * np.sin(np.pi * i / seg)
    x[s:e] = bp(n, c * .55, c)[s:e]
pan = np.linspace(0.85, 0.15, len(tt)); save('swish', np.stack([x * env * pan, x * env * (1 - pan)], 1))
# pop: rounded bubble (fast upward pitch blip) + soft body
tt = t(0.16); f = 420 + 900 * (1 - np.exp(-tt * 60)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 28)
save('pop', st(x + 0.15 * np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 40)))
# tap: glassy touch click
tt = t(0.12); x = (np.sin(2 * np.pi * 2900 * tt) * 0.6 + np.sin(2 * np.pi * 4350 * tt) * 0.3) * np.exp(-tt * 70) + hp(rng.standard_normal(len(tt)), 4000) * np.exp(-tt * 400) * 0.4
save('tap', st(x))
# tick: soft UI tick
tt = t(0.06); save('tick', st(np.sin(2 * np.pi * 1850 * tt) * np.exp(-tt * 120)))
# shimmer: bright arpeggiated chime for the hosting card
tt = t(1.4); x = np.zeros(len(tt))
for i, m in enumerate([84, 88, 91, 96]):
    s = int(i * 0.06 * SR); f = 440 * 2 ** ((m - 69) / 12); u = tt[:len(tt) - s]
    x[s:] += (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(2 * np.pi * 2.01 * f * u)) * np.exp(-u * 3.2)
save('shimmer', st(x))
# rise: filtered-noise swell into the CTA
d = 0.75; tt = t(d); n = rng.standard_normal(len(tt)); x = np.zeros(len(tt))
for i in range(10):
    s, e = i * len(tt) // 10, (i + 1) * len(tt) // 10; c = 600 + 7000 * (i / 10) ** 1.5
    x[s:e] = bp(n, c * .6, c)[s:e]
save('rise', st(x * (tt / d) ** 2.2))
# hit: soft sub drop + airy tail (opening / CTA accent)
tt = t(1.1); x = np.sin(2 * np.pi * np.cumsum(42 + 70 * np.exp(-tt * 12)) / SR) * np.exp(-tt * 4) + hp(rng.standard_normal(len(tt)), 5000) * np.exp(-tt * 6) * 0.18
save('hit', st(np.tanh(x * 1.3)))
print('sfx ok')
