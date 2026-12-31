#!/bin/bash
# what lives inside the page: the caramel curtain, the cake (wide), the cake seen close (twice as sharp, only its part of the page). Two at a time; a finished picture is kept
cd "$(dirname "$0")"; P=/home/user/clip-studio/.venv3d/bin/python; A="--alpha --samples 12 --noise .08 --pre FAST --prev --threads 2"; W="--width 1440 --height 900"
one() { $P anim.py --pass curtain --out media/curtf $A $W --frames 86,206,2; $P anim.py --pass cake --out media/cakef $A --width 2560 --height 1600 --border .25,.75,0,1 --frames 298,480,2; $P anim.py --pass cake --out media/cakef $A $W --frames 148,298,2; $P anim.py --pass cake --out media/cakef $A $W --frames 480,820,2; }
find media/cakef media/curtf -name '*.lock' -delete 2>/dev/null
one 2>&1 | grep "^frame\|rror:" & sleep 1; one 2>&1 | grep "^frame\|rror:" & wait; echo RECORDED $(ls media/curtf/*.png | wc -l) $(ls media/cakef/*.png | wc -l)
