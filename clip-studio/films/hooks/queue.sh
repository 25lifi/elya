# two at a time: the three shots of the second scene beside the third scene, then the first one
cd "$(dirname "$0")"; (bash take.sh "case 1" "case 2" "case 3") & (while pgrep -f "take.sh slam" > /dev/null; do sleep 10; done; while [ ! -e media/fog.ok ]; do sleep 10; done; bash take.sh "fog 1") & wait; echo ALL DONE
