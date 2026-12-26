"""Poly Haven textures (CC0) → assets/tex/<id>/{diff,rough,nor}.jpg   Usage: python3 -I tools/get_tex.py id [id…] [--res 2k]"""
import json, os, sys, urllib.request
R = '/home/user/clip-studio/assets/tex'; res = sys.argv[sys.argv.index('--res') + 1] if '--res' in sys.argv else '2k'
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
for i in [a for a in sys.argv[1:] if not a.startswith('--') and a != res]:
    F = json.loads(get('https://api.polyhaven.com/files/' + i)); os.makedirs(f'{R}/{i}', exist_ok=True)
    for key, out in (('Diffuse', 'diff'), ('Rough', 'rough'), ('nor_gl', 'nor')):
        k = next((k for k in F if k.lower() == key.lower()), None)
        if not k: print(i, 'no', key); continue
        u = F[k][res]['jpg']['url']; assert u.startswith('https://dl.polyhaven.org/'); b = get(u); assert b[:3] == b'\xff\xd8\xff'; open(f'{R}/{i}/{out}.jpg', 'wb').write(b)
    print(i, [f'{f} {os.path.getsize(f"{R}/{i}/{f}") // 1024}k' for f in sorted(os.listdir(f'{R}/{i}'))])
open(f'{R}/LICENSE.txt', 'w').write('Textures from Poly Haven (polyhaven.com), CC0 1.0: free for commercial use, no credit needed.\n')
