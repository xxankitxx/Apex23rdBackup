# go.sh script arg...  one run per arg, retry when the queue is full
s=$1; shift
for a in "$@"; do for t in 1 2 3 4 5; do o=$(py -3.13 -B research/loss30/run.py research/loss30/agents/19_work/$s $a 2>&1); echo "$o"; echo "$o" | grep -q "no place" || break; done; done
