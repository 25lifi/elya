"""Depth map for a photo, so the site can show it with real parallax, focus pulls and moving light.
Model: Depth Anything V2 Small (Apache-2.0), run locally with onnxruntime. Nothing is sent anywhere.
usage: python3 tools/depth.py photo.jpg out-depth.png [long_side=768] [model_side=770]"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
import onnxruntime as ort
H = os.path.dirname(os.path.abspath(__file__))
_s = None
def depth(im, side=770):
    global _s
    if _s is None: _s = ort.InferenceSession(f'{H}/.build/da2s.onnx', providers=['CPUExecutionProvider'])
    w, h = im.size; k = side / max(w, h); W, Hh = max(14, round(w * k / 14) * 14), max(14, round(h * k / 14) * 14)
    x = np.asarray(im.convert('RGB').resize((W, Hh), Image.BICUBIC), dtype=np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = _s.run(None, {_s.get_inputs()[0].name: x})[0].squeeze()
    lo, hi = np.percentile(d, 0.5), np.percentile(d, 99.5); d = np.clip((d - lo) / max(1e-6, hi - lo), 0, 1)
    return Image.fromarray((d * 255).astype(np.uint8))        # white = near
if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]; long = int(sys.argv[3]) if len(sys.argv) > 3 else 768; side = int(sys.argv[4]) if len(sys.argv) > 4 else 770
    im = Image.open(src); d = depth(im, side); w, h = im.size; k = long / max(w, h)
    d = d.resize((round(w * k), round(h * k)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2)); d.save(out); print(out, d.size)
