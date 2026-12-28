#!/bin/bash
# The last build (same code, additions moved to free spots, opposite premium in). One process at a time.
cd "D:/ApexOptions/research/ui30/doc195/11_work" || exit 1
ON='{"LEVEL_HISTORY_REPAIR":true,"STEADY_LEVEL_ZONES":true}'; OFF='{"LEVEL_HISTORY_REPAIR":true}'; TODAY='{"LEVEL_HISTORY_REPAIR":false}'
B=fix/b/insight-levels.js; A=fix/a/insight-levels.js
sha256sum $A $B fix/with10/insight-levels.js | cut -c1-24,65-
for d in 23 24; do for s in "$TODAY" "$OFF"; do timeout 110 node identical.mjs fut $d "$s" $B; done; done
timeout 110 node identical.mjs lean 23 "$OFF" $B 13:30:00 15:00:00
timeout 110 node identical.mjs lean 24 "$TODAY" $B 11:00:00 12:20:00
timeout 59 node identical.mjs full 23 "$OFF" $B 14:00:00 14:15:00
timeout 59 node identical.mjs full 24 "$TODAY" $B 09:40:00 09:55:00
timeout 59 node identical.mjs full 24 "$OFF" $A 10:00:00 10:15:00
timeout 110 node cover.mjs 24 "$OFF" $A | head -4
timeout 110 node shuffle.mjs 24 $B "$ON" 4 09:15:00 12:00:00
ALL="11_zones_added.patch 11_zones_switch.patch 11_record.patch"
./run_tests.sh F1 "11_zones_added.patch" zone_sides_25dec avwap_lights_25dec dashboard_169 ideas182_avwap ideas182_levels ideas182_queue ideas184_levels ideas184_pipeline ideas186_levels levels_oi_25dec stocks_queue_25dec ideas184_model ideas186_model
./run_tests.sh F2 "$ALL" zone_sides_25dec level_order_25dec zone_record_25dec levels_oi_25dec stocks_queue_25dec ideas182_levels ideas184_levels ideas186_levels evidence194_25dec observer187 observer_24dec ideas184_model ideas186_model dashboard_169 ideas184_pipeline live_view_25dec doc194_call_order_25dec
echo "== end"
