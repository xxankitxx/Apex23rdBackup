#!/bin/bash
# Puts my seven files of the REAL tree (as installed so far) into copy/, then applies the items given. Usage: rebuild.sh [tests N | page N]...
H=/d/ApexOptions/research/ui30/break/mend_card2
for f in apex/static/live-card.js apex/static/live-card.css apex/static/score-trail.js apex/static/score-trail.css tests/live_card_25dec.cjs tests/mend_25dec.cjs tests/test_live_card_25dec.py; do cp /d/ApexOptions/$f $H/copy/$f || exit 2; done
while [ $# -gt 1 ]; do py -3.13 $H/edits.py $H/copy $1 $2 || exit 3; shift 2; done
