# one film's final at 1080x1920, 60 fps, on a small disk: bash final4.sh ID FRAMES RECORDER WORKERS [OUTDIR]
# two seconds at a time: record, join, let the pictures go. A part that needs another take: delete its part-*.mp4 and its .ok files, run again.
id=$1; n=$2; rec=$3; w=$4; cd /home/user/clip-studio/films; d=${5:-../out/films/$id-final}; mkdir -p $d; P=../.venv/bin/python; a=0; : > $d/parts.txt
while [ $a -lt $n ]; do b=$((a+120)); [ $b -gt $n ] && b=$n; k=$d/part-$(printf %05d $a).mp4
  if [ ! -s $k ]; then i=$a; while [ $i -lt $b ]; do j=$((i+20)); [ $j -gt $b ] && j=$b; echo $i:$j; i=$j; done | xargs -P $w -I{} nice -n 8 sh -c "node $rec $id $d 1080 60 --range={} > $d/log-\$(echo {} | tr : -) 2>&1"
    m=0; for q in $(seq -f %05g $a $((b-1))); do [ -e $d/f$q.ok ] || m=$((m+1)); done; [ $m -gt 0 ] && { echo "$id part $a: $m pictures missing"; exit 1; }
    $P mjoin2.py $d $d/tmp.mp4 60 --part $a:$b || exit 1; mv $d/tmp.mp4 $k; for q in $(seq -f %05g $a $((b-1))); do rm -f $d/f$q-*.jpg; done; fi
  echo "file '$(basename $k)'" >> $d/parts.txt; a=$b; done
ffmpeg -v error -y -f concat -safe 0 -i $d/parts.txt -i ../out/films/$id.wav -map 0:v -map 1:a -c:v copy -af "volume=-1dB,lowpass=f=17500" -c:a aac -b:a 320k -shortest -movflags +faststart $d.mp4 && echo "$d.mp4 joined"
[ -z "$5" ] && cd .. && .venv/bin/python films/mgates.py $id out/films/$id-final.mp4
