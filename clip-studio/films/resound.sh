#!/bin/bash
# a finished clip with the licensed sound pack in: the picture is copied untouched, only the sound is new. resound.sh ID SOURCE.mp4 FPS → deliver/v9
S=/home/user/clip-studio; cd $S; KIT=clashi .venv/bin/python films/mix.py $1 out/films/clashi/$1.wav
O=deliver/v9/elya-$1-1080.mp4
ffmpeg -v error -y -i "$2" -i out/films/clashi/$1.wav -map 0:v -map 1:a -c:v copy -af volume=-1dB,lowpass=f=17500 -c:a aac -b:a 320k -shortest -movflags +faststart $O && KIT=clashi .venv/bin/python films/mgates.py $1 $O 1080 1920 $3 | sed "s/^/$1 /"
