"""Élya studio — interface sounds for the clips that ship without music, synthesised in code (original, no samples).
usage: python3 sfx4.py sfx
  click        mouse button, down and up            tapf         a finger landing on glass
  key1..key6   laptop keys     space, enter         wheel        a few notches of a scroll wheel
  whoosh1..3   air on a cut (short, deep, rising)   tick1..3     soft ticks for words arriving
  thud         low impact for a word that slams in  pop2         small soft pop for a chip or a button
  glint        one quiet high ring (end card)       swell        a screen waking up
  blip, roll   a choice registering, a price counting up"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; rng = np.random.default_rng(41); out = sys.argv[1]
t = lambda d: np.arange(int(SR * d)) / SR
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
hp = lambda x, f: sosfilt(butter(2, f, 'highpass', fs=SR, output='sos'), x)
lp = lambda x, f: sosfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x)
noise = lambda n: rng.standard_normal(n)
def st(x, pan=0.5): return np.stack([x * np.sqrt(1 - pan), x * np.sqrt(pan)], 1) * 1.2
def save(n, x, peak=0.85):
    x = np.asarray(x, dtype=np.float64); f = int(SR * 0.004); x[-f:] *= np.linspace(1, 0, f)[:, None] if x.ndim == 2 else np.linspace(1, 0, f)
    sf.write(f'{out}/{n}.wav', (x / (np.abs(x).max() + 1e-9) * peak).astype(np.float32), SR)
def put(buf, x, at):
    i = int(at * SR); buf[i:i + len(x)] += x[:len(buf) - i]

# mouse click: the button going down, then coming back up a touch higher and quieter
def snap(f, amp, dur=0.05):
    tt = t(dur); return amp * (bp(noise(len(tt)), 1700, 5200) * np.exp(-tt * 900) * 0.9 + np.sin(2 * np.pi * f * tt) * np.exp(-tt * 650) * 0.45 + np.sin(2 * np.pi * 290 * tt) * np.exp(-tt * 240) * 0.3)
x = np.zeros(int(SR * 0.16)); put(x, snap(2300, 1.0), 0); put(x, snap(2750, 0.55), 0.066); save('click', st(x))

# finger on glass: a soft low pat with a faint skin tick
tt = t(0.13); f = 185 - 70 * (1 - np.exp(-tt * 40))
x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 85) + lp(noise(len(tt)), 1100) * np.exp(-tt * 170) * 0.5 + hp(noise(len(tt)), 3500) * np.exp(-tt * 700) * 0.1
save('tapf', st(x))

# laptop keys: a short dull tap and its lighter release; each one a little different
def keyhit(body, lo, hi, amp=1.0, rel=0.06, dur=0.13, dec=400):
    tt = t(dur); x = bp(noise(len(tt)), lo, hi) * np.exp(-tt * dec) + np.sin(2 * np.pi * body * tt) * np.exp(-tt * 190) * 0.55
    r = t(0.03); put(x, (bp(noise(len(r)), lo * 1.3, hi * 1.2) * np.exp(-r * 700)) * 0.22, rel); return x * amp
for i, (b, lo, hi, rel) in enumerate([(215, 900, 3600, 0.058), (240, 1000, 3900, 0.064), (198, 850, 3300, 0.055), (262, 1100, 4200, 0.07), (226, 950, 3500, 0.061), (250, 1050, 4000, 0.066)]):
    save(f'key{i + 1}', st(keyhit(b, lo, hi, rel=rel), 0.42 + 0.03 * i), 0.8)
save('space', st(keyhit(150, 500, 2400, rel=0.075, dur=0.16, dec=300)))
save('enter', st(keyhit(170, 600, 2800, rel=0.085, dur=0.18, dec=260)))

# scroll wheel: a handful of small notches, slowing down
x = np.zeros(int(SR * 0.5)); at = 0.0
for i in range(7):
    c = t(0.012); put(x, bp(noise(len(c)), 2200, 5200) * np.exp(-c * 900) * (0.9 - i * 0.09), at); at += 0.038 + i * 0.006
save('wheel', st(x))

# air on a cut
def sweep(d, f0, f1, env, seg=14, q=0.55):
    tt = t(d); n = noise(len(tt)); x = np.zeros(len(tt))
    for i in range(seg):
        s, e = i * len(tt) // seg, (i + 1) * len(tt) // seg; c = f0 + (f1 - f0) * (i / (seg - 1)); x[s:e] = bp(n, c * q, c)[s:e]
    return x * env(tt / d), tt
x, tt = sweep(0.26, 900, 5200, lambda u: np.sin(np.pi * u ** 0.7) ** 2); pan = np.linspace(0.8, 0.2, len(tt)); save('whoosh1', np.stack([x * (1 - pan), x * pan], 1))
x, tt = sweep(0.44, 260, 2400, lambda u: np.sin(np.pi * u ** 0.8) ** 2, q=0.45); x += np.sin(2 * np.pi * 62 * tt) * np.sin(np.pi * tt / 0.44) ** 2 * 0.35
pan = np.linspace(0.25, 0.75, len(tt)); save('whoosh2', np.stack([x * (1 - pan), x * pan], 1))
x, tt = sweep(0.36, 1100, 6400, lambda u: u ** 2.4 * np.clip((1 - u) / 0.06, 0, 1)); save('whoosh3', st(x))

# words arriving: three soft ticks a few notes apart, so a line never sounds like one sample repeated
for i, f in enumerate([1480, 1760, 2090]):
    tt = t(0.05); x = lp(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 150) + hp(noise(len(tt)), 3000) * np.exp(-tt * 900) * 0.12, 5200); save(f'tick{i + 1}', st(x), 0.7)

# a word that slams in
tt = t(0.6); x = np.sin(2 * np.pi * np.cumsum(46 + 64 * np.exp(-tt * 18)) / SR) * np.exp(-tt * 7.5) + bp(noise(len(tt)), 700, 3000) * np.exp(-tt * 260) * 0.28
save('thud', st(np.tanh(x * 1.4)))

# a chip or a button appearing
tt = t(0.13); f = 300 + 520 * (1 - np.exp(-tt * 70)); save('pop2', st(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 34)), 0.7)

# end card: one quiet high ring and a breath of air (a single sound, not a tune)
tt = t(0.95); a = np.clip(tt / 0.012, 0, 1)
x = (np.sin(2 * np.pi * 3520 * tt) * np.exp(-tt * 5.5) + 0.45 * np.sin(2 * np.pi * 5290 * tt) * np.exp(-tt * 8)) * a + hp(noise(len(tt)), 6500) * np.exp(-tt * 9) * 0.06
save('glint', st(x), 0.6)

# a screen waking up
d = 0.8; tt = t(d); u = tt / d; env = u ** 2 * np.clip((1 - u) / 0.18, 0, 1)
x = lp(bp(noise(len(tt)), 180, 1500), 1800) * env + np.sin(2 * np.pi * 88 * tt) * env * 0.5; save('swell', st(x))

# a choice registering; a price counting up
x = np.zeros(int(SR * 0.16))
for i, f in enumerate([880, 1320]):
    c = t(0.07); put(x, np.sin(2 * np.pi * f * c) * np.exp(-c * 55) * np.clip(c / 0.004, 0, 1) * (1 - 0.25 * i), i * 0.055)
save('blip', st(lp(x, 4200)), 0.6)
x = np.zeros(int(SR * 0.42))
for i in range(7):
    c = t(0.035); put(x, np.sin(2 * np.pi * (1250 + i * 110) * c) * np.exp(-c * 170) * (0.6 + i * 0.06), i * 0.045)
save('roll', st(lp(x, 5200)), 0.6)
print('sfx4 ok')
