"""Moments → frames → MP4 for a motion film: the moments of each frame are averaged in linear light (true motion blur), then a lens finish
(glow around the bright parts, darker corners, fine grain that also hides colour steps). usage: .venv/bin/python films/mjoin.py DIR OUT.mp4 FPS [AUDIO] [--still N OUT.png | --part a:b]"""
import glob, json, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(3); a = sys.argv[1:]; D, out, fps = a[0], a[1], a[2]; wav = a[3] if len(a) > 3 and a[3].endswith('.wav') else None
LIN = ((np.arange(256) / 255.0) ** 2.2).astype(np.float32); vig = None
def frame(i):
    global vig
    S = sorted(glob.glob(f'{D}/f{i:05d}-*.jpg')); assert S, i; x = 0
    try: z = json.load(open(f'{D}/f{i:05d}.ok'))
    except ValueError: z = None
    for s in S:
        im = LIN[cv2.imread(s)]; h, w = im.shape[:2]
        if z:      # [size speed, turn speed, the still point, moments]: smear each moment over its own share of the frame
            d = .6 / float(fps) / len(S); m = min(24, max(1, int(np.ceil(max(abs(z[0]), abs(z[1])) * d * w * .9 / 2.5))))
            if m > 1:
                acc = 0; k = w / 1080; F = (z[2] * k, z[3] * k)
                for j in range(m): e = ((j + .5) / m - .5) * d; acc = acc + cv2.warpAffine(im, cv2.getRotationMatrix2D(F, -np.degrees(z[1] * e), float(np.exp(z[0] * e))), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                im = acc / m
        x = x + im
    x /= len(S); h, w = x.shape[:2]
    if vig is None: yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; vig = (1 - .20 * np.clip((xx ** 2 * .8 + yy ** 2 * .7), 0, 1.6) ** 1.5).astype(np.float32)[..., None]
    q = cv2.resize(np.clip(x - .42, 0, 1), (w // 4, h // 4), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(q, (0, 0), w / 4 * .012) * .15 + cv2.GaussianBlur(q, (0, 0), w / 4 * .05) * .15; g = g.mean(2, keepdims=True) * .45 * np.float32([1.12, .86, 1.04]) + g * .55
    x = (x + cv2.resize(g, (w, h))) * vig; x = np.clip(x, 0, 1) ** (1 / 2.2); r = np.random.default_rng(i); n = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), .6) * .013
    return (np.clip(x + n[..., None] * (1 - .55 * x), 0, 1) * 255 + .5).astype(np.uint8)
if '--still' in a: k = a.index('--still'); cv2.imwrite(a[k + 2], frame(int(a[k + 1]))); sys.exit()
A, N = map(int, a[a.index('--part') + 1].split(':')) if '--part' in a else (0, len(glob.glob(f'{D}/f*.ok'))); h, w = cv2.imread(sorted(glob.glob(f'{D}/f{A:05d}-*.jpg'))[0]).shape[:2]; big = w >= 1000   # --part a:b = these frames only
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', fps, '-i', '-'] + (['-i', wav] if wav else []) + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv'] + (['-crf', '16', '-maxrate', '24M', '-bufsize', '40M'] if big else ['-b:v', '6500k', '-minrate', '5000k', '-maxrate', '8000k', '-bufsize', '9000k']) + (['-c:a', 'aac', '-b:a', '256k', '-shortest'] if wav else []) + ['-movflags', '+faststart', out], stdin=subprocess.PIPE)
for i in range(A, N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); assert p.wait() == 0; print(out, N - A, 'frames')
