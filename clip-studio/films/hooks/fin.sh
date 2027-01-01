# words + lens + finish + sound: bash fin.sh fog|case|slam → media/NAME.mp4 (720 × 1280, 30 a second)
cd "$(dirname "$0")"; k=$1; V=/home/user/clip-studio/.venv/bin/python; n=$(ls media/plates-$k | grep -c '^f[0-9]*\.png$'); [ "$n" = 192 ] || { echo "$k: only $n of 192 pictures"; exit 1; }
(cd $k && node ../../m17/over.cjs ../media/w720-$k 720 30 192 --film=. --tall=648) & [ $k = fog ] && P=media/plates-fog || { $V extra.py $k media/plates-$k media/lens-$k; P=media/lens-$k; }; wait
GAIN=${G:-1.5} $V ../m17/finish.py $P media/w720-$k media/$k.mp4 30 192 /home/user/clip-studio/out/films/clashi/hk-$k.wav
