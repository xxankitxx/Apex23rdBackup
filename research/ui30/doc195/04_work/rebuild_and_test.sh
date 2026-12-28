#!/bin/sh
# Takes the page files as they are now, makes the four patches again on copies, and runs the new test and the existing page tests there.
R=D:/ApexOptions; W=$R/research/ui30/doc195/04_work; P=$W/patched
for f in $R/apex/static/*.js $R/apex/static/*.css $R/apex/static/*.html; do cp -p "$f" "$P/apex/static/"; done
for t in health_card_25dec.cjs trade_view_25dec.cjs live_card_25dec.cjs live_card_25dec_states.js exit_rail_24dec.cjs panels_25dec.cjs sold_receipt_25dec.cjs sale_line_25dec.cjs ideas184_accounts.cjs ideas184_surfaces.cjs ui188_glance.cjs plain_reasons_24dec.cjs test174_ui.cjs ideas186_accounts.cjs dashboard_169.cjs; do cp -p $R/tests/$t $P/tests/; done
mkdir -p $P/data/paper $P/tests/fixtures; cp -p $R/data/paper/trades_2026-12-23.csv $R/data/paper/trades_2026-12-24.csv $P/data/paper/; cp -rp $R/tests/fixtures/voice $P/tests/fixtures/
for t in ideas182_queue.cjs ideas184_research.cjs; do cp -p $R/tests/$t $P/tests/; done
cd $W && py -3.13 s10_patch.py || exit 1
py -3.13 check_patches.py
for t in giveback_195 health_card_25dec trade_view_25dec live_card_25dec exit_rail_24dec panels_25dec sold_receipt_25dec sale_line_25dec ideas184_accounts ideas184_surfaces ui188_glance plain_reasons_24dec test174_ui ideas186_accounts dashboard_169; do
  out=$(cd $P && timeout 50 node tests/$t.cjs 2>&1); echo "$t exit $? | $(echo "$out" | grep -v '^$' | tail -1 | cut -c1-110)"; done
# deletes nothing: the copies under patched/ stay (small)
