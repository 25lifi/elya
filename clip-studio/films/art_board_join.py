import glob, os
from PIL import Image
A = '/home/user/clip-studio/films/art/board/'; N = 11
for n in ('wall', 'hero'):
    ims = [Image.open(f'{A}{n}-{i}.png').convert('RGB') for i in range(N)]; w, h = ims[0].size; W = Image.new('RGB', (w * N, h)); [W.paste(m, (i * w, 0)) for i, m in enumerate(ims)]; W.save(f'{A}{n}.png'); print(n, W.size); [os.remove(f'{A}{n}-{i}.png') for i in range(N)]
