# waits for the running recording to end, then records the pictures that are missing
cd "$(dirname "$0")"; q=0; while [ $q -lt 4 ]; do pgrep -f "room.py --cut" > /dev/null && q=0 || q=$((q+1)); sleep 8; done; rm -f media/plates/*.lock media/plates/*.part.png; for c in A B C D; do bash take.sh $c; done; echo "ALL RECORDED $(ls media/plates | grep -c '^f[0-9]*\.png$')"
