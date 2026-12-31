#!/bin/bash
# the five shots of the clip, two at a time: bash take.sh OUTDIR WIDTH SAMPLES [more]. Finished pictures are skipped, so it can be started again
P=/home/user/clip-studio/.venv3d/bin/python; O=$1; W=$2; S=$3; shift 3; cd "$(dirname "$0")"; mkdir -p "$O"
go() { nice -n ${NICE:-0} $P room.py --cut $1 --out "$O" --width $W --samples $S --frames $2,$3,2 --threads 2 --prev --pre FAST "${@:4}" >> "$O/log-$1.txt" 2>&1; }
(go A 1 306 "$@"; go D 693 794 "$@"; go B 307 524 "$@") & (go E 795 1152 "$@"; go C 525 692 "$@") & wait; echo "TAKEN $(ls "$O"/f*.png | wc -l)"
