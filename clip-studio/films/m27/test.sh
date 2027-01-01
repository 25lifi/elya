# a few pictures of a cut, two cuts at a time: [W=360 S=10] bash test.sh "A 3,91,105" "D 750,900"  → media/t-CUT
P=/home/user/clip-studio/.venv3d/bin/python; cd "$(dirname "$0")"; n=0
for j in "$@"; do c=${j% *}; l=${j#* }; rm -rf media/t-$c; $P room.py --cut $c --out media/t-$c --width ${W:-360} --samples ${S:-10} --list $l --threads 2 --prev --pre FAST > media/t-$c.log 2>&1 & n=$((n+1)); [ $((n%2)) = 0 ] && wait; done; wait
