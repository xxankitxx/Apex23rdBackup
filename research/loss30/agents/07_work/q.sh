# q.sh name script args : retries while the queue is full
n=$1; shift; while :; do py -3.13 -B D:/ApexOptions/research/loss30/run.py "$@" > $n.out 2>&1; grep -q "no place in" $n.out || break; done
