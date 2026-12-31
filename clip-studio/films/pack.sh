#!/bin/bash
# a recorded take → two finished files, both checked: pack.sh ID FRAMES   (FRAMES at 30 a second; pictures in ID/media/prev, words in ID/media/words and words1080, sound in out/films/ID.wav)
# pictures 720 wide: the preview is made from them as they are, the big one is enlarged. Wider pictures: the big one is made first (enlarged if it must be) and the preview is that one made small
S=/home/user/clip-studio; F=$(cd "$(dirname "$0")" && pwd); D=$S/deliver/v8; id=$1; n=$2; P=$S/.venv/bin/python; W=$S/out/films/$id.wav; cd "$F/$id"; w=$(ffprobe -v error -show_entries stream=width -of csv=p=0 media/prev/f00001.png)
[ "$(ls media/words1080/*.png 2>/dev/null | wc -l)" -ge $n ] || node ../m17/over.cjs media/words1080 1080 30 $n --film=../$id
$P ../m17/finish.py media/prev media/words1080 $D/elya-$id-1080-30fps.mp4 30 $n $W --up 1080 || exit 1
if [ "$w" -gt 720 ]; then ffmpeg -v error -y -i $D/elya-$id-1080-30fps.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -b:v 7M -maxrate 8M -bufsize 12M -c:a copy -movflags +faststart $D/elya-$id-preview-720.mp4 || exit 1
else [ "$(ls media/words/*.png 2>/dev/null | wc -l)" -ge $n ] || node ../m17/over.cjs media/words 720 30 $n --film=../$id; $P ../m17/finish.py media/prev media/words $D/elya-$id-preview-720.mp4 30 $n $W || exit 1; fi
cd $S; echo "== 720"; $P films/mgates.py $id $D/elya-$id-preview-720.mp4 720 1280 30; echo "== 1080"; $P films/mgates.py $id $D/elya-$id-1080-30fps.mp4 1080 1920 30; ls -la $D/elya-$id-*; echo PACKED
