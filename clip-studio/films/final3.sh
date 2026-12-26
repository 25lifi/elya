# one film's final at 1080x1920, 60 fps: bash final3.sh ID FRAMES RECORDER WORKERS
id=$1; n=$2; rec=$3; w=$4; cd /home/user/clip-studio/films; d=../out/films/$id-final; mkdir -p $d; i=0
while [ $i -lt $n ]; do j=$((i+24)); [ $j -gt $n ] && j=$n; echo $i:$j; i=$j; done | xargs -P $w -I{} nice -n 8 sh -c "node $rec $id $d 1080 60 --range={} > $d/log-\$(echo {} | tr : -) 2>&1"
echo "$id pictures: $(ls $d/*.ok | wc -l) of $n"; cd ..; .venv/bin/python films/mjoin2.py out/films/$id-final out/films/$id-final.mp4 60 out/films/$id.wav && .venv/bin/python films/mgates.py $id out/films/$id-final.mp4
