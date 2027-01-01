# record: bash take.sh fog 1 | case 1|2|3 | slam 1   (pictures already there are skipped)
P=/home/user/clip-studio/.venv3d/bin/python; cd "$(dirname "$0")"; declare -A R=([fog1]=1,384 [case1]=1,146 [case2]=145,254 [case3]=253,384 [slam1]=1,384)
for j in "$@"; do f=${j% *}; c=${j#* }; [ $f = case ] && d=plates-case || d=plates-$f; for try in 1 2 3; do $P open3.py --film $f --cut $c --out media/$d --width 720 --samples ${S:-12} --frames ${R[$f$c]},2 --threads 2 --prev --pre FAST && break; done >> media/take-$f$c.log 2>&1; done; echo DONE "$@"
