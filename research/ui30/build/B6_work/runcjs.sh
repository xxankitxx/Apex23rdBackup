#!/bin/sh
# every page test, one after another; prints seconds, the failures and a count
cd /d/ApexOptions
ok=0; bad=0
for f in tests/*.cjs tests/js/*.js; do
  a=$(date +%s)
  if timeout 170 node "$f" > research/ui30/build/B6_work/cjs_last.txt 2>&1; then ok=$((ok+1)); r=ok; else bad=$((bad+1)); r=FAIL; fi
  echo "$r $(( $(date +%s) - a ))s $f"
  if [ $r = FAIL ]; then tail -6 research/ui30/build/B6_work/cjs_last.txt | cut -c1-300; fi
done
echo "ok $ok bad $bad"
