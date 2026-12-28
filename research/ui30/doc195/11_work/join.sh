#!/bin/bash
# Do my patches go in together with the neighbours' patches that touch the same files? On a copy only.   join.sh "<patches in order>"
W=D:/ApexOptions/research/ui30/doc195; S=D:/ApexOptions; cd $W/11_work || exit 1; rm -rf tmp/join; mkdir -p tmp/join/apex/static tmp/join/tests
cp $S/apex/static/*.js tmp/join/apex/static/; cp $S/apex/session_evidence.cjs tmp/join/apex/; cp $S/tests/*.cjs tmp/join/tests/; cd tmp/join
for p in $1; do o=$(patch -p1 --binary -f < $W/$p 2>&1); r=$(echo "$o" | grep -c "FAILED"); echo "$(basename $p): $(echo "$o" | grep -c "succeeded at") moved, $r refused"; [ $r != 0 ] && echo "$o" | grep "FAILED"; done
find . -name "*.rej" | head; node --check apex/static/insight-levels.js && node --check apex/static/insight-model.js && node --check apex/session_evidence.cjs && echo "syntax ok"
