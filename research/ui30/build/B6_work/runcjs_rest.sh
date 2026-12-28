#!/bin/sh
# the page tests after ideas184_flows (the ones before it passed at 16:26); same order as runcjs.sh
cd /d/ApexOptions
ok=0; bad=0; go=0
for f in tests/*.cjs tests/js/*.js; do
  if [ $go = 0 ]; then [ "$f" = tests/ideas184_flows.cjs ] && go=1; continue; fi
  a=$(date +%s)
  if timeout 170 node "$f" > research/ui30/build/B6_work/cjs_last2.txt 2>&1; then ok=$((ok+1)); r=ok; else bad=$((bad+1)); r=FAIL; fi
  echo "$r $(( $(date +%s) - a ))s $f"
  if [ $r = FAIL ]; then tail -6 research/ui30/build/B6_work/cjs_last2.txt | cut -c1-300; fi
done
echo "ok $ok bad $bad"
