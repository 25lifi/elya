#!/bin/bash
# the two recordings that live in the page: the caramel curtain, then the cake (two at a time)
cd "$(dirname "$0")"; P=/home/user/clip-studio/.venv3d/bin/python; A="--alpha --width 960 --height 600 --samples 12 --noise .08 --pre FAST --prev --threads 2"
$P anim.py --pass cake --out media/cakef $A --frames 104,456,2 2>&1 | grep "^frame\|rror:" &
( $P anim.py --pass curtain --out media/curtf $A --frames 62,152,2; $P anim.py --pass cake --out media/cakef $A --frames 104,456,2 ) 2>&1 | grep "^frame\|rror:" & wait; echo RECORDED
