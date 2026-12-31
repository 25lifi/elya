#!/bin/bash
# small pictures of some moments: bash look.sh "A 20,110" "C 530,560" …  → media/t.png  (W=324 S=10 COLS=6)
cd "$(dirname "$0")"; P=/home/user/clip-studio/.venv3d/bin/python; rm -rf media/tr; for x in "$@"; do set -- $x; timeout 114 $P room.py --cut $1 --out media/tr --width ${W:-324} --samples ${S:-10} --list $2 --threads 2 --prev --pre FAST $3 $4 2>&1 | grep -E "Error|line [0-9]" | grep -v CUEW | tail -4 & done; wait; ls media/tr | grep -c png; /home/user/clip-studio/.venv/bin/python ../m25/sheet.py media/t.png 202020 ${COLS:-6} ${W:-324} media/tr/f*.png 2>/dev/null
