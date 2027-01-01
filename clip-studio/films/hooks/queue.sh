# when one recording ends, the next scene takes its place (two at a time)
cd "$(dirname "$0")"; w() { while pgrep -f "take.sh $1" > /dev/null; do sleep 15; done; }
(w fog; bash take.sh "case 1" "case 2" "case 3") & (w slam; bash take.sh "case 3" "case 2" "case 1") & wait; echo ALL DONE
