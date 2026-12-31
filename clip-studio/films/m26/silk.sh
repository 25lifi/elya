#!/bin/bash
# The silk's pictures for the page, two workers; finished ones are skipped. bash silk.sh DIR
cd "$(dirname "$0")"; P=/home/user/clip-studio/.venv3d/bin/python; mkdir -p "$1"
for r in 180,356,2 356,532,2 690,800,2; do nice -n 6 $P flow.py --out "$1" --alpha --width 1280 --height 800 --samples 12 --frames $r --threads 2 > "$1/log-$r.txt" 2>&1 & [ $r = 356,532,2 ] && wait -n; done; wait; echo "SILK $(ls $1/f*.png | wc -l)" > "$1/done.txt"
