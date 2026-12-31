"""The clock of m25, in seconds: every script of this film reads it. The voice leads: six short sentences, each with its own picture, said slowly."""
import json, os
T = dict(curt=1.45, cover=2.50, clear=3.35, land=3.50, run=6.70, stop=6.45, B=5.05, nuts=6.85, C=7.95, open=8.35, opened=9.45, lab=9.00, D=11.25, shut=11.30, press=12.95, done=13.15, E=13.60, ring=13.85, logo=16.0, end=19.0)
FPS = 60; HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(HERE + '/media', exist_ok=True); json.dump(T, open(HERE + '/media/t.json', 'w'))
