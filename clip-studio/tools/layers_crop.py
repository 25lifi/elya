"""The main button's label cut out of label.png (made by tools/layers.cjs), for the gold button of the "layers" shot.
    python3 tools/layers_crop.py brands/elya/art/layers-<site>"""
import json, os, sys
from PIL import Image
d = sys.argv[1]; B = json.load(open(os.path.join(d, 'boxes.json'))); bx, by, bw, bh = B['boxes']['button'][:4]; k = B['dpr']
Image.open(os.path.join(d, 'label.png')).crop((round(bx * k), round(by * k), round((bx + bw) * k), round((by + bh) * k))).save(os.path.join(d, 'label-crop.png'))
print(os.path.join(d, 'label-crop.png'))
