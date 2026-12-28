# the room's light, apart: the shapes, two stations, then the sun step by step as the finger draws it (66 steps = 2.2 s at 30 fps)
P=/home/user/clip-studio/.venv3d/bin/python; cd "$(dirname "$0")"; W=${1:-720}; H=${2:-1280}; O=${3:-media/room}; N=${4:-66}
$P room.py $O --mesh --w=$W --h=$H > media/plates.log 2>&1; $P room.py $O --cam=a,b --w=$W --h=$H --spp=96 >> media/plates.log 2>&1
$P room.py $O --sun=0:$((N*85/100+3)) --n=$N --w=$W --h=$H --spp=20 >> media/plates.log 2>&1; echo all-done >> media/plates.log
