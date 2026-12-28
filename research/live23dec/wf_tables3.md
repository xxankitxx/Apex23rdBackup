### 7e. Is the rest rule clever, or does any cut in trading help? (placebo test on the 72 recipes, 30 days)

If cutting trades at random helps as much as resting after losses, then the gain comes from simply trading less with books that have no edge (all-in, every extra coin-toss trade drags the compounded figure down), not from the losses telling us anything.

| what is cut | runs | fewer losing days | more losing days | compounding higher (rule price) | compounding higher (cost stand-in) | higher sum % | runs ending above 1 lakh (rule price) | above 1 lakh (cost stand-in) | average change in trades | average change in sum % |
|---|---|---|---|---|---|---|---|---|---|---|
| rest after the book's 2nd LOSS of the day | 72 | 76 % | 14 % | 90 % | 97 % | 67 % | 60 % | 38 % | -305 | +81.7 |
| placebo: rest after the book's 2nd WIN of the day | 72 | 89 % | 3 % | 94 % | 97 % | 67 % | 57 % | 42 % | -297 | +78.8 |
| placebo: only the book's first 2 trades of the day | 72 | 72 % | 10 % | 85 % | 97 % | 49 % | 49 % | 33 % | -349 | +10.1 |
| placebo: only the book's first 3 trades of the day | 72 | 78 % | 6 % | 97 % | 97 % | 67 % | 67 % | 60 % | -323 | +94.5 |
| placebo: only the book's first 4 trades of the day | 72 | 83 % | 7 % | 89 % | 97 % | 62 % | 49 % | 29 % | -301 | +46.0 |
| placebo: skip half of all trades at random (10 draws each) | 720 | 66 % | 19 % | 76 % | 86 % | 48 % | 26 % | 14 % | -166 | -8.3 |

(With nothing cut, 9 of 72 recipes end above 1 lakh at rule prices and 2 with the cost stand-in.)

### 7f. More trades on top of the core: apex_edge > spot_orb45 plus fillers chosen walk-forward

The core is kept first; below it come the top 1, 2 or 3 books of each walk-forward ranking (36 rankings on pattern books), chosen on prior days only. `rested` = the fillers (not the core) rest after their own 2nd loss of the day.

| design | period | variants | variants compounding ABOVE core alone (rule price) | above core alone (cost stand-in) | with fewer losing days than core | with more losing days | trades (average) | losing days (average) | sum % (average, rule price) | 1 lakh compounded (middle variant, rule price) | 1 lakh compounded (middle variant, cost stand-in) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| core alone | all 30 days | 1 |  |  |  |  | 93 | 9 | +398.1 | 1,557,393 | 1,130,433 |
| core + fillers, no rest | all 30 days | 27 | 0 | 0 | 0 | 27 | 421 | 14.5 | +214.2 | 37,707 | 17,141 |
| core + fillers, fillers rested | all 30 days | 27 | 0 | 0 | 2 | 20 | 148 | 10.8 | +340.3 | 577,241 | 385,693 |
| core + fillers, fillers rested after 1st loss | all 30 days | 27 | 5 | 4 | 3 | 19 | 121 | 11.0 | +361.1 | 901,534 | 607,577 |
| core alone | 9 Nov-1 Dec (15 days) | 1 |  |  |  |  | 45 | 5 | +216.6 | 496,770 | 425,796 |
| core + fillers, no rest | 9 Nov-1 Dec (15 days) | 27 | 2 | 0 | 0 | 22 | 213 | 7.4 | +168.5 | 145,661 | 57,719 |
| core + fillers, fillers rested | 9 Nov-1 Dec (15 days) | 27 | 6 | 3 | 5 | 2 | 77 | 4.9 | +217.5 | 418,570 | 328,573 |
| core + fillers, fillers rested after 1st loss | 9 Nov-1 Dec (15 days) | 27 | 7 | 7 | 4 | 7 | 61 | 5.1 | +211.5 | 407,666 | 330,890 |
| core alone | 2 Dec-22 Dec (15 days) | 1 |  |  |  |  | 48 | 4 | +181.5 | 313,504 | 265,487 |
| core + fillers, no rest | 2 Dec-22 Dec (15 days) | 27 | 0 | 0 | 0 | 21 | 208 | 7.0 | +45.7 | 50,980 | 18,517 |
| core + fillers, fillers rested | 2 Dec-22 Dec (15 days) | 27 | 1 | 1 | 1 | 22 | 71 | 5.9 | +122.8 | 165,659 | 132,054 |
| core + fillers, fillers rested after 1st loss | 2 Dec-22 Dec (15 days) | 27 | 6 | 6 | 1 | 20 | 60 | 5.9 | +149.6 | 206,380 | 173,179 |

### 7g. The core on the days after it was first chosen (28 Nov)

apex_edge + spot_orb45 was named as the live pool on 28 Nov. The days from 30 Nov on are therefore days that choice had not seen.

| design | period | days | LOSING days | winning days | trades | won | sum % (rule price) | 1 lakh compounded (rule price) | sum % (ask/bid where recorded) | 1 lakh (ask/bid mix) | sum % (cost stand-in) | 1 lakh compounded (cost stand-in) | losing days (cost stand-in) | worst day % | better / worse / same as live | 1 lakh without best 2 days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LIVE ACCOUNT (as it traded) | 30 Nov-22 Dec (17 days) | 17 | **11** | 6 | 89 | 40 | -27.6 | 24,581 | -43.9 | 20,545 | -58.7 | 17,842 | 11 | -38.4 | 0 / 0 / 17 | 11,293 |
| apex_edge > spot_orb45 | 30 Nov-22 Dec (17 days) | 17 | **5** | 11 | 50 | 24 | +169.3 | 269,965 | +159.7 | 248,249 | +151.8 | 226,876 | 5 | -21.5 | 12 / 3 / 2 | 94,320 |
| apex_edge alone | 30 Nov-22 Dec (17 days) | 17 | **4** | 7 | 36 | 16 | +76.8 | 155,706 | +66.3 | 143,024 | +64.2 | 137,307 | 4 | -12.9 | 13 / 4 / 0 | 111,800 |
| spot_orb45 alone | 30 Nov-22 Dec (17 days) | 17 | **7** | 8 | 16 | 8 | +71.4 | 138,733 | +74.3 | 142,126 | +65.8 | 131,180 | 7 | -20.2 | 12 / 3 / 2 | 62,162 |
| today's pool, no rules | 30 Nov-22 Dec (17 days) | 17 | **10** | 7 | 147 | 69 | +98.7 | 31,487 | +81.9 | 26,738 | +47.3 | 18,608 | 10 | -65.3 | 7 / 5 / 5 | 9,474 |
| R2: today's pool, Leader/others rest after 2nd loss, apex_edge never rested | 30 Nov-22 Dec (17 days) | 17 | **8** | 9 | 94 | 44 | +157.1 | 144,541 | +143.1 | 126,412 | +124.2 | 103,721 | 8 | -30.9 | 9 / 4 / 4 | 68,270 |

| day | expiry day | LIVE trades | LIVE day % (rule price) | core trades | core day % (rule price) | core day % (cost stand-in) | core's trades (book, time in, ret %) |
|---|---|---|---|---|---|---|---|
| 2026-11-09 | yes | 12 | +65.0 | 1 | -10.6 | -11.0 | apex 09:44 -10.6 |
| 2026-11-11 |  | 4 | +10.4 | 3 | +20.4 | +19.2 | apex 09:25 +1.8; apex 10:00 +3.2; orb 13:11 +14.6 |
| 2026-11-12 |  | 3 | +4.3 | 1 | -37.1 | -37.4 | orb 10:00 -37.1 |
| 2026-11-13 |  | 3 | -28.7 | 3 | -10.8 | -11.8 | apex 09:30 -9.6; apex 10:19 +20.6; orb 14:04 -18.2 |
| 2026-11-16 |  | 1 | -14.9 | 1 | -12.0 | -12.4 | orb 10:46 -12.0 |
| 2026-11-17 | yes | 10 | +289.2 | 3 | +32.6 | +31.3 | apex 09:35 -9.8; apex 09:42 +21.9; apex 09:50 +20.5 |
| 2026-11-18 |  | 6 | -24.7 | 5 | +8.6 | +6.7 | apex 09:25 -10.9; apex 09:58 +8.7; orb 12:30 +7.0; apex 13:16 +7.4; apex 14:37 -2.5 |
| 2026-11-19 |  | 1 | +17.0 | 3 | +21.9 | +20.7 | apex 09:36 -10.0; orb 10:00 +12.9; apex 10:26 +20.0 |
| 2026-11-20 |  | 4 | -32.8 | 3 | +77.8 | +76.3 | apex 09:26 +19.8; apex 10:20 +19.8; orb 10:37 +23.9 |
| 2026-11-23 | yes | 30 | -64.8 | 4 | +42.3 | +40.5 | apex 09:27 +19.9; apex 09:37 -9.9; apex 09:59 +19.1; orb 10:51 +10.6 |
| 2026-11-25 |  | 10 | +4.7 | 5 | +47.6 | +45.1 | apex 09:25 +20.2; apex 09:38 -0.1; orb 10:18 +34.3; apex 12:16 +19.9; orb 13:06 -23.7 |
| 2026-11-26 |  | 7 | -5.9 | 5 | +21.8 | +19.8 | apex 09:30 +20.8; apex 09:51 -10.0; orb 10:18 +7.5; apex 11:54 -6.1; apex 13:19 +10.9 |
| 2026-11-27 |  | 5 | +22.4 | 6 | +35.9 | +33.2 | apex 09:33 +2.7; orb 10:25 +17.6; apex 11:38 -9.4; apex 12:05 +0.1; apex 12:42 +11.7; apex 13:49 +11.1 |
| 2026-11-30 |  | 1 | +7.9 | 1 | +7.9 | +7.6 | orb 11:20 +7.9 |
| 2026-12-01 | yes | 1 | -20.2 | 1 | -20.2 | -20.6 | orb 10:01 -20.2 |
| 2026-12-02 |  | 3 | -3.5 | 1 | +4.9 | +4.6 | orb 10:00 +4.9 |
| 2026-12-03 |  | 2 | -15.8 | 0 | +0.0 | +0.0 |  |
| 2026-12-04 |  | 6 | -3.7 | 6 | +6.2 | +4.0 | apex 09:34 -9.8; orb 10:03 +21.8; apex 10:06 -11.9; orb 10:10 -12.4; apex 13:31 +21.4; apex 13:47 +3.1 |
| 2026-12-07 |  | 4 | +3.1 | 2 | +6.7 | +5.9 | apex 09:25 +19.6; orb 10:16 -10.8 |
| 2026-12-08 | yes | 13 | +80.5 | 5 | +123.3 | +119.9 | apex 09:32 +21.3; orb 10:09 +92.6; apex 10:29 -9.8; apex 10:39 +20.6; apex 13:37 -12.1 |
| 2026-12-09 |  | 9 | -9.2 | 1 | +3.0 | +2.6 | orb 10:33 +3.0 |
| 2026-12-10 |  | 3 | -13.6 | 2 | -19.2 | -19.8 | apex 09:39 -10.1; orb 10:43 -10.1 |
| 2026-12-11 |  | 6 | +20.6 | 4 | +18.9 | +17.3 | apex 10:14 -10.2; apex 10:58 +7.3; orb 12:20 +15.8; apex 14:30 +6.6 |
| 2026-12-14 |  | 6 | -28.3 | 3 | +5.3 | +4.2 | apex 09:43 +20.9; apex 10:09 -10.3; apex 10:21 -2.9 |
| 2026-12-15 | yes | 15 | -19.3 | 4 | +16.4 | +14.8 | apex 09:27 -9.7; apex 09:30 +20.9; apex 09:38 -10.4; apex 09:47 +19.0 |
| 2026-12-16 |  | 1 | +1.9 | 3 | -21.5 | -22.4 | apex 09:25 -10.1; apex 10:02 -3.1; orb 12:21 -9.9 |
| 2026-12-17 |  | 5 | -38.4 | 4 | +10.1 | +8.6 | apex 09:38 +19.8; apex 10:03 -10.2; orb 10:34 +8.5; apex 11:01 -5.6 |
| 2026-12-18 |  | 5 | +5.0 | 4 | +28.2 | +26.5 | apex 09:50 -10.1; orb 10:47 +12.6; apex 11:35 +19.9; apex 12:25 +5.5 |
| 2026-12-21 |  | 3 | -15.9 | 1 | -10.6 | -11.0 | orb 10:09 -10.6 |
| 2026-12-22 | yes | 6 | -35.3 | 8 | -1.6 | -4.4 | apex 09:30 +20.4; apex 09:32 -10.3; apex 09:44 -10.2; apex 09:56 -10.4; orb 10:04 -12.0; apex 10:50 -9.6; apex 14:19 +19.5; apex 14:41 +19.2 |

- apex_edge: 72 own trades in the 30 days, average +4.01 % a trade at rule prices, typical hold 13.3 min, average gap between rule price and ask/bid 0.28 % a trade on the 66 trades that have it; first trade of the day typically at 09:33:51.
- spot_orb45: 30 own trades in the 30 days, average +2.56 % a trade at rule prices, typical hold 15.2 min, average gap between rule price and ask/bid -0.15 % a trade on the 26 trades that have it; first trade of the day typically at 10:25:17.

