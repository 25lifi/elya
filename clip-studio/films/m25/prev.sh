#!/bin/bash
# the short preview of m25, start to end, when the cake and the caramel are recorded: page → room → words and sound
cd "$(dirname "$0")"; S=/home/user/clip-studio; P=$S/.venv3d/bin/python; N=228; D=$S/deliver/v9; mkdir -p media/prev
until [ "$(ls media/cakef/*.png 2>/dev/null | wc -l)" -ge 176 ] && [ "$(ls media/curtf/*.png 2>/dev/null | wc -l)" -ge 45 ]; do sleep 5; done
node play.cjs || exit 1
for i in 1 2; do $P room.py --play --page pour --out media/prev --frames 1,456,2 --width 540 --samples 14 --noise .08 --pre FAST --prev --threads 2 2>&1 | grep "^frame\|rror:" & done; wait
[ "$(ls media/prev/*.png | wc -l)" -ge $N ] || { echo "pictures missing"; exit 1; }
rm -rf media/words1080; node ../m17/over.cjs media/words1080 1080 30 $N --film=../m25
$S/.venv/bin/python ../m17/finish.py media/prev media/words1080 $D/elya-m25-preview.mp4 30 $N $S/out/films/clashi/m25.wav --up 1080 && ls -la $D/elya-m25-preview.mp4 && echo PREVIEW DONE
