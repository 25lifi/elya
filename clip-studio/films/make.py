"""One film from script to MP4.
  python3 films/make.py preview f07 [scale=40] [step=2] [procs=2]   light motion preview → deliver/<name>-PREVIEW.mp4 and contact sheets
  python3 films/make.py look f07 [procs=2]                           true 720×1280, 30 fps, 6–8 Mbps with sound, to judge a film before its final render → deliver/<name>-720p.mp4 (about 25 min)
  python3 films/make.py full f07 [procs=2]                           1080×1920, 60 fps → deliver/<name>.mp4 (stop and start again at will: finished frames stay)
  python3 films/make.py stills f07 44,620,875                        full-quality pictures → deliver/<name>-still-N.jpg"""
import glob, os, re, subprocess, sys, time
R = '/home/user/clip-studio'; os.chdir(R); kind, film = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:] if '=' in a); src = glob.glob(f'films/{film}_*.py')[0]; name = f"elya-{'film' if film[0] == 'f' else 'cgi'}{film[1:]}-{os.path.basename(src)[4:-3]}"; DUR = float(re.search(r'DUR = ([\d.]+)', open(src).read()).group(1)); N = round(DUR * 60)
PY = '.venv3d/bin/python'; W = os.path.join(R, 'out/films', film + {'preview': '-p', 'look': '-v', 'full': '', 'stills': '-s'}[kind]); os.makedirs(W, exist_ok=True); [os.remove(f) for f in glob.glob(W + '/*.lock') + glob.glob(W + '/*.part.png')]; procs = int(o.get('procs', 2)); th = str(max(1, 4 // procs))
done = lambda: len(re.findall(r'f\d{5}\.png\b(?!\.)', ' '.join(os.listdir(W))))
def go(args, n):
    ps = []
    for k in range(n): ps.append(subprocess.Popen([PY, src, '--out', W, '--threads', th, *args], stdout=open(f'{W}/log{k}.txt', 'w'), stderr=subprocess.STDOUT)); time.sleep(1.5)
    return [p.wait() for p in ps]
def sound():
    w = f'out/films/{film}.wav'
    if not os.path.exists(w) or os.path.getmtime(w) < os.path.getmtime(f'films/{film}.cues.py'): subprocess.run(['.venv/bin/python', 'films/mix.py', film, w], check=True)
    return w
def encode(out, fps, step, extra, vf):
    fr = sorted(glob.glob(W + '/f?????.png')); want = len(range(0, N, step)); assert len(fr) == want, f'{len(fr)} of {want} frames'; tags = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', f'{want / fps:.4f}', '-movflags', '+faststart', out]
    if kind == 'preview': subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-pattern_type', 'glob', '-i', W + '/f?????.png', '-i', sound(), '-vf', vf + ',format=yuv420p', '-c:v', 'libx264', *extra, *tags], check=True)
    else: subprocess.run(['.venv/bin/python', 'films/steady.py', W, str(fps), sound(), out, vf + ',format=yuv420p', '--', '-c:v', 'libx264', *extra, *tags[:-1]], check=True)
    print(out, f'{os.path.getsize(out) / 1e6:.1f} MB')
CS = 'scale=in_range=full:out_range=tv:out_color_matrix=bt709'
if kind == 'preview':
    step = int(o.get('step', 2)); print(go(['--scale', o.get('scale', '40'), '--samples', '4', '--dq', 'FAST', '--frames', f'0,{N},{step}'], procs), done()); encode(f'deliver/{name}-PREVIEW.mp4', 60 // step, step, ['-crf', '17', '-preset', 'medium'], 'scale=720:1280:flags=lanczos:in_range=full:out_range=tv:out_color_matrix=bt709')
elif kind == 'look':
    print(go(['--width', '720', '--samples', '3', '--pre', 'FAST', '--dq', 'FAST', '--frames', f'0,{N},2'], procs), done()); encode(f'deliver/{name}-720p.mp4', 30, 2, ['-b:v', '6500k', '-maxrate', '8000k', '-bufsize', '12000k', '-preset', 'slow', '-profile:v', 'high'], CS)
elif kind == 'full': print(go(['--frames', f'0,{N}'], procs), done(), 'of', N); encode(f'deliver/{name}.mp4', 60, 1, ['-crf', '14', '-preset', 'slow', '-profile:v', 'high', '-tune', 'film'], CS)
else: print(go(['--list', sys.argv[3]], 1)); [subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/f{int(f):05d}.png', '-q:v', '2', f'deliver/{name}-still-{i + 1}.jpg'], check=True) for i, f in enumerate(sys.argv[3].split(','))]
