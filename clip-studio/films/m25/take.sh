#!/bin/bash
# the five shots of the clip, two at a time: bash take.sh OUTDIR WIDTH SAMPLES [more]. Finished pictures are skipped, so it can be started again
P=/home/user/clip-studio/.venv3d/bin/python; O=$1; W=$2; S=$3; shift 3; cd "$(dirname "$0")"; mkdir -p "$O"
go() { $P room.py --play --cut $1 --out "$O" --width $W --samples $S --frames $2,$3,2 --threads 2 --prev --pre FAST "${@:4}" >> "$O/log-$1.txt" 2>&1; }
(go A 1 302 "$@"; go C 477 674 "$@") & (go B 303 476 "$@"; go D 675 816 "$@"; go E 817 1140 "$@") & wait; echo "TAKEN $(ls "$O"/f*.png | wc -l)"
