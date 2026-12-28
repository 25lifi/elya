# the villa's pictures for the 720p preview: the opening fills the frame (only the 9:16 middle is needed), then the whole 3:4 page
P=/home/user/clip-studio/.venv3d/bin/python; cd "$(dirname "$0")"
r(){ d=$1; shift; nice -n 10 $P villa.py media/$d --fps=30 "$@" >> media/villa.log 2>&1 ; }
r p-top --range=0:70 --w=960 --h=1280 --crop=.12,.88,0,1 --spp=14
r p-main --range=56:330 --w=630 --h=840 --spp=14
r p-main --range=330:400:3 --w=630 --h=840 --spp=14
echo all-done >> media/villa.log
