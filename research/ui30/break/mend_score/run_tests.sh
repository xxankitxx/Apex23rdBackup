#!/bin/bash
# Runs the page checks of the files of the group "score". Usage: run_tests.sh OUT name1.cjs name2.cjs ...
cd /d/ApexOptions
out=$1; shift
: > "$out"
for t in "$@"; do
  s=$(date +%s)
  node tests/$t > "$out.$t.log" 2>&1; rc=$?
  e=$(date +%s)
  echo "$t rc=$rc $((e-s))s | $(tail -n 1 "$out.$t.log" | cut -c1-120)" >> "$out"
done
echo DONE >> "$out"
