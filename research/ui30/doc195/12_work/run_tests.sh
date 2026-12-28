# The project's own page tests that load one of the four changed files, and my three, on a throwaway copy of the tree.
#   bash run_tests.sh before | after | after_a      One at a time; the copy is removed at the end.
cd "$(dirname "$0")"; W=${1:-after}; export PYTHONDONTWRITEBYTECODE=1 APEX_PORT=8912; R=../../../..; M=mirror_$W
rm -rf $M; mkdir -p $M/apex/static $M/apex/rules $M/tests $M/research/ui30/build
cp -p $R/apex/static/*.js $R/apex/static/*.html $R/apex/static/*.css $M/apex/static/; cp -p $R/apex/*.cjs $M/apex/; cp -p $R/tests/*.cjs $R/tests/*.js $R/tests/*.json $M/tests/ 2>/dev/null; cp -rp $R/tests/fixtures $R/tests/js $M/tests/ 2>/dev/null
cp -p $R/research/ui30/build/view_example.json $R/research/ui30/build/trade_example.json $M/research/ui30/build/; cp -p $R/apex/rules/nifty50_20261125.csv $M/apex/rules/
echo "import runpy; runpy.run_path('D:/ApexOptions/tests/test_ideas184_avwap_producer.py',run_name='__main__')" > $M/tests/test_ideas184_avwap_producer.py
cp $W/apex/static/*.js $M/apex/static/; [ "$W" = before ] || cp tests/*.cjs $M/tests/
for f in ${ONLY:-$(cd $M/tests; grep -lE "insight-levels|insight-model|insights\.js|live-card|dashboard_169|live187_panel|held_pair_195" *.cjs | sed 's/.cjs$//')}; do
  (cd $M; timeout 150 node tests/$f.cjs >out.txt 2>&1); c=$?; echo "$f exit $c $([ $c = 0 ] || grep -m1 -iE 'fail|error' $M/out.txt | cut -c1-160)"
done
rm -rf $M
