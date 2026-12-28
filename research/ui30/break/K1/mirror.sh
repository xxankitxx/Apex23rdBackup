#!/bin/sh
# Runs the page's own JavaScript tests on two copies: the page as it is (m0) and with the proposed fixes (m1). Reads only.
R=D:/ApexOptions; W=$R/research/ui30/break/K1/work
for m in m0 m1; do rm -rf $W/$m; mkdir -p $W/$m/apex $W/$m/tests $W/$m/research/ui30/build; cp $R/apex/*.cjs $W/$m/apex/ 2>/dev/null; cp $R/tests/*.cjs $R/tests/*.js $R/tests/*.json $W/$m/tests/ 2>/dev/null; cp $R/research/ui30/build/view_example.json $W/$m/research/ui30/build/; done
cp -r $R/apex/static $W/m0/apex/static; cp -r $W/static $W/m1/apex/static
: > $W/mirror.txt
for t in $(cd $R/tests && grep -ln "live-card.js\|score-trail.js\|insights.js\|app.js" *.cjs); do for m in m0 m1; do ( cd $W/$m && timeout 100 node tests/$t > $W/$m/$t.out 2>&1; echo "$t $m exit $?" >> $W/mirror.txt ); done; done
echo done >> $W/mirror.txt
