#!/bin/bash
cd "D:/ApexOptions/research/ui30/doc195/11_work" || exit 1
until grep -q "^== end" proof5.txt; do sleep 5; done
ON='{"LEVEL_HISTORY_REPAIR":true,"STEADY_LEVEL_ZONES":true}'; OFF='{"LEVEL_HISTORY_REPAIR":true}'
echo "== as saved on the two days"; timeout 110 node recorded.mjs
echo "== which lines collect tests"
for d in 23 24; do timeout 59 node who_tested.mjs $d orig/insight-levels.js "$OFF"; timeout 59 node who_tested.mjs $d fix/b/insight-levels.js "$ON"; done
echo "== coverage with the switch on"
for d in 23 24; do timeout 110 node cover.mjs $d "$ON" fix/b/insight-levels.js; done
echo "== end"
