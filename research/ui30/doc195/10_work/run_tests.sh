# The project's own page tests on a throwaway copy of the tree with the two corrected files in it.
#   bash run_tests.sh <folder with the two files | present> <on|off> [names]   One at a time; the copy is removed at the end.
cd "$(dirname "$0")"; W=$1; SW=$2; shift 2; export PYTHONDONTWRITEBYTECODE=1 APEX_PORT=8910; R=../../../..
rm -rf mirror; mkdir -p mirror/apex/static mirror/apex/rules mirror/tests
cp -p $R/apex/static/*.js $R/apex/static/*.html $R/apex/static/*.css mirror/apex/static/ 2>/dev/null; cp -p $R/apex/*.cjs mirror/apex/; cp -p $R/tests/*.cjs mirror/tests/
cp -p $R/apex/rules/nifty50_20261125.csv mirror/apex/rules/
echo "import runpy; runpy.run_path('D:/ApexOptions/tests/test_ideas184_avwap_producer.py',run_name='__main__')" > mirror/tests/test_ideas184_avwap_producer.py
[ "$W" = present ] || cp $W/insight-levels.js $W/insight-model.js mirror/apex/static/
[ "$SW" = on ] && sed -i 's/LEVEL_HISTORY_REPAIR: false,/LEVEL_HISTORY_REPAIR: true, /' mirror/apex/static/insight-model.js
# most level tests load insight-levels.js alone, without the switches: with "on" the copy brings the switch itself
[ "$SW" = on ] && sed -i '1i window.ApexSwitches??={LEVEL_HISTORY_REPAIR:true};' mirror/apex/static/insight-levels.js
for f in ${@:-levels_oi_25dec ideas182_levels ideas184_levels ideas186_levels ideas182_model ideas184_model ideas186_model ideas182_avwap evidence194_25dec live187_panel challenge171}; do
  (cd mirror; timeout ${LIMIT:-55} node tests/$f.cjs >../out_$f.txt 2>&1); c=$?; echo "$f exit $c ok $(grep -c '^ok' out_$f.txt) fail $(grep -c '^FAIL\|AssertionError' out_$f.txt)"
done
rm -rf mirror
