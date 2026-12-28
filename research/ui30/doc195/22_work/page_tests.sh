#!/bin/bash
# The page's own tests, first on untouched copies of its files, then on the patched ones. One at a time. bash page_tests.sh > page_tests.txt
H=/d/ApexOptions/research/ui30/doc195/22_work; cd $H/shadow/tests
one(){ local s=$(date +%s) o; o=$(timeout 110 node $1.cjs 2>&1); local c=$?; echo "$2 $1 exit $c, $(( $(date +%s)-s )) s, ok $(echo "$o" | grep -ciE '^(ok|  ok|✓|PASS)') | $(echo "$o" | tail -1 | cut -c1-150)"; [ $c -ne 0 ] && echo "$o" | grep -vE '^(ok|  ok)' | head -14 | cut -c1-220; }
T="live_card_25dec live_view_25dec levels_oi_25dec even_price_195 giveback_195 trade_view_25dec dashboard_169 acceptance171 ideas184_model live187_panel page188_cost health_card_25dec"
for t in $T; do one $t before; done
for f in insight-levels.js app.js live-card.js insights.js index.html level-scene.js level-scene.css level-live.js; do cp $H/static/$f $H/shadow/apex/static/; done; cp $H/../17_work/chance_reached.js $H/shadow/apex/static/
for t in $T; do one $t after; done
