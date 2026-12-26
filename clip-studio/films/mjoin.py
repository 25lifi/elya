"""Moments → frames → MP4 for a motion film: the moments of each frame are averaged in linear light (true motion blur), then a lens finish
(glow around the bright parts, darker corners, fine grain that also hides colour steps). usage: .venv/bin/python films/mjoin.py DIR OUT.mp4 FPS [AUDIO] [--still N OUT.png]"""
import glob, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(3); a = sys.argv[1:]; D, out, fps = a[0], a[1], a[2]; wav = a[3] if len(a) > 3 and a[3].endswith('.wav') else None
LIN = ((np.arange(256) / 255.0) ** 2.2).astype(np.float32); vig = None
def frame(i):
    global vig
    S = sorted(glob.glob(f'{D}/f{i:05d}-*.jpg')); assert S, i; x = 0
    for s in S: x = x + LIN[cv2.imread(s)]
    x /= len(S); h, w = x.shape[:2]
    if vig is None: yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; vig = (1 - .20 * np.clip((xx ** 2 * .8 + yy ** 2 * .7), 0, 1.6) ** 1.5).astype(np.float32)[..., None]
    q = cv2.resize(np.clip(x - .42, 0, 1), (w // 4, h // 4), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(q, (0, 0), w / 4 * .012) * .15 + cv2.GaussianBlur(q, (0, 0), w / 4 * .05) * .15; g = g.mean(2, keepdims=True) * .45 * np.float32([1.12, .86, 1.04]) + g * .55
    x = (x + cv2.resize(g, (w, h))) * vig; x = np.clip(x, 0, 1) ** (1 / 2.2); r = np.random.default_rng(i); n = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), .6) * .013
    return (np.clip(x + n[..., None] * (1 - .55 * x), 0, 1) * 255 + .5).astype(np.uint8)
if '--still' in a: k = a.index('--still'); cv2.imwrite(a[k + 2], frame(int(a[k + 1]))); sys.exit()
N = len(glob.glob(f'{D}/f*.ok')); h, w = cv2.imread(sorted(glob.glob(f'{D}/f00000-*.jpg'))[0]).shape[:2]; big = w >= 1000
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', fps, '-i', '-'] + (['-i', wav] if wav else []) + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv'] + (['-crf', '16', '-maxrate', '24M', '-bufsize', '40M'] if big else ['-b:v', '6500k', '-minrate', '5000k', '-maxrate', '8000k', '-bufsize', '9000k']) + (['-c:a', 'aac', '-b:a', '256k', '-shortest'] if wav else []) + ['-movflags', '+faststart', out], stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); assert p.wait() == 0; print(out, N, 'frames')
