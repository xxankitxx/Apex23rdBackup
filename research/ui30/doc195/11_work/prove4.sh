#!/bin/bash
# The last build once more (old levels of another day are no longer shown). One process at a time.
cd "D:/ApexOptions/research/ui30/doc195/11_work" || exit 1
OFF='{"LEVEL_HISTORY_REPAIR":true}'; TODAY='{"LEVEL_HISTORY_REPAIR":false}'; B=fix/b/insight-levels.js
sha256sum fix/a/insight-levels.js $B | cut -c1-24,65-; diff fix/a/insight-levels.js $B > /dev/null; echo "== time with a trade open"
timeout 110 node --expose-gc measure.mjs time 24 10:00:00 10:08:00 trade
echo "== the same points"
timeout 110 node identical.mjs fut 23 "$OFF" $B
timeout 110 node identical.mjs fut 24 "$TODAY" $B
timeout 59 node identical.mjs full 23 "$OFF" $B 14:00:00 14:15:00
timeout 59 node identical.mjs full 24 "$TODAY" $B 09:40:00 09:55:00
ALL="11_zones_added.patch 11_zones_switch.patch 11_record.patch"
./run_tests.sh G1 "11_zones_added.patch" zone_sides_25dec dashboard_169 ideas182_levels ideas184_levels ideas184_pipeline ideas186_levels levels_oi_25dec
./run_tests.sh G2 "$ALL" zone_sides_25dec level_order_25dec zone_record_25dec levels_oi_25dec stocks_queue_25dec evidence194_25dec observer187 ideas186_model
echo "== end"
