"""The clock of m27 «امسح هالجملة», in seconds. The voice leads: one short sentence, one picture."""
import json, os
T = dict(sel=.50, seld=1.00, key=1.38, fall=1.40, blank=2.75, B=4.85, w1=5.45, w1e=6.45, w2=7.65, w2e=8.60, C=9.25, btn=9.85, press=10.95, D=11.55, out=12.05, land=12.62, back=13.9, list=14.0, end=18.0)
FPS = 60; HERE = os.path.dirname(os.path.abspath(__file__)); json.dump(T, open(HERE + '/media/t.json', 'w'))
