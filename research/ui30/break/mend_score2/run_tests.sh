#!/bin/bash
# Runs page checks of the group "score" on the real tree. Usage: run_tests.sh OUT name1.cjs name2.cjs ...
cd /d/ApexOptions
out=/d/ApexOptions/research/ui30/break/mend_score2/logs/$1; shift
: > "$out"
for t in "$@"; do
  node tests/$t > "$out.$t.log" 2>&1; rc=$?
  echo "$t rc=$rc | $(tail -n 1 "$out.$t.log" | cut -c1-120)" >> "$out"
done
echo DONE >> "$out"
