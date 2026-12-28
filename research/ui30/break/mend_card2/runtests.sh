#!/bin/bash
# The tests that read the card's files, against a tree (default: my copy). Usage: runtests.sh [root]
ROOT=${1:-/d/ApexOptions/research/ui30/break/mend_card2/copy}
cd "$ROOT" || exit 2
bad=0
for t in live_card_25dec mend_25dec mend_page_25dec even_price_195 giveback_195 health_card_25dec dashboard_169 doc194_missing_cases_25dec; do
  out=$(node tests/$t.cjs 2>&1); rc=$?
  echo "$t rc=$rc :: $(echo "$out" | tail -1 | cut -c1-200)"
  if [ $rc -ne 0 ]; then bad=1; echo "$out" | grep -i "fail\|error" | head -8 | cut -c1-600; fi
done
out=$(APEX_PORT=8871 py -3.13 -B -m pytest tests/test_live_card_25dec.py -q -p no:cacheprovider 2>&1); rc=$?
echo "pytest test_live_card_25dec rc=$rc :: $(echo "$out" | tail -1 | cut -c1-200)"; [ $rc -ne 0 ] && { bad=1; echo "$out" | tail -15 | cut -c1-400; }
exit $bad
