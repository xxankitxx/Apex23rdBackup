#!/bin/bash
# The project's own page tests that touch the level file, on the private copy mirror/ (today's files + 08_card + 08_word + 18_on_level). One at a time.
cd D:/ApexOptions/research/ui30/doc195/18_work/mirror || exit 1
export APEX_PORT=8918 PYTHONDONTWRITEBYTECODE=1; mkdir -p ../testlog; good=0; all=0
for f in $(grep -l "insight-levels\|ApexLevels" tests/*.cjs); do t=$(basename $f .cjs); timeout 100 node $f > ../testlog/$t.txt 2>&1; c=$?; all=$((all+1)); if [ $c = 0 ]; then good=$((good+1)); else echo "$t exit $c"; grep -i '^ *fail\|^not ok\|Error:' ../testlog/$t.txt | cut -c1-260 | head -3; fi; done
echo "$good of $all test files pass"
