#!/bin/bash
# mirror.sh make NAME "patches"  : a fresh copy of the PRESENT page, observer and page tests, with the named patches on it (in the scratchpad)
# mirror.sh run NAME "tests"     : those page tests there, one at a time, with the seconds each took
SP="C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/ag27"; S=D:/ApexOptions; W=$S/research/ui30/doc195; M="$SP/m_$2"
export APEX_PORT=8927 PYTHONDONTWRITEBYTECODE=1
if [ "$1" = make ]; then
  rm -rf "$M"; mkdir -p "$M/apex/static" "$M/apex/rules" "$M/tests" "$M/research/ui30/build"
  cp -p $S/apex/static/*.js $S/apex/static/*.css $S/apex/static/*.html "$M/apex/static/"; cp -p $S/apex/*.cjs $S/apex/__init__.py $S/apex/config.py $S/apex/book_names.py $S/apex/option_swings.py "$M/apex/"
  cp -p $S/apex/rules/nifty50_20261125.csv "$M/apex/rules/"; mkdir -p "$M/apex/forecast_lab"; cp -p $S/apex/forecast_lab/live.py $S/apex/forecast_lab/core.py "$M/apex/forecast_lab/"; cp -p $S/tests/*.cjs $S/tests/live_card_25dec_states.js $S/tests/test_ideas184_avwap_producer.py $S/tests/*.json "$M/tests/"; mkdir -p "$M/tests/fixtures" "$M/data/paper"; cp -rp $S/tests/fixtures/voice "$M/tests/fixtures/"; cp -p $S/data/paper/trades_2026-12-2?.csv "$M/data/paper/"; cp -p $S/research/ui30/build/view_example.json "$M/research/ui30/build/"
  cd "$M"; for p in $3; do patch -p1 --binary --no-backup-if-mismatch < $W/$p > patch.log 2>&1; c=$?; echo "$p exit $c $(grep -c '^Hunk.*succeeded' patch.log) moved, $(grep -c FAILED patch.log) failed"; grep -i "fail\|fuzz" patch.log | head -5; [ $c = 0 ] || exit 1; done; rm -f patch.log
else
  cd "$M"; for t in $3; do s=$(date +%s%N); timeout ${4:-55} node tests/$t.cjs > "$SP/out_$2_$t.txt" 2>&1; c=$?; e=$(( ($(date +%s%N)-s)/1000000 )); echo "$2 $t exit $c ${e} ms"; [ $c = 0 ] || grep -i '^ *fail\|^not ok\|Error:\|AssertionError' "$SP/out_$2_$t.txt" | cut -c1-240 | head -3; done
fi
