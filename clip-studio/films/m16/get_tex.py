"""Fetches CC0 materials from Poly Haven (colour, roughness, normal; 2k JPG) into the current folder: python3 -I get_tex.py oak_veneer_01 …"""
import json, subprocess, sys, os
g = lambda u, o=None: subprocess.run(['curl', '-s', '-m', '60', '-A', 'Mozilla/5.0', '-L', u] + (['-o', o] if o else []), capture_output=True).stdout
for a in sys.argv[1:]:
    d = json.loads(g('https://api.polyhaven.com/files/' + a)); os.makedirs(a, exist_ok=True); s = 0
    for k, f in (('Diffuse', 'diff'), ('Rough', 'rough'), ('nor_gl', 'nor')):
        q = next((d[x] for x in d if x.lower() == k.lower()), None)
        if q: u = q['2k']['jpg']; g(u['url'], f'{a}/{f}.jpg'); s += u['size']
    print(a, round(s / 1e6, 1), 'MB', os.listdir(a))
