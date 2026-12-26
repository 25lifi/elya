# preview of a 3D-in-the-page film: bash look3.sh ID FRAMES RECORDER
id=$1; n=$2; rec=$3; cd /home/user/clip-studio/films; d=../out/films/$id-look; mkdir -p $d; i=0
while [ $i -lt $n ]; do j=$((i+21)); [ $j -gt $n ] && j=$n; echo $i:$j; i=$j; done | xargs -P 2 -I{} nice -n 6 sh -c "node $rec $id $d 720 30 --range={} > $d/log-\$(echo {} | tr : -) 2>&1"
echo "$id pictures: $(ls $d/*.ok | wc -l) of $n"; cd ..; .venv/bin/python films/mjoin2.py out/films/$id-look out/films/$id-look.mp4 30 out/films/$id.wav && .venv/bin/python films/mgates.py $id out/films/$id-look.mp4 720 1280 30
