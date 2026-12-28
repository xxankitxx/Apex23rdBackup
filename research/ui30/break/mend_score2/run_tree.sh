#!/bin/bash
# The same checks on the copy (tree/): a change is tried there first, the real page is written only when they pass.
cd /d/ApexOptions/research/ui30/break/mend_score2/tree
out=../$1; shift
: > "$out"
for t in "$@"; do
  node tests/$t > "$out.$t.log" 2>&1; rc=$?
  echo "$t rc=$rc | $(tail -n 1 "$out.$t.log" | cut -c1-110)" >> "$out"
done
echo DONE >> "$out"
