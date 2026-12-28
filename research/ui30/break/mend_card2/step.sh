#!/bin/bash
# One item: copy = the real files + this item; its tests; install the changed files; the tests on the real tree. Usage: step.sh N
H=/d/ApexOptions/research/ui30/break/mend_card2; i=$1
bash $H/rebuild.sh tests $i page $i > /dev/null || { echo "item $i: did not apply"; exit 1; }
bash $H/runtests.sh > $H/logs/step_$i.copy.txt 2>&1 || { echo "item $i: tests fail on the copy"; cat $H/logs/step_$i.copy.txt | cut -c1-300; exit 1; }
ch=""; for f in apex/static/live-card.js apex/static/live-card.css apex/static/score-trail.js apex/static/score-trail.css tests/live_card_25dec.cjs tests/mend_25dec.cjs; do cmp -s $H/copy/$f /d/ApexOptions/$f || ch="$ch $f"; done
[ -z "$ch" ] && { echo "item $i: nothing to install"; exit 1; }
py -3.13 $H/install.py $ch || { echo "item $i: not installed"; exit 1; }
bash $H/runtests.sh /d/ApexOptions > $H/logs/step_$i.real.txt 2>&1; rc=$?
echo "item $i installed at $(date +%H:%M):$ch"; cat $H/logs/step_$i.real.txt | cut -c1-120; exit $rc
