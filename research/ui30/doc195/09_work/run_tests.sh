# The project's own page tests that load the level module, the model or the observer, plus test_b_row, on a throwaway copy of the tree.
#   bash run_tests.sh after     (or: before = the present files). One at a time; the copy is removed at the end.
cd "$(dirname "$0")"; W=${1:-after}; export PYTHONDONTWRITEBYTECODE=1 APEX_PORT=8909; R=../../../..
rm -rf mirror; mkdir -p mirror/apex/static mirror/apex/rules mirror/tests
cp -p $R/apex/static/*.js $R/apex/static/*.html $R/apex/static/*.css mirror/apex/static/ 2>/dev/null; cp -p $R/apex/*.cjs mirror/apex/; cp -p $R/tests/*.cjs test_b_row.cjs mirror/tests/
cp -p $R/apex/rules/nifty50_20261125.csv mirror/apex/rules/
echo "import runpy; runpy.run_path('D:/ApexOptions/tests/test_ideas184_avwap_producer.py',run_name='__main__')" > mirror/tests/test_ideas184_avwap_producer.py
cp $W/insight-levels.js $W/insight-model.js mirror/apex/static/; cp $W/session_evidence.cjs mirror/apex/
for f in ideas182_levels ideas184_levels ideas186_levels levels_oi_25dec avwap_lights_25dec ideas182_avwap ideas182_queue ideas184_model ideas186_model ideas184_pipeline doc194_call_order_25dec call_ages_25dec challenge171 observer187 observer_24dec ipc171 peer171 live187_panel exact_contract_25dec dashboard_169 ideas184_stocks evidence194_25dec test_b_row; do
  (cd mirror; timeout 55 node tests/$f.cjs >/dev/null 2>&1); echo "$f exit $?"
done
rm -rf mirror
