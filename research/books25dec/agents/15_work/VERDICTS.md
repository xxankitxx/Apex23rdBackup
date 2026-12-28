# Every configured book (170), last 10 sessions 11-24 Dec

n10 = trades / days traded in the last 10; earlier = trades a day before 11 Dec; twin = book with the same contract, buy second and sell second.

|book|first seen|first trade|last trade|n10|a day now|a day earlier|verdict|why|closest twin|
|-|-|-|-|-|-|-|-|-|-|
|m1.5_s0.4|2026-10-19|2026-10-19|2026-12-24|8/6|0.8|2.2|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)|m2.0_s0.4 98 %|
|m1.5_s0.5|2026-10-19|2026-10-19|2026-12-24|5/5|0.5|1.7|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)|m2.0_s0.5_ivinterp 94 %|
|m1.5_s0.6|2026-10-19|2026-10-19|2026-12-22|2/2|0.2|1.2|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)|m2.0_s0.6 93 %|
|m2.0_s0.4|2026-10-19|2026-10-19|2026-12-24|8/6|0.8|2.2|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)|m1.5_s0.4 98 %|
|m2.0_s0.5|2026-10-19|2026-10-19|2026-12-24|5/5|0.5|1.6|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)|m2.0_s0.5_ivinterp 100 %|
|m2.0_s0.6|2026-10-19|2026-10-19|2026-12-22|2/2|0.2|1.1|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)|m1.5_s0.6 93 %|
|m2.5_s0.4|2026-10-19|2026-10-19|2026-12-24|8/6|0.8|1.9|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)|m1.5_s0.4_r003 97 %|
|m2.5_s0.5|2026-10-19|2026-10-19|2026-12-24|5/5|0.5|1.4|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)||
|m2.5_s0.6|2026-10-19|2026-10-19|2026-12-22|2/2|0.2|1.0|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)||
|gap3_s0.4|2026-10-19|2026-10-19|2026-12-22|1/1|0.1|0.7|RULE CANCELS ITSELF|idea is "stocks moved, future has not", but the common floor also demands the future moved 15 points in 15 s (paper.py evaluate_entry)|gap3_s0.4_r003 100 %|
|gap5_s0.4|2026-10-19|2026-10-19|2026-12-10|0/0|0.0|0.5|RULE CANCELS ITSELF|idea is "stocks moved, future has not", but the common floor also demands the future moved 15 points in 15 s (paper.py evaluate_entry)||
|m2.0_s0.5_bookexit|2026-10-19|2026-10-19|2026-12-24|5/5|0.5|1.7|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)||
|straddle_spike|2026-10-19|2026-10-19|2026-12-22|38/4|3.8|2.9|WORKING|||
|futures_only|2026-10-19|2026-10-19|2026-12-24|59/10|5.9|12.2|WORKING|||
|random_entry|2026-10-19|2026-10-19|2026-12-24|57/10|5.7|5.5|WORKING|||
|premium_momentum|2026-10-19|2026-10-19|2026-12-24|141/10|14.1|17.8|WORKING|||
|m2.0_s0.5_ivinterp|2026-10-19|2026-10-19|2026-12-24|5/5|0.5|1.6|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)|m2.0_s0.5 100 %|
|m2.0_s0.5_novol|2026-10-19|2026-10-19|2026-12-24|13/9|1.3|3.2|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)||
|m2.0_s0.5_trend|2026-10-21|2026-10-21|2026-12-24|3/3|0.3|0.9|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)||
|spot_dc12_t12|2026-10-21|2026-10-21|2026-12-24|179/10|17.9|21.2|WORKING||spot_dc12_t12_nolock 98 %|
|spot_dc12_t12_first|2026-10-22|2026-10-22|2026-12-24|371/10|37.1|40.3|WORKING|||
|spot_dc12_t12_1130|2026-10-21|2026-10-21|2026-12-24|157/10|15.7|19.4|WORKING||spot_dc12_t12 91 %|
|spot_dc12_t12_nolock|2026-10-21|2026-10-21|2026-12-24|179/10|17.9|21.2|WORKING||spot_dc12_t12 98 %|
|spot_pb45|2026-10-22|2026-10-22|2026-12-24|37/10|3.7|3.3|WORKING|||
|spot_dual|2026-10-22|2026-10-22|2026-12-24|68/10|6.8|5.9|WORKING||spot_dual_rg 97 %|
|spot_dual_rg|2026-10-23|2026-10-23|2026-12-24|67/10|6.7|5.7|WORKING||spot_dual 97 %|
|spot_dual_lvl|2026-10-23|2026-10-23|2026-12-24|69/10|6.9|5.9|WORKING|||
|spot_ft_prem10|2026-10-23|2026-10-23|2026-12-24|335/10|33.5|28.4|WORKING|||
|spot_orb45|2026-10-23|2026-10-23|2026-12-24|10/9|1.0|1.1|FAULT (live book)|trades when it should except 9 Nov (engine stall) and 3 Dec (index distrusted); range itself wrong on 25 Nov, 1, 10, 14 Dec|spot_orb45_r005 100 %|
|m2.0_s0.5_d20|2026-10-21|2026-10-21|2026-12-24|5/5|0.5|1.0|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)||
|m2.0_s0.5_tvfast|2026-10-21|2026-10-21|2026-12-24|5/5|0.5|1.1|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)||
|fade_switch|2026-10-21|2026-10-21|2026-12-24|372/10|37.2|49.4|WORKING|||
|n01_absorb|2026-11-11|2026-11-11|2026-12-24|17/9|1.7|1.6|WORKING|||
|n01_release|2026-11-11|2026-11-11|2026-12-24|8/6|0.8|0.8|WORKING|||
|n01_ctl_price|2026-11-11|2026-11-11|2026-12-24|549/10|54.9|61.6|WORKING||n01_ctl_price_ind 99 %|
|n01_ctl_flow|2026-11-11|2026-11-11|2026-12-24|194/10|19.4|19.0|WORKING|||
|n02_relax|2026-11-11|2026-11-11|2026-12-24|135/10|13.5|17.6|WORKING|||
|n02_ctl_mr|2026-11-11|2026-11-11|2026-12-24|606/10|60.6|69.2|WORKING|||
|n06_lead|2026-11-11|2026-11-11|2026-12-23|14/6|1.4|3.3|WORKING|||
|n06_ctl_breadth|2026-11-11|2026-11-11|2026-12-24|740/10|74.0|72.5|WORKING|||
|n01_ctl_price_ind|2026-11-11|2026-11-11|2026-12-24|555/10|55.5|61.7|WORKING||n01_ctl_price 99 %|
|s01_transmit|2026-11-11|2026-11-11|2026-12-24|126/10|12.6|14.5|WORKING|||
|s01_ctl_cash|2026-11-11|2026-11-11|2026-12-24|58/9|5.8|8.7|WORKING|||
|s01_ctl_sfut|2026-11-11|2026-11-11|2026-12-23|54/9|5.4|9.3|WORKING|||
|s03_recruit|2026-11-11|2026-11-11|2026-12-24|942/10|94.2|96.0|WORKING|||
|p02_clock|2026-11-11|2026-11-11|2026-12-24|436/10|43.6|37.7|WORKING|||
|p02_top1|2026-11-11|2026-11-16|2026-12-24|169/10|16.9|16.7|WORKING|||
|p02_ctl_mom|2026-11-11|2026-11-11|2026-12-24|251/10|25.1|29.6|WORKING|||
|p05_adaptive|2026-11-11|2026-11-11|2026-12-24|573/10|57.3|48.7|WORKING|||
|apex_edge|2026-10-28|2026-10-28|2026-12-24|33/9|3.3|2.2|WORKING|||
|edge_gate_only|2026-10-28|2026-10-28|2026-12-24|32/9|3.2|2.2|WORKING|||
|edge_bracket_only|2026-10-28|2026-10-28|2026-12-24|76/10|7.6|5.7|WORKING|||
|edge_breakout|2026-10-28|2026-10-28|2026-12-24|60/10|6.0|4.6|WORKING|||
|edge_gate_trail|2026-10-28|2026-10-28|2026-12-24|32/9|3.2|2.3|WORKING|||
|lvl_trail|2026-10-28|2026-10-28|2026-12-24|71/10|7.1|5.8|WORKING||lvl_trail_be 94 %|
|lvl_trail_re|2026-10-28|2026-10-28|2026-12-24|66/10|6.6|5.5|WORKING||t28_gap 99 %|
|lvl_trail_rx|2026-10-28|2026-10-28|2026-12-24|66/10|6.6|5.3|WORKING||lvl_trail_re 97 %|
|lvl_trail_rx_c10|2026-10-28|2026-10-28|2026-12-24|67/10|6.7|5.3|WORKING||lvl_trail_rx 95 %|
|lvl_trail_rx_be|2026-10-28|2026-10-28|2026-12-24|66/10|6.6|5.3|WORKING||lvl_trail_rx 94 %|
|lvl_trail_be|2026-10-28|2026-10-28|2026-12-24|71/10|7.1|5.8|WORKING||lvl_trail 94 %|
|t28_d46|2026-10-29|2026-10-29|2026-12-24|66/10|6.6|5.6|WORKING|||
|t28_gap|2026-10-29|2026-10-29|2026-12-24|66/10|6.6|5.4|WORKING||lvl_trail_re 99 %|
|t28_dur20|2026-10-29|2026-10-29|2026-12-24|58/10|5.8|4.7|WORKING|||
|t28_ts|2026-10-29|2026-10-29|2026-12-24|66/10|6.6|5.6|WORKING||t28_gap_ts 99 %|
|t28_fill|2026-10-29|2026-10-29|2026-12-24|152/10|15.2|14.4|WORKING|||
|t28_core|2026-10-29|2026-10-29|2026-12-24|58/10|5.8|4.7|WORKING|||
|t28_core_fill|2026-10-29|2026-10-29|2026-12-24|143/10|14.3|14.8|WORKING|||
|t28_all|2026-10-29|2026-10-29|2026-12-24|146/10|14.6|15.0|WORKING|||
|t28_d46_fill|2026-10-29|2026-10-29|2026-12-24|144/10|14.4|14.8|WORKING|||
|t28_gap_ts|2026-10-29|2026-10-29|2026-12-24|66/10|6.6|5.5|WORKING||t28_ts 99 %|
|t28_ivfall|2026-10-29|2026-10-29|2026-12-24|43/9|4.3|4.3|WORKING|||
|t28_bidpile|2026-10-29|2026-10-29|2026-12-24|65/10|6.5|5.2|WORKING||t28_gap 96 %|
|t28_st20|2026-10-29|2026-10-29|2026-12-24|68/10|6.8|5.2|WORKING|||
|t28_nohigh|2026-10-29|2026-10-29|2026-12-24|62/10|6.2|5.2|WORKING||t28_cheap 91 %|
|t28_req|2026-10-29|2026-10-29|2026-12-24|61/10|6.1|5.0|WORKING||t28_gap 91 %|
|t28_cheap|2026-10-29|2026-10-29|2026-12-24|57/10|5.7|4.8|WORKING||t28_nohigh 91 %|
|t28_cheapK|2026-10-29|2026-10-29|2026-12-24|63/10|6.3|5.3|WORKING|||
|t28_fwd|2026-10-29|2026-10-29|2026-12-24|85/10|8.5|6.4|WORKING|||
|t28_mh15|2026-10-29|2026-10-29|2026-12-24|66/10|6.6|5.6|WORKING|||
|t28_tt8|2026-10-29|2026-10-29|2026-12-24|66/10|6.6|5.4|WORKING|||
|c20_8x|2026-10-30|2026-10-30|2026-12-24|61/9|6.1|6.0|WORKING|||
|c20_9x|2026-10-30|2026-10-30|2026-12-24|56/9|5.6|5.6|WORKING||conductor_v1 94 %|
|c20_9t|2026-11-02|2026-11-02|2026-12-24|55/9|5.5|6.1|WORKING|||
|c20_9v|2026-11-02|2026-11-02|2026-12-24|56/9|5.6|5.7|WORKING||c20_9x 92 %|
|c20_9e|2026-11-04|2026-11-04|2026-12-24|64/9|6.4|6.6|WORKING|||
|c20_9h|2026-11-04|2026-11-04|2026-12-24|58/9|5.8|5.8|WORKING|||
|c20_9s|2026-11-04|2026-11-04|2026-12-24|54/9|5.4|5.0|WORKING||c20_9x 91 %|
|c20_9y|2026-11-05|2026-11-05|2026-12-24|53/9|5.3|5.1|WORKING||lw_c20_9y 100 %|
|spot_dc12_t12_r002|2026-11-09|2026-11-09|2026-12-24|43/5|4.3|4.4|BLOCKED BY ITS OWN RULE|R-002 refuses nearly every normal-day trade||
|spot_pb45_r002|2026-11-09|2026-11-09|2026-12-22|8/2|0.8|0.8|BLOCKED BY ITS OWN RULE|R-002 never passed on any normal day; the book is only its parent on expiry days||
|spot_orb45_r002|2026-11-09|2026-11-17|2026-12-22|1/1|0.1|0.2|BLOCKED BY ITS OWN RULE|R-002: 1 normal-day trade; a break before 10:15 is always refused and uses up that side for the day||
|m1.5_s0.4_r002|2026-11-09|2026-11-09|2026-12-22|3/2|0.3|0.5|BLOCKED BY ITS OWN RULE|R-002 refuses nearly every normal-day trade||
|gap3_s0.4_r002|2026-11-09|2026-11-09|2026-12-22|1/1|0.1|0.2|RULE CANCELS ITSELF|as gap3; plus R-002: no normal-day trade in 25 normal days||
|fade_switch_r002|2026-11-09|2026-11-09|2026-12-24|294/10|29.4|33.4|WORKING|||
|c20_9x_r002|2026-11-09|2026-11-09|2026-12-22|37/2|3.7|3.5|BLOCKED BY ITS OWN RULE|R-002 never passed on any normal day; the book is only its parent on expiry days||
|spot_dc12_t12_first_r003|2026-11-09|2026-11-09|2026-12-24|362/10|36.2|37.5|WORKING|||
|spot_orb45_r003|2026-11-09|2026-11-11|2026-12-24|8/7|0.8|1.0|FAULT (shares it)|same wrong opening range as spot_orb45||
|m1.5_s0.4_r003|2026-11-09|2026-11-09|2026-12-24|7/6|0.7|1.4|QUIET, AS DESIGNED|needs a 15-point move in 15 s; such moves are about a third as frequent now (12 a day against 39)|m2.0_s0.4 97 %|
|gap3_s0.4_r003|2026-11-09|2026-11-09|2026-12-22|1/1|0.1|0.4|RULE CANCELS ITSELF|idea is "stocks moved, future has not", but the common floor also demands the future moved 15 points in 15 s (paper.py evaluate_entry)|gap3_s0.4 100 %|
|c20_9x_r004|2026-11-09|2026-11-09|2026-12-24|48/9|4.8|4.4|WORKING|||
|spot_orb45_r005|2026-11-09|2026-11-11|2026-12-24|10/9|1.0|1.0|FAULT (shares it)|same wrong opening range as spot_orb45|spot_orb45 100 %|
|conductor|2026-11-09|2026-11-09|2026-12-24|55/10|5.5|6.3|WORKING||trial_summit 100 %|
|fx_c20_9y|2026-11-11|2026-11-11|2026-12-24|82/9|8.2|8.5|WORKING|||
|fr_c20_9y|2026-11-11|2026-11-11|2026-12-24|53/9|5.3|5.0|WORKING||c20_9y 95 %|
|rx_c20_9y|2026-11-12|2026-11-12|2026-12-24|54/9|5.4|5.2|WORKING||c20_9y 99 %|
|tp_c20_9y|2026-11-16|2026-11-16|2026-12-24|53/9|5.3|5.5|WORKING||rx_c20_9y 94 %|
|pgb_c20_9y|2026-11-16|2026-11-16|2026-12-24|53/9|5.3|5.4|WORKING||lw_c20_9y 98 %|
|pm_c20_9y|2026-11-16|2026-11-16|2026-12-24|43/9|4.3|4.7|WORKING|||
|conductor_sl|2026-11-16|2026-11-16|2026-12-24|64/10|6.4|5.9|WORKING|||
|conductor_wp60|2026-11-16|2026-11-16|2026-12-24|85/10|8.5|7.5|WORKING|||
|thr_sis|2026-11-16|2026-11-16|2026-12-21|38/2|3.8|3.2|QUIET, AS DESIGNED|only the session before expiry; traded on 6 of 6 such days||
|thr_hw|2026-11-16|2026-11-16|2026-12-21|36/2|3.6|3.1|QUIET, AS DESIGNED|only the session before expiry; traded on 6 of 6 such days||
|st15_c20_9y|2026-11-16|2026-11-16|2026-12-24|53/9|5.3|5.7|WORKING||ts_c20_9y 94 %|
|conductor_d1|2026-11-16|2026-11-16|2026-12-24|124/10|12.4|11.7|WORKING|||
|fade20|2026-11-16|2026-11-19|2026-12-04|0/0|0.0|0.2|QUIET, AS DESIGNED|signals re-counted on Nifty: only a big stretched move fires it; one or none in the last 10 days||
|fade60|2026-11-16|2026-11-19|2026-12-11|1/1|0.1|0.3|QUIET, AS DESIGNED|signals re-counted on Nifty: only a big stretched move fires it; one or none in the last 10 days||
|conductor_fd|2026-11-16|2026-11-16|2026-12-24|95/10|9.5|9.4|WORKING|over 90 % the same trades as conductor_m|conductor_m 94 %|
|orbfade|2026-11-16|2026-11-16|2026-12-24|8/8|0.8|0.8|QUIET, AS DESIGNED|normal days only||
|conductor_fo|2026-11-16|2026-11-19|2026-12-11|1/1|0.1|0.4|QUIET, AS DESIGNED|signals re-counted on Nifty: only a big stretched move fires it; one or none in the last 10 days||
|fade60x|2026-11-16|2026-12-08|2026-12-22|2/2|0.2|0.1|QUIET, AS DESIGNED|expiry days only||
|fade3x|2026-11-16|2026-11-17|2026-12-22|5/2|0.5|0.3|QUIET, AS DESIGNED|expiry days only||
|conductor_xs|2026-11-16|2026-11-16|2026-12-24|90/10|9.0|8.8|NEVER TESTED|the expiry switch has chosen the normal pool on every expiry day; identical to conductor_m|conductor_m 100 %|
|conductor_rt|2026-11-16|2026-11-16|2026-12-24|90/10|9.0|9.0|WORKING||conductor_xs 93 %|
|lw_c20_9y|2026-11-16|2026-11-16|2026-12-24|53/9|5.3|5.4|WORKING||c20_9y 100 %|
|conductor_v1|2026-11-17|2026-11-17|2026-12-24|56/9|5.6|6.6|WORKING||c20_9x 94 %|
|conductor_candidate|2026-11-17|2026-11-17|2026-12-24|58/9|5.8|8.6|WORKING|||
|ts_c20_9y|2026-11-17|2026-11-17|2026-12-24|53/9|5.3|6.1|WORKING||st15_c20_9y 94 %|
|conductor_m|2026-11-17|2026-11-17|2026-12-24|90/10|9.0|9.2|WORKING||conductor_xs 100 %|
|conductor_g1|2026-11-17|2026-11-17|2026-12-24|70/10|7.0|7.6|WORKING|||
|conductor_g2|2026-11-17|2026-11-17|2026-12-24|68/10|6.8|7.1|WORKING|||
|conductor_g3|2026-11-17|2026-11-17|2026-12-24|72/10|7.2|7.3|WORKING|||
|conductor_g4|2026-11-17|2026-11-17|2026-12-24|69/10|6.9|5.8|WORKING|||
|conductor_f1|2026-11-17|2026-11-17|2026-12-24|107/10|10.7|12.4|WORKING|||
|conductor_f2|2026-11-17|2026-11-17|2026-12-24|90/10|9.0|9.2|NEVER TESTED|its extra book is refused every time by the bench rule or because the account is busy; identical to conductor_m|conductor_xs 100 %|
|conductor_f3|2026-11-17|2026-11-17|2026-12-24|98/10|9.8|14.2|WORKING|||
|conductor_f4|2026-11-17|2026-11-17|2026-12-24|135/10|13.5|19.1|WORKING|||
|conductor_f5|2026-11-17|2026-11-17|2026-12-24|173/10|17.3|21.1|WORKING|||
|conductor_f6|2026-11-17|2026-11-17|2026-12-24|93/10|9.3|11.1|WORKING|||
|conductor_ts|2026-11-17|2026-11-17|2026-12-24|90/10|9.0|10.1|WORKING||conductor_alt 92 %|
|conductor_alt|2026-11-17|2026-11-17|2026-12-24|90/10|9.0|9.2|WORKING||conductor_xs 99 %|
|sq_expand|2026-11-17|2026-11-17|2026-12-24|20/10|2.0|2.4|WORKING|||
|rev_fbreak|2026-11-17|2026-11-18|2026-12-23|12/6|1.2|0.9|QUIET, AS DESIGNED|normal days only||
|ch_break|2026-11-18|2026-11-19|2026-12-24|39/9|3.9|3.4|WORKING|||
|adv_expand|2026-11-23|2026-11-23|2026-12-24|128/10|12.8|15.2|WORKING|||
|conductor_f7|2026-11-17|2026-11-17|2026-12-24|94/10|9.4|10.0|WORKING|over 90 % the same trades as conductor_m|conductor_xs 92 %|
|conductor_f8|2026-11-17|2026-11-17|2026-12-24|99/10|9.9|9.5|WORKING|over 90 % the same trades as conductor_m|conductor_xs 95 %|
|conductor_nd|2026-11-23|2026-11-25|2026-12-24|124/8|12.4|10.6|QUIET, AS DESIGNED|normal days only; also silent 3 Dec (index distrusted)||
|conductor_rg|2026-11-23|2026-11-23|2026-12-24|74/10|7.4|5.3|WORKING||conductor_four 100 %|
|conductor_av|2026-12-07|2026-12-07|2026-12-24|52/10|5.2|3.5|WORKING|||
|conductor_cy|2026-12-14|2026-12-14|2026-12-24|67/9|7.4||WORKING||conductor_c9s 97 %|
|conductor_p1|2026-12-14|2026-12-14|2026-12-24|188/9|20.9||WORKING|||
|conductor_fl|2026-12-14|2026-12-14|2026-12-24|71/9|7.9||WORKING||conductor_rg 93 %|
|conductor_c9s|2026-12-14|2026-12-14|2026-12-24|67/9|7.4||WORKING||conductor_cy 97 %|
|conductor_cxe|2026-12-16|2026-12-16|2026-12-24|47/7|6.7||WORKING||conductor_cy 96 %|
|conductor_four|2026-12-16|2026-12-16|2026-12-24|47/7|6.7||WORKING||conductor_rg 100 %|
|conductor_alpha|2026-12-16|2026-12-16|2026-12-24|37/7|5.3||WORKING|||
|conductor_s17|2026-12-18|2026-12-18|2026-12-24|22/5|4.4||WORKING||trial_summit 100 %|
|conductor_pf|2026-12-24|2026-12-24|2026-12-24|4/1|4.0||WORKING|||
|conductor_p4|2026-12-24|2026-12-24|2026-12-24|6/1|6.0||WORKING|||
|conductor_pp|2026-12-24|2026-12-24|2026-12-24|4/1|4.0||WORKING|||
|conductor_pl|None|None|None|0/0|||NOT STARTED|built 24 Dec, first session is the next one||
|mem_brk|2026-12-17|None|None|0/0|0.0||QUIET, AS DESIGNED|6 live days, 0 triggers when re-run on full option prices; nearest 22 Dec 4.7x volume against 5x. Its own log lines are lost (record fault)||
|itm_vw|2026-12-07|2026-12-08|2026-12-22|13/2|1.3|2.0|QUIET, AS DESIGNED|expiry days only||
|ec_noise_brk|2026-12-14|2026-12-14|2026-12-24|18/7|2.0||QUIET, AS DESIGNED|normal days only||
|noise_brk|2026-12-02|2026-12-02|2026-12-24|20/8|2.0|0.9|QUIET, AS DESIGNED|normal days only||
|summit_turn|2026-12-21|2026-12-21|2026-12-24|19/4|4.8||WORKING|||
|trial_summit|2026-12-21|2026-12-21|2026-12-24|17/4|4.2||WORKING||trial_plan_pressure 100 %|
|trial_plan_pressure|2026-12-21|2026-12-21|2026-12-24|17/4|4.2||WORKING||trial_summit 100 %|
|trial_entry|2026-12-21|2026-12-21|2026-12-24|17/4|4.2||WORKING||trial_summit 100 %|
|conductor_y23|2026-12-24|2026-12-24|2026-12-24|4/1|4.0||WORKING|||
