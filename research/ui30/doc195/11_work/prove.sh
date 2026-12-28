#!/bin/bash
# Every proof again on the final files, one process at a time.
cd "D:/ApexOptions/research/ui30/doc195/11_work" || exit 1
ON='{"LEVEL_HISTORY_REPAIR":true,"STEADY_LEVEL_ZONES":true}'; OFF='{"LEVEL_HISTORY_REPAIR":true}'; TODAY='{"LEVEL_HISTORY_REPAIR":false}'
B=fix/b/insight-levels.js; A=fix/a/insight-levels.js; J=fix/with10/insight-levels.js
sha256sum $A $B $J | cut -c1-24,65-
echo "== time"
timeout 110 node --expose-gc measure.mjs time 24 10:00:00 10:12:00
timeout 110 node --expose-gc measure.mjs time 23 13:40:00 13:52:00
echo "== points and fields the same with the switch off"
for d in 23 24; do for s in "$TODAY" "$OFF"; do timeout 110 node identical.mjs fut $d "$s" $B; done; done
timeout 110 node identical.mjs lean 23 "$OFF" $B 13:30:00 15:00:00
timeout 110 node identical.mjs lean 24 "$OFF" $B 11:00:00 12:20:00
timeout 110 node identical.mjs lean 24 "$TODAY" $B 11:00:00 12:20:00
timeout 59 node identical.mjs full 23 "$OFF" $B 14:00:00 14:15:00
timeout 59 node identical.mjs full 24 "$TODAY" $B 09:40:00 09:55:00
echo "== coverage of the cards"
for d in 23 24; do for s in "$OFF" "$TODAY"; do timeout 110 node cover.mjs $d "$s" $A; done; done
echo "== coverage with agent 10's correction"
for d in 23 24; do timeout 110 node cover.mjs $d "$OFF" $J; done
echo "== next and tested"
for d in 23 24; do timeout 110 node next_tested.mjs $d "$OFF"; done
echo "== memory"
for d in 23 24; do timeout 110 node --expose-gc measure.mjs memory $d; done
echo "== order, switch on, with agent 10's correction"
timeout 110 node shuffle.mjs 23 $J "$ON" 3 09:15:00 12:00:00
timeout 110 node shuffle.mjs 24 $J "$ON" 3 12:00:00 15:45:00
echo "== end"
