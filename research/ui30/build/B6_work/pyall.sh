cd /d/ApexOptions; export APEX_PORT=8846
L=research/ui30/build/B6_work/pyall.log; : > $L
for f in test_ui_layout test_page_25dec "test174_panels" "test175_panels" "test_header_atm" "test_moneymap_13dec" "test_revisit_7dec" "test_tradecard_13dec" "test_agree_10dec" "test_wp5" "test_laptop_24dec" "test_indicators_6dec" "test_ops169" "test_install" "test_slow_clock_25dec" "test_forecast_repairs" "test_page188" "test_live187_panel" "test_live_card_25dec" "test_exit_rail_24dec" "test_ideas184_accounts" "test_ideas184_surfaces" "test_ideas185_account_integrity"; do
  s=$(date +%s); timeout 600 py -3.13 -m pytest -q tests/$f.py > research/ui30/build/B6_work/py_$f.log 2>&1; r=$?
  echo "$r $f $(tail -1 research/ui30/build/B6_work/py_$f.log) [$(( $(date +%s)-s )) s]" >> $L
done
echo "py done $(date +%H:%M:%S)" >> $L
