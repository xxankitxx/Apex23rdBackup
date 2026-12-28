## 7. Follow-up: the candidates for tomorrow, and whether they hold in both halves of the period

These designs were put together AFTER seeing sections 1-5, so the 30-day rows are in-sample. Two things make some rows more honest than that: (i) the rest rule has no setting fitted to the data, and (ii) today's pool was fixed on 1-2 Dec, so its rows for 2-22 Dec are days it was not chosen on.

| design | period | days | LOSING days | winning days | trades | won | sum % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded) | 1 lakh (ask/bid mix) | sum % (cost stand-in) | 1 lakh compounded (cost stand-in) | losing days (cost stand-in) | worst day % | better / worse / same as live | 1 lakh without best 2 days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LIVE ACCOUNT (as it traded) | all 30 days | 30 | **17** | 13 | 185 | 77 | +97.4 | 27,693 | +70.2 | 20,623 | +32.6 | 14,312 | 17 | -64.8 | 0 / 0 / 30 | 3,941 |
| LIVE ACCOUNT (as it traded) | 9 Nov-1 Dec (15 days) | 15 | **7** | 8 | 98 | 38 | +112.7 | 97,015 | +103.0 | 87,694 | +78.4 | 68,550 | 7 | -64.8 | 0 / 0 / 15 | 15,108 |
| LIVE ACCOUNT (as it traded) | 2 Dec-22 Dec (15 days) | 15 | **10** | 5 | 87 | 39 | -15.3 | 28,545 | -32.8 | 23,517 | -45.7 | 20,878 | 10 | -38.4 | 0 / 0 / 15 | 13,114 |
| today's pool, no rules | all 30 days | 30 | **16** | 14 | 224 | 110 | +398.0 | 208,170 | +369.1 | 157,492 | +319.6 | 94,193 | 16 | -65.3 | 17 / 8 / 5 | 17,326 |
| today's pool, no rules | 9 Nov-1 Dec (15 days) | 15 | **6** | 9 | 95 | 52 | +436.4 | 1,576,358 | +426.0 | 1,437,832 | +403.2 | 1,134,940 | 6 | -64.9 | 11 / 3 / 1 | 131,200 |
| today's pool, no rules | 2 Dec-22 Dec (15 days) | 15 | **10** | 5 | 129 | 58 | -38.4 | 13,206 | -56.9 | 10,953 | -83.6 | 8,299 | 10 | -65.3 | 6 / 5 / 4 | 6,883 |
| R1: today's pool + every book rests after its own 2nd loss of the day | all 30 days | 30 | **12** | 18 | 140 | 73 | +418.0 | 1,088,449 | +394.8 | 876,878 | +369.0 | 668,076 | 12 | -40.1 | 18 / 8 / 4 | 387,213 |
| R1: today's pool + every book rests after its own 2nd loss of the day | 9 Nov-1 Dec (15 days) | 15 | **4** | 11 | 57 | 36 | +342.4 | 1,335,860 | +330.9 | 1,204,044 | +322.5 | 1,100,842 | 4 | -37.1 | 11 / 3 / 1 | 475,229 |
| R1: today's pool + every book rests after its own 2nd loss of the day | 2 Dec-22 Dec (15 days) | 15 | **8** | 7 | 83 | 37 | +75.6 | 81,479 | +63.9 | 72,828 | +46.5 | 60,688 | 8 | -40.1 | 7 / 5 / 3 | 38,484 |
| R2: as R1 but apex_edge never rested | all 30 days | 30 | **12** | 18 | 146 | 77 | +450.8 | 1,436,519 | +424.0 | 1,117,409 | +399.7 | 864,062 | 12 | -37.1 | 19 / 7 / 4 | 511,039 |
| R2: as R1 but apex_edge never rested | 9 Nov-1 Dec (15 days) | 15 | **4** | 11 | 58 | 37 | +353.4 | 1,481,976 | +341.4 | 1,331,239 | +333.1 | 1,217,399 | 4 | -37.1 | 11 / 3 / 1 | 527,210 |
| R2: as R1 but apex_edge never rested | 2 Dec-22 Dec (15 days) | 15 | **8** | 7 | 88 | 40 | +97.4 | 96,933 | +82.5 | 83,937 | +66.6 | 70,976 | 8 | -30.9 | 8 / 4 / 3 | 45,783 |
| R3: as R1 + skip a book's losing time windows (set on prior days) | all 30 days | 30 | **12** | 18 | 113 | 59 | +394.1 | 1,074,163 | +379.9 | 945,383 | +354.5 | 725,282 | 12 | -40.1 | 18 / 9 / 3 | 362,760 |
| R3: as R1 + skip a book's losing time windows (set on prior days) | 9 Nov-1 Dec (15 days) | 15 | **3** | 12 | 47 | 31 | +323.4 | 1,226,052 | +312.8 | 1,111,768 | +306.9 | 1,046,458 | 3 | -37.1 | 11 / 3 / 1 | 526,634 |
| R3: as R1 + skip a book's losing time windows (set on prior days) | 2 Dec-22 Dec (15 days) | 15 | **9** | 6 | 66 | 28 | +70.7 | 87,612 | +67.1 | 85,034 | +47.6 | 69,308 | 9 | -40.1 | 7 / 6 / 2 | 31,772 |
| apex_edge > spot_orb45, no rules | all 30 days | 30 | **9** | 20 | 93 | 52 | +398.1 | 1,557,393 | +380.1 | 1,329,353 | +365.6 | 1,130,433 | 9 | -37.1 | 22 / 6 / 2 | 392,203 |
| apex_edge > spot_orb45, no rules | 9 Nov-1 Dec (15 days) | 15 | **5** | 10 | 45 | 29 | +216.6 | 496,770 | +209.3 | 467,807 | +200.8 | 425,796 | 5 | -37.1 | 10 / 3 / 2 | 189,342 |
| apex_edge > spot_orb45, no rules | 2 Dec-22 Dec (15 days) | 15 | **4** | 10 | 48 | 23 | +181.5 | 313,504 | +170.8 | 284,167 | +164.7 | 265,487 | 4 | -21.5 | 12 / 3 / 0 | 109,531 |
| apex_edge > spot_orb45 + rest after 2nd loss | all 30 days | 30 | **11** | 18 | 85 | 46 | +324.9 | 816,460 | +311.5 | 727,889 | +295.2 | 608,273 | 11 | -37.1 | 21 / 7 / 2 | 205,612 |
| apex_edge > spot_orb45 + rest after 2nd loss | 9 Nov-1 Dec (15 days) | 15 | **5** | 10 | 44 | 28 | +205.6 | 447,791 | +198.7 | 423,110 | +190.2 | 385,029 | 5 | -37.1 | 10 / 3 / 2 | 170,674 |
| apex_edge > spot_orb45 + rest after 2nd loss | 2 Dec-22 Dec (15 days) | 15 | **6** | 8 | 41 | 18 | +119.3 | 182,331 | +112.8 | 172,033 | +104.9 | 157,981 | 6 | -21.5 | 11 / 4 / 0 | 63,702 |
| apex_edge alone | all 30 days | 30 | **5** | 19 | 72 | 40 | +288.9 | 970,139 | +270.5 | 833,079 | +263.7 | 758,200 | 5 | -12.9 | 20 / 10 / 0 | 398,934 |
| apex_edge alone | 9 Nov-1 Dec (15 days) | 15 | **1** | 12 | 36 | 24 | +212.1 | 623,060 | +204.2 | 582,474 | +199.5 | 552,195 | 1 | -10.6 | 8 / 7 / 0 | 256,211 |
| apex_edge alone | 2 Dec-22 Dec (15 days) | 15 | **4** | 7 | 36 | 16 | +76.8 | 155,706 | +66.3 | 143,024 | +64.2 | 137,307 | 4 | -12.9 | 12 / 3 / 0 | 111,800 |
| ts_c20_9y alone | all 30 days | 30 | **15** | 9 | 155 | 70 | +136.1 | 39,574 | +111.2 | 31,000 | +81.8 | 22,747 | 16 | -67.5 | 12 / 16 / 2 | 3,442 |
| ts_c20_9y alone | 9 Nov-1 Dec (15 days) | 15 | **3** | 6 | 67 | 32 | +270.3 | 480,257 | +262.6 | 446,954 | +246.9 | 380,509 | 3 | -67.5 | 8 / 6 / 1 | 41,769 |
| ts_c20_9y alone | 2 Dec-22 Dec (15 days) | 15 | **12** | 3 | 88 | 38 | -134.2 | 8,240 | -151.4 | 6,936 | -165.0 | 5,978 | 13 | -65.2 | 4 / 10 / 1 | 6,319 |
| ts_c20_9y alone + rest after 2nd loss | all 30 days | 30 | **12** | 12 | 71 | 34 | +182.6 | 266,500 | +162.8 | 221,316 | +157.7 | 207,966 | 13 | -28.2 | 14 / 14 / 2 | 109,106 |
| ts_c20_9y alone + rest after 2nd loss | 9 Nov-1 Dec (15 days) | 15 | **2** | 7 | 27 | 15 | +179.9 | 423,654 | +171.0 | 389,550 | +170.4 | 386,956 | 2 | -12.4 | 8 / 6 / 1 | 191,723 |
| ts_c20_9y alone + rest after 2nd loss | 2 Dec-22 Dec (15 days) | 15 | **10** | 5 | 44 | 19 | +2.7 | 62,905 | -8.1 | 56,813 | -12.7 | 53,744 | 11 | -28.2 | 6 / 8 / 1 | 31,822 |
| c20_9y alone | all 30 days | 30 | **14** | 15 | 170 | 75 | +211.2 | 50,314 | +190.8 | 41,183 | +151.7 | 27,423 | 14 | -67.5 | 13 / 13 / 4 | 4,747 |
| c20_9y alone | 9 Nov-1 Dec (15 days) | 15 | **6** | 8 | 87 | 36 | +245.2 | 285,099 | +242.1 | 274,797 | +214.8 | 210,028 | 6 | -67.5 | 5 / 6 / 4 | 26,901 |
| c20_9y alone | 2 Dec-22 Dec (15 days) | 15 | **8** | 7 | 83 | 39 | -34.0 | 17,648 | -51.3 | 14,987 | -63.1 | 13,057 | 8 | -66.1 | 8 / 7 / 0 | 10,111 |
| c20_9y alone + rest after 2nd loss | all 30 days | 30 | **13** | 16 | 79 | 37 | +209.4 | 265,690 | +192.5 | 226,428 | +181.7 | 201,447 | 13 | -28.2 | 17 / 11 / 2 | 117,398 |
| c20_9y alone + rest after 2nd loss | 9 Nov-1 Dec (15 days) | 15 | **6** | 8 | 37 | 16 | +102.0 | 199,553 | +94.9 | 187,163 | +89.1 | 175,519 | 6 | -18.6 | 7 / 6 / 2 | 101,430 |
| c20_9y alone + rest after 2nd loss | 2 Dec-22 Dec (15 days) | 15 | **7** | 8 | 42 | 21 | +107.3 | 133,143 | +97.5 | 120,979 | +92.6 | 114,772 | 7 | -28.2 | 10 / 5 / 0 | 58,830 |
| R4: apex_edge > spot_orb45 > c20_9y > noise_brk + rest after 2nd loss | all 30 days | 30 | **13** | 17 | 142 | 74 | +405.8 | 888,290 | +389.6 | 760,026 | +356.1 | 540,863 | 13 | -40.1 | 18 / 10 / 2 | 255,545 |
| R4: apex_edge > spot_orb45 > c20_9y > noise_brk + rest after 2nd loss | 9 Nov-1 Dec (15 days) | 15 | **4** | 11 | 65 | 37 | +255.9 | 584,640 | +244.9 | 530,206 | +233.1 | 467,114 | 4 | -37.1 | 10 / 4 / 1 | 207,984 |
| R4: apex_edge > spot_orb45 > c20_9y > noise_brk + rest after 2nd loss | 2 Dec-22 Dec (15 days) | 15 | **9** | 6 | 77 | 37 | +150.0 | 151,938 | +144.8 | 143,345 | +123.0 | 115,788 | 9 | -40.1 | 8 / 6 / 1 | 48,863 |
| R5: apex_edge > spot_orb45 > t28_fill > ts_c20_9y > noise_brk + rest after 2nd loss | all 30 days | 30 | **11** | 19 | 187 | 95 | +514.4 | 2,617,534 | +476.5 | 1,819,837 | +448.9 | 1,366,507 | 11 | -44.8 | 20 / 8 / 2 | 800,714 |
| R5: apex_edge > spot_orb45 > t28_fill > ts_c20_9y > noise_brk + rest after 2nd loss | 9 Nov-1 Dec (15 days) | 15 | **3** | 12 | 88 | 51 | +425.3 | 2,913,010 | +404.9 | 2,398,942 | +394.5 | 2,159,121 | 3 | -13.0 | 12 / 3 / 0 | 914,318 |
| R5: apex_edge > spot_orb45 > t28_fill > ts_c20_9y > noise_brk + rest after 2nd loss | 2 Dec-22 Dec (15 days) | 15 | **8** | 7 | 99 | 44 | +89.1 | 89,857 | +71.6 | 75,860 | +54.4 | 63,290 | 8 | -44.8 | 8 / 5 / 2 | 33,025 |
| as R5, no rules | all 30 days | 30 | **14** | 16 | 454 | 205 | +551.0 | 480,131 | +463.7 | 207,906 | +392.1 | 97,051 | 14 | -64.7 | 18 / 11 / 1 | 32,236 |
| as R5, no rules | 9 Nov-1 Dec (15 days) | 15 | **5** | 10 | 202 | 93 | +508.8 | 2,314,835 | +475.1 | 1,673,783 | +438.1 | 1,145,609 | 5 | -64.7 | 12 / 3 / 0 | 155,418 |
| as R5, no rules | 2 Dec-22 Dec (15 days) | 15 | **9** | 6 | 252 | 112 | +42.2 | 20,741 | -11.4 | 12,421 | -46.0 | 8,472 | 9 | -57.2 | 6 / 8 / 1 | 8,386 |

### 7a. How many losses before a book rests? (sensitivity; today's pool and the Leader alone, 30 days)

| design | period | days | LOSING days | winning days | trades | won | sum % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded) | 1 lakh (ask/bid mix) | sum % (cost stand-in) | 1 lakh compounded (cost stand-in) | losing days (cost stand-in) | worst day % | better / worse / same as live | 1 lakh without best 2 days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| today's pool: no rest | all 30 days | 30 | **16** | 14 | 224 | 110 | +398.0 | 208,170 | +369.1 | 157,492 | +319.6 | 94,193 | 16 | -65.3 | 17 / 8 / 5 | 17,326 |
| today's pool: no rest | 9 Nov-1 Dec (15 days) | 15 | **6** | 9 | 95 | 52 | +436.4 | 1,576,358 | +426.0 | 1,437,832 | +403.2 | 1,134,940 | 6 | -64.9 | 11 / 3 / 1 | 131,200 |
| today's pool: no rest | 2 Dec-22 Dec (15 days) | 15 | **10** | 5 | 129 | 58 | -38.4 | 13,206 | -56.9 | 10,953 | -83.6 | 8,299 | 10 | -65.3 | 6 / 5 / 4 | 6,883 |
| today's pool: rest after loss number 1 | all 30 days | 30 | **13** | 17 | 101 | 55 | +374.9 | 766,559 | +355.3 | 638,035 | +339.5 | 538,687 | 13 | -55.3 | 18 / 9 / 3 | 234,617 |
| today's pool: rest after loss number 1 | 9 Nov-1 Dec (15 days) | 15 | **5** | 10 | 44 | 28 | +214.2 | 353,121 | +205.3 | 328,023 | +198.8 | 302,949 | 5 | -55.3 | 10 / 4 / 1 | 125,538 |
| today's pool: rest after loss number 1 | 2 Dec-22 Dec (15 days) | 15 | **8** | 7 | 57 | 27 | +160.7 | 217,081 | +150.0 | 194,509 | +140.7 | 177,814 | 8 | -33.3 | 8 / 5 / 2 | 66,441 |
| today's pool: rest after loss number 2 | all 30 days | 30 | **12** | 18 | 140 | 73 | +418.0 | 1,088,449 | +394.8 | 876,878 | +369.0 | 668,076 | 12 | -40.1 | 18 / 8 / 4 | 387,213 |
| today's pool: rest after loss number 2 | 9 Nov-1 Dec (15 days) | 15 | **4** | 11 | 57 | 36 | +342.4 | 1,335,860 | +330.9 | 1,204,044 | +322.5 | 1,100,842 | 4 | -37.1 | 11 / 3 / 1 | 475,229 |
| today's pool: rest after loss number 2 | 2 Dec-22 Dec (15 days) | 15 | **8** | 7 | 83 | 37 | +75.6 | 81,479 | +63.9 | 72,828 | +46.5 | 60,688 | 8 | -40.1 | 7 / 5 / 3 | 38,484 |
| today's pool: rest after loss number 3 | all 30 days | 30 | **12** | 18 | 152 | 76 | +404.0 | 755,474 | +379.9 | 592,048 | +350.8 | 443,723 | 12 | -50.1 | 19 / 7 / 4 | 235,083 |
| today's pool: rest after loss number 3 | 9 Nov-1 Dec (15 days) | 15 | **4** | 11 | 63 | 37 | +310.6 | 934,257 | +298.4 | 837,000 | +288.6 | 752,807 | 4 | -37.1 | 11 / 3 / 1 | 355,620 |
| today's pool: rest after loss number 3 | 2 Dec-22 Dec (15 days) | 15 | **8** | 7 | 89 | 39 | +93.4 | 80,864 | +81.5 | 70,735 | +62.2 | 58,942 | 8 | -50.1 | 8 / 4 / 3 | 27,772 |
| today's pool: rest after loss number 4 | all 30 days | 30 | **15** | 15 | 162 | 79 | +333.6 | 349,953 | +311.2 | 279,879 | +276.9 | 197,875 | 15 | -53.1 | 18 / 7 / 5 | 131,308 |
| today's pool: rest after loss number 4 | 9 Nov-1 Dec (15 days) | 15 | **7** | 8 | 68 | 38 | +271.1 | 610,243 | +258.4 | 544,198 | +247.3 | 482,397 | 7 | -37.1 | 11 / 3 / 1 | 235,381 |
| today's pool: rest after loss number 4 | 2 Dec-22 Dec (15 days) | 15 | **8** | 7 | 94 | 41 | +62.5 | 57,347 | +52.8 | 51,430 | +29.6 | 41,019 | 8 | -53.1 | 7 / 4 / 4 | 23,437 |
| c20_9y alone: no rest | all 30 days | 30 | **14** | 15 | 170 | 75 | +211.2 | 50,314 | +190.8 | 41,183 | +151.7 | 27,423 | 14 | -67.5 | 13 / 13 / 4 | 4,747 |
| c20_9y alone: no rest | 9 Nov-1 Dec (15 days) | 15 | **6** | 8 | 87 | 36 | +245.2 | 285,099 | +242.1 | 274,797 | +214.8 | 210,028 | 6 | -67.5 | 5 / 6 / 4 | 26,901 |
| c20_9y alone: no rest | 2 Dec-22 Dec (15 days) | 15 | **8** | 7 | 83 | 39 | -34.0 | 17,648 | -51.3 | 14,987 | -63.1 | 13,057 | 8 | -66.1 | 8 / 7 / 0 | 10,111 |
| c20_9y alone: rest after loss number 1 | all 30 days | 30 | **17** | 12 | 50 | 26 | +103.3 | 172,555 | +92.2 | 155,953 | +85.8 | 144,858 | 17 | -15.6 | 18 / 10 / 2 | 69,881 |
| c20_9y alone: rest after loss number 1 | 9 Nov-1 Dec (15 days) | 15 | **7** | 7 | 23 | 12 | +85.1 | 185,396 | +79.9 | 177,853 | +77.0 | 171,277 | 7 | -14.9 | 8 / 5 / 2 | 102,570 |
| c20_9y alone: rest after loss number 1 | 2 Dec-22 Dec (15 days) | 15 | **10** | 5 | 27 | 14 | +18.2 | 93,074 | +12.4 | 87,686 | +8.8 | 84,576 | 10 | -15.6 | 10 / 5 / 0 | 47,635 |
| c20_9y alone: rest after loss number 2 | all 30 days | 30 | **13** | 16 | 79 | 37 | +209.4 | 265,690 | +192.5 | 226,428 | +181.7 | 201,447 | 13 | -28.2 | 17 / 11 / 2 | 117,398 |
| c20_9y alone: rest after loss number 2 | 9 Nov-1 Dec (15 days) | 15 | **6** | 8 | 37 | 16 | +102.0 | 199,553 | +94.9 | 187,163 | +89.1 | 175,519 | 6 | -18.6 | 7 / 6 / 2 | 101,430 |
| c20_9y alone: rest after loss number 2 | 2 Dec-22 Dec (15 days) | 15 | **7** | 8 | 42 | 21 | +107.3 | 133,143 | +97.5 | 120,979 | +92.6 | 114,772 | 7 | -28.2 | 10 / 5 / 0 | 58,830 |
| c20_9y alone: rest after loss number 3 | all 30 days | 30 | **14** | 15 | 92 | 38 | +139.1 | 106,630 | +122.5 | 90,490 | +106.9 | 76,946 | 14 | -39.9 | 16 / 11 / 3 | 35,747 |
| c20_9y alone: rest after loss number 3 | 9 Nov-1 Dec (15 days) | 15 | **7** | 7 | 45 | 16 | +30.5 | 93,188 | +22.7 | 86,726 | +14.8 | 79,470 | 7 | -28.7 | 6 / 6 / 3 | 55,350 |
| c20_9y alone: rest after loss number 3 | 2 Dec-22 Dec (15 days) | 15 | **7** | 8 | 47 | 22 | +108.6 | 114,424 | +99.8 | 104,341 | +92.2 | 96,823 | 7 | -39.9 | 10 / 5 / 0 | 38,360 |
| c20_9y alone: rest after loss number 4 | all 30 days | 30 | **14** | 15 | 102 | 40 | +51.1 | 41,278 | +33.7 | 34,734 | +15.4 | 28,657 | 15 | -49.4 | 15 / 12 / 3 | 16,326 |
| c20_9y alone: rest after loss number 4 | 9 Nov-1 Dec (15 days) | 15 | **7** | 7 | 51 | 17 | -14.6 | 57,471 | -22.9 | 53,240 | -32.4 | 47,904 | 8 | -28.7 | 6 / 6 / 3 | 34,590 |
| c20_9y alone: rest after loss number 4 | 2 Dec-22 Dec (15 days) | 15 | **7** | 8 | 51 | 23 | +65.7 | 71,823 | +56.5 | 65,240 | +47.8 | 59,822 | 7 | -49.4 | 9 / 6 / 0 | 28,406 |
| ts_c20_9y alone: no rest | all 30 days | 30 | **15** | 9 | 155 | 70 | +136.1 | 39,574 | +111.2 | 31,000 | +81.8 | 22,747 | 16 | -67.5 | 12 / 16 / 2 | 3,442 |
| ts_c20_9y alone: no rest | 9 Nov-1 Dec (15 days) | 15 | **3** | 6 | 67 | 32 | +270.3 | 480,257 | +262.6 | 446,954 | +246.9 | 380,509 | 3 | -67.5 | 8 / 6 / 1 | 41,769 |
| ts_c20_9y alone: no rest | 2 Dec-22 Dec (15 days) | 15 | **12** | 3 | 88 | 38 | -134.2 | 8,240 | -151.4 | 6,936 | -165.0 | 5,978 | 13 | -65.2 | 4 / 10 / 1 | 6,319 |
| ts_c20_9y alone: rest after loss number 1 | all 30 days | 30 | **12** | 12 | 45 | 25 | +197.7 | 412,567 | +183.1 | 361,764 | +182.0 | 353,528 | 13 | -15.6 | 17 / 12 / 1 | 133,220 |
| ts_c20_9y alone: rest after loss number 1 | 9 Nov-1 Dec (15 days) | 15 | **3** | 6 | 19 | 13 | +161.7 | 382,243 | +154.1 | 357,830 | +155.1 | 359,017 | 3 | -7.4 | 8 / 6 / 1 | 170,430 |
| ts_c20_9y alone: rest after loss number 1 | 2 Dec-22 Dec (15 days) | 15 | **9** | 6 | 26 | 12 | +36.0 | 107,933 | +29.0 | 101,099 | +26.9 | 98,471 | 10 | -15.6 | 9 / 6 / 0 | 49,470 |
| ts_c20_9y alone: rest after loss number 2 | all 30 days | 30 | **12** | 12 | 71 | 34 | +182.6 | 266,500 | +162.8 | 221,316 | +157.7 | 207,966 | 13 | -28.2 | 14 / 14 / 2 | 109,106 |
| ts_c20_9y alone: rest after loss number 2 | 9 Nov-1 Dec (15 days) | 15 | **2** | 7 | 27 | 15 | +179.9 | 423,654 | +171.0 | 389,550 | +170.4 | 386,956 | 2 | -12.4 | 8 / 6 / 1 | 191,723 |
| ts_c20_9y alone: rest after loss number 2 | 2 Dec-22 Dec (15 days) | 15 | **10** | 5 | 44 | 19 | +2.7 | 62,905 | -8.1 | 56,813 | -12.7 | 53,744 | 11 | -28.2 | 6 / 8 / 1 | 31,822 |
| ts_c20_9y alone: rest after loss number 3 | all 30 days | 30 | **13** | 11 | 81 | 35 | +154.7 | 162,075 | +135.4 | 132,737 | +126.3 | 121,826 | 14 | -39.9 | 13 / 15 / 2 | 66,333 |
| ts_c20_9y alone: rest after loss number 3 | 9 Nov-1 Dec (15 days) | 15 | **3** | 6 | 32 | 15 | +137.1 | 267,077 | +128.0 | 244,925 | +125.9 | 239,283 | 3 | -21.8 | 8 / 6 / 1 | 146,002 |
| ts_c20_9y alone: rest after loss number 3 | 2 Dec-22 Dec (15 days) | 15 | **10** | 5 | 49 | 20 | +17.6 | 60,685 | +7.4 | 54,195 | +0.4 | 50,913 | 11 | -39.9 | 5 / 9 / 1 | 26,312 |
| ts_c20_9y alone: rest after loss number 4 | all 30 days | 30 | **13** | 11 | 92 | 38 | +73.9 | 67,256 | +55.1 | 55,478 | +41.7 | 48,478 | 14 | -49.4 | 13 / 15 / 2 | 33,191 |
| ts_c20_9y alone: rest after loss number 4 | 9 Nov-1 Dec (15 days) | 15 | **3** | 6 | 37 | 16 | +97.6 | 174,451 | +87.9 | 159,244 | +84.6 | 153,332 | 3 | -21.8 | 8 / 6 / 1 | 99,910 |
| ts_c20_9y alone: rest after loss number 4 | 2 Dec-22 Dec (15 days) | 15 | **10** | 5 | 55 | 22 | -23.7 | 38,553 | -32.8 | 34,838 | -43.0 | 31,616 | 11 | -49.4 | 5 / 9 / 1 | 22,102 |
| apex_edge alone: no rest | all 30 days | 30 | **5** | 19 | 72 | 40 | +288.9 | 970,139 | +270.5 | 833,079 | +263.7 | 758,200 | 5 | -12.9 | 20 / 10 / 0 | 398,934 |
| apex_edge alone: no rest | 9 Nov-1 Dec (15 days) | 15 | **1** | 12 | 36 | 24 | +212.1 | 623,060 | +204.2 | 582,474 | +199.5 | 552,195 | 1 | -10.6 | 8 / 7 / 0 | 256,211 |
| apex_edge alone: no rest | 2 Dec-22 Dec (15 days) | 15 | **4** | 7 | 36 | 16 | +76.8 | 155,706 | +66.3 | 143,024 | +64.2 | 137,307 | 4 | -12.9 | 12 / 3 / 0 | 111,800 |
| apex_edge alone: rest after loss number 1 | all 30 days | 30 | **12** | 12 | 35 | 16 | +51.6 | 124,468 | +39.8 | 111,591 | +39.4 | 110,069 | 12 | -10.9 | 18 / 12 / 0 | 60,188 |
| apex_edge alone: rest after loss number 1 | 9 Nov-1 Dec (15 days) | 15 | **6** | 7 | 20 | 11 | +50.3 | 142,142 | +46.6 | 137,635 | +43.3 | 132,614 | 6 | -10.9 | 8 / 7 / 0 | 68,734 |
| apex_edge alone: rest after loss number 1 | 2 Dec-22 Dec (15 days) | 15 | **6** | 5 | 15 | 5 | +1.3 | 87,566 | -6.7 | 81,077 | -3.9 | 83,000 | 6 | -10.2 | 10 / 5 / 0 | 66,921 |
| apex_edge alone: rest after loss number 2 | all 30 days | 30 | **6** | 18 | 62 | 33 | +220.9 | 540,452 | +204.3 | 469,879 | +199.2 | 436,693 | 6 | -20.6 | 19 / 11 / 0 | 236,029 |
| apex_edge alone: rest after loss number 2 | 9 Nov-1 Dec (15 days) | 15 | **1** | 12 | 34 | 22 | +195.0 | 528,821 | +187.1 | 494,668 | +183.1 | 471,712 | 1 | -10.6 | 8 / 7 / 0 | 230,950 |
| apex_edge alone: rest after loss number 2 | 2 Dec-22 Dec (15 days) | 15 | **5** | 6 | 28 | 11 | +25.9 | 102,199 | +17.1 | 94,989 | +16.1 | 92,576 | 5 | -20.6 | 11 / 4 / 0 | 73,690 |
| apex_edge alone: rest after loss number 3 | all 30 days | 30 | **5** | 19 | 68 | 38 | +271.2 | 850,410 | +252.3 | 723,150 | +247.4 | 673,804 | 5 | -13.1 | 20 / 10 / 0 | 349,700 |
| apex_edge alone: rest after loss number 3 | 9 Nov-1 Dec (15 days) | 15 | **1** | 12 | 36 | 24 | +212.1 | 623,060 | +204.2 | 582,474 | +199.5 | 552,195 | 1 | -10.6 | 8 / 7 / 0 | 256,211 |
| apex_edge alone: rest after loss number 3 | 2 Dec-22 Dec (15 days) | 15 | **4** | 7 | 32 | 14 | +59.1 | 136,489 | +48.1 | 124,151 | +47.9 | 122,023 | 4 | -13.1 | 12 / 3 / 0 | 98,002 |
| apex_edge alone: rest after loss number 4 | all 30 days | 30 | **5** | 19 | 69 | 38 | +259.8 | 753,532 | +243.5 | 659,181 | +235.7 | 594,686 | 5 | -23.0 | 20 / 10 / 0 | 309,863 |
| apex_edge alone: rest after loss number 4 | 9 Nov-1 Dec (15 days) | 15 | **1** | 12 | 36 | 24 | +212.1 | 623,060 | +204.2 | 582,474 | +199.5 | 552,195 | 1 | -10.6 | 8 / 7 / 0 | 256,211 |
| apex_edge alone: rest after loss number 4 | 2 Dec-22 Dec (15 days) | 15 | **4** | 7 | 33 | 14 | +47.7 | 120,940 | +39.3 | 113,169 | +36.2 | 107,695 | 4 | -23.0 | 12 / 3 / 0 | 86,838 |

### 7b. The rest rule on all 72 walk-forward recipes, by half of the period

| rule | period | recipes | fewer losing days | more losing days | compounding higher (rule price) | compounding higher (cost stand-in) | higher sum % | recipes ending above 1 lakh (rule price) | above 1 lakh (cost stand-in) | average change in trades |
|---|---|---|---|---|---|---|---|---|---|---|
| rest after loss number 1 | all 30 days | 72 | 31 | 26 | 57 | 68 | 38 | 28 | 21 | -352 |
| rest after loss number 1 | 9 Nov-1 Dec (15 days) | 72 | 25 | 27 | 56 | 64 | 31 | 19 | 18 | -179 |
| rest after loss number 1 | 2 Dec-22 Dec (15 days) | 72 | 29 | 22 | 57 | 64 | 45 | 37 | 29 | -173 |
| rest after loss number 2 | all 30 days | 72 | 55 | 10 | 65 | 70 | 48 | 43 | 27 | -305 |
| rest after loss number 2 | 9 Nov-1 Dec (15 days) | 72 | 48 | 10 | 64 | 66 | 38 | 52 | 39 | -152 |
| rest after loss number 2 | 2 Dec-22 Dec (15 days) | 72 | 41 | 15 | 57 | 64 | 45 | 32 | 24 | -153 |
| rest after loss number 3 | all 30 days | 72 | 53 | 8 | 61 | 70 | 48 | 36 | 20 | -273 |
| rest after loss number 3 | 9 Nov-1 Dec (15 days) | 72 | 45 | 16 | 58 | 64 | 35 | 43 | 33 | -132 |
| rest after loss number 3 | 2 Dec-22 Dec (15 days) | 72 | 42 | 10 | 55 | 65 | 44 | 26 | 24 | -141 |

### 7c. R1 day by day beside today's pool without the rule and the live account (rule prices)

| day | expiry day | LIVE trades | LIVE day % | today's pool trades | day % | R1 trades | R1 day % | R1 day % with cost stand-in | R1 against the pool without the rule |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-09 | yes | 12 | +65.0 | 1 | -10.6 | 1 | -10.6 | -11.0 | same |
| 2026-11-11 |  | 4 | +10.4 | 3 | +20.4 | 3 | +20.4 | +19.2 | same |
| 2026-11-12 |  | 3 | +4.3 | 1 | -37.1 | 1 | -37.1 | -37.4 | same |
| 2026-11-13 |  | 3 | -28.7 | 3 | -10.8 | 3 | -10.8 | -11.8 | same |
| 2026-11-16 |  | 1 | -14.9 | 1 | -12.0 | 1 | -12.0 | -12.4 | same |
| 2026-11-17 | yes | 10 | +289.2 | 9 | +443.9 | 3 | +67.1 | +65.6 | worse |
| 2026-11-18 |  | 6 | -24.7 | 8 | -5.0 | 6 | +6.7 | +4.5 | better |
| 2026-11-19 |  | 1 | +17.0 | 4 | +42.6 | 4 | +42.6 | +40.8 | same |
| 2026-11-20 |  | 4 | -32.8 | 5 | +50.2 | 4 | +68.2 | +66.1 | better |
| 2026-11-23 | yes | 30 | -64.8 | 23 | -64.9 | 7 | +36.6 | +33.4 | better |
| 2026-11-25 |  | 10 | +4.7 | 6 | +58.2 | 6 | +58.2 | +55.1 | same |
| 2026-11-26 |  | 7 | -5.9 | 6 | +28.8 | 5 | +16.1 | +14.2 | worse |
| 2026-11-27 |  | 5 | +22.4 | 7 | +56.9 | 7 | +56.9 | +53.4 | same |
| 2026-11-30 |  | 1 | +7.9 | 1 | +7.9 | 1 | +7.9 | +7.6 | same |
| 2026-12-01 | yes | 1 | -20.2 | 17 | +120.9 | 5 | +38.2 | +35.8 | worse |
| 2026-12-02 |  | 3 | -3.5 | 5 | +16.5 | 5 | +16.5 | +14.5 | same |
| 2026-12-03 |  | 2 | -15.8 | 2 | -15.8 | 2 | -15.8 | -16.4 | same |
| 2026-12-04 |  | 6 | -3.7 | 9 | -21.1 | 8 | -23.5 | -25.7 | worse |
| 2026-12-07 |  | 4 | +3.1 | 4 | +3.1 | 4 | +3.1 | +1.6 | same |
| 2026-12-08 | yes | 13 | +80.5 | 20 | -4.8 | 8 | +40.7 | +36.9 | better |
| 2026-12-09 |  | 9 | -9.2 | 9 | -9.2 | 6 | -10.2 | -12.2 | worse |
| 2026-12-10 |  | 3 | -13.6 | 3 | -13.6 | 3 | -13.6 | -14.5 | same |
| 2026-12-11 |  | 6 | +20.6 | 7 | +20.8 | 7 | +20.8 | +18.0 | same |
| 2026-12-14 |  | 6 | -28.3 | 7 | -21.1 | 7 | -21.1 | -23.1 | same |
| 2026-12-15 | yes | 15 | -19.3 | 20 | -44.8 | 5 | +39.4 | +37.0 | better |
| 2026-12-16 |  | 1 | +1.9 | 5 | -19.7 | 5 | -19.7 | -21.1 | same |
| 2026-12-17 |  | 5 | -38.4 | 8 | -21.3 | 8 | -21.3 | -23.6 | same |
| 2026-12-18 |  | 5 | +5.0 | 8 | +27.5 | 8 | +27.5 | +24.1 | same |
| 2026-12-21 |  | 3 | -15.9 | 3 | +50.4 | 3 | +50.4 | +49.1 | same |
| 2026-12-22 | yes | 6 | -35.3 | 19 | -65.3 | 4 | -40.1 | -41.1 | better |

The rule changed the day on 11 of 30 days: better on 6, worse on 5.

- expiry days, LIVE: 7 days, 4 losing, 87 trades, sum +232.6 %, 1 lakh over those days alone -> 169,859 (rule price), 124,775 (cost stand-in).
- expiry days, today's pool, no rules: 7 days, 5 losing, 109 trades, sum +199.3 %, 1 lakh over those days alone -> 68,872 (rule price), 46,604 (cost stand-in).
- expiry days, R1: 7 days, 2 losing, 33 trades, sum +213.0 %, 1 lakh over those days alone -> 331,221 (rule price), 295,506 (cost stand-in).
- other days, LIVE: 23 days, 13 losing, 98 trades, sum -135.2 %, 1 lakh over those days alone -> 16,303 (rule price), 11,470 (cost stand-in).
- other days, today's pool, no rules: 23 days, 11 losing, 115 trades, sum +198.8 %, 1 lakh over those days alone -> 302,257 (rule price), 202,116 (cost stand-in).
- other days, R1: 23 days, 10 losing, 107 trades, sum +205.0 %, 1 lakh over those days alone -> 328,618 (rule price), 226,078 (cost stand-in).

| book inside R1 | trades | won | sum ret % (rule price) |
|---|---|---|---|
| apex_edge | 47 | 23 | +95.6 |
| spot_orb45 | 25 | 16 | +152.8 |
| ts_c20_9y | 52 | 25 | +161.7 |
| noise_brk | 16 | 9 | +7.9 |

| book | its own trades that came after its 2nd loss of the day (30 days) | won | sum ret % (rule price) |
|---|---|---|---|
| ts_c20_9y | 84 | 36 | -46.5 |
| apex_edge | 10 | 7 | +68.0 |
| noise_brk | 2 | 1 | -7.1 |

### 7d. Days on file for the pool's books in the 30 days

| book | days on file of the 30 | first day on file |
|---|---|---|
| ts_c20_9y | 25 | 2026-11-17 |
| spot_orb45 | 30 | 2026-10-23 |
| apex_edge | 30 | 2026-10-28 |
| noise_brk | 15 | 2026-12-02 |
| c20_9y | 30 | 2026-11-05 |
| t28_fill | 30 | 2026-10-29 |

