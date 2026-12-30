"""Views cut out of Poly Haven's CC0 panoramas (media/pano/*.jpg): night, dusk, hills → media/ph.   python -I scapes.py HERE"""
import sys, cv2, numpy as np
H = sys.argv[1]
def view(name, out, head, pitch, fov, w, h, gain=1., gamma=1., sat=1., tint=(1, 1, 1)):
    p = cv2.imread(f'{H}/media/pano/{name}.jpg')
    if p is None: print(name, 'not fetched, kept'); return
    ph, pw = p.shape[:2]; f = w / 2 / np.tan(np.radians(fov / 2)); x, y = np.meshgrid(np.arange(w) - w / 2 + .5, np.arange(h) - h / 2 + .5); a, b = np.radians(head), np.radians(pitch)
    dz = f * np.cos(b) + y * np.sin(b); dy = y * np.cos(b) - f * np.sin(b); lon = a + np.arctan2(x, dz); lat = np.arctan2(-dy, np.hypot(x, dz)); u = (lon / (2 * np.pi) * pw) % pw; v = (.5 - lat / np.pi) * ph
    p = np.hstack([p, p[:, :8]]); q = cv2.remap(p, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LANCZOS4 if pw < 9000 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
    q = np.clip(q * gain, 0, 1) ** gamma; g = q.mean(2, keepdims=True); q = np.clip((g + (q - g) * sat) * np.array(tint[::-1]), 0, 1); cv2.imwrite(f'{H}/media/ph/{out}.jpg', (q * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93]); print(out, pw, q.mean().round(3))
view('rogland_clear_night', 'night', 166, 20, 64, 1600, 1725, 1.12, .95, 1.25, (.97, .98, 1.06))
view('goegap_road', 'dusk', 192, 9, 66, 1600, 1725, .97, 1.38, 1.4, (1.06, .98, .92))
view('champagne_castle_1', 'hills', 125, 8, 60, 1200, 1000, 1.0, 1.05, 1.1)
