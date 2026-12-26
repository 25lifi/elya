"""Framing lab: try camera positions on one still of the footage before filming a clip.
usage: python3 clips/lab.py <out.jpg> <footage-folder> <frame> "<label>|u,v|az,el,dist,fov|drop[|roll]" …      (target is a point u,v on the laptop page)
       add  phone=<folder>:<frame>:<x>,<lift>,<z>,<turn>,<tilt>  to place a phone;  "<label>|@x,y,z|…" aims at a point in the room instead."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
src = open(os.path.join(H, 'batch2.py'), encoding='utf-8').read().split("L = '/studio3/cap/live/'")[0]; exec(src)
out, folder, fr = sys.argv[1:4]; shots = [a for a in sys.argv[4:] if '|' in a]; opts = dict(a.split('=', 1) for a in sys.argv[4:] if '|' not in a and '=' in a)
cam = []
for i, sh in enumerate(shots):
    p = sh.split('|'); tg = [float(v) for v in p[1][1:].split(',')] if p[1][0] == '@' else P(*[float(v) for v in p[1].split(',')])
    a = tuple(float(v) for v in p[2].split(',')); dr = float(p[3]) if len(p) > 3 and p[3] else 0; rl = float(p[4]) if len(p) > 4 else 0
    k = shot(i, i + 0.5, tg, a, drop=(dr, dr), roll=(rl, rl), step=0.5); cam += k; frame(k[:1], p[0])
s = {'name': 'lab', 'w': 1080, 'h': 1920, 'fps': 10, 'dur': len(shots), 'cam': cam, 'screens': {'laptop': {'seq': '/studio3/cap/live/' + folder, 'start': int(fr), 'rate': 0, 'fps': 60}}, 'show': {'phone': [[0, 0]]}}
if 'look' in opts: s['look'] = json.loads(opts['look'])
if 'lid' in opts: s['lid'] = [[0, float(opts['lid'])]]
if 'phone' in opts:
    f, n, pose = opts['phone'].split(':'); s['screens']['phone'] = {'seq': '/studio3/cap/live/' + f, 'start': int(n), 'rate': 0, 'fps': 60}; s['show'] = {}; s['phk'] = [[0] + [float(v) for v in pose.split(',')]]
if 'nolaptop' in opts: s['show'] = {**s.get('show', {}), 'laptop': [[0, 0]]}
json.dump(s, open(os.path.join(H, 'lab.json'), 'w'))
fl = ','.join(str(i * 10 + 1) for i in range(len(shots)))
subprocess.run(['node', os.path.join(H, '..', 'stage_film.js'), os.path.join(H, 'lab.json'), f'--frames={fl}', '--scale=0.5'], check=True, stdout=subprocess.DEVNULL)
d = os.path.join(H, '..', 'cap/stage/lab-test'); ins = []
for i in range(len(shots)): ins += ['-i', f'{d}/f{i * 10 + 1:05d}.jpg']
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', f'hstack=inputs={len(shots)}' if len(shots) > 1 else 'null', '-q:v', '3', out], check=True); print(out)
