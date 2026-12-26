"""Élya music engine v2: energetic, modern beds synthesised in code (no samples, no third-party audio),
so every track is ours and safe for commercial use. Each style writes a 48 kHz stereo WAV plus a JSON
beat grid (bpm, beat/bar length, sections) that the editor uses to cut and animate on the beat.

usage: python music2.py OUT_DIR [style ...]   styles: lux-trap, future-house, afro-house, khaleeji-pop, drive-edm
"""
import json, os, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
rng = np.random.default_rng(11)


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(SR * d)) / SR
def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)
def noise(d): return rng.standard_normal(int(SR * d))


# ---------- instruments ----------
def kick(punch=1.0):
    t = tt(0.45); f = 46 + 120 * np.exp(-t * 32)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
    click = filt(noise(0.45), 'highpass', 2500) * np.exp(-t * 400) * 0.5
    return np.tanh((body + click) * 1.6 * punch) * 0.9

def snare():
    t = tt(0.3)
    return filt(noise(0.3), 'bandpass', [1200, 9000]) * np.exp(-t * 17) * 0.35 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28) * 0.3

def clap():
    t = tt(0.35); x = np.zeros(len(t)); n = filt(noise(0.35), 'bandpass', [900, 4000])
    for k, off in enumerate([0, 0.011, 0.022]):
        s = int(off * SR); x[s:] += n[:len(x) - s] * np.exp(-(t[:len(x) - s]) * (140 if k < 2 else 16))
    return x * 0.45

def hat(open_=False):
    d = 0.32 if open_ else 0.06; t = tt(d)
    return filt(noise(d), 'highpass', 7500, 4) * np.exp(-t * (11 if open_ else 70)) * (0.2 if open_ else 0.19)

def shaker():
    t = tt(0.09); env = np.minimum(1, t / 0.02) * np.exp(-t * 40)
    return filt(noise(0.09), 'bandpass', [5000, 12000]) * env * 0.22

def tom(m=50):
    t = tt(0.4); f = hz(m) * (1 + 0.6 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.5

def doum():  # deep frame-drum hit
    t = tt(0.5); f = 70 * (1 + 0.5 * np.exp(-t * 25))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + filt(noise(0.5), 'lowpass', 400) * np.exp(-t * 20) * 0.3) * 0.7

def tak():  # bright rim hit
    t = tt(0.12)
    return (filt(noise(0.12), 'bandpass', [2000, 7000]) * np.exp(-t * 60) + np.sin(2 * np.pi * 820 * t) * np.exp(-t * 50) * 0.4) * 0.45

def bass808(m, d, glide_from=None):
    t = tt(d); f0 = hz(m)
    f = f0 if glide_from is None else f0 + (hz(glide_from) - f0) * np.exp(-t * 18)
    x = np.sin(2 * np.pi * np.cumsum(np.full(len(t), f) if np.isscalar(f) else f) / SR)
    env = np.minimum(1, t / 0.005) * np.minimum(1, (d - t) / 0.05).clip(0, 1) * np.exp(-t * 0.9)
    return np.tanh(x * 2.2) * env * 0.55

def saw(f, t, phase=0.0):
    p = (f * t + phase) % 1.0
    return 2 * p - 1

def supersaw(notes, d, cutoff=2600, atk=0.01, rel=0.15, voices=5, spread=0.012):
    t = tt(d); out = np.zeros((len(t), 2))
    for m in notes:
        f = hz(m)
        for v in range(voices):
            det = 1 + spread * (v - (voices - 1) / 2) / ((voices - 1) / 2)
            w = saw(f * det, t, rng.random()); pan = v / (voices - 1)
            out[:, 0] += w * (1 - pan); out[:, 1] += w * pan
    env = np.minimum(1, t / atk) * np.minimum(1, (d - t) / rel).clip(0, 1)
    out = np.stack([filt(out[:, c], 'lowpass', cutoff) for c in range(2)], 1)
    return out * env[:, None] / (len(notes) * voices) * 1.6

def pad(notes, d, cutoff=1400):
    return supersaw(notes, d, cutoff=cutoff, atk=0.35, rel=0.6, voices=4, spread=0.008) * 0.8

def pluck(m, d=0.6, bright=0.5):
    """Karplus-Strong string (oud/marimba-like)."""
    f = hz(m); N = int(SR / f); n = int(SR * d)
    buf = filt(rng.standard_normal(N), 'lowpass', min(0.45 * SR, 2000 + 9000 * bright))
    out = np.empty(n); idx = 0; decay = 0.996
    for i in range(n):
        out[i] = buf[idx]; nxt = (idx + 1) % N
        buf[idx] = decay * 0.5 * (buf[idx] + buf[nxt]); idx = nxt
    return out * np.exp(-np.arange(n) / SR * 2.0) * 0.5

def bell(m, d=0.9):
    t = tt(d); f = hz(m)
    return (np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t * 6)) * np.exp(-t * 4.5)) * 0.3

def impact():
    t = tt(1.6)
    boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 9)) / SR) * np.exp(-t * 3)
    crash = filt(noise(1.6), 'highpass', 3000) * np.exp(-t * 2.8) * 0.12
    return np.tanh(boom * 1.4) * 0.8 + crash

def riser(d):
    t = tt(d); x = np.zeros(len(t)); n = noise(d)
    for i, c in enumerate(np.linspace(800, 9000, 8)):
        s, e = int(i * len(t) / 8), int((i + 1) * len(t) / 8)
        x[s:e] = filt(n, 'bandpass', [c * 0.6, c])[s:e]
    return x * (t / d) ** 2 * 0.45


# ---------- arrangement helpers ----------
class Track:
    def __init__(self, bpm, bars):
        self.bpm = bpm; self.beat = 60 / bpm; self.bar = 4 * self.beat; self.bars = bars
        self.len = int(SR * (bars * self.bar + 3)); self.dry = np.zeros((self.len, 2)); self.wet = np.zeros((self.len, 2))
        self.kicks = []

    def add(self, x, at, gain=1.0, pan=0.0, send=0.0, duck=True):
        if x.ndim == 1:
            x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
        s = int(at * SR); e = min(self.len, s + len(x)); seg = x[:e - s] * gain
        self.dry[s:e] += seg * (1 - send * 0.5)
        if send: self.wet[s:e] += seg * send
        return self

    def k(self, at, punch=1.0):
        self.kicks.append((at, punch))

    def render(self, depth=0.45):
        ir_t = tt(1.9); ir = np.stack([rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2) for _ in range(2)], 1)
        ir[:, 0] = filt(ir[:, 0], 'lowpass', 6000); ir[:, 1] = filt(ir[:, 1], 'lowpass', 6000)
        wet = np.stack([fftconvolve(self.wet[:, c], ir[:, c])[:self.len] for c in range(2)], 1) * 0.08
        mix = self.dry + wet
        # sidechain pump on everything except the kick itself
        env = np.ones(self.len); tk = tt(0.28); shape = 1 - depth * np.exp(-tk / 0.09)
        for at, _ in self.kicks:
            s = int(at * SR); e = min(self.len, s + len(shape)); env[s:e] = np.minimum(env[s:e], shape[:e - s])
        kicks = np.zeros((self.len, 2))
        for at, pu in self.kicks:
            x = kick(pu); s = int(at * SR); e = min(self.len, s + len(x)); kicks[s:e] += x[:e - s, None] * 0.95
        mix = mix * env[:, None] + kicks
        mix = filt(mix.T, 'highpass', 28).T
        mix = mix + filt(mix.T, 'highpass', 6000).T * 0.6   # air / high shelf for a crisp, premium top end
        mix = mix / (np.abs(mix).max() + 1e-9) * 0.75
        mix = np.tanh(mix * 1.15) / np.tanh(1.15)        # gentle glue/saturation
        mix = mix[:int(SR * self.bars * self.bar + SR * 1.5)]
        fl = int(SR * 1.2); mix[-fl:] *= np.linspace(1, 0, fl)[:, None]
        return mix / (np.abs(mix).max() + 1e-9) * 0.89


# ---------- styles ----------
def lux_trap():
    T = Track(140, 24); b = T.beat; B = T.bar
    prog = [[57, 60, 64, 71], [53, 57, 60, 67], [48, 52, 55, 62], [55, 59, 62, 69]]   # Am9 Fmaj9 Cadd9 G6
    roots = [33, 29, 36, 31]
    mel = [76, 74, 72, 71, 72, 74, 76, 79]
    T.add(impact(), 0, 0.9, send=0.5)
    for bar in range(T.bars):
        t0 = bar * B; ch = prog[bar % 4]; drop = bar % 8 == 7
        T.add(pad(ch, B + 0.3), t0, 0.55, send=0.4)
        if not drop:
            T.k(t0); T.k(t0 + 2.5 * b)
            if bar % 2: T.k(t0 + 3.5 * b, 0.8)
            T.add(clap(), t0 + 2 * b, 0.9, send=0.25)
            T.add(bass808(roots[bar % 4], 2.4 * b, glide_from=roots[(bar - 1) % 4] + 12 if bar % 4 == 0 else None), t0, 1.0, duck=True)
            T.add(bass808(roots[bar % 4] + (7 if bar % 2 else 0), 1.4 * b), t0 + 2.5 * b, 0.9)
            for i in range(8):
                if bar % 4 == 3 and i >= 6:
                    for r in range(4): T.add(hat(), t0 + i * b / 2 + r * b / 8, 0.7 + r * 0.1, pan=0.2)
                else:
                    T.add(hat(), t0 + i * b / 2, 0.9 if i % 2 == 0 else 0.6, pan=0.2)
        else:
            T.add(riser(B), t0, 0.8, send=0.3)
        for i, m in enumerate(mel):
            if (bar + i) % 3 != 2: T.add(bell(m + (0 if bar % 8 < 4 else 2) - 12, 0.8), t0 + i * b / 2, 0.7, pan=0.3 * np.sin(i), send=0.6)
    return T

def future_house():
    T = Track(124, 24); b = T.beat; B = T.bar
    prog = [[62, 65, 69, 72], [58, 62, 65, 69], [60, 64, 67, 71], [57, 60, 64, 67]]   # Dm7 Bbmaj7 C Am
    roots = [38, 34, 36, 33]
    T.add(impact(), 0, 0.85, send=0.5)
    for bar in range(T.bars):
        t0 = bar * B; ch = prog[bar % 4]; brk = bar % 8 == 7
        for q in range(4):
            if not brk or q < 2: T.k(t0 + q * b)
            T.add(hat(True), t0 + q * b + b / 2, 0.8, pan=-0.15)
            if q % 2: T.add(clap(), t0 + q * b, 0.9, send=0.3)
            for s in range(4): T.add(shaker(), t0 + q * b + s * b / 4, 0.5 + 0.3 * (s == 2), pan=0.3)
        for q in [0.5, 1.5, 2.5, 3.25, 3.75]:  # offbeat chord stabs
            T.add(supersaw(ch, b * 0.38, cutoff=3200, rel=0.08), t0 + q * b, 0.75, send=0.45)
        for q in [0, 0.75, 1.5, 2.5, 3.0]:
            T.add(bass808(roots[bar % 4] + (12 if q == 1.5 else 0), b * 0.45), t0 + q * b, 0.85)
        if brk: T.add(riser(B), t0, 0.7, send=0.3)
    return T

def afro_house():
    T = Track(120, 24); b = T.beat; B = T.bar
    prog = [[57, 60, 64], [55, 59, 62], [53, 57, 60], [55, 59, 62]]
    riff = [69, 72, 76, 72, 74, 72, 69, 67]
    T.add(impact(), 0, 0.7, send=0.5)
    for bar in range(T.bars):
        t0 = bar * B
        for q in range(4):
            T.k(t0 + q * b, 0.9)
            for s in range(4): T.add(shaker(), t0 + q * b + s * b / 4, 0.45 + 0.35 * (s % 2), pan=-0.35)
        T.add(clap(), t0 + b, 0.6, send=0.3); T.add(clap(), t0 + 3 * b, 0.7, send=0.3)
        for q, m in [(0.75, 50), (1.5, 55), (2.25, 50), (3.5, 45), (3.75, 50)]: T.add(tom(m), t0 + q * b, 0.8, pan=0.3)
        T.add(pad(prog[bar % 4], B + 0.2, cutoff=1100), t0, 0.5, send=0.5)
        for i, m in enumerate(riff):
            if bar % 2 or i % 2 == 0: T.add(pluck(m, 0.5, 0.35), t0 + i * b / 2, 0.8, pan=0.25 * np.cos(i), send=0.4)
        T.add(bass808([33, 31, 29, 31][bar % 4], b * 0.9), t0, 0.7); T.add(bass808([33, 31, 29, 31][bar % 4] + 12, b * 0.4), t0 + 2.5 * b, 0.55)
    return T

def khaleeji_pop():
    T = Track(105, 20); b = T.beat; B = T.bar
    # D hijaz: D Eb F# G A Bb C
    scale = [62, 63, 66, 67, 69, 70, 72, 74]
    phrase = [7, 6, 5, 4, 2, 4, 3, 2, 1, 2, 0, 0, 2, 4, 5, 4]
    chords = [[50, 57, 62, 66], [48, 55, 60, 63], [46, 53, 58, 62], [48, 55, 60, 63]]
    T.add(impact(), 0, 0.85, send=0.5)
    for bar in range(T.bars):
        t0 = bar * B
        # khaleeji-style groove: doum on 1 and the "and" of 2, taks around it, + modern kick and claps
        for q, w in [(0, 'd'), (0.75, 't'), (1.5, 'd'), (2, 't'), (2.5, 't'), (3, 'd'), (3.5, 't'), (3.75, 't')]:
            T.add(doum() if w == 'd' else tak(), t0 + q * b, 0.9, pan=0.2 if w == 't' else 0)
        T.k(t0); T.k(t0 + 1.5 * b, 0.8); T.k(t0 + 3 * b, 0.9)
        T.add(clap(), t0 + b, 0.7, send=0.3); T.add(clap(), t0 + 3 * b, 0.7, send=0.3)
        for i in range(8): T.add(hat(), t0 + i * b / 2, 0.5, pan=0.3)
        T.add(pad(chords[bar % 4], B + 0.2, cutoff=1300), t0, 0.5, send=0.5)
        T.add(bass808([38, 36, 34, 36][bar % 4], 1.4 * b), t0, 0.9); T.add(bass808([38, 36, 34, 36][bar % 4], 0.9 * b), t0 + 1.5 * b, 0.75)
        if bar >= 2:
            for i in range(8):
                n = phrase[(i + 8 * (bar % 2))]
                if (i + bar) % 4 != 3: T.add(pluck(scale[n], 0.7, 0.6), t0 + i * b / 2, 0.9, pan=-0.2, send=0.35)
    return T

def drive_edm():
    T = Track(128, 24); b = T.beat; B = T.bar
    prog = [[64, 67, 71], [60, 64, 67], [55, 59, 62], [62, 66, 69]]   # Em C G D
    T.add(impact(), 0, 0.9, send=0.5)
    for bar in range(T.bars):
        t0 = bar * B; ch = prog[bar % 4]; brk = bar % 8 == 7
        for q in range(4):
            if not brk: T.k(t0 + q * b, 1.05)
            T.add(hat(True), t0 + q * b + b / 2, 0.7)
            if q % 2: T.add(snare(), t0 + q * b, 0.8, send=0.3)
        T.add(supersaw(ch, B, cutoff=4200 if not brk else 1200, atk=0.02, rel=0.2, voices=7, spread=0.016), t0, 0.7, send=0.35)
        for i in range(16):  # arpeggio
            m = ch[i % 3] + 12 * (1 + (i // 3) % 2)
            T.add(supersaw([m], b / 4 * 0.9, cutoff=5000, rel=0.03, voices=3, spread=0.006), t0 + i * b / 4, 0.45, pan=0.3 * np.sin(i), send=0.3)
        for i in range(8): T.add(bass808([40, 36, 31, 38][bar % 4], b / 2 * 0.9), t0 + i * b / 2, 0.6)
        if brk: T.add(riser(B), t0, 0.8, send=0.3)
    return T

STYLES = {'lux-trap': lux_trap, 'future-house': future_house, 'afro-house': afro_house, 'khaleeji-pop': khaleeji_pop, 'drive-edm': drive_edm}

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or STYLES:
        T = STYLES[name](); mix = T.render()
        sf.write(f'{out}/elyaweb-beat-{name}.wav', mix.astype(np.float32), SR, subtype='PCM_16')
        json.dump({'style': name, 'bpm': T.bpm, 'beat': T.beat, 'bar': T.bar, 'bars': T.bars,
                   'duration': len(mix) / SR, 'license': 'Original, synthesised in code by Élya. No samples. Free for commercial use.'},
                  open(f'{out}/elyaweb-beat-{name}.json', 'w'), indent=1)
        print(name, f'{len(mix) / SR:.1f}s', T.bpm, 'bpm')
