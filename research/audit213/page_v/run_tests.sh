#!/bin/sh
# Verifier page_v: the page test files that load the four files a proposed fix would change, run one by one on MY copy (tree/).
# tree/ was removed after the run. Remake it first: tree/apex/static (copy of apex/static), tree/apex/session_evidence.cjs,
# tree/apex/rules/nifty50_20261125.csv, tree/research/ui30/build/view_example.json, tree/tests (tests/*.cjs *.js *.json, fixtures).
# Usage: sh run_tests.sh base | fixed   (run proof/apply_fixes.cjs between the two)
cd "D:/ApexOptions/research/audit213/page_v/tree/tests" || exit 1
export APEX_PORT=8947
for t in levels_oi_25dec evidence194_25dec live187_panel observer_24dec stocks_queue_25dec grades201 doc194_missing_cases_25dec dashboard_169 doc194_call_order_25dec ideas184_surfaces panels_25dec ui188_glance acceptance171 early_reply_25dec ideas182_panels ideas184_model live_view_25dec mend_score2_25dec peer171 ideas184_accounts ideas186_accounts mend_page2_25dec mend_25dec avwap_lights_25dec exit_rail_24dec lab_day_25dec mend_page_25dec page188_cost plain_reasons_24dec sold_receipt_25dec test174_ui trade_view_25dec; do
  timeout 100 node "$t.cjs" > "../../run_$1_$t.log" 2>&1; echo "$t $?"
done
