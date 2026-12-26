"""Élya studio v3 music: new tracks in a modern lifestyle/creator style (nu-disco / chill-house),
synthesised in code (no samples) -> original, ours, free for commercial use. Writes WAV + beat grid JSON.
usage: python music3.py OUT_DIR [style]"""
import json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, '/home/user/elya/tools/video')
from music2 import SR, Track, hz, tt, filt, noise, kick, clap, hat, shaker, bass808, pad, impact, riser, rng, pluck, bell

def epiano(m, d, vel=1.0):
    """FM electric piano (Rhodes-like): bell attack, warm body, tremolo"""
    t = tt(d); f = hz(m)
    mod = np.sin(2 * np.pi * f * t) * (2.2 * np.exp(-t * 7) + 0.25)
    x = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 1.6) * vel
    x *= np.minimum(1, (d - t) / 0.08).clip(0, 1)
    trem = 1 + 0.12 * np.sin(2 * np.pi * 5.2 * t)
    return np.stack([x * trem, x * (2 - trem)], 1) * 0.22

def snap():
    t = tt(0.18)
    return (filt(noise(0.18), 'bandpass', [1800, 6500]) * np.exp(-t * 55) + filt(noise(0.18), 'bandpass', [2500, 4000]) * np.exp(-t * 18) * 0.25) * 0.45

def funk_bass(m, d):
    t = tt(d); f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)
    env = np.minimum(1, t / 0.004) * np.minimum(1, (d - t) / 0.03).clip(0, 1) * np.exp(-t * 2.2)
    return np.tanh(x * 1.8) * env * 0.5

def nudisco():
    T = Track(116, 22); b = T.beat; B = T.bar
    chords = [[57, 60, 64, 67, 71], [62, 65, 69, 72], [55, 59, 62, 65, 69], [60, 64, 67, 71]]   # Am9 Dm7 G9 Cmaj7
    roots = [45, 50, 43, 48]
    bassline = [(0, 0, .45), (.75, 12, .2), (1.5, 0, .4), (2, 7, .3), (2.5, 0, .3), (3, 12, .2), (3.5, 10, .3)]
    T.add(impact(), 0, 0.55, send=0.4)
    for bar in range(T.bars):
        t0 = bar * B; ch = chords[bar % 4]; lift = bar % 8 == 7
        for q in range(4):
            if not lift or q < 2: T.k(t0 + q * b, 0.85)
            T.add(hat(True), t0 + q * b + b / 2, 0.75, pan=-0.2)
            T.add(hat(), t0 + q * b + b / 4, 0.35, pan=0.25); T.add(hat(), t0 + q * b + 3 * b / 4, 0.4, pan=0.25)
            if q % 2: T.add(snap(), t0 + q * b, 1.0, pan=0.1, send=0.35); T.add(clap(), t0 + q * b, 0.45, send=0.3)
        # syncopated e-piano chord stabs
        for q, v in [(0, 1), (0.75, .7), (1.5, .85), (2.5, .9), (3.25, .7)]:
            for m in ch: T.add(epiano(m, b * 0.9, v), t0 + q * b, 1.0, send=0.4)
        for q, o, d in bassline: T.add(funk_bass(roots[bar % 4] + o - 12, b * d * 2), t0 + q * b, 0.9)
        T.add(pad(ch[:4], B + 0.3, cutoff=900), t0, 0.35, send=0.5)
        for s in range(16):
            if s % 4 == 2: T.add(shaker(), t0 + s * b / 4, 0.6, pan=-0.35)
        if lift: T.add(riser(B), t0, 0.55, send=0.3)
    return T

def soft_kick():
    t = tt(0.35); f = 48 + 60 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.55

def piano(m, d=1.6, vel=1.0):
    """felt-piano-ish: soft FM tone + string pluck, gentle decay"""
    t = tt(d); f = hz(m)
    x = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4)) * np.exp(-t * 2.2)
    x += 0.35 * np.sin(2 * np.pi * 2.003 * f * t) * np.exp(-t * 3.5)
    x *= np.minimum(1, t / 0.006) * np.minimum(1, (d - t) / 0.2).clip(0, 1)
    return filt(x, 'lowpass', 4200) * 0.28 * vel

def aurora():
    """calm, warm and creative: felt piano, airy pads, a soft beat that arrives later, darker break, gentle resolve"""
    T = Track(78, 30); b = T.beat; B = T.bar
    prog = [[60, 64, 67, 71, 74], [57, 60, 64, 67, 71], [53, 57, 60, 64, 67], [55, 59, 62, 65, 69]]  # Cmaj9 Am9 Fmaj9 G9sus
    roots = [36, 33, 29, 31]
    arp = [0, 2, 4, 2, 1, 3, 4, 3]
    motif = [76, 74, 72, 71, 72, 74, 79, 76]
    for bar in range(T.bars):
        t0 = bar * B; ch = prog[bar % 4]
        brk = 22 <= bar <= 24; end = bar >= 28
        T.add(pad(ch[:4], B + 0.6, cutoff=700 if brk else 1100), t0, 0.55, send=0.6)
        if not end or bar == 28:
            for i, n in enumerate(arp):  # piano arpeggio in 8ths
                if brk and i % 2: continue
                T.add(piano(ch[n] + 12, 1.4, 0.8 + 0.2 * (i == 0)), t0 + i * b / 2, 1.0, pan=0.25 * np.sin(i), send=0.5)
        if 4 <= bar < 22 or 25 <= bar < 28:
            T.add(bass808(roots[bar % 4], B * 0.9), t0, 0.45)
            for i, m in enumerate(motif):
                if (bar + i) % 3 == 0: T.add(piano(m + (0 if bar % 8 < 4 else 2), 1.8, 0.7), t0 + i * b / 2 + b / 4, 0.8, pan=-0.2, send=0.7)
        if 8 <= bar < 22 or 25 <= bar < 28:     # the soft beat arrives
            T.add(soft_kick(), t0, 0.9); T.add(soft_kick(), t0 + 2.5 * b, 0.6)
            T.add(snap(), t0 + b, 0.55, send=0.5); T.add(snap(), t0 + 3 * b, 0.55, send=0.5)
            for s in range(8): T.add(shaker(), t0 + s * b / 2, 0.35 + 0.2 * (s % 2), pan=-0.3)
        if bar in (7, 21, 24): T.add(riser(B), t0, 0.25, send=0.4)
        if bar == 29: T.add(piano(prog[0][0] + 12, 4.0, 1.0), t0, 1.0, send=0.8)
    return T

def crackle(d):
    """vinyl dust: sparse clicks + soft hiss"""
    n = int(SR * d); x = filt(noise(d), 'bandpass', [900, 6000]) * 0.012
    idx = rng.integers(0, n, int(d * 9)); x[idx] += rng.uniform(-0.25, 0.25, len(idx)); return filt(x, 'lowpass', 7000)

def lofi():
    """warm lo-fi hip hop for behind-the-scenes clips: dusty e-piano 7ths, swung hats, soft kick and snap, vinyl dust"""
    T = Track(84, 22); b = T.beat; B = T.bar; sw = b * 0.08
    prog = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60, 64], [48, 52, 55, 59]]   # Fmaj7 Em7 Dm9 Cmaj7
    roots = [41, 40, 38, 36]
    T.add(crackle(T.bars * B + 2), 0, 1.0, duck=False)
    for bar in range(T.bars):
        t0 = bar * B; ch = prog[bar % 4]; intro = bar < 2
        for q, v in [(0, 1), (1.5, .7), (2.75, .6)]:
            for m in ch: T.add(filt(epiano(m, b * 1.6, v)[:, 0], 'lowpass', 2400), t0 + q * b, 0.9, pan=0.15, send=0.35)
        if not intro:
            T.add(soft_kick(), t0, 1.0); T.add(soft_kick(), t0 + 2.5 * b, 0.8)
            T.add(snap(), t0 + b, 0.9, send=0.3); T.add(snap(), t0 + 3 * b, 0.9, send=0.3)
            for e in range(8): T.add(hat(), t0 + e * b / 2 + (sw if e % 2 else 0), 0.55 if e % 2 else 0.8, pan=-0.25)
            T.add(bass808(roots[bar % 4], b * 1.8), t0, 0.5); T.add(bass808(roots[bar % 4] + 7, b * 0.9), t0 + 2.5 * b, 0.35)
        if bar % 2 == 1 and not intro:
            for i, m in enumerate([72, 74, 76, 79] if bar % 4 == 1 else [79, 76, 74, 72]): T.add(bell(m, 0.8), t0 + (2 + i * .5) * b, 0.22, pan=0.3, send=0.6)
    return T

def glide():
    """bright melodic house for before/after reveals: four-on-floor, offbeat bass, plucked arps, airy chords, risers into drops"""
    T = Track(122, 22); b = T.beat; B = T.bar
    prog = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 66]]   # Am7 Fmaj7 Cmaj7 G6
    roots = [45, 41, 48, 43]; arp = [0, 2, 3, 2, 1, 3, 2, 3]
    T.add(impact(), 0, 0.6, send=0.4)
    for bar in range(T.bars):
        t0 = bar * B; ch = prog[bar % 4]; brk = bar in (8, 9); lift = bar % 8 == 7
        T.add(pad(ch, B + 0.2, cutoff=1500 if not brk else 800), t0, 0.4, send=0.5)
        for i in range(16 if not brk else 8):
            n = ch[arp[i % 8]] + 12; T.add(pluck(n, 0.35, 0.6), t0 + i * b / (4 if not brk else 2), 0.42, pan=0.3 * np.sin(i * 1.3), send=0.45)
        if not brk:
            for q in range(4):
                if not (lift and q == 3): T.k(t0 + q * b, 0.9)
                T.add(funk_bass(roots[bar % 4] - 12, b * 0.45), t0 + q * b + b / 2, 0.8)
                T.add(hat(True), t0 + q * b + b / 2, 0.55, pan=0.2)
                if q % 2: T.add(clap(), t0 + q * b, 0.8, send=0.35)
            for s in range(16): T.add(hat(), t0 + s * b / 4, 0.25 + 0.15 * (s % 2), pan=-0.3)
        if lift or bar == 9: T.add(riser(B), t0, 0.5, send=0.3)
    return T

STYLES = {'nudisco': nudisco, 'aurora': aurora, 'lofi': lofi, 'glide': glide}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or STYLES:
        T = STYLES[name](); mix = T.render(depth=0.35)
        sf.write(f'{out}/elyaweb-{name}.wav', mix.astype(np.float32), SR, subtype='PCM_16')
        json.dump({'style': name, 'bpm': T.bpm, 'beat': T.beat, 'bar': T.bar, 'duration': len(mix) / SR,
                   'license': 'Original, synthesised in code by Élya. No samples. Free for commercial use.'}, open(f'{out}/elyaweb-{name}.json', 'w'), indent=1)
        print(name, round(len(mix) / SR, 1), 's')
