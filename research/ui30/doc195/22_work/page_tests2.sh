#!/bin/bash
# The page's own tests on the newest page files (builder's change of 19:43) with the patch on top. One at a time. bash page_tests2.sh > page_tests2.txt
H=/d/ApexOptions/research/ui30/doc195/22_work; cd $H/shadow/tests
one(){ local s=$(date +%s) o; o=$(timeout 200 node $1.cjs 2>&1); local c=$?; echo "after $1 exit $c, $(( $(date +%s)-s )) s, ok $(echo "$o" | grep -ciE '^(ok|  ok|✓|PASS)') | $(echo "$o" | tail -1 | cut -c1-150)"; [ $c -ne 0 ] && echo "$o" | grep -vE '^(ok|  ok)' | head -14 | cut -c1-220; }
for t in live_card_25dec live_view_25dec levels_oi_25dec even_price_195 giveback_195 trade_view_25dec dashboard_169 acceptance171 ideas184_model live187_panel page188_cost health_card_25dec; do one $t; done; echo finished
