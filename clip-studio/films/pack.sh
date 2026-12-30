#!/bin/bash
# a recorded preview → two finished files, both checked: pack.sh ID FRAMES   (FRAMES at 30 a second; pictures in ID/media/prev, words in ID/media/words and words1080, sound in out/films/ID.wav)
S=/home/user/clip-studio; F=$(cd "$(dirname "$0")" && pwd); D=$S/deliver/v8; id=$1; n=$2; P=$S/.venv/bin/python; W=$S/out/films/$id.wav; cd "$F/$id"
[ "$(ls media/words1080/*.png 2>/dev/null | wc -l)" -ge $n ] || node ../m17/over.cjs media/words1080 1080 30 $n --film=../$id
$P ../m17/finish.py media/prev media/words $D/elya-$id-preview-720.mp4 30 $n $W || exit 1
$P ../m17/finish.py media/prev media/words1080 $D/elya-$id-1080-30fps.mp4 30 $n $W --up 1080 || exit 1
cd $S; echo "== 720"; $P films/mgates.py $id $D/elya-$id-preview-720.mp4 720 1280 30; echo "== 1080"; $P films/mgates.py $id $D/elya-$id-1080-30fps.mp4 1080 1920 30; ls -la $D/elya-$id-*; echo PACKED
