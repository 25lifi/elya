"""How loud a film's sound is, every 0.2 s (dB), to see its hits and its breaths. usage: .venv/bin/python films/levels.py out/films/m02.wav"""
import sys, soundfile as sf, numpy as np
x, sr = sf.read(sys.argv[1]); n = int(.2 * sr); print(round(len(x) / sr, 2), 's'); print(' '.join(f"{i * .2:.1f}:{20 * np.log10(np.sqrt((x[i * n:(i + 1) * n] ** 2).mean()) + 1e-6):.0f}" for i in range(len(x) // n)))
