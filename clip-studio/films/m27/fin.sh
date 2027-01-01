# pictures + words + sound → media/prev.mp4 (720 x 1280, 30 a second): bash fin.sh [how many pictures]
cd "$(dirname "$0")"; n=${1:-540}; V=/home/user/clip-studio/.venv/bin/python; node ../m17/over.cjs media/w720 720 30 $n --film=. --tall=660 | tail -1; GAIN=1.5 $V ../m17/finish.py media/plates media/w720 media/prev.mp4 30 $n /home/user/clip-studio/out/films/clashi/m27.wav
