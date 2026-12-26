"""Cut a product out of its photo (background -> transparent) with the IS-Net general-use model (Apache-2.0,
from the rembg project's model releases) on onnxruntime. python3 tools/cutout.py in.jpg out.png [--soft 0.0-1.0]"""
import sys, numpy as np
try: import onnxruntime as ort
except ImportError: sys.exit('cutout: pip install onnxruntime (MIT licence) first')
from PIL import Image, ImageFilter
M = __file__.rsplit('/', 2)[0] + '/models/isnet-general-use.onnx'
URL = 'https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx'   # official release of the rembg project
SHA = '60920e99c45464f2ba57bee2ad08c919a52bbf852739e96947fbb4358c0d964a'
_s = None


def fetch():
    """The model (171 MB) is not in the kit: download it once from its official release and check its SHA-256."""
    import hashlib, os, urllib.request
    if os.path.exists(M): return
    os.makedirs(os.path.dirname(M), exist_ok=True); tmp = M + '.part'
    urllib.request.urlretrieve(URL, tmp)
    h = hashlib.sha256(open(tmp, 'rb').read()).hexdigest()
    if h != SHA: os.remove(tmp); sys.exit(f'cutout: model checksum {h} does not match; not used')
    os.replace(tmp, M)


def mask(im):
    global _s
    if _s is None: fetch()
    _s = _s or ort.InferenceSession(M, providers=['CPUExecutionProvider'])
    x = np.asarray(im.convert('RGB').resize((1024, 1024), Image.LANCZOS), np.float32) / 255.0
    x = ((x - 0.5) / 1.0).transpose(2, 0, 1)[None]
    y = _s.run(None, {_s.get_inputs()[0].name: x})[0][0, 0]
    y = (y - y.min()) / (y.max() - y.min() + 1e-8)
    return Image.fromarray((y * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS)


def cut(src, dst):
    im = Image.open(src).convert('RGB'); m = mask(im)
    out = im.copy(); out.putalpha(m.filter(ImageFilter.GaussianBlur(0.6)))
    bb = m.point(lambda v: 255 if v > 40 else 0).getbbox(); out = out.crop(bb) if bb else out
    out.save(dst); return out.size


if __name__ == '__main__':
    print(cut(sys.argv[1], sys.argv[2]))
