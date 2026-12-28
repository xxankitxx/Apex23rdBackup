## 1. Every book as the whole account

167 names are on file; 150 have at least 15 live days. Each book is treated as the entire account: all-in, its own trades one after another, compounding inside the day. All 167 are in `wf_books.csv`. `[account]` marks a shadow account (a conductor variant), which is itself a pool of books. The ask/bid column uses the engine's at-ask/at-bid figure for the trades that have one (count in brackets) and the rule price for the rest. The cost stand-in takes 0.35 % off every trade; it is a guess standing in for charges and slippage, not a measurement.

### 1a. Ranked by smallest share of losing days (144 books with 15+ days and 10+ trades; top 30)

| book | days on file | days traded | LOSING days | winning days | trades | won | lost | sum ret % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded; trades covered) | sum % (with cost stand-in) | 1 lakh compounded (with cost stand-in) | losing days (with cost stand-in) | worst day % (rule price) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| spot_pb45_r002 | 30 | 7 | **2** (7 %) | 5 | 25 | 20 | 5 | +92.5 | 98,999 | +82.2 (23) | +83.7 | 90,240 | 2 | -54.4 |
| c20_9x_r002 | 30 | 7 | **3** (10 %) | 4 | 114 | 51 | 63 | +210.2 | 76,111 | +197.0 (102) | +170.3 | 50,624 | 3 | -77.0 |
| fade3x | 26 | 6 | **3** (12 %) | 3 | 11 | 4 | 7 | -3.2 | 78,521 | -10.8 (11) | -7.0 | 75,435 | 3 | -37.3 |
| spot_dc12_t12_r002 | 30 | 14 | **4** (13 %) | 10 | 137 | 53 | 83 | +217.1 | 308,728 | +206.4 (130) | +169.1 | 191,092 | 5 | -36.2 |
| m1.5_s0.4_r002 | 30 | 8 | **4** (13 %) | 4 | 15 | 7 | 8 | +21.3 | 101,884 | +15.0 (13) | +16.0 | 96,607 | 5 | -17.0 |
| gap5_s0.4 | 46 | 11 | **7** (15 %) | 4 | 19 | 7 | 10 | +12.1 | 107,351 | +14.2 (6) | +5.4 | 100,441 | 7 | -7.8 |
| gap3_s0.4_r003 | 30 | 8 | **5** (17 %) | 3 | 10 | 3 | 7 | +16.4 | 113,242 | +17.2 (7) | +12.9 | 109,374 | 5 | -6.1 |
| gap3_s0.4 | 46 | 13 | **8** (17 %) | 5 | 27 | 8 | 17 | +6.5 | 100,270 | +7.3 (7) | -3.0 | 91,195 | 8 | -22.8 |
| thr_hw | 26 | 6 | **5** (19 %) | 1 | 92 | 51 | 41 | -11.6 | 38,217 | -27.6 (92) | -43.8 | 27,505 | 5 | -43.9 |
| thr_sis | 26 | 6 | **5** (19 %) | 1 | 95 | 46 | 49 | -205.4 | 4,126 | -211.0 (95) | -238.7 | 2,913 | 6 | -60.3 |
| noise_brk | 15 | 9 | **3** (20 %) | 6 | 20 | 12 | 8 | +8.3 | 94,344 | +5.4 (20) | +1.3 | 87,894 | 3 | -31.7 |
| spot_orb45_r003 | 30 | 23 | **7** (23 %) | 16 | 26 | 16 | 10 | +100.1 | 117,368 | +104.1 (22) | +91.0 | 106,865 | 7 | -59.6 |
| apex_edge | 38 | 32 | **9** (24 %) | 23 | 92 | 51 | 41 | +337.0 | 1,340,249 | +318.6 (66) | +304.8 | 977,119 | 9 | -13.2 |
| m2.0_s0.5_trend | 43 | 23 | **11** (26 %) | 12 | 32 | 18 | 14 | +106.7 | 241,041 | +104.4 (17) | +95.5 | 215,999 | 11 | -17.0 |
| m2.5_s0.6 | 46 | 22 | **12** (26 %) | 10 | 39 | 19 | 20 | +78.4 | 175,623 | +73.9 (16) | +64.8 | 153,373 | 12 | -17.0 |
| m2.0_s0.6 | 46 | 22 | **12** (26 %) | 10 | 42 | 19 | 23 | +49.8 | 128,955 | +45.2 (16) | +35.1 | 111,309 | 12 | -36.0 |
| m1.5_s0.6 | 46 | 22 | **12** (26 %) | 10 | 44 | 19 | 25 | +38.4 | 114,677 | +33.8 (16) | +23.0 | 98,252 | 12 | -43.1 |
| spot_orb45 | 41 | 37 | **12** (29 %) | 25 | 44 | 29 | 15 | +180.5 | 152,869 | +184.5 (26) | +165.1 | 130,448 | 12 | -59.6 |
| m2.0_s0.5_d20 | 43 | 26 | **13** (30 %) | 13 | 40 | 19 | 21 | +16.7 | 63,498 | +8.2 (20) | +2.7 | 54,969 | 13 | -38.8 |
| n01_release | 29 | 16 | **9** (31 %) | 7 | 22 | 9 | 13 | +9.2 | 106,977 | -4.6 (20) | +1.5 | 99,051 | 9 | -8.0 |
| spot_orb45_r005 | 30 | 27 | **10** (33 %) | 17 | 30 | 17 | 13 | +76.8 | 90,535 | +80.8 (26) | +66.3 | 81,203 | 10 | -59.6 |
| straddle_spike | 44 | 24 | **15** (34 %) | 9 | 144 | 57 | 87 | +3.6 | 12,430 | -6.5 (89) | -46.8 | 7,396 | 15 | -49.4 |
| orbfade | 26 | 20 | **9** (35 %) | 11 | 20 | 11 | 9 | +67.8 | 165,363 | +64.6 (20) | +60.8 | 154,355 | 9 | -10.9 |
| m2.5_s0.5 | 46 | 27 | **16** (35 %) | 11 | 54 | 23 | 31 | +7.9 | 79,617 | +6.7 (22) | -11.0 | 65,763 | 16 | -39.8 |
| m2.0_s0.5 | 46 | 27 | **16** (35 %) | 11 | 63 | 24 | 38 | -15.3 | 61,526 | -16.6 (22) | -37.4 | 49,193 | 16 | -53.5 |
| m1.5_s0.5 | 46 | 27 | **16** (35 %) | 11 | 64 | 24 | 39 | -29.6 | 52,846 | -30.9 (22) | -52.0 | 42,081 | 16 | -60.1 |
| rev_fbreak | 25 | 17 | **9** (36 %) | 8 | 26 | 10 | 16 | +26.3 | 95,808 | +18.2 (26) | +17.2 | 87,356 | 9 | -25.5 |
| m2.0_s0.5_ivinterp | 44 | 27 | **16** (36 %) | 11 | 63 | 24 | 38 | -15.3 | 61,526 | -16.6 (22) | -37.4 | 49,193 | 16 | -53.5 |
| c20_9x_r004 | 30 | 26 | **11** (37 %) | 15 | 144 | 65 | 79 | +208.2 | 52,640 | +193.5 (130) | +157.8 | 31,442 | 11 | -77.0 |
| m2.5_s0.4 | 46 | 31 | **17** (37 %) | 14 | 76 | 30 | 43 | +1.8 | 68,896 | -1.6 (32) | -24.8 | 52,642 | 18 | -31.8 |

### 1b. Ranked by 1 lakh compounded at rule prices (top 30)

| book | days on file | days traded | LOSING days | winning days | trades | won | lost | sum ret % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded; trades covered) | sum % (with cost stand-in) | 1 lakh compounded (with cost stand-in) | losing days (with cost stand-in) | worst day % (rule price) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| apex_edge | 38 | 32 | **9** (24 %) | 23 | 92 | 51 | 41 | +337.0 | 1,340,249 | +318.6 (66) | +304.8 | 977,119 | 9 | -13.2 |
| p05_adaptive | 29 | 29 | **13** (45 %) | 16 | 1489 | 784 | 693 | +251.5 | 419,031 | -18.5 (1445) | -269.6 | 2,267 | 20 | -31.7 |
| edge_bracket_only | 38 | 37 | **17** (45 %) | 20 | 240 | 103 | 137 | +351.6 | 374,149 | +293.0 (187) | +267.6 | 160,852 | 18 | -55.2 |
| t28_fill | 37 | 36 | **15** (41 %) | 21 | 545 | 234 | 308 | +347.4 | 353,025 | +256.5 (395) | +156.6 | 52,073 | 19 | -59.1 |
| spot_dc12_t12_r002 | 30 | 14 | **4** (13 %) | 10 | 137 | 53 | 83 | +217.1 | 308,728 | +206.4 (130) | +169.1 | 191,092 | 5 | -36.2 |
| t28_tt8 | 37 | 36 | **17** (46 %) | 19 | 216 | 102 | 114 | +220.3 | 283,654 | +198.0 (173) | +144.7 | 132,985 | 19 | -18.9 |
| sq_expand | 25 | 23 | **13** (52 %) | 10 | 58 | 27 | 31 | +171.1 | 262,694 | +154.0 (58) | +150.8 | 214,600 | 13 | -39.1 |
| m2.0_s0.5_trend | 43 | 23 | **11** (26 %) | 12 | 32 | 18 | 14 | +106.7 | 241,041 | +104.4 (17) | +95.5 | 215,999 | 11 | -17.0 |
| edge_gate_trail | 38 | 32 | **18** (47 %) | 14 | 95 | 46 | 49 | +132.3 | 230,021 | +127.0 (69) | +99.0 | 165,068 | 18 | -17.0 |
| s01_ctl_cash | 29 | 27 | **11** (38 %) | 16 | 231 | 133 | 97 | +115.1 | 224,049 | +83.8 (218) | +34.3 | 99,841 | 14 | -15.2 |
| t28_mh15 | 37 | 36 | **20** (54 %) | 16 | 221 | 96 | 125 | +188.9 | 209,644 | +169.5 (176) | +111.6 | 96,482 | 23 | -16.6 |
| lvl_trail_rx_be | 38 | 37 | **22** (58 %) | 15 | 219 | 98 | 121 | +191.0 | 195,306 | +178.2 (170) | +114.4 | 90,466 | 25 | -17.5 |
| t28_ivfall | 37 | 33 | **19** (51 %) | 14 | 163 | 72 | 91 | +158.1 | 180,111 | +158.2 (129) | +101.0 | 101,583 | 20 | -25.5 |
| m2.5_s0.6 | 46 | 22 | **12** (26 %) | 10 | 39 | 19 | 20 | +78.4 | 175,623 | +73.9 (16) | +64.8 | 153,373 | 12 | -17.0 |
| lvl_trail_be | 38 | 37 | **22** (58 %) | 15 | 238 | 103 | 135 | +189.4 | 168,171 | +170.7 (187) | +106.1 | 72,811 | 24 | -32.5 |
| orbfade | 26 | 20 | **9** (35 %) | 11 | 20 | 11 | 9 | +67.8 | 165,363 | +64.6 (20) | +60.8 | 154,355 | 9 | -10.9 |
| t28_nohigh | 37 | 36 | **22** (59 %) | 14 | 207 | 87 | 120 | +188.7 | 154,347 | +181.4 (164) | +116.2 | 74,460 | 24 | -26.2 |
| spot_orb45 | 41 | 37 | **12** (29 %) | 25 | 44 | 29 | 15 | +180.5 | 152,869 | +184.5 (26) | +165.1 | 130,448 | 12 | -59.6 |
| fade_switch_r002 | 30 | 30 | **16** (53 %) | 14 | 976 | 489 | 486 | +240.6 | 135,914 | -26.3 (804) | -101.0 | 4,409 | 19 | -80.5 |
| s01_ctl_sfut | 29 | 29 | **15** (52 %) | 14 | 244 | 133 | 109 | +56.0 | 129,078 | +23.1 (227) | -29.4 | 54,857 | 15 | -35.7 |
| m2.0_s0.6 | 46 | 22 | **12** (26 %) | 10 | 42 | 19 | 23 | +49.8 | 128,955 | +45.2 (16) | +35.1 | 111,309 | 12 | -36.0 |
| t28_ts | 37 | 36 | **21** (57 %) | 15 | 220 | 92 | 128 | +149.3 | 127,774 | +134.2 (175) | +72.3 | 58,888 | 22 | -27.6 |
| n02_ctl_mr | 29 | 29 | **16** (55 %) | 13 | 1930 | 929 | 999 | +222.2 | 126,642 | -56.8 (1686) | -453.3 | 145 | 26 | -41.3 |
| lvl_trail_rx_c10 | 38 | 37 | **22** (58 %) | 15 | 220 | 95 | 125 | +151.6 | 123,027 | +131.9 (171) | +74.6 | 56,682 | 24 | -26.2 |
| t28_req | 37 | 34 | **21** (57 %) | 13 | 200 | 84 | 116 | +139.5 | 120,093 | +125.7 (163) | +69.5 | 59,363 | 22 | -36.0 |
| spot_orb45_r003 | 30 | 23 | **7** (23 %) | 16 | 26 | 16 | 10 | +100.1 | 117,368 | +104.1 (22) | +91.0 | 106,865 | 7 | -59.6 |
| m1.5_s0.6 | 46 | 22 | **12** (26 %) | 10 | 44 | 19 | 25 | +38.4 | 114,677 | +33.8 (16) | +23.0 | 98,252 | 12 | -43.1 |
| t28_cheapK | 37 | 36 | **22** (59 %) | 14 | 209 | 87 | 122 | +149.7 | 114,091 | +160.1 (166) | +76.5 | 54,611 | 23 | -26.2 |
| t28_gap_ts | 37 | 36 | **21** (57 %) | 15 | 219 | 91 | 128 | +137.1 | 113,826 | +122.0 (175) | +60.5 | 52,624 | 22 | -27.6 |
| gap3_s0.4_r003 | 30 | 8 | **5** (17 %) | 3 | 10 | 3 | 7 | +16.4 | 113,242 | +17.2 (7) | +12.9 | 109,374 | 5 | -6.1 |

### 1c. The same ranking with the cost stand-in (top 15)

| book | days on file | days traded | LOSING days | winning days | trades | won | lost | sum ret % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded; trades covered) | sum % (with cost stand-in) | 1 lakh compounded (with cost stand-in) | losing days (with cost stand-in) | worst day % (rule price) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| apex_edge | 38 | 32 | **9** (24 %) | 23 | 92 | 51 | 41 | +337.0 | 1,340,249 | +318.6 (66) | +304.8 | 977,119 | 9 | -13.2 |
| m2.0_s0.5_trend | 43 | 23 | **11** (26 %) | 12 | 32 | 18 | 14 | +106.7 | 241,041 | +104.4 (17) | +95.5 | 215,999 | 11 | -17.0 |
| sq_expand | 25 | 23 | **13** (52 %) | 10 | 58 | 27 | 31 | +171.1 | 262,694 | +154.0 (58) | +150.8 | 214,600 | 13 | -39.1 |
| spot_dc12_t12_r002 | 30 | 14 | **4** (13 %) | 10 | 137 | 53 | 83 | +217.1 | 308,728 | +206.4 (130) | +169.1 | 191,092 | 5 | -36.2 |
| edge_gate_trail | 38 | 32 | **18** (47 %) | 14 | 95 | 46 | 49 | +132.3 | 230,021 | +127.0 (69) | +99.0 | 165,068 | 18 | -17.0 |
| edge_bracket_only | 38 | 37 | **17** (45 %) | 20 | 240 | 103 | 137 | +351.6 | 374,149 | +293.0 (187) | +267.6 | 160,852 | 18 | -55.2 |
| orbfade | 26 | 20 | **9** (35 %) | 11 | 20 | 11 | 9 | +67.8 | 165,363 | +64.6 (20) | +60.8 | 154,355 | 9 | -10.9 |
| m2.5_s0.6 | 46 | 22 | **12** (26 %) | 10 | 39 | 19 | 20 | +78.4 | 175,623 | +73.9 (16) | +64.8 | 153,373 | 12 | -17.0 |
| t28_tt8 | 37 | 36 | **17** (46 %) | 19 | 216 | 102 | 114 | +220.3 | 283,654 | +198.0 (173) | +144.7 | 132,985 | 19 | -18.9 |
| spot_orb45 | 41 | 37 | **12** (29 %) | 25 | 44 | 29 | 15 | +180.5 | 152,869 | +184.5 (26) | +165.1 | 130,448 | 12 | -59.6 |
| m2.0_s0.6 | 46 | 22 | **12** (26 %) | 10 | 42 | 19 | 23 | +49.8 | 128,955 | +45.2 (16) | +35.1 | 111,309 | 12 | -36.0 |
| gap3_s0.4_r003 | 30 | 8 | **5** (17 %) | 3 | 10 | 3 | 7 | +16.4 | 113,242 | +17.2 (7) | +12.9 | 109,374 | 5 | -6.1 |
| spot_orb45_r003 | 30 | 23 | **7** (23 %) | 16 | 26 | 16 | 10 | +100.1 | 117,368 | +104.1 (22) | +91.0 | 106,865 | 7 | -59.6 |
| t28_ivfall | 37 | 33 | **19** (51 %) | 14 | 163 | 72 | 91 | +158.1 | 180,111 | +158.2 (129) | +101.0 | 101,583 | 20 | -25.5 |
| gap5_s0.4 | 46 | 11 | **7** (15 %) | 4 | 19 | 7 | 10 | +12.1 | 107,351 | +14.2 (6) | +5.4 | 100,441 | 7 | -7.8 |

Of those 144 books, 36 end above 1 lakh at rule prices and 15 with the cost stand-in. 29 have fewer losing days than winning days.

### 1d. The books named in the brief, on the 30 days the live account traded (9 Nov-22 Dec)

| book | days on file | days traded | LOSING days | winning days | trades | won | lost | sum ret % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded; trades covered) | sum % (with cost stand-in) | 1 lakh compounded (with cost stand-in) | losing days (with cost stand-in) | worst day % (rule price) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LIVE ACCOUNT (conductor) | 30 | 30 | **17** (57 %) | 13 | 185 | 77 | 108 | +97.4 | 27,693 | +70.2 (163) | +32.6 | 14,312 | 17 | -64.8 |
| c20_9y | 30 | 29 | **14** (47 %) | 15 | 170 | 75 | 95 | +211.2 | 50,314 | +190.8 (149) | +151.7 | 27,423 | 14 | -67.5 |
| ts_c20_9y | 25 | 24 | **15** (60 %) | 9 | 155 | 70 | 85 | +136.1 | 39,574 | +111.2 (155) | +81.8 | 22,747 | 16 | -67.5 |
| apex_edge | 30 | 24 | **5** (17 %) | 19 | 72 | 40 | 32 | +288.9 | 970,139 | +270.5 (66) | +263.7 | 758,200 | 5 | -12.9 |
| spot_orb45 | 30 | 27 | **10** (33 %) | 17 | 30 | 17 | 13 | +76.8 | 90,535 | +80.8 (26) | +66.3 | 81,203 | 10 | -59.6 |
| noise_brk | 15 | 9 | **3** (20 %) | 6 | 20 | 12 | 8 | +8.3 | 94,344 | +5.4 (20) | +1.3 | 87,894 | 3 | -31.7 |
| spot_pb45 | 30 | 29 | **17** (57 %) | 12 | 96 | 53 | 43 | -27.2 | 11,664 | -48.6 (87) | -60.8 | 8,198 | 18 | -54.4 |
| c20_9s | 30 | 29 | **13** (43 %) | 16 | 171 | 76 | 95 | +218.9 | 52,854 | +202.1 (151) | +159.1 | 28,708 | 13 | -77.0 |

## 2. The honest walk-forward

For each of the 30 days from 2026-11-09 to 2026-12-22 (every day from the 16th session on which the live account also traded), the pool is chosen from days BEFORE that day only, traded on that day, and rolled forward. A book needs at least 8 days on file and 5 trades in the look-back to be eligible. Priority inside the pool = its rank. Nothing in a recipe's row was chosen with knowledge of the day it trades. **72 recipes were fixed before looking** (3 ranking methods x 3 look-backs x 4 pool sizes x 2 lists of candidates).

### 2a. Benchmarks on the same days

| design | days | days traded | LOSING days (rule price) | winning days | trades | won | lost | sum ret % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded; trades covered) | 1 lakh compounded (ask/bid mix) | sum % (with cost stand-in) | 1 lakh compounded (with cost stand-in) | losing days (with cost stand-in) | worst day % | days better / worse / same as live | sum % without its best 2 days | 1 lakh without its best 2 days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LIVE ACCOUNT (as it traded) | 30 | 30 | **17** | 13 | 185 | 77 | 108 | +97.4 | 27,693 | +70.2 (163) | 20,623 | +32.6 | 14,312 | 17 | -64.8 | 0 / 0 / 30 | -182.3 | 3,941 |
| c20_9y alone | 30 | 29 | **14** | 15 | 170 | 75 | 95 | +211.2 | 50,314 | +190.8 (149) | 41,183 | +151.7 | 27,423 | 14 | -67.5 | 13 / 13 / 4 | -102.4 | 4,747 |
| apex_edge alone | 30 | 24 | **5** | 19 | 72 | 40 | 32 | +288.9 | 970,139 | +270.5 (66) | 833,079 | +263.7 | 758,200 | 5 | -12.9 | 20 / 10 / 0 | +190.8 | 398,934 |
| today's pool (ts_c20_9y > spot_orb45 > apex_edge > noise_brk) | 30 | 30 | **16** | 14 | 224 | 110 | 114 | +398.0 | 208,170 | +369.1 (216) | 157,492 | +319.6 | 94,193 | 16 | -65.3 | 17 / 8 / 5 | +67.4 | 17,326 |
| HINDSIGHT: apex_edge > spot_orb45 | 30 | 29 | **9** | 20 | 93 | 52 | 41 | +398.1 | 1,557,393 | +380.1 (85) | 1,329,353 | +365.6 | 1,130,433 | 9 | -37.1 | 22 / 6 / 2 | +222.0 | 392,203 |
| HINDSIGHT: apex_edge > spot_orb45 > c20_9y | 30 | 30 | **15** | 15 | 221 | 105 | 116 | +389.7 | 153,313 | +372.6 (196) | 129,762 | +312.3 | 69,985 | 15 | -66.2 | 16 / 12 / 2 | +68.3 | 13,844 |
| HINDSIGHT: apex_edge > spot_orb45 > ts_c20_9y > noise_brk (today's pool, apex first) | 30 | 30 | **16** | 14 | 224 | 110 | 114 | +398.0 | 208,170 | +369.1 (216) | 157,492 | +319.6 | 94,193 | 16 | -65.3 | 17 / 8 / 5 | +67.4 | 17,326 |

The three HINDSIGHT rows are pools suggested by the earlier findings on these same days; they are in-sample and are shown only for scale.

### 2b. All 72 recipes, out of sample, ranked by 1 lakh compounded at rule prices

| design | days | days traded | LOSING days (rule price) | winning days | trades | won | lost | sum ret % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded; trades covered) | 1 lakh compounded (ask/bid mix) | sum % (with cost stand-in) | 1 lakh compounded (with cost stand-in) | losing days (with cost stand-in) | worst day % | days better / worse / same as live | sum % without its best 2 days | 1 lakh without its best 2 days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| best win-day ratio (10+ trades), prior 15 days, top 1, pattern books only | 30 | 21 | **6** | 15 | 114 | 56 | 58 | +226.0 | 423,253 | +191.3 (112) | 308,353 | +186.1 | 284,424 | 7 | -37.1 | 21 / 9 / 0 | +158.5 | 233,154 |
| best win-day ratio (10+ trades), prior 15 days, top 1, books + shadow accounts | 30 | 21 | **6** | 15 | 114 | 56 | 58 | +226.0 | 423,253 | +191.3 (112) | 308,353 | +186.1 | 284,424 | 7 | -37.1 | 21 / 9 / 0 | +158.5 | 233,154 |
| best win-day ratio (10+ trades), prior 10 days, top 1, pattern books only | 30 | 19 | **9** | 10 | 187 | 89 | 97 | +118.6 | 145,077 | +84.0 (182) | 105,287 | +53.2 | 75,192 | 10 | -59.1 | 17 / 12 / 1 | -10.4 | 45,048 |
| best win-day ratio (10+ trades), prior 10 days, top 1, books + shadow accounts | 30 | 19 | **9** | 10 | 187 | 89 | 97 | +118.6 | 145,077 | +84.0 (182) | 105,287 | +53.2 | 75,192 | 10 | -59.1 | 17 / 12 / 1 | -10.4 | 45,048 |
| best win-day ratio (10+ trades), prior all days, top 2, pattern books only | 30 | 28 | **12** | 16 | 303 | 150 | 152 | +218.7 | 142,006 | +146.5 (297) | 69,320 | +112.6 | 48,824 | 13 | -59.6 | 17 / 11 / 2 | +21.7 | 30,154 |
| best win-day ratio (10+ trades), prior all days, top 2, books + shadow accounts | 30 | 28 | **12** | 16 | 303 | 150 | 152 | +218.7 | 142,006 | +146.5 (297) | 69,320 | +112.6 | 48,824 | 13 | -59.6 | 17 / 11 / 2 | +21.7 | 30,154 |
| best win-day ratio (10+ trades), prior all days, top 5, pattern books only | 30 | 29 | **16** | 13 | 541 | 250 | 291 | +345.2 | 130,423 | +231.8 (500) | 42,525 | +155.8 | 19,385 | 19 | -49.0 | 17 / 13 / 0 | +24.8 | 9,059 |
| fewest losing days (sum > 0), prior 10 days, top 5, pattern books only | 30 | 24 | **12** | 12 | 305 | 140 | 164 | +302.1 | 103,291 | +245.1 (299) | 60,833 | +195.4 | 35,110 | 13 | -72.3 | 19 / 11 / 0 | +130.8 | 24,716 |
| fewest losing days (sum > 0), prior 10 days, top 5, books + shadow accounts | 30 | 24 | **12** | 12 | 305 | 140 | 164 | +302.1 | 103,291 | +245.1 (299) | 60,833 | +195.4 | 35,110 | 13 | -72.3 | 19 / 11 / 0 | +130.8 | 24,716 |
| best win-day ratio (10+ trades), prior 15 days, top 5, pattern books only | 30 | 29 | **15** | 14 | 588 | 285 | 300 | +272.6 | 90,836 | +148.0 (553) | 26,732 | +66.8 | 11,441 | 17 | -59.6 | 16 / 14 / 0 | +95.1 | 20,284 |
| best win-day ratio (10+ trades), prior 15 days, top 5, books + shadow accounts | 30 | 29 | **15** | 14 | 588 | 285 | 300 | +272.6 | 90,836 | +148.0 (553) | 26,732 | +66.8 | 11,441 | 17 | -59.6 | 16 / 14 / 0 | +95.1 | 20,284 |
| best win-day ratio (10+ trades), prior 10 days, top 5, pattern books only | 30 | 29 | **16** | 13 | 698 | 323 | 372 | +300.9 | 85,246 | +164.2 (651) | 22,054 | +56.6 | 7,297 | 20 | -78.2 | 16 / 14 / 0 | -49.1 | 4,358 |
| best win-day ratio (10+ trades), prior 10 days, top 5, books + shadow accounts | 30 | 29 | **16** | 13 | 698 | 323 | 372 | +300.9 | 85,246 | +164.2 (651) | 22,054 | +56.6 | 7,297 | 20 | -78.2 | 16 / 14 / 0 | -49.1 | 4,358 |
| best win-day ratio (10+ trades), prior all days, top 5, books + shadow accounts | 30 | 30 | **17** | 13 | 544 | 249 | 295 | +302.8 | 84,288 | +189.9 (503) | 27,590 | +112.4 | 12,377 | 20 | -49.0 | 16 / 13 / 1 | -17.6 | 5,855 |
| best win-day ratio (10+ trades), prior 15 days, top 2, pattern books only | 30 | 29 | **13** | 16 | 294 | 139 | 154 | +88.3 | 66,152 | +6.8 (287) | 29,980 | -14.6 | 23,455 | 14 | -51.2 | 15 / 13 / 2 | -27.9 | 24,796 |
| best win-day ratio (10+ trades), prior 15 days, top 2, books + shadow accounts | 30 | 29 | **13** | 16 | 294 | 139 | 154 | +88.3 | 66,152 | +6.8 (287) | 29,980 | -14.6 | 23,455 | 14 | -51.2 | 15 / 13 / 2 | -27.9 | 24,796 |
| best win-day ratio (10+ trades), prior all days, top 3, pattern books only | 30 | 29 | **14** | 15 | 320 | 158 | 161 | +158.0 | 65,752 | +88.2 (286) | 32,726 | +46.0 | 21,228 | 16 | -59.6 | 16 / 12 / 2 | -43.8 | 14,163 |
| best win-day ratio (10+ trades), prior all days, top 3, books + shadow accounts | 30 | 29 | **14** | 15 | 320 | 158 | 161 | +158.0 | 65,752 | +88.2 (286) | 32,726 | +46.0 | 21,228 | 16 | -59.6 | 16 / 12 / 2 | -43.8 | 14,163 |
| top by sum of ret %, prior 15 days, top 1, pattern books only | 30 | 28 | **16** | 12 | 535 | 255 | 278 | +196.6 | 65,297 | +55.4 (485) | 16,505 | +9.4 | 9,912 | 18 | -59.1 | 15 / 14 / 1 | +65.4 | 27,255 |
| best win-day ratio (10+ trades), prior 15 days, top 3, pattern books only | 30 | 29 | **13** | 16 | 509 | 243 | 263 | +186.2 | 51,806 | +70.3 (475) | 16,622 | +8.1 | 8,599 | 15 | -59.6 | 16 / 14 / 0 | +1.4 | 12,150 |
| best win-day ratio (10+ trades), prior 15 days, top 3, books + shadow accounts | 30 | 29 | **13** | 16 | 509 | 243 | 263 | +186.2 | 51,806 | +70.3 (475) | 16,622 | +8.1 | 8,599 | 15 | -59.6 | 16 / 14 / 0 | +1.4 | 12,150 |
| fewest losing days (sum > 0), prior 10 days, top 2, pattern books only | 30 | 22 | **11** | 11 | 198 | 86 | 111 | +139.1 | 45,554 | +90.8 (194) | 29,611 | +69.8 | 22,530 | 12 | -69.5 | 17 / 12 / 1 | -46.4 | 11,673 |
| fewest losing days (sum > 0), prior 10 days, top 2, books + shadow accounts | 30 | 22 | **11** | 11 | 198 | 86 | 111 | +139.1 | 45,554 | +90.8 (194) | 29,611 | +69.8 | 22,530 | 12 | -69.5 | 17 / 12 / 1 | -46.4 | 11,673 |
| top by sum of ret %, prior 15 days, top 1, books + shadow accounts | 30 | 30 | **18** | 12 | 553 | 262 | 289 | +162.6 | 41,973 | +27.6 (503) | 10,964 | -30.9 | 5,970 | 20 | -59.1 | 13 / 13 / 4 | +31.4 | 17,519 |
| fewest losing days (sum > 0), prior 10 days, top 3, pattern books only | 30 | 24 | **13** | 11 | 269 | 119 | 149 | +176.1 | 40,832 | +107.8 (263) | 21,729 | +81.9 | 15,713 | 14 | -69.5 | 17 / 13 / 0 | -6.1 | 8,937 |
| fewest losing days (sum > 0), prior 10 days, top 3, books + shadow accounts | 30 | 24 | **13** | 11 | 269 | 119 | 149 | +176.1 | 40,832 | +107.8 (263) | 21,729 | +81.9 | 15,713 | 14 | -69.5 | 17 / 13 / 0 | -6.1 | 8,937 |
| best win-day ratio (10+ trades), prior all days, top 1, pattern books only | 30 | 22 | **10** | 12 | 219 | 97 | 121 | +26.0 | 35,444 | -18.0 (214) | 22,817 | -50.6 | 16,317 | 11 | -59.1 | 18 / 9 / 3 | -89.6 | 15,427 |
| best win-day ratio (10+ trades), prior all days, top 1, books + shadow accounts | 30 | 22 | **10** | 12 | 219 | 97 | 121 | +26.0 | 35,444 | -18.0 (214) | 22,817 | -50.6 | 16,317 | 11 | -59.1 | 18 / 9 / 3 | -89.6 | 15,427 |
| best win-day ratio (10+ trades), prior 10 days, top 3, pattern books only | 30 | 29 | **15** | 14 | 570 | 269 | 299 | +150.6 | 34,156 | +30.0 (546) | 10,547 | -48.9 | 4,571 | 18 | -71.9 | 14 / 16 / 0 | -31.6 | 7,476 |
| best win-day ratio (10+ trades), prior 10 days, top 3, books + shadow accounts | 30 | 29 | **15** | 14 | 570 | 269 | 299 | +150.6 | 34,156 | +30.0 (546) | 10,547 | -48.9 | 4,571 | 18 | -71.9 | 14 / 16 / 0 | -31.6 | 7,476 |
| top by sum of ret %, prior 15 days, top 2, pattern books only | 30 | 30 | **18** | 12 | 642 | 304 | 336 | +201.6 | 33,082 | +33.1 (592) | 6,496 | -23.1 | 3,434 | 22 | -63.5 | 14 / 14 / 2 | -1.8 | 6,754 |
| top by sum of ret %, prior 15 days, top 2, books + shadow accounts | 30 | 30 | **18** | 12 | 662 | 314 | 346 | +204.7 | 29,468 | +50.5 (612) | 6,510 | -27.0 | 2,849 | 23 | -63.5 | 15 / 12 / 3 | +1.3 | 6,016 |
| best win-day ratio (10+ trades), prior 10 days, top 2, pattern books only | 30 | 25 | **14** | 11 | 431 | 190 | 240 | +38.7 | 26,436 | -36.2 (406) | 12,941 | -112.2 | 5,773 | 16 | -59.1 | 13 / 16 / 1 | -89.1 | 8,760 |
| best win-day ratio (10+ trades), prior 10 days, top 2, books + shadow accounts | 30 | 25 | **14** | 11 | 431 | 190 | 240 | +38.7 | 26,436 | -36.2 (406) | 12,941 | -112.2 | 5,773 | 16 | -59.1 | 13 / 16 / 1 | -89.1 | 8,760 |
| fewest losing days (sum > 0), prior 15 days, top 3, pattern books only | 30 | 20 | **13** | 7 | 172 | 77 | 95 | +79.7 | 22,949 | +47.0 (167) | 16,901 | +19.5 | 12,402 | 14 | -67.5 | 16 / 14 / 0 | -69.5 | 8,254 |
| fewest losing days (sum > 0), prior 15 days, top 3, books + shadow accounts | 30 | 20 | **13** | 7 | 172 | 77 | 95 | +79.7 | 22,949 | +47.0 (167) | 16,901 | +19.5 | 12,402 | 14 | -67.5 | 16 / 14 / 0 | -69.5 | 8,254 |
| top by sum of ret %, prior 10 days, top 2, pattern books only | 30 | 29 | **19** | 10 | 692 | 330 | 360 | +133.4 | 20,083 | -64.4 (653) | 2,902 | -108.8 | 1,749 | 21 | -59.1 | 12 / 15 / 3 | -158.7 | 3,332 |
| fewest losing days (sum > 0), prior 10 days, top 1, pattern books only | 30 | 17 | **8** | 9 | 116 | 47 | 68 | -88.4 | 16,386 | -119.7 (113) | 12,267 | -129.0 | 10,806 | 9 | -63.6 | 18 / 12 / 0 | -159.6 | 8,755 |
| fewest losing days (sum > 0), prior 10 days, top 1, books + shadow accounts | 30 | 17 | **8** | 9 | 116 | 47 | 68 | -88.4 | 16,386 | -119.7 (113) | 12,267 | -129.0 | 10,806 | 9 | -63.6 | 18 / 12 / 0 | -159.6 | 8,755 |
| fewest losing days (sum > 0), prior 15 days, top 5, pattern books only | 30 | 27 | **16** | 11 | 289 | 128 | 159 | +12.9 | 7,425 | -29.9 (283) | 4,902 | -88.2 | 2,647 | 19 | -63.8 | 17 / 12 / 1 | -86.0 | 4,367 |
| fewest losing days (sum > 0), prior 15 days, top 5, books + shadow accounts | 30 | 27 | **16** | 11 | 289 | 128 | 159 | +12.9 | 7,425 | -29.9 (283) | 4,902 | -88.2 | 2,647 | 19 | -63.8 | 17 / 12 / 1 | -86.0 | 4,367 |
| top by sum of ret %, prior 10 days, top 1, pattern books only | 30 | 29 | **19** | 10 | 553 | 259 | 291 | -78.4 | 6,969 | -234.9 (517) | 1,519 | -272.0 | 987 | 21 | -59.1 | 13 / 15 / 2 | -218.3 | 2,442 |
| fewest losing days (sum > 0), prior 15 days, top 2, pattern books only | 30 | 16 | **11** | 5 | 120 | 53 | 67 | -65.2 | 6,437 | -84.9 (115) | 5,401 | -107.2 | 4,158 | 11 | -71.3 | 16 / 14 / 0 | -215.6 | 2,327 |
| fewest losing days (sum > 0), prior 15 days, top 2, books + shadow accounts | 30 | 16 | **11** | 5 | 120 | 53 | 67 | -65.2 | 6,437 | -84.9 (115) | 5,401 | -107.2 | 4,158 | 11 | -71.3 | 16 / 14 / 0 | -215.6 | 2,327 |
| fewest losing days (sum > 0), prior all days, top 1, pattern books only | 30 | 9 | **7** | 2 | 97 | 41 | 56 | -85.8 | 6,130 | -100.7 (94) | 5,379 | -119.8 | 4,294 | 7 | -77.0 | 15 / 15 / 0 | -283.4 | 2,230 |
| fewest losing days (sum > 0), prior all days, top 1, books + shadow accounts | 30 | 9 | **7** | 2 | 97 | 41 | 56 | -85.8 | 6,130 | -100.7 (94) | 5,379 | -119.8 | 4,294 | 7 | -77.0 | 15 / 15 / 0 | -283.4 | 2,230 |
| fewest losing days (sum > 0), prior 15 days, top 1, pattern books only | 30 | 10 | **8** | 2 | 75 | 29 | 46 | -159.9 | 6,061 | -178.9 (73) | 5,077 | -186.2 | 4,597 | 8 | -77.0 | 15 / 15 / 0 | -242.9 | 4,412 |
| fewest losing days (sum > 0), prior 15 days, top 1, books + shadow accounts | 30 | 10 | **8** | 2 | 75 | 29 | 46 | -159.9 | 6,061 | -178.9 (73) | 5,077 | -186.2 | 4,597 | 8 | -77.0 | 15 / 15 / 0 | -242.9 | 4,412 |
| top by sum of ret %, prior 10 days, top 2, books + shadow accounts | 30 | 29 | **18** | 11 | 633 | 299 | 331 | -52.4 | 4,503 | -229.5 (594) | 787 | -274.0 | 480 | 21 | -59.1 | 12 / 15 / 3 | -217.3 | 1,063 |
| fewest losing days (sum > 0), prior all days, top 5, pattern books only | 30 | 23 | **14** | 9 | 209 | 92 | 116 | -64.4 | 3,942 | -93.6 (201) | 3,013 | -137.6 | 1,856 | 16 | -63.2 | 16 / 13 / 1 | -126.2 | 2,251 |
| fewest losing days (sum > 0), prior all days, top 5, books + shadow accounts | 30 | 23 | **14** | 9 | 209 | 92 | 116 | -64.4 | 3,942 | -93.6 (201) | 3,013 | -137.6 | 1,856 | 16 | -63.2 | 16 / 13 / 1 | -126.2 | 2,251 |
| top by sum of ret %, prior 10 days, top 1, books + shadow accounts | 30 | 29 | **19** | 10 | 524 | 243 | 279 | -167.6 | 3,913 | -289.4 (488) | 1,170 | -351.0 | 613 | 22 | -59.1 | 14 / 14 / 2 | -280.1 | 1,390 |
| top by sum of ret %, prior 10 days, top 3, pattern books only | 30 | 29 | **19** | 10 | 768 | 371 | 396 | +30.0 | 3,816 | -156.5 (718) | 621 | -238.8 | 253 | 23 | -66.5 | 12 / 15 / 3 | -242.9 | 809 |
| top by sum of ret %, prior 15 days, top 3, books + shadow accounts | 30 | 30 | **19** | 11 | 711 | 332 | 378 | +43.7 | 3,607 | -94.6 (658) | 949 | -205.2 | 291 | 23 | -71.5 | 12 / 15 / 3 | -117.8 | 1,133 |
| top by sum of ret %, prior 10 days, top 5, books + shadow accounts | 30 | 30 | **18** | 12 | 867 | 408 | 459 | +159.6 | 3,491 | +10.1 (807) | 817 | -143.8 | 162 | 23 | -66.5 | 13 / 15 / 2 | -122.5 | 873 |
| top by sum of ret %, prior 10 days, top 3, books + shadow accounts | 30 | 29 | **18** | 11 | 734 | 347 | 386 | -16.5 | 1,984 | -179.5 (684) | 399 | -273.4 | 148 | 21 | -66.5 | 12 / 15 / 3 | -285.9 | 446 |
| fewest losing days (sum > 0), prior all days, top 2, pattern books only | 30 | 15 | **12** | 3 | 135 | 55 | 80 | -207.0 | 1,659 | -220.6 (130) | 1,474 | -254.2 | 1,012 | 12 | -79.8 | 14 / 16 / 0 | -349.9 | 631 |
| fewest losing days (sum > 0), prior all days, top 2, books + shadow accounts | 30 | 15 | **12** | 3 | 135 | 55 | 80 | -207.0 | 1,659 | -220.6 (130) | 1,474 | -254.2 | 1,012 | 12 | -79.8 | 14 / 16 / 0 | -349.9 | 631 |
| top by sum of ret %, prior 15 days, top 5, pattern books only | 30 | 30 | **19** | 11 | 897 | 425 | 469 | -50.7 | 1,328 | -228.3 (843) | 237 | -364.7 | 56 | 22 | -77.0 | 14 / 15 / 1 | -267.7 | 334 |
| top by sum of ret %, prior all days, top 1, pattern books only | 30 | 28 | **18** | 10 | 549 | 264 | 285 | -71.6 | 1,217 | -97.5 (499) | 1,005 | -263.7 | 173 | 18 | -77.0 | 14 / 16 / 0 | -270.7 | 297 |
| top by sum of ret %, prior all days, top 1, books + shadow accounts | 30 | 28 | **18** | 10 | 549 | 264 | 285 | -71.6 | 1,217 | -97.5 (499) | 1,005 | -263.7 | 173 | 18 | -77.0 | 14 / 16 / 0 | -270.7 | 297 |
| top by sum of ret %, prior 15 days, top 5, books + shadow accounts | 30 | 30 | **20** | 10 | 910 | 435 | 472 | -38.6 | 1,179 | -212.2 (856) | 217 | -357.1 | 47 | 23 | -77.0 | 13 / 15 / 2 | -216.4 | 319 |
| fewest losing days (sum > 0), prior all days, top 3, pattern books only | 30 | 18 | **14** | 4 | 143 | 59 | 84 | -242.6 | 915 | -258.5 (136) | 796 | -292.6 | 541 | 14 | -74.7 | 13 / 17 / 0 | -385.5 | 348 |
| fewest losing days (sum > 0), prior all days, top 3, books + shadow accounts | 30 | 18 | **14** | 4 | 143 | 59 | 84 | -242.6 | 915 | -258.5 (136) | 796 | -292.6 | 541 | 14 | -74.7 | 13 / 17 / 0 | -385.5 | 348 |
| top by sum of ret %, prior all days, top 2, books + shadow accounts | 30 | 30 | **20** | 10 | 590 | 278 | 312 | -58.6 | 852 | -98.0 (540) | 607 | -265.1 | 104 | 20 | -77.0 | 12 / 18 / 0 | -275.7 | 186 |
| top by sum of ret %, prior all days, top 2, pattern books only | 30 | 30 | **20** | 10 | 589 | 278 | 311 | -111.4 | 651 | -152.3 (539) | 464 | -317.5 | 80 | 20 | -77.0 | 12 / 18 / 0 | -328.6 | 143 |
| top by sum of ret %, prior 10 days, top 5, pattern books only | 30 | 30 | **20** | 10 | 880 | 413 | 467 | -73.7 | 514 | -232.2 (820) | 110 | -381.7 | 23 | 24 | -84.2 | 13 / 15 / 2 | -241.3 | 139 |
| top by sum of ret %, prior 15 days, top 3, pattern books only | 30 | 30 | **21** | 9 | 711 | 324 | 386 | -195.1 | 453 | -340.8 (658) | 113 | -443.9 | 36 | 24 | -71.5 | 10 / 18 / 2 | -396.3 | 134 |
| top by sum of ret %, prior all days, top 3, books + shadow accounts | 30 | 30 | **20** | 10 | 603 | 281 | 322 | -138.4 | 347 | -182.7 (550) | 237 | -349.5 | 40 | 21 | -77.0 | 12 / 18 / 0 | -314.8 | 96 |
| top by sum of ret %, prior all days, top 5, pattern books only | 30 | 30 | **23** | 7 | 691 | 327 | 364 | -137.3 | 286 | -199.0 (637) | 176 | -379.2 | 25 | 25 | -76.9 | 11 / 19 / 0 | -333.9 | 64 |
| top by sum of ret %, prior all days, top 3, pattern books only | 30 | 30 | **20** | 10 | 602 | 281 | 321 | -190.4 | 268 | -235.6 (549) | 185 | -401.1 | 31 | 21 | -77.0 | 12 / 18 / 0 | -366.8 | 74 |
| top by sum of ret %, prior all days, top 5, books + shadow accounts | 30 | 30 | **23** | 7 | 660 | 309 | 351 | -140.6 | 252 | -193.7 (606) | 161 | -371.6 | 24 | 25 | -77.1 | 11 / 19 / 0 | -337.2 | 56 |

Against the live account (losing days 17 of 30, sum +97.4 %, 1 lakh -> 27,693, with cost stand-in 14,312):

- recipes with FEWER losing days than live: 48 of 72; the same or more: 24.
- recipes with a higher sum of ret % than live: 30 of 72.
- recipes that compound to more than live (rule price): 32; to more than 1 lakh: 9; to more than 1 lakh with the cost stand-in: 2.
- recipes better than live on MORE days than worse: 38; better on at least 18 of the 30 days: 8.
- recipes still above 1 lakh after removing their own two best days: 2.
- the middle recipe ends at 21,516; the worst at 252; the best at 423,253.

### 2c. Which part of a recipe matters (average over the recipes that share it)

| shared part | recipes | average losing days of 30 | average trades | average sum % (rule price) | middle 1 lakh compounded (rule price) | average sum % (cost stand-in) | middle 1 lakh compounded (cost stand-in) | recipes that beat live | recipes above 1 lakh with cost stand-in |
|---|---|---|---|---|---|---|---|---|---|
| ranking: top by sum | 24 | 19.2 | 671 | -19.2 | 1,656 | -254.1 | 168 | 4 | 0 |
| ranking: fewest losing days | 24 | 11.6 | 177 | -16.9 | 6,931 | -79.0 | 4,445 | 6 | 0 |
| ranking: win-day ratio | 24 | 12.8 | 398 | +175.7 | 75,220 | +36.4 | 16,317 | 22 | 2 |
| look-back 10 days | 24 | 14.4 | 467 | +92.1 | 30,296 | -71.2 | 6,535 | 12 | 0 |
| look-back 15 days | 24 | 14.1 | 414 | +75.3 | 26,209 | -69.7 | 5,284 | 12 | 2 |
| look-back all days | 24 | 15.0 | 365 | -27.8 | 2,801 | -155.6 | 1,434 | 8 | 0 |
| pool of 1 | 18 | 11.3 | 271 | +2.4 | 16,386 | -92.5 | 7,941 | 8 | 2 |
| pool of 2 | 18 | 14.4 | 376 | +41.3 | 26,436 | -90.4 | 4,158 | 8 | 0 |
| pool of 3 | 18 | 15.6 | 450 | +30.5 | 22,949 | -126.9 | 4,571 | 8 | 0 |
| pool of 5 | 18 | 16.8 | 565 | +111.9 | 7,425 | -85.8 | 2,647 | 8 | 0 |
| pattern books only | 36 | 14.6 | 417 | +43.9 | 21,516 | -102.1 | 4,584 | 16 | 1 |
| books + shadow accounts | 36 | 14.5 | 414 | +49.2 | 19,668 | -95.7 | 4,584 | 16 | 1 |

### 2d. Is choosing on the past better than choosing blindly?

300 accounts were run that pick their pool at RANDOM each morning from the eligible pattern books (same days, same simulation). If the recipes' ranking has skill, they should sit well above these.

| blind account | runs | middle losing days of 30 | middle sum % (rule price) | middle 1 lakh compounded (rule price) | best-tenth mark | blind runs that beat the live account | recipes of that size above the blind middle (compounded) | recipes above the blind best-tenth mark | recipes above the blind middle (sum %) |
|---|---|---|---|---|---|---|---|---|---|
| random pool of 1 | 300 | 14 | +56.1 | 44,802 | 314,434 | 195 of 300 | 3 of 9 | 1 of 9 | 3 of 9 |
| random pool of 3 | 300 | 18 | +84.3 | 15,022 | 175,626 | 113 of 300 | 5 of 9 | 0 of 9 | 4 of 9 |

## 3. Simple rules on top, tested the same walk-forward way

Each rule's settings for a day come from days before it only. `rest after 2nd loss` = a book is rested for the session once its own record shows two losing trades that day. `adaptive` = the same, but applied only to books whose trades after a second loss lost money on prior days. `skip losing time window` = skip a book inside any of five fixed windows (09:15-09:45, 09:45-11:00, 11:00-13:00, 13:00-15:00, after 15:00) where its prior trades (5+) summed to a loss. `daily cap` = keep only the book's first 1, 2, 3 or 5 trades of the day, whichever did best on prior days (no cap if none beat taking everything). `expiry split` = rank the books on prior expiry days for an expiry day and on prior other days otherwise (falls back to the plain ranking when under 3 such days are on file). Rule prices unless stated.

| rule | recipes tested | recipes with FEWER losing days | recipes with MORE losing days | recipes compounding higher (rule price) | recipes compounding higher (cost stand-in) | recipes with higher sum % | average change in sum % | middle change in sum % | average change in trades | on today's pool | on c20_9y alone | on apex_edge alone |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rest after 2nd loss (always) | 72 | 55 | 10 | 65 | 70 | 48 | +81.7 | +102.0 | -304.9 | 16->12 losing days; 224->140 trades; +398.0->+418.0 %; 208,170->1,088,449 | 14->13 losing days; 170->79 trades; +211.2->+209.4 %; 50,314->265,690 | 5->6 losing days; 72->62 trades; +288.9->+220.9 %; 970,139->540,452 |
| rest after 2nd loss (adaptive) | 72 | 3 | 12 | 12 | 16 | 12 | -6.7 | +0.0 | -9.4 | 16->16 losing days; 224->213 trades; +398.0->+436.5 %; 208,170->414,224 | 14->14 losing days; 170->170 trades; +211.2->+211.2 %; 50,314->50,314 | 5->5 losing days; 72->72 trades; +288.9->+288.9 %; 970,139->970,139 |
| skip losing time window | 72 | 31 | 16 | 54 | 59 | 51 | +30.8 | +23.3 | -51.9 | 16->13 losing days; 224->183 trades; +398.0->+448.3 %; 208,170->582,416 | 14->14 losing days; 170->131 trades; +211.2->+312.1 %; 50,314->241,656 | 5->5 losing days; 72->64 trades; +288.9->+277.5 %; 970,139->940,090 |
| daily cap | 72 | 6 | 30 | 24 | 28 | 23 | -38.9 | -9.9 | -21.5 | 16->16 losing days; 224->192 trades; +398.0->+341.6 %; 208,170->227,947 | 14->14 losing days; 170->170 trades; +211.2->+211.2 %; 50,314->50,314 | 5->6 losing days; 72->66 trades; +288.9->+259.2 %; 970,139->737,218 |
| expiry split | 72 | 29 | 31 | 52 | 33 | 57 | +180.1 | +176.7 | +258.1 | n/a | n/a | n/a |

Best single (recipe + rule) of the 360 tried: fewest losing days (sum > 0), prior 10 days, top 3, books + shadow accounts + expiry split: 

| design | days | days traded | LOSING days (rule price) | winning days | trades | won | lost | sum ret % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded; trades covered) | 1 lakh compounded (ask/bid mix) | sum % (with cost stand-in) | 1 lakh compounded (with cost stand-in) | losing days (with cost stand-in) | worst day % | days better / worse / same as live | sum % without its best 2 days | 1 lakh without its best 2 days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fewest losing days (sum > 0), prior 10 days, top 3, books + shadow accounts + expiry split | 30 | 27 | **12** | 15 | 656 | 327 | 328 | +666.4 | 1,036,219 | +512.1 (592) | 242,044 | +436.8 | 103,348 | 13 | -77.2 | 17 / 13 / 0 | +338.2 | 84,491 |
| the same recipe without the rule | 30 | 24 | **13** | 11 | 269 | 119 | 149 | +176.1 | 40,832 | +107.8 (263) | 21,729 | +81.9 | 15,713 | 14 | -69.5 | 17 / 13 / 0 | -6.1 | 8,937 |

## 4. More trades: what the account could not take while it was holding

### 4a. The live account's own `occupied` skips (from its journal), judged by what the skipped book did with the same signal in its own record

| skipped book | account was holding a trade from | signals skipped | found in the book's own record | of those won | their sum ret % (rule price) |
|---|---|---|---|---|---|
| t28_fill | adv_expand | 7 | 7 | 5 | +36.1 |
| apex_edge | ts_c20_9y | 7 | 7 | 4 | +51.4 |
| c20_9t | c20_9y | 6 | 6 | 4 | +25.1 |
| c20_9y | adv_expand | 6 | 6 | 3 | +9.4 |
| t28_fwd | adv_expand | 6 | 6 | 4 | +22.4 |
| c20_9s | adv_expand | 5 | 5 | 2 | -3.1 |
| c20_9v | adv_expand | 5 | 5 | 2 | -3.1 |
| c20_9x | adv_expand | 5 | 5 | 2 | -3.1 |
| c20_9t | adv_expand | 5 | 5 | 2 | +8.3 |
| adv_expand | t28_fill | 4 | 4 | 0 | -31.1 |
| ts_c20_9y | apex_edge | 4 | 4 | 3 | +13.6 |
| t28_fill | t28_fwd | 3 | 3 | 1 | -10.2 |
| c20_9y | c20_9t | 2 | 2 | 0 | -25.2 |
| c20_9s | c20_9t | 2 | 2 | 0 | -25.2 |
| c20_9v | c20_9t | 2 | 2 | 0 | -25.2 |
| c20_9x | c20_9t | 2 | 2 | 0 | -25.2 |
| c20_9s | c20_9y | 2 | 2 | 1 | +2.6 |
| adv_expand | c20_9y | 2 | 2 | 0 | -30.2 |
| t28_fwd | c20_9y | 2 | 2 | 0 | -13.2 |
| t28_fwd | t28_fill | 2 | 2 | 2 | +3.9 |
| adv_expand | t28_fwd | 2 | 2 | 0 | -30.4 |
| t28_fill | apex_edge | 2 | 2 | 1 | +9.1 |
| c20_9y | c20_9s | 1 | 1 | 0 | -3.4 |
| c20_9s | c20_9v | 1 | 1 | 1 | +13.5 |
| c20_9y | c20_9v | 1 | 1 | 1 | +10.3 |
| t28_fill | c20_9y | 1 | 1 | 0 | -6.3 |
| adv_expand | c20_9t | 1 | 1 | 0 | -9.6 |
| c20_9y | t28_fwd | 1 | 1 | 0 | -12.0 |
| c20_9s | t28_fwd | 1 | 1 | 0 | -12.0 |
| c20_9v | t28_fwd | 1 | 1 | 0 | -12.0 |
| c20_9x | t28_fwd | 1 | 1 | 0 | -12.0 |
| c20_9t | t28_fwd | 1 | 1 | 0 | -10.6 |
| c20_9y | t28_fill | 1 | 1 | 1 | +13.7 |
| t28_fill | t28_dur20 | 1 | 1 | 0 | -1.1 |
| noise_brk | spot_orb45 | 1 | 1 | 1 | +2.5 |
| ts_c20_9y | spot_orb45 | 1 | 1 | 1 | +59.1 |
| noise_brk | apex_edge | 1 | 1 | 1 | +4.9 |
| spot_orb45 | noise_brk | 1 | 1 | 0 | -9.9 |

All together: 99 skipped signals, 99 found: 42 won, sum -28.4 % at rule prices. A second all-in account is not allowed, so this is only the size of what was passed up, not something that could have been added.

### 4b. Switching to a higher-ranked book's fresh signal, and putting the shorter-holding book first

`switch` = when a higher-ranked book of the pool signals while the account holds a lower-ranked book's trade, the held trade is closed at that moment and the new one taken. The held contract's price at that moment is known from the record only when some book bought or sold that same contract within 15 seconds (or the new signal is in the same contract); where it is not known the switch is skipped and counted. `shorter first` = the pool's priority is re-ordered each morning so the book with the shortest typical holding time on prior days goes first (holding time cannot be known at entry, so the prior typical time is used). Rule prices; every extra trade also pays the cost stand-in in the last columns.

| variant | recipes with 2+ books | average change in trades | average change in sum % | middle change in sum % | recipes with fewer losing days | recipes with more losing days | recipes compounding higher (rule price) | recipes compounding higher (cost stand-in) | switches over all recipes | on today's pool | on today's pool with apex_edge first (hindsight order) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| switch | 54 | +52.0 | -3.0 | -1.5 | 20 | 5 | 22 | 16 | 2190 done, 639 skipped (price not on record) | 224->242 trades; 16->17 losing days; +398.0->+261.2 %; 208,170->63,825; switches 15, unknown 8 | 224->249 trades; 16->16 losing days; +398.0->+390.0 %; 208,170->233,000; switches 21, unknown 3 |
| shorter first | 54 | +3.8 | -24.3 | -4.4 | 1 | 18 | 10 | 10 | 0 done, 0 skipped (price not on record) | 224->224 trades; 16->16 losing days; +398.0->+398.0 %; 208,170->208,170; switches 0, unknown 0 | 224->224 trades; 16->16 losing days; +398.0->+398.0 %; 208,170->208,170; switches 0, unknown 0 |
| shorter first + switch | 54 | +69.3 | -47.7 | -42.7 | 18 | 11 | 18 | 16 | 2444 done, 885 skipped (price not on record) | 224->252 trades; 16->17 losing days; +398.0->+289.1 %; 208,170->96,319; switches 21, unknown 5 | 224->252 trades; 16->17 losing days; +398.0->+289.1 %; 208,170->96,319; switches 21, unknown 5 |

Trades of the pool's own books that the one-position account could not take because it was holding (30 days):

| pool | trades taken | trades it could not take | of those won | their sum ret % (rule price) |
|---|---|---|---|---|
| today's pool (ts_c20_9y > spot_orb45 > apex_edge > noise_brk) | 224 | 53 | 29 | +112.1 |
| HINDSIGHT: apex_edge > spot_orb45 | 93 | 9 | 5 | -32.4 |
| HINDSIGHT: apex_edge > spot_orb45 > c20_9y | 221 | 51 | 27 | +187.3 |
| HINDSIGHT: apex_edge > spot_orb45 > ts_c20_9y > noise_brk (today's pool, apex first) | 224 | 53 | 29 | +112.1 |
| best win-day ratio (10+ trades), prior 15 days, top 1, pattern books only | 114 | 0 | 0 | +0.0 |
| best win-day ratio (10+ trades), prior 15 days, top 1, books + shadow accounts | 114 | 0 | 0 | +0.0 |
| best win-day ratio (10+ trades), prior 10 days, top 1, pattern books only | 187 | 0 | 0 | +0.0 |
| best win-day ratio (10+ trades), prior 10 days, top 1, books + shadow accounts | 187 | 0 | 0 | +0.0 |
| best win-day ratio (10+ trades), prior all days, top 2, pattern books only | 303 | 68 | 28 | -54.6 |

## 5. Does a book's record in one half of the days tell you its record in the other half?

| split | names (15+ days, 10+ trades) | count | rank correlation: sum ret % | rank correlation: ret % per day | rank correlation: losing-day share | books in the top 10 of BOTH halves | top 10 of half A that also made money in half B | their average sum % in half B | average sum % of ALL books in half B |
|---|---|---|---|---|---|---|---|---|---|
| odd days against even days | pattern books | 118 | -0.04 | +0.06 | +0.54 | 2 | 7 of 10 | +27.7 | +50.7 |
| odd days against even days | all names | 144 | -0.15 | -0.07 | +0.51 | 0 | 5 of 10 | -19.7 | +48.6 |
| first half against second half (by date) | pattern books | 118 | -0.34 | -0.32 | +0.50 | 0 | 1 of 10 | -59.7 | -12.8 |
| first half against second half (by date) | all names | 144 | -0.35 | -0.34 | +0.50 | 0 | 1 of 10 | -52.6 | -14.3 |

Rank correlation runs from -1 (the order reverses) through 0 (no relation) to +1 (the same order). Books are near-copies of one another in families, so even these figures overstate the agreement.

| top 10 on ODD days (sum ret %) | odd-days sum % | losing days | the same book on EVEN days: sum % | losing days | its rank on even days |
|---|---|---|---|---|---|
| spot_ft_prem10 | +579.7 | 10 of 21 | -257.9 | 13 of 20 | 116 |
| c20_9v | +237.7 | 6 of 18 | +13.3 | 9 of 17 | 86 |
| adv_expand | +235.8 | 6 of 11 | -67.9 | 8 of 10 | 110 |
| c20_9t | +190.4 | 6 of 18 | -99.0 | 10 of 17 | 114 |
| p05_adaptive | +175.4 | 6 of 15 | +76.2 | 7 of 14 | 46 |
| c20_9s | +168.7 | 6 of 17 | +102.9 | 9 of 16 | 29 |
| c20_9x_r002 | +147.1 | 1 of 15 | +63.1 | 2 of 15 | 55 |
| sq_expand | +140.1 | 7 of 13 | +31.1 | 6 of 12 | 74 |
| apex_edge | +136.2 | 4 of 19 | +200.9 | 5 of 19 | 7 |
| t28_fill | +133.4 | 8 of 19 | +214.0 | 7 of 18 | 6 |

## 6. Day by day: live account, today's pool, and the recipes worth naming

| day | expiry day | LIVE trades | day % | today's pool trades | day % | apex_edge alone trades | day % | c20_9y alone trades | day % | A: best win-day ratio (10+ trades), prior 15 days, top 1, pattern books only trades | day % | B: best win-day ratio (10+ trades), prior 15 days, top 1, pattern books only trades | day % | C: best win-day ratio (10+ trades), prior 15 days, top 1, pattern books only trades | day % | A's pool that day | B's pool that day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-09 | yes | 12 | +65.0 | 1 | -10.6 | 1 | -10.6 | 12 | +30.9 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | spot_orb45 | spot_orb45 |
| 2026-11-11 |  | 4 | +10.4 | 3 | +20.4 | 2 | +5.0 | 3 | -5.1 | 1 | +14.6 | 1 | +14.6 | 1 | +14.6 | spot_orb45 | spot_orb45 |
| 2026-11-12 |  | 3 | +4.3 | 1 | -37.1 | 1 | +1.0 | 3 | +4.0 | 1 | -37.1 | 1 | -37.1 | 1 | -37.1 | spot_orb45 | spot_orb45 |
| 2026-11-13 |  | 3 | -28.7 | 3 | -10.8 | 2 | +9.0 | 3 | -28.7 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | m2.0_s0.5_trend | m2.0_s0.5_trend |
| 2026-11-16 |  | 1 | -14.9 | 1 | -12.0 | 1 | +1.4 | 1 | -14.9 | 2 | -4.9 | 2 | -4.9 | 2 | -4.9 | m1.5_s0.6 | m1.5_s0.6 |
| 2026-11-17 | yes | 10 | +289.2 | 9 | +443.9 | 3 | +32.6 | 9 | +358.3 | 10 | +17.6 | 10 | +17.6 | 10 | +17.6 | t28_fill | t28_fill |
| 2026-11-18 |  | 6 | -24.7 | 8 | -5.0 | 4 | +1.5 | 6 | -24.7 | 13 | +19.3 | 13 | +19.3 | 13 | +19.3 | t28_fill | t28_fill |
| 2026-11-19 |  | 1 | +17.0 | 4 | +42.6 | 2 | +8.0 | 1 | +17.0 | 18 | +2.4 | 18 | +2.4 | 18 | +2.4 | t28_fill | t28_fill |
| 2026-11-20 |  | 4 | -32.8 | 5 | +50.2 | 3 | +72.3 | 3 | -21.8 | 19 | +17.8 | 19 | +17.8 | 19 | +17.8 | t28_fill | t28_fill |
| 2026-11-23 | yes | 30 | -64.8 | 23 | -64.9 | 3 | +28.6 | 21 | -67.5 | 3 | +28.6 | 3 | +28.6 | 3 | +28.6 | apex_edge | apex_edge |
| 2026-11-25 |  | 10 | +4.7 | 6 | +58.2 | 5 | +41.2 | 5 | +10.2 | 5 | +41.2 | 5 | +41.2 | 5 | +41.2 | apex_edge | apex_edge |
| 2026-11-26 |  | 7 | -5.9 | 6 | +28.8 | 4 | +13.3 | 3 | +20.4 | 4 | +13.3 | 4 | +13.3 | 4 | +13.3 | apex_edge | apex_edge |
| 2026-11-27 |  | 5 | +22.4 | 7 | +56.9 | 5 | +15.6 | 1 | +15.5 | 5 | +15.6 | 5 | +15.6 | 5 | +15.6 | apex_edge | apex_edge |
| 2026-11-30 |  | 1 | +7.9 | 1 | +7.9 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | apex_edge | apex_edge |
| 2026-12-01 | yes | 1 | -20.2 | 17 | +120.9 | 0 | +0.0 | 16 | +131.3 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | apex_edge | apex_edge |
| 2026-12-02 |  | 3 | -3.5 | 5 | +16.5 | 0 | +0.0 | 2 | +16.8 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | apex_edge | apex_edge |
| 2026-12-03 |  | 2 | -15.8 | 2 | -15.8 | 0 | +0.0 | 1 | -6.4 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | apex_edge | apex_edge |
| 2026-12-04 |  | 6 | -3.7 | 9 | -21.1 | 4 | -0.5 | 4 | -13.4 | 4 | -0.5 | 4 | -0.5 | 4 | -0.5 | apex_edge | apex_edge |
| 2026-12-07 |  | 4 | +3.1 | 4 | +3.1 | 1 | +19.6 | 2 | -27.0 | 1 | +19.6 | 1 | +19.6 | 1 | +19.6 | apex_edge | apex_edge |
| 2026-12-08 | yes | 13 | +80.5 | 20 | -4.8 | 4 | +15.9 | 17 | +18.9 | 4 | +15.9 | 4 | +15.9 | 4 | +15.9 | apex_edge | apex_edge |
| 2026-12-09 |  | 9 | -9.2 | 9 | -9.2 | 0 | +0.0 | 3 | -21.1 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | apex_edge | apex_edge |
| 2026-12-10 |  | 3 | -13.6 | 3 | -13.6 | 1 | -10.1 | 2 | +18.8 | 1 | -10.1 | 1 | -10.1 | 1 | -10.1 | apex_edge | apex_edge |
| 2026-12-11 |  | 6 | +20.6 | 7 | +20.8 | 3 | +2.6 | 3 | +46.8 | 3 | +2.6 | 3 | +2.6 | 3 | +2.6 | apex_edge | apex_edge |
| 2026-12-14 |  | 6 | -28.3 | 7 | -21.1 | 3 | +5.3 | 4 | -2.1 | 3 | +5.3 | 3 | +5.3 | 3 | +5.3 | apex_edge | apex_edge |
| 2026-12-15 | yes | 15 | -19.3 | 20 | -44.8 | 4 | +16.4 | 19 | -44.8 | 4 | +16.4 | 4 | +16.4 | 4 | +16.4 | apex_edge | apex_edge |
| 2026-12-16 |  | 1 | +1.9 | 5 | -19.7 | 2 | -12.9 | 2 | +9.8 | 2 | -12.9 | 2 | -12.9 | 2 | -12.9 | apex_edge | apex_edge |
| 2026-12-17 |  | 5 | -38.4 | 8 | -21.3 | 3 | +1.5 | 3 | +2.5 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | spot_dc12_t12_r002 | spot_dc12_t12_r002 |
| 2026-12-18 |  | 5 | +5.0 | 8 | +27.5 | 3 | +13.8 | 3 | +5.4 | 3 | +13.8 | 3 | +13.8 | 3 | +13.8 | apex_edge | apex_edge |
| 2026-12-21 |  | 3 | -15.9 | 3 | +50.4 | 0 | +0.0 | 2 | -28.2 | 0 | +0.0 | 0 | +0.0 | 0 | +0.0 | apex_edge | apex_edge |
| 2026-12-22 | yes | 6 | -35.3 | 19 | -65.3 | 8 | -0.9 | 16 | -66.1 | 8 | -0.9 | 8 | -0.9 | 8 | -0.9 | apex_edge | apex_edge |

(Day % at rule prices, all-in, compounding inside the day. A = the recipe that ended highest; B = the recipe with the best combined rank on four counts (compounded at rule price, compounded with the cost stand-in, losing days, compounded without its two best days); C = the recipe with the fewest losing days.)

### What each recipe would hold tomorrow (chosen on all 46 sessions to 22 Dec)

|  | recipe | pool for the next session, in priority order |
|---|---|---|
| A | best win-day ratio (10+ trades), prior 15 days, top 1, pattern books only | spot_dc12_t12_r002 |
| B | best win-day ratio (10+ trades), prior 15 days, top 1, pattern books only | spot_dc12_t12_r002 |
| C | best win-day ratio (10+ trades), prior 15 days, top 1, pattern books only | spot_dc12_t12_r002 |
|  | top by sum of ret %, prior 15 days, top 5, pattern books only | fade_switch > fade_switch_r002 > adv_expand > straddle_spike > spot_dc12_t12_r002 |
|  | top by sum of ret %, prior all days, top 5, pattern books only | edge_bracket_only > t28_fill > apex_edge > spot_ft_prem10 > c20_9y |
|  | fewest losing days (sum > 0), prior 15 days, top 5, pattern books only | spot_pb45_r002 > spot_dc12_t12_r002 > m1.5_s0.4_r002 > straddle_spike > itm_vw |
|  | fewest losing days (sum > 0), prior all days, top 5, pattern books only | gap3_s0.4_r002 > spot_pb45_r002 > c20_9x_r002 > spot_orb45_r002 > spot_dc12_t12_r002 |
|  | best win-day ratio (10+ trades), prior 15 days, top 5, pattern books only | spot_dc12_t12_r002 > straddle_spike > p02_ctl_mom > futures_only > noise_brk |
|  | best win-day ratio (10+ trades), prior all days, top 5, pattern books only | apex_edge > spot_dc12_t12_r002 > spot_pb45_r002 > spot_orb45_r003 > spot_orb45 |

