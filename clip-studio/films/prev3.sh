# one film's preview at 720x1280, 30 fps: bash prev3.sh ID FRAMES WORKERS
id=$1; n=$2; w=$3; cd /home/user/clip-studio/films; d=../out/films/$id-prev; mkdir -p $d; i=0
while [ $i -lt $n ]; do j=$((i+16)); [ $j -gt $n ] && j=$n; echo $i:$j; i=$j; done | xargs -P $w -I{} nice -n 8 sh -c "node mrec3.cjs $id $d 720 30 --fast=1 --range={} > $d/log-\$(echo {} | tr : -) 2>&1"
echo "$id pictures: $(ls $d/*.ok | wc -l) of $n"; cd ..; .venv/bin/python films/mjoin2.py out/films/$id-prev out/films/$id-prev.mp4 30 out/films/$id.wav
