#!/bin/bash
# copy2 = the real tree's files as installed so far + the items given (tests and page). Usage: rebuild2.sh 2 3 4 ...
H=/d/ApexOptions/research/ui30/break/mend_card2
rm -rf $H/copy2 && mkdir -p $H/copy2/apex $H/copy2/tests && cp -r $H/copy/apex/static $H/copy2/apex/static && cp $H/copy/apex/session_evidence.cjs $H/copy2/apex/ && cp -r $H/copy/apex/rules $H/copy2/apex/rules && cp $H/copy/tests/* $H/copy2/tests/ 2>/dev/null
for f in apex/static/live-card.js apex/static/live-card.css apex/static/score-trail.js apex/static/score-trail.css tests/live_card_25dec.cjs tests/mend_25dec.cjs tests/test_live_card_25dec.py; do cp /d/ApexOptions/$f $H/copy2/$f || exit 2; done
for i in "$@"; do py -3.13 $H/edits.py $H/copy2 tests $i >/dev/null || { echo "tests $i did not apply"; exit 3; }; py -3.13 $H/edits.py $H/copy2 page $i >/dev/null || { echo "page $i did not apply"; exit 3; }; done
echo "copy2 = real + items $*"
