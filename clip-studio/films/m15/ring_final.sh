# the final's ring pictures: 60 fps numbering; the opening and the pull-back complete, the page and the phone every second frame first, then the frames between
P=/home/user/clip-studio/.venv3d/bin/python; cd "$(dirname "$0")"; O=media
r(){ d=$1; shift; nice -n 19 $P ring.py $O/$d --fps=60 "$@" >> $O/ring-final.log 2>&1 ; }
r f-top --range=0:114 --w=3072 --h=1920 --crop=.3242,.6758,0,1 --spp=24
r f-mid --range=104:170 --w=1920 --h=1200 --spp=20
r f-main --range=164:752:2 --w=1200 --h=750 --spp=20
r f-phone --range=624:924:2 --phone --w=480 --h=1040 --spp=18
r f-main --range=165:752:2 --w=1200 --h=750 --spp=20
echo all-done >> $O/ring-final.log
