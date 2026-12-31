"""The clock of m25, in seconds: every script of this film reads it."""
import json, os
T = dict(old=0., curt=1.05, cover=1.78, clear=2.48, land=2.46, run=4.20, stop=4.10, nuts=4.36, open=5.05, opened=6.00, lab=5.72, prev=7.6)
FPS = 60; json.dump(T, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'media/t.json'), 'w'))
