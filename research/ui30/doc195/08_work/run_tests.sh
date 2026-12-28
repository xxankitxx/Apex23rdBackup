#!/bin/bash
# Builds a small copy of the page and its tests in mirror/, applies the named patches and runs the project's own page tests there, one at a time.
# run_tests.sh <label> "<patch files or nothing>" test1 test2 ...      Example: run_tests.sh both "08_card.patch 08_word.patch" levels_oi_25dec
cd "D:/ApexOptions/research/ui30/doc195/08_work" || exit 1; L=$1; P=$2; shift 2; S=D:/ApexOptions
rm -rf mirror; mkdir -p mirror/apex/static mirror/tests mirror/research/ui30/build testlog
cp $S/apex/static/*.js $S/apex/static/*.css $S/apex/static/*.html mirror/apex/static/; cp $S/tests/*.cjs $S/tests/live_card_25dec_states.js $S/tests/test_ideas184_avwap_producer.py mirror/tests/
cp $S/apex/*.cjs $S/apex/__init__.py $S/apex/config.py $S/apex/book_names.py $S/apex/option_swings.py mirror/apex/; cp $S/research/ui30/build/view_example.json mirror/research/ui30/build/
cd mirror; for p in $P; do patch -s -p1 --binary < ../$p || { echo "$p does not apply"; exit 1; }; done
export APEX_PORT=8908 PYTHONDONTWRITEBYTECODE=1; good=0; all=0
for t in "$@"; do timeout 100 node tests/$t.cjs > ../testlog/$L.$t.txt 2>&1; c=$?; all=$((all+1)); [ $c = 0 ] && good=$((good+1)) || { echo "$L $t exit $c"; grep -i '^ *fail\|^not ok\|Error:' ../testlog/$L.$t.txt | cut -c1-260 | head -3; }; done
echo "$L ($P): $good of $all test files pass, $(cat ../testlog/$L.*.txt | grep -c -i '^ *ok\b') named checks"; cd ..; rm -rf mirror
