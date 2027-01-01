"""3D pictures + written words + lens finish + sound → MP4: python finish.py PLATES WORDS OUT.mp4 FPS FRAMES [WAV] [--still N OUT.png] [--up 1080]     (--up: smaller plates are enlarged to that width, for a copy to post before the full-size take; plates are numbered 60 to the second, from 1; GAIN=1.5: the sound's level, dB)"""
import os, subprocess, sys
import cv2, numpy as np
a = sys.argv[1:]; P, O, out, fps, n = a[0], a[1], a[2], int(a[3]), int(a[4]); wav = a[5] if len(a) > 5 and a[5].endswith('.wav') else None; step = 60 // fps; vig = None; UP = int(a[a.index('--up') + 1]) if '--up' in a else 0
def plate(f):
    x = cv2.imread(f)
    if UP and x.shape[1] < UP: x = cv2.resize(x.astype(np.float32), (UP, round(x.shape[0] * UP / x.shape[1])), interpolation=cv2.INTER_LANCZOS4); x = np.clip(x + .55 * (x - cv2.GaussianBlur(x, (0, 0), 1.5)), 0, 255)
    return x
def frame(i):
    global vig
    x = plate(f'{P}/f{i * step + 1:05d}.png').astype(np.float32) / 255; h, w = x.shape[:2]; x = x ** 2.2
    if vig is None: yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; vig = (1 - .16 * np.clip(xx ** 2 * .8 + yy ** 2 * .7, 0, 1.6) ** 1.5).astype(np.float32)[..., None]
    q = cv2.resize(np.clip(x - .62, 0, 1), (w // 4, h // 4), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(q, (0, 0), w / 4 * .012) * .10 + cv2.GaussianBlur(q, (0, 0), w / 4 * .05) * .10; x = np.clip((x + cv2.resize(g, (w, h))) * vig, 0, 1) ** (1 / 2.2)
    o = cv2.imread(f'{O}/o{i:05d}.png', cv2.IMREAD_UNCHANGED)
    if o is not None: k = min(h, o.shape[0]); al = o[:k, :w, 3:].astype(np.float32) / 255; x[:k] = x[:k] * (1 - al) + o[:k, :w, :3].astype(np.float32) / 255 * al
    r = cv2.GaussianBlur(np.random.default_rng(i).standard_normal((h, w)).astype(np.float32), (0, 0), .6) * .011; return (np.clip(x + r[..., None] * (1 - .55 * x), 0, 1) * 255 + .5).astype(np.uint8)
if '--still' in a: k = a.index('--still'); cv2.imwrite(a[k + 2], frame(int(a[k + 1]))); sys.exit()
h, w = plate(f'{P}/f00001.png').shape[:2]; big = w >= 1000
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-'] + (['-i', wav] if wav else []) + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-b:v', '22M' if big else '7M', '-maxrate', '30M' if big else '8M', '-bufsize', '40M' if big else '12M'] + (['-af', f'volume={os.environ.get("GAIN", "-1")}dB,lowpass=f=17500', '-c:a', 'aac', '-b:a', '320k', '-shortest'] if wav else []) + ['-movflags', '+faststart', out], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i).tobytes())
p.stdin.close(); assert p.wait() == 0; print(out, n, 'frames')
