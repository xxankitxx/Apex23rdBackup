#!/bin/sh
# one test file at a time, own port, 4 minute cap each
cd /d/ApexOptions
export APEX_PORT=9481
out=research/audit213/engine/tests_out.txt
: > $out
for f in "$@"; do
  s=$(date +%s)
  echo "=== $f  start $(date +%H:%M:%S)" >> $out
  timeout 240 py -3.13 -m pytest "$f" -q -x -p no:cacheprovider 2>&1 | tail -15 >> $out
  echo "=== $f  exit ${PIPESTATUS:-?}  secs $(( $(date +%s) - s ))" >> $out
done
echo "ALL DONE $(date +%H:%M:%S)" >> $out
