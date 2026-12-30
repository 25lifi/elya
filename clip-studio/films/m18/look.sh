# stills of the 3D take: look.sh "FRAMES (60 to the second)" WIDTH SAMPLES [more]
cd "$(dirname "$0")"; O=media/look; mkdir -p $O; for f in $(echo $1 | tr , ' '); do rm -f $O/f$(printf %05d $f).png*; done
/home/user/clip-studio/.venv3d/bin/python show.py --out $O --list $1 --width ${2:-360} --samples ${3:-16} "${@:4}" 2>&1 | grep -v "EGL\|CUEW\|Deprec\|Fra:\|render  \|^$" | cut -c1-300
/home/user/clip-studio/.venv/bin/python - $1 <<'P'
import sys, cv2, numpy as np
F = [int(x) for x in sys.argv[1].split(',')]; I = [cv2.imread(f'media/look/f{f:05d}.png') for f in F]; cv2.imwrite('media/look/sheet.png', np.hstack([x for x in I if x is not None]))
P
