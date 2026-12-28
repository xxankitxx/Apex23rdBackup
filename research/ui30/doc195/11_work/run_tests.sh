#!/bin/bash
# A small copy of the page and its tests in mirror/, the named patches put in, the project's own page tests run there one at a time.
# run_tests.sh <label> "<patch files, or nothing>" test1 test2 ...
cd "D:/ApexOptions/research/ui30/doc195/11_work" || exit 1; L=$1; P=$2; shift 2; S=D:/ApexOptions
rm -rf mirror; mkdir -p mirror/apex/static mirror/tests mirror/research/ui30/build mirror/research/live23dec/pre testlog
cp $S/apex/static/*.js $S/apex/static/*.css $S/apex/static/*.html mirror/apex/static/; cp $S/tests/*.cjs $S/tests/live_card_25dec_states.js $S/tests/test_ideas184_avwap_producer.py mirror/tests/; cp fix/tests/*.cjs mirror/tests/
cp $S/apex/*.cjs $S/apex/__init__.py $S/apex/config.py $S/apex/book_names.py $S/apex/option_swings.py mirror/apex/; cp $S/research/ui30/build/view_example.json mirror/research/ui30/build/; cp $S/research/live23dec/pre/apex_session_evidence.cjs mirror/research/live23dec/pre/ 2>/dev/null
cp -r $S/apex/rules mirror/apex/ 2>/dev/null
cd mirror; for p in $P; do patch -s -p1 --binary < ../$p || { echo "$p does not apply"; exit 1; }; done
export APEX_PORT=8911 PYTHONDONTWRITEBYTECODE=1; good=0; all=0
for t in "$@"; do timeout 100 node tests/$t.cjs > ../testlog/$L.$t.txt 2>&1; c=$?; all=$((all+1)); [ $c = 0 ] && good=$((good+1)) || { echo "$L $t exit $c"; grep -i '^ *fail\|^not ok\|Error:' ../testlog/$L.$t.txt | cut -c1-260 | head -3; }; done
echo "$L ($P): $good of $all test files pass, $(cat ../testlog/$L.*.txt | grep -c -i '^ *\(ok\|pass\)\b') named checks"; cd ..; rm -rf mirror
