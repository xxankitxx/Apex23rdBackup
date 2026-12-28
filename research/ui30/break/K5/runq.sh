#!/bin/sh
# runs my job files one after the other; waits until my two ports are free
cd /d/ApexOptions/research/ui30/break/K5 || exit 1
for a in "$@"; do f=${a%%:*}; par=${a#*:}; [ "$par" = "$a" ] && par=3; base=$(basename "$f" .json)
  for i in $(seq 1 200); do if netstat -ano -p tcp | grep LISTENING | grep -qE "127.0.0.1:(8865|9865) "; then sleep 3; else break; fi; done
  node drive.mjs "$f" --par "$par" > "logs/$base.out" 2>&1; echo "$(date +%H:%M:%S) $base ended $?" >> logs/queue.log
done
