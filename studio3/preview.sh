#!/usr/bin/env bash
# mix an episode without voice (music + SFX) and make the dashboard preview (720p, small). usage: ./preview.sh ep05 d02b tips
set -e; cd "$(dirname "$0")"; M=/home/user/elya/marketing/studio3
python3 mix.py $1 $M/elya-$2-$3-preview-no-voice.mp4
ffmpeg -v error -y -i $M/elya-$2-$3-preview-no-voice.mp4 -vf scale=720:1280 -r 30 -c:v libx264 -preset medium -crf 25 -c:a aac -b:a 128k -movflags +faststart $M/preview/$2-$1-preview.mp4
ls -la $M/elya-$2-$3-preview-no-voice.mp4 $M/preview/$2-$1-preview.mp4
