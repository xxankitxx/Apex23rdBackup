#!/bin/sh
# runs the node page checks that read the files of group "page" against a root (default: the copy). sh runtests.sh [ROOT] [names...]
R=${1:-D:/ApexOptions/research/ui30/break/mend_page/root}; shift 2>/dev/null
L=${@:-dashboard_169 doc194_call_order_25dec exit_rail_24dec ideas184_accounts ideas184_model ideas184_surfaces ideas186_accounts lab_day_25dec live187_panel mend_page_25dec page188_cost peer171 plain_reasons_24dec sold_receipt_25dec test174_ui trade_view_25dec ui188_glance panels_25dec doc194_missing_cases_25dec mend_25dec live_view_25dec live_card_25dec acceptance171 health_card_25dec mend_score_25dec mend_score2_25dec mend_page2_25dec}
ok=0; bad=""
for t in $L; do
  f=$R/tests/$t.cjs
  [ -f "$f" ] || { bad="$bad $t(missing)"; continue; }
  if (cd "$R" && node "tests/$t.cjs" > "D:/ApexOptions/research/ui30/break/mend_page/run/$t.log" 2>&1); then ok=$((ok+1)); else bad="$bad $t"; fi
done
echo "passed $ok; failed:$bad"
