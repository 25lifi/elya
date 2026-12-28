# the third station, square to the glass: the way out of the page, and the look at the stone (its sun stands still)
P=/home/user/clip-studio/.venv3d/bin/python; cd "$(dirname "$0")"; W=${1:-720}; H=${2:-1280}; O=${3:-media/room}
$P room.py $O --mesh --w=$W --h=$H > media/plates_c.log 2>&1; $P room.py $O --cam=c --w=$W --h=$H --spp=96 >> media/plates_c.log 2>&1; $P room.py $O --sun=0:1 --scam=c --w=$W --h=$H --spp=48 >> media/plates_c.log 2>&1; echo all-done >> media/plates_c.log
