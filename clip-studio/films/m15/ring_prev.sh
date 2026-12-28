# the preview's ring pictures (30 fps): the opening sharp and upright, the pull-back larger, then the page size, then the phone
P=/home/user/clip-studio/.venv3d/bin/python; O=/tmp/claude-0/s/073791235049/scratchpad/m15; cd "$(dirname "$0")"
r(){ d=$1; shift; nice -n 5 $P ring.py $O/$d --fps=30 "$@" 2>&1 | grep -E "made|Error|error" ; }
r p-main --range=82:376 --w=800 --h=500 --spp=22
r p-top --range=0:57 --w=2048 --h=1280 --crop=.3242,.6758,0,1 --spp=26
r p-mid --range=52:85 --w=1360 --h=850 --spp=22
r p-phone --range=312:462 --phone --w=300 --h=650 --spp=22
echo all-done
