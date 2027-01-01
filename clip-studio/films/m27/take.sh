# record the preview: bash take.sh A B & bash take.sh D C &   → media/plates (720 x 1280, 30 a second, 540 pictures)
P=/home/user/clip-studio/.venv3d/bin/python; cd "$(dirname "$0")"; declare -A R=([A]=1,290 [B]=291,554 [C]=555,692 [D]=693,1080)
for c in "$@"; do for try in 1 2 3; do $P room.py --cut $c --out media/plates --width ${W:-720} --samples ${S:-12} --frames ${R[$c]},2 --threads 2 --prev --pre FAST && break; done >> media/take-$c.log 2>&1; done; echo DONE "$@"
