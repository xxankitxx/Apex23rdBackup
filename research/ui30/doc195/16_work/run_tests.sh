#!/bin/bash
# Builds a small copy of the page and its tests in mirror/, applies the named patches, runs the project's own page tests there, one at a time, and removes the copy.
# run_tests.sh "<patch files or nothing>" test1 test2 ...
cd "D:/ApexOptions/research/ui30/doc195/16_work" || exit 1; P=$1; shift; S=D:/ApexOptions
rm -rf mirror; mkdir -p mirror/apex/static mirror/tests mirror/research/ui30/build
cp $S/apex/static/*.js $S/apex/static/*.css $S/apex/static/*.html mirror/apex/static/; cp $S/tests/*.cjs $S/tests/live_card_25dec_states.js $S/tests/test_ideas184_avwap_producer.py mirror/tests/
cp $S/apex/*.cjs $S/apex/__init__.py $S/apex/config.py $S/apex/book_names.py $S/apex/option_swings.py mirror/apex/ 2>/dev/null; cp $S/research/ui30/build/view_example.json mirror/research/ui30/build/
cd mirror; for p in $P; do patch -s -p1 --binary < ../$p || { echo "$p does not apply"; exit 1; }; done
export APEX_PORT=8916 PYTHONDONTWRITEBYTECODE=1; good=0; all=0; ok=0
for t in "$@"; do out=$(timeout 100 node tests/$t.cjs 2>&1); c=$?; all=$((all+1)); [ $c = 0 ] && good=$((good+1)) || { echo "$t exit $c"; echo "$out" | grep -i '^ *fail\|^not ok\|Error:' | cut -c1-260 | head -4; }; ok=$((ok+$(echo "$out" | grep -c -i '^ *ok\b'))); done
echo "patches [$P]: $good of $all test files pass, $ok named checks"; cd ..; rm -rf mirror
