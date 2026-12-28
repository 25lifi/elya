# the wall in green marble for the preview: every picture after the touch, with the richer stone (the final's f-main has it from the start)
P=/home/user/clip-studio/.venv3d/bin/python; cd "$(dirname "$0")"
r(){ d=$1; shift; nice -n 5 $P villa.py media/$d --fps=30 "$@" >> media/villa-fin.log 2>&1 ; }
r p-fin --range=232:330 --w=630 --h=840 --spp=14
r p-fin --range=330:400:3 --w=630 --h=840 --spp=14
echo all-done >> media/villa-fin.log
