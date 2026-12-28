#!/bin/sh
# waits for the line "$1 ended" in logs/queue.log, then runs file:par[:static] one after the other
cd /d/ApexOptions/research/ui30/break/K5 || exit 1
after=$1; shift
while ! grep -q "$after ended" logs/queue.log 2>/dev/null; do sleep 3; done
for a in "$@"; do f=$(echo "$a" | cut -d: -f1); par=$(echo "$a" | cut -d: -f2); st=$(echo "$a" | cut -d: -f3); base=$(basename "$f" .json)
  for i in $(seq 1 200); do if netstat -ano -p tcp | grep LISTENING | grep -qE "127.0.0.1:(8865|9865) "; then sleep 3; else break; fi; done
  if [ -n "$st" ]; then node drive.mjs "$f" --par "$par" --static "$st" > "logs/$base.out" 2>&1; else node drive.mjs "$f" --par "$par" > "logs/$base.out" 2>&1; fi
  echo "$(date +%H:%M:%S) $base ended $?" >> logs/queue.log
done
