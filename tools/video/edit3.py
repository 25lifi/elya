"""Élya editor v3: rebuilds a vertical ad on the music's beat grid.
- hook text pops in on the first hit, second message lands on a bar line, the end card cuts in on a downbeat
- smooth zoom "punch" on every bar + slow push-in, soft flash + whoosh on each transition
- clean end card (brand rule: no third-party names or logos); music from music2.py (original, ours, commercial-safe)

usage: python edit3.py VID STYLE OUT.mp4 [--voice VO.wav]   e.g. python edit3.py v01-italian future-house out.mp4
"""
import json, subprocess, sys, math
import numpy as np
from PIL import Image

E = '/home/user/elya'; W, H, FPS = 1080, 1920, 30
vid, style, out = sys.argv[1:4]
grid = json.load(open(f'{E}/marketing/music-v2/elyaweb-beat-{style}.json'))
BAR, BEAT = grid['bar'], grid['beat']
LY = f'{E}/marketing/src/vlayers'; REC = f'{E}/marketing/src/rec/{vid}.mp4'
SS = 0.5
rec_len = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', REC])) - SS - 0.1
bars_body = max(5, min(9, round(rec_len / BAR)))            # recording fills whole bars
SW = 2 * BAR if bars_body < 7 else 3 * BAR                     # second message on a bar line
END = bars_body * BAR                                          # end card on a downbeat
D = END + 2 * BAR                                              # total length
NF = int(round(D * FPS))
scene = next(s for s in json.loads(subprocess.check_output(['node', '-e', 'console.log(JSON.stringify(require("./tools/video/scenes.js")))'], cwd=E)) if s['id'] == vid)
mac = scene.get('device') == 'mac'
x, y, w, h = (60, 700, 960, 600) if mac else (240, 450, 600, 1298)

def rgba(p): return Image.open(p).convert('RGBA')
A, B = rgba(f'{LY}/{vid}/a.png'), rgba(f'{LY}/{vid}/b.png')
ENDC = Image.open(f'{LY}/end.png').convert('RGB')

def ease_out_back(u, k=1.6): u = min(1, max(0, u)); return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2
def ease_out(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3

def zoom(img, z, cx=540, cy=1100):
    if abs(z - 1) < 1e-4: return img
    zw, zh = int(W * z), int(H * z)
    big = img.resize((zw, zh), Image.BICUBIC)
    ox, oy = int(cx * z - cx), int(cy * z - cy)
    ox, oy = min(max(0, ox), zw - W), min(max(0, oy), zh - H)
    return big.crop((ox, oy, ox + W, oy + H))

def pop(frame, layer, t, t_in, t_out):
    """overlay a full-frame text layer with a springy scale-in and quick fade-out"""
    if t < t_in or t >= t_out: return
    u = (t - t_in) / 0.32; s = 0.86 + 0.14 * ease_out_back(u)
    a = min(1, (t - t_in) / 0.12) * min(1, (t_out - t) / 0.15)
    bb = layer.getbbox(); crop = layer.crop(bb); cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    cw, ch = max(1, int(crop.width * s)), max(1, int(crop.height * s))
    c = crop.resize((cw, ch), Image.BICUBIC)
    if a < 1: c.putalpha(c.getchannel('A').point(lambda v: int(v * a)))
    frame.alpha_composite(c, (int(cx - cw / 2), int(cy - ch / 2)))

# base video (background + screen recording + device frame), decoded as raw frames
fc = (f"[1:v]trim=start={SS}:duration={END},setpts=PTS-STARTPTS,scale={w}:{h}:flags=lanczos,tpad=stop_mode=clone:stop_duration=3[rec];"
      f"[0:v][rec]overlay={x}:{y}:shortest=0[b1];[b1][2:v]overlay=0:0,trim=duration={END:.3f},fps={FPS},format=rgb24[v]")
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-loop', '1', '-t', f'{END + 1}', '-i', f'{LY}/{vid}/bg.png', '-i', REC,
                        '-loop', '1', '-t', f'{END + 1}', '-i', f'{LY}/{vid}/mask.png', '-filter_complex', fc, '-map', '[v]',
                        '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)

# audio: music from the first hit + whooshes into each transition (+ optional voice, ducked)
SFX = f'{E}/motion/public/sfx'
ain = ['-i', f'{E}/marketing/music-v2/elyaweb-beat-{style}.wav', '-i', f'{SFX}/whoosh.wav', '-i', f'{SFX}/whoosh.wav', '-i', f'{SFX}/pop.wav']
afc = (f"[2:a]adelay={int((SW - 0.3) * 1000)}|{int((SW - 0.3) * 1000)},volume=0.35[w1];[3:a]adelay={int((END - 0.3) * 1000)}|{int((END - 0.3) * 1000)},volume=0.4[w2];"
       f"[4:a]adelay={int(SW * 1000)}|{int(SW * 1000)},volume=0.25[p1];"
       f"[1:a]atrim=duration={D:.3f},afade=t=out:st={D - 1.3:.3f}:d=1.3[m];[m][w1][w2][p1]amix=inputs=4:normalize=0:duration=first[mus]")
if '--voice' in sys.argv:
    ain += ['-i', sys.argv[sys.argv.index('--voice') + 1]]
    afc += (";[5:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-16:TP=-2,asplit=2[vo][sc];"
            "[mus]volume=-6dB[mb];[mb][sc]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[duck];"
            "[duck][vo]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[aout]")
else:
    afc += ";[mus]volume=-2dB,loudnorm=I=-14:TP=-1.5:LRA=9[aout]"

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *ain,
                        '-filter_complex', afc, '-map', '0:v', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)

last = None
for i in range(NF):
    t = i / FPS
    if t < END:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) == W * H * 3: last = Image.frombytes('RGB', (W, H), raw)
        bar_t = t % BAR; nbar = int(t // BAR)
        z = 1 + 0.025 * (t / END)                                   # slow push-in
        if nbar > 0: z += 0.028 * math.exp(-bar_t / 0.16)           # punch on each downbeat
        if t < BEAT: z += 0.06 * (1 - ease_out(t / BEAT))           # hook: settle in from a zoom
        f = zoom(last, z).convert('RGBA')
        pop(f, A, t, 0.0, SW - 0.05)
        pop(f, B, t, SW, END - 0.1)
    else:
        u = (t - END) / 0.4; f = zoom(ENDC, 1 + 0.07 * (1 - ease_out(u)), 540, 960).convert('RGBA')
    for tr in (SW, END):                                            # soft flash on transitions
        if 0 <= t - tr < 0.2:
            f = Image.blend(f, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.28 * (1 - (t - tr) / 0.2))
    enc.stdin.write(f.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.kill()
print(out, f'{D:.2f}s', style, grid['bpm'], 'bpm', 'bars', bars_body)
