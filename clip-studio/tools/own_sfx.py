"""Élya's own small sounds, synthesised here (no recordings, nothing to license): 48 kHz stereo 16-bit into brands/elya/sfx/own/.

    python3 tools/own_sfx.py [name …]      (no name: all of them)

zip     a needle of light shooting past: a thin whistle that bends up, inside a rush of air that passes from right to left
stitch  the needle going through a piece: a dry tick with a short bright ring after it
pluck   a thread pulled tight: a low string that rises in pitch as it tightens, then a soft snap
spark   a sign's letter catching: a crackle of tiny clicks over a short electric hum
hum     a lit sign: a warm mains hum with a slow flicker, 1.5 s, made to loop under a scene
door    a heavy door swinging open: a low creakless sweep of air and a deep soft knock at the end
whirr   towers sliding over a floor: a low rolling rumble with a rise and fall
rain    steady night rain, 11 s: a soft wide hiss with drops landing near and far (a bed under a whole scene)
"""
import os, sys, wave
import numpy as np

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'brands', 'elya', 'sfx', 'own')
rng = np.random.default_rng(7)


def t_(d): return np.arange(int(d * SR)) / SR


def env(n, a, r, curve=4.0):
    """Attack in a seconds, then an exponential fall over the rest."""
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na) ** 2
    rest = n - na; e[na:] = np.exp(-curve * np.linspace(0, 1, rest)) if rest > 0 else e[na:]
    return e * (1 - np.exp(-np.linspace(0, 1, n)[::-1] * r * 40))       # a clean tail


def lowpass(x, fc):
    """One-pole low pass with a moving corner (fc: a number or an array in Hz)."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape); a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y


def bandnoise(n, lo, hi):
    """Noise between lo and hi Hz (arrays allowed), made by subtracting two low passes."""
    w = rng.standard_normal(n); return lowpass(w, hi) - lowpass(w, lo)


def pan(x, p):
    """p from -1 (left) to 1 (right), a number or an array: equal-power."""
    p = np.broadcast_to(np.asarray(p, float), x.shape); a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def norm(y, peak=0.89):
    m = np.abs(y).max() or 1; return y / m * peak


def save(name, y):
    os.makedirs(OUT, exist_ok=True); y = norm(y); fade = int(0.004 * SR); y[:fade] *= np.linspace(0, 1, fade)[:, None]; y[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes())
    print(name, f'{len(y) / SR:.2f}s')


def zip_():
    d = 0.62; t = t_(d); n = len(t); u = t / d
    f = 1400 + 2600 * u ** 1.6                                                     # the whistle bends up
    ph = 2 * np.pi * np.cumsum(f) / SR; tone = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-((u - 0.42) / 0.26) ** 2)
    air = bandnoise(n, 900 + 1800 * u, 5000 + 6000 * u) * np.exp(-((u - 0.45) / 0.3) ** 2)
    x = 0.55 * tone + 1.6 * air; return pan(x, 0.85 - 1.7 * u)


def stitch():
    d = 0.42; t = t_(d); n = len(t)
    tick = bandnoise(n, 2500, 9000) * np.exp(-t / 0.004) * 3
    ring = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * a for f, a in ((3150, 1), (4720, .6), (6280, .35))) * np.exp(-t / 0.09) * 0.25
    body = np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.02) * 0.4
    return pan(tick + ring + body, 0.0)


def pluck():
    d = 0.9; t = t_(d); n = len(t); u = t / d
    f = 70 + 110 * (1 - np.exp(-u * 5))                                              # the string rises as it tightens
    ph = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(k * ph) / k ** 1.3 for k in range(1, 7)) * (0.4 + 0.6 * u) * (u < 0.78)
    snap_at = int(0.7 * SR); snap = np.zeros(n); m = n - snap_at; ts = np.arange(m) / SR
    snap[snap_at:] = bandnoise(m, 600, 5000) * np.exp(-ts / 0.012) * 3 + np.sin(2 * np.pi * 95 * ts) * np.exp(-ts / 0.08) * 1.2
    fade = np.ones(n); fade[int(0.66 * SR):int(0.72 * SR)] = np.linspace(1, 0, int(0.72 * SR) - int(0.66 * SR)); fade[int(0.72 * SR):] = 0
    return pan(lowpass(s, 2400) * 0.8 * fade + snap, 0.0)


def spark():
    d = 0.55; t = t_(d); n = len(t); x = np.zeros(n)
    for c in np.sort(rng.uniform(0, 0.32, 14)):
        i = int(c * SR); m = min(n - i, int(0.012 * SR)); x[i:i + m] += bandnoise(m, 2000, 11000) * np.exp(-np.arange(m) / SR / 0.0018) * rng.uniform(0.5, 1.4)
    hum = (np.sin(2 * np.pi * 100 * t) + 0.5 * np.sin(2 * np.pi * 200 * t) + 0.3 * np.sign(np.sin(2 * np.pi * 50 * t)) * 0.3) * env(n, 0.05, 1, 2.5) * 0.18
    return pan(x * 0.9 + hum, rng.uniform(-0.2, 0.2))


def hum():
    d = 1.5; t = t_(d); n = len(t)
    h = np.sin(2 * np.pi * 100 * t) + 0.45 * np.sin(2 * np.pi * 200 * t) + 0.2 * np.sin(2 * np.pi * 300 * t)
    flick = 1 - 0.12 * (np.sin(2 * np.pi * 7.3 * t) > 0.92); return pan(lowpass(h * flick, 1800) * 0.5 + bandnoise(n, 3000, 7000) * 0.02, 0.0)


def door():
    d = 1.4; t = t_(d); n = len(t); u = t / d
    air = bandnoise(n, 120 + 300 * u, 900 + 1500 * u) * np.sin(np.pi * np.clip(u / 0.85, 0, 1)) ** 1.5
    k_at = int(1.05 * SR); knock = np.zeros(n); m = n - k_at; tk = np.arange(m) / SR
    knock[k_at:] = np.sin(2 * np.pi * 62 * tk) * np.exp(-tk / 0.14) * 1.4 + bandnoise(m, 200, 1500) * np.exp(-tk / 0.02) * 0.8
    return pan(air * 1.3 + knock, 0.0)


def whirr():
    d = 1.6; t = t_(d); n = len(t); u = t / d
    r = bandnoise(n, 40, 260) * (np.sin(np.pi * u) ** 1.2) * (1 + 0.3 * np.sin(2 * np.pi * 9 * t)); grit = bandnoise(n, 1500, 4000) * np.sin(np.pi * u) ** 3 * 0.15
    return pan(r * 2.2 + grit, 0.3 - 0.6 * u)


def rain():
    d = 11.0; t = t_(d); n = len(t); L_ = bandnoise(n, 500, 7000); R_ = bandnoise(n, 500, 7000); body = lowpass(rng.standard_normal(n), 400) * 0.6
    x = np.stack([L_ + body, R_ + body], 1) * 0.5
    for c in rng.uniform(0, d - 0.05, 520):          # drops: short bright ticks, some near (louder, drier)
        i = int(c * SR); m = int(0.006 * SR); near = rng.random() < 0.15; g = rng.uniform(0.6, 1.6) * (2.5 if near else 1.0); p_ = rng.uniform(-0.9, 0.9)
        k = bandnoise(m, 1500, 9000 if near else 5000) * np.exp(-np.arange(m) / SR / 0.0012) * g; x[i:i + m, 0] += k * np.cos((p_ + 1) * np.pi / 4); x[i:i + m, 1] += k * np.sin((p_ + 1) * np.pi / 4)
    fade = int(0.4 * SR); x[:fade] *= np.linspace(0, 1, fade)[:, None]; x[-fade:] *= np.linspace(1, 0, fade)[:, None]; return x


ALL = {'zip': zip_, 'stitch': stitch, 'pluck': pluck, 'spark': spark, 'hum': hum, 'door': door, 'whirr': whirr, 'rain': rain}
if __name__ == '__main__':
    for k in (sys.argv[1:] or ALL):
        save(k, ALL[k]())
