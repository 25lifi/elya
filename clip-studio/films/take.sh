# record a 3D take to the end, whatever interrupts it: take.sh ID DIR WIDTH SAMPLES STEP LAST [more]   (finished pictures are kept; claims left by a stopped run are cleared)
cd "$(dirname "$0")/$1"; id=$1; o=media/$2; mkdir -p $o
for try in 1 2 3 4; do
  python3 -I - $o $5 $6 <<'P' && break
import os, sys
o, step, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); miss = [f for f in range(1, last + 1, step) if not os.path.exists(f'{o}/f{f:05d}.png')]
for f in miss:
    l = f'{o}/f{f:05d}.png.lock'
    if os.path.exists(l): os.remove(l)
print(len(miss), 'pictures to make', flush=True); sys.exit(1 if miss else 0)
P
  nice -n 4 /home/user/clip-studio/.venv3d/bin/python show.py --out $o --frames 1,$6,$5 --width $3 --samples $4 "${@:7}" 2>&1 | grep "^frame\|rror"
done; echo "$id done: $(ls $o/f*.png | wc -l) pictures"
